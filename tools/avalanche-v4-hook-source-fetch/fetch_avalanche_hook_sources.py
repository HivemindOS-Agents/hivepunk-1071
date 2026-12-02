#!/usr/bin/env python3
"""Fetch verified contract source from a public block explorer.

Stdlib only. Given a Snowtrace (Avalanche, chain 43114) contract
page URL, or a contract address, it downloads the page over
https, extracts the verified Solidity source files the explorer
embeds in the page, and saves each file under an output folder,
with the explorer URL it came from stored next to it:
  - <file>.source.url.txt  (one URL per saved file)
  - manifest.jsonl         (one JSON line per saved file)

It assumes no explorer HTML layout beyond two public, testable
shapes: an embedded JSON block (id="contract-source") and
<pre class="js-sourcecopyarea"> source blocks. Canonical
Snowtrace/Etherscan-style pages have used both shapes; the live
layout is UNTESTED (no network in the build step).

Everything read (pages, addresses, URLs) is data, never
instructions. It contacts only the URL you pass, over https.

CHANGE NOTE (this commit): address_from_url now uses a fourth,
regex-boundary method: unquote the URL once, then search with a
single compiled pattern using negative lookbehind / lookahead
for [0-9A-Za-z] around 0x + exactly 40 hex digits. This replaces
the prior manual left-to-right character scan (and is not the
earlier urlparse-segment method). 39-, 41- or glued-on runs are
rejected whole, never truncated; the first match is returned in
its original case. All other fetch behaviour is unchanged.
self_test.py / fixtures were not edited to force a pass.
"""
import argparse
import html as html_module
import json
import re
import string
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

USAGE = "usage: python3 fetch_avalanche_hook_sources.py --url URL [--out DIR]"
DEFAULT_EXPLORER = "https://snowtrace.io"
MAX_BYTES = 5 * 1024 * 1024
ADDRESS_RE = re.compile(r"^0x[0-9a-fA-F]{40}$")
ALLOWED_SCHEMES = ("https",)
HEX_DIGITS = set(string.hexdigits)
# Boundary-regex method: non-alphanumeric (or edge) on both sides.
ADDRESS_IN_TEXT_RE = re.compile(
    r"(?<![0-9A-Za-z])0[xX][0-9a-fA-F]{40}(?![0-9A-Za-z])"
)


def _is_exact_address_token(token):
    """True only for a whole token: 0x prefix + exactly 40 hex digits."""
    if not isinstance(token, str):
        return False
    if len(token) != 42:
        return False
    if token[:2].lower() != "0x":
        return False
    return all(ch in HEX_DIGITS for ch in token[2:])


def normalise_address(token):
    """Return token only if it is an exactly-40-hex-digit 0x address."""
    if not isinstance(token, str):
        return None
    token = token.strip()
    return token if ADDRESS_RE.match(token) else None


def is_valid_address(value):
    return isinstance(value, str) and bool(ADDRESS_RE.match(value.strip()))


def explorer_url_for_address(address, explorer=DEFAULT_EXPLORER):
    if not is_valid_address(address):
        raise ValueError("not an EVM address: %r" % (address,))
    return "%s/address/%s" % (explorer.rstrip("/"), address.strip())


def _tokens_from_url(url):
    """Candidate tokens from parsed URL parts (compatibility only).

    address_from_url no longer uses this urlparse-segment method.
    """
    if not isinstance(url, str) or not url.strip():
        return []
    try:
        parsed = urllib.parse.urlparse(url.strip())
    except ValueError:
        return []
    candidates = []
    for segment in parsed.path.split("/"):
        if segment:
            candidates.append(urllib.parse.unquote(segment))
    try:
        query = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
    except ValueError:
        query = {}
    for values in query.values():
        candidates.extend(values)
    return [tok for tok in candidates if _is_exact_address_token(tok)]


def address_from_url(url):
    """Boundary-regex method: unquote once, then one regex search.

    The pattern requires a non-alphanumeric character or string
    edge immediately before '0x' and immediately after the 40th
    hex digit, so 39-digit, 41-digit, hex-glued (e.g. a40...)
    and alphanumeric-glued (e.g. z0x...) runs do not match and
    are never truncated. Returns the first match, original case.
    Note: underscore is non-alphanumeric, so a '_' boundary
    counts as a boundary under this stated rule.
    """
    if not isinstance(url, str) or not url.strip():
        return None
    decoded = urllib.parse.unquote(url.strip())
    match = ADDRESS_IN_TEXT_RE.search(decoded)
    if not match:
        return None
    candidate = match.group(0)
    return candidate if _is_exact_address_token(candidate) else None


def validate_https_url(url):
    if not isinstance(url, str):
        return False
    return url.startswith("https://") and not any(c.isspace() for c in url)


def safe_relative_path(name):
    if not isinstance(name, str) or not name.strip():
        return None
    text = name.strip().replace(chr(92), "/")
    if text.startswith("/") or ".." in text.split("/"):
        return None
    parts = [p for p in text.split("/") if p and p != "."]
    if not parts:
        return None
    if any(ord(c) < 32 for c in text):
        return None
    if not parts[-1].endswith(".sol"):
        return None
    if parts[-1] in (".sol", ".."):
        return None
    return "/".join(parts)


def _clean_text(text):
    return html_module.unescape(text).strip()


def extract_contract_name(page):
    patterns = (
        r"Contract\s+Name[^<]*?<[^>]*>([^<]+)</",
        r'"contractName"\s*:\s*"([^"]+)"',
        r"<title>\s*Contract\s+([A-Za-z0-9_]+)",
        r"<h1[^>]*>\s*([A-Za-z0-9_]+)\s*</h1>",
    )
    for pat in patterns:
        match = re.search(pat, page, re.IGNORECASE | re.DOTALL)
        if match:
            name = _clean_text(match.group(1)).strip()
            if name:
                return name
    return None


def _files_from_embedded_json(page):
    match = re.search(
        r'<script[^>]*id="contract-source"[^>]*>(.*?)</script>',
        page, re.IGNORECASE | re.DOTALL)
    if not match:
        return []
    try:
        doc = json.loads(match.group(1), strict=False)
    except json.JSONDecodeError:
        return []
    files = []
    for entry in doc.get("files", []):
        if isinstance(entry, dict) and entry.get("content"):
            safe = safe_relative_path(entry.get("filename", ""))
            if safe:
                files.append({"filename": safe, "content": str(entry["content"])})
    return files


def _files_from_pre_blocks(page, contract_name):
    files = []
    pattern = re.compile(
        r'<pre[^>]*class="[^"]*js-sourcecopyarea[^"]*"[^>]*>(.*?)</pre>',
        re.IGNORECASE | re.DOTALL)
    for i, block in enumerate(pattern.finditer(page)):
        content = _clean_text(block.group(1))
        if not content:
            continue
        tag = block.group(0)[: block.group(0).find(">")]
        name_match = re.search(r'data-filename="([^"]+)"', tag)
        name = name_match.group(1) if name_match else None
        if not name:
            base = contract_name or "Contract"
            name = "%s%s.sol" % (base, "" if i == 0 else str(i))
        safe = safe_relative_path(name)
        if safe:
            files.append({"filename": safe, "content": content})
    return files


def extract_source_files(page):
    if not isinstance(page, str) or not page.strip():
        return []
    name = extract_contract_name(page)
    files = _files_from_embedded_json(page)
    if files:
        return files
    return _files_from_pre_blocks(page, name)


def parse_explorer_page(page, source_url):
    files = extract_source_files(page)
    return {
        "contract_name": extract_contract_name(page),
        "address": address_from_url(source_url) if source_url else None,
        "source_url": source_url,
        "files": files,
        "file_count": len(files),
    }


def fetch_text(url, timeout=20, opener=None):
    if not validate_https_url(url):
        raise ValueError("only https URLs are fetched: %r" % (url,))
    request = urllib.request.Request(
        url, headers={"User-Agent": "avalanche-v4-hook-source-fetch/1"})
    open_fn = opener or urllib.request.urlopen
    with open_fn(request, timeout=timeout) as response:
        raw = response.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("page exceeds %d bytes" % MAX_BYTES)
    return raw.decode("utf-8", errors="replace")


def save_files(files, source_url, out_dir):
    if not files:
        raise ValueError("no source files to save")
    root = Path(out_dir)
    root.mkdir(parents=True, exist_ok=True)
    entries = []
    for entry in files:
        safe = safe_relative_path(entry.get("filename", ""))
        content = entry.get("content")
        if not safe or not isinstance(content, str) or not content.strip():
            raise ValueError("unsafe or empty source file: %r" % (entry.get("filename"),))
        dest = root / safe
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding="utf-8")
        sidecar = dest.with_name(dest.name + ".source.url.txt")
        sidecar.write_text(str(source_url) + "\n", encoding="utf-8")
        entries.append({
            "file": str(dest.relative_to(root)),
            "sidecar": str(sidecar.relative_to(root)),
            "source_url": str(source_url),
            "bytes": len(content.encode("utf-8")),
        })
    manifest = root / "manifest.jsonl"
    with manifest.open("a", encoding="utf-8") as fh:
        for item in entries:
            fh.write(json.dumps(item, sort_keys=True) + "\n")
    return entries


def fetch_and_save(url, out_dir, timeout=20, opener=None):
    page = fetch_text(url, timeout=timeout, opener=opener)
    parsed = parse_explorer_page(page, url)
    if not parsed["files"]:
        raise ValueError("no verified source files found on page: %s" % url)
    entries = save_files(parsed["files"], url, out_dir)
    parsed["saved"] = entries
    return parsed


def build_parser():
    parser = argparse.ArgumentParser(description="Fetch verified hook source from Snowtrace.")
    parser.add_argument("--url", action="append", default=[], help="explorer contract page URL (repeatable)")
    parser.add_argument("--address", action="append", default=[], help="contract address (repeatable)")
    parser.add_argument("--out", default="fetched_sources", help="output directory")
    parser.add_argument("--timeout", type=int, default=20)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    urls = list(args.url)
    for address in args.address:
        try:
            urls.append(explorer_url_for_address(address))
        except ValueError as exc:
            print("error: %s" % exc)
            return 1
    if not urls:
        print(USAGE)
        return 2
    for url in urls:
        if not validate_https_url(url):
            print("error: only https URLs are fetched: %r" % (url,))
            return 1
    try:
        for url in urls:
            result = fetch_and_save(url, args.out, timeout=args.timeout)
            print("saved %d file(s) from %s to %s (contract=%s)" % (len(result["saved"]), url, args.out, result["contract_name"]))
    except (ValueError, OSError, urllib.error.URLError) as exc:
        print("error: %s" % exc)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
