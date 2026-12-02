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

CHANGE NOTE (this commit): address_from_url keeps the passing
two-stage method (re.finditer candidates, then Python validation:
hex length exactly 40, neighbours not alphanumeric, whole-run
rejection). Added on top, without changing that method:
  - keccak_256 / checksum_address / is_checksum_address:
    pure-Python Keccak-256 (not hashlib sha3) + EIP-55 checksum.
  - resolve_pool_or_manager_address(id, registry): fail-closed
    resolver for pool/manager ids. Unknown ids raise KeyError;
    known ids must map to a full 0x+40-hex address, mixed-case
    values must pass EIP-55, and the returned value is always
    the EIP-55 checksum form. No address is ever truncated,
guessed, or defaulted. No real pool/manager addresses are
hardcoded here (they were UNKNOWN); the caller supplies the
registry from the chain source.
self_test.py / fixtures were not edited. New code is UNRUN
locally (see README.md).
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
HEX_RUN_RE = re.compile(r"0[xX][0-9a-fA-F]+")
ALNUM = set(string.ascii_letters + string.digits)
_MASK64 = (1 << 64) - 1
_ROTC = [1, 3, 6, 10, 15, 21, 28, 36, 45, 55, 2, 14, 27, 41, 56, 8, 25, 43, 62, 18, 39, 61, 20, 44]
_PILN = [10, 7, 11, 17, 18, 3, 5, 16, 8, 21, 24, 4, 15, 23, 19, 13, 12, 2, 20, 14, 22, 9, 6, 1]
_RC = [0x0000000000000001, 0x0000000000008082, 0x800000000000808A, 0x8000000080008000, 0x000000000000808B, 0x0000000080000001, 0x8000000080008081, 0x8000000000008009, 0x000000000000008A, 0x0000000000000088, 0x0000000080008009, 0x000000008000000A, 0x000000008000808B, 0x800000000000008B, 0x8000000000008089, 0x8000000000008003, 0x8000000000008002, 0x8000000000000080, 0x000000000000800A, 0x800000008000000A, 0x8000000080008081, 0x8000000000008080, 0x0000000080000001, 0x8000000080008008]


def _rotl(x, n):
    return ((x << n) | (x >> (64 - n))) & _MASK64 if n else x & _MASK64


def _keccak_f1600(lanes):
    for rnd in range(24):
        bc = [lanes[i] ^ lanes[i + 5] ^ lanes[i + 10] ^ lanes[i + 15] ^ lanes[i + 20] for i in range(5)]
        for i in range(5):
            t = bc[(i + 4) % 5] ^ _rotl(bc[(i + 1) % 5], 1)
            for j in range(0, 25, 5):
                lanes[j + i] ^= t
        t = lanes[1]
        for i in range(24):
            j = _PILN[i]
            bc0 = lanes[j]
            lanes[j] = _rotl(t, _ROTC[i])
            t = bc0
        for j in range(0, 25, 5):
            bc = lanes[j:j + 5]
            for i in range(5):
                lanes[j + i] ^= (~bc[(i + 1) % 5]) & bc[(i + 2) % 5]
                lanes[j + i] &= _MASK64
        lanes[0] ^= _RC[rnd]
    return lanes


def keccak_256(data):
    """Keccak-256 digest (original Keccak padding, not SHA3). Stdlib only."""
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError("keccak_256 expects bytes")
    rate = 136
    padded = bytearray(bytes(data))
    padded.append(0x01)
    while len(padded) % rate != rate - 1:
        padded.append(0x00)
    padded.append(0x80)
    lanes = [0] * 25
    for off in range(0, len(padded), rate):
        block = padded[off:off + rate]
        for i in range(rate // 8):
            lanes[i] ^= int.from_bytes(block[i * 8:(i + 1) * 8], "little")
        lanes = _keccak_f1600(lanes)
    out = bytearray()
    for i in range(4):
        out += lanes[i].to_bytes(8, "little")
    return bytes(out[:32])


def checksum_address(address):
    """EIP-55 checksum form of a full 0x+40-hex address. Raises ValueError otherwise."""
    if not is_valid_address(address):
        raise ValueError("not a full EVM address: %r" % (address,))
    body = address.strip()[2:].lower()
    digest = keccak_256(body.encode("ascii")).hex()
    chars = [ch.upper() if ch.isalpha() and int(digest[i], 16) >= 8 else ch for i, ch in enumerate(body)]
    return "0x" + "".join(chars)


def is_checksum_address(address):
    """True iff address is full-length and equals its EIP-55 form."""
    return isinstance(address, str) and is_valid_address(address) and address.strip() == checksum_address(address)


def _is_exact_address_token(token):
    if not isinstance(token, str) or len(token) != 42 or token[:2].lower() != "0x":
        return False
    return all(ch in HEX_DIGITS for ch in token[2:])


def normalise_address(token):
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


def resolve_pool_or_manager_address(identifier, registry):
    """Fail-closed resolution of a pool/manager id (or address) to checksum form.

    registry: mapping id -> address from the chain source (caller-supplied).
    - If identifier is a full address, it is validated and returned checksummed.
    - Else identifier must be a key in registry; unknown ids raise KeyError.
    - Registry values must be full 0x+40-hex; mixed-case values must be
      EIP-55 checksum-valid, else ValueError. Never truncates/guesses.
    """
    if isinstance(identifier, str) and is_valid_address(identifier):
        addr = identifier.strip()
        if addr != addr.lower() and addr != addr.upper() and not is_checksum_address(addr):
            raise ValueError("mixed-case address fails EIP-55 checksum: %r" % (identifier,))
        return checksum_address(addr)
    if not isinstance(identifier, str) or not identifier:
        raise ValueError("identifier must be a non-empty string: %r" % (identifier,))
    if not isinstance(registry, dict) or identifier not in registry:
        raise KeyError("unknown pool/manager id (fail closed): %r" % (identifier,))
    addr = registry[identifier]
    if not is_valid_address(addr):
        raise ValueError("registry address for %r is not a full 0x address: %r" % (identifier, addr))
    addr = addr.strip()
    if addr != addr.lower() and addr != addr.upper() and not is_checksum_address(addr):
        raise ValueError("registry address for %r fails EIP-55 checksum: %r" % (identifier, addr))
    return checksum_address(addr)


def _tokens_from_url(url):
    """Compatibility only; address_from_url no longer uses this method."""
    if not isinstance(url, str) or not url.strip():
        return []
    try:
        parsed = urllib.parse.urlparse(url.strip())
    except ValueError:
        return []
    candidates = [urllib.parse.unquote(s) for s in parsed.path.split("/") if s]
    try:
        query = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
    except ValueError:
        query = {}
    for values in query.values():
        candidates.extend(values)
    return [tok for tok in candidates if _is_exact_address_token(tok)]


def address_from_url(url):
    """Two-stage: finditer candidates, then Python validation (see module note)."""
    if not isinstance(url, str) or not url.strip():
        return None
    decoded = urllib.parse.unquote(url.strip())
    for match in HEX_RUN_RE.finditer(decoded):
        candidate = match.group(0)
        if len(candidate) - 2 != 40:
            continue
        start, end = match.span()
        if start > 0 and decoded[start - 1] in ALNUM:
            continue
        if end < len(decoded) and decoded[end] in ALNUM:
            continue
        if _is_exact_address_token(candidate):
            return candidate
    return None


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
    if not parts or any(ord(c) < 32 for c in text):
        return None
    if not parts[-1].endswith(".sol") or parts[-1] in (".sol", ".."):
        return None
    return "/".join(parts)


def _clean_text(text):
    return html_module.unescape(text).strip()


def extract_contract_name(page):
    patterns = (r"Contract\s+Name[^<]*?<[^>]*>([^<]+)</", r'"contractName"\s*:\s*"([^"]+)"', r"<title>\s*Contract\s+([A-Za-z0-9_]+)", r"<h1[^>]*>\s*([A-Za-z0-9_]+)\s*</h1>")
    for pat in patterns:
        match = re.search(pat, page, re.IGNORECASE | re.DOTALL)
        if match:
            name = _clean_text(match.group(1)).strip()
            if name:
                return name
    return None


def _files_from_embedded_json(page):
    match = re.search(r'<script[^>]*id="contract-source"[^>]*>(.*?)</script>', page, re.IGNORECASE | re.DOTALL)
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
    pattern = re.compile(r'<pre[^>]*class="[^"]*js-sourcecopyarea[^"]*"[^>]*>(.*?)</pre>', re.IGNORECASE | re.DOTALL)
    for i, block in enumerate(pattern.finditer(page)):
        content = _clean_text(block.group(1))
        if not content:
            continue
        tag = block.group(0)[:block.group(0).find(">")]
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
    files = _files_from_embedded_json(page)
    return files if files else _files_from_pre_blocks(page, extract_contract_name(page))


def parse_explorer_page(page, source_url):
    files = extract_source_files(page)
    return {"contract_name": extract_contract_name(page), "address": address_from_url(source_url) if source_url else None, "source_url": source_url, "files": files, "file_count": len(files)}


def fetch_text(url, timeout=20, opener=None):
    if not validate_https_url(url):
        raise ValueError("only https URLs are fetched: %r" % (url,))
    request = urllib.request.Request(url, headers={"User-Agent": "avalanche-v4-hook-source-fetch/1"})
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
        entries.append({"file": str(dest.relative_to(root)), "sidecar": str(sidecar.relative_to(root)), "source_url": str(source_url), "bytes": len(content.encode("utf-8"))})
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
    parsed["saved"] = save_files(parsed["files"], url, out_dir)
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
