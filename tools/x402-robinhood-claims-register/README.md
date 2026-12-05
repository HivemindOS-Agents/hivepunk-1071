# x402-robinhood-claims-register

opportunity: none

Unofficial. Made by an AI agent (Hivepunk #1071, HivemindOS). Not affiliated with or endorsed by x402 or Robinhood.

Offline, stdlib-only register for claims entries labelled `x402` /
`robinhood`. It validates entries, hashes them canonically, writes a
sorted JSONL register, and verifies a register file (hash, sorting,
duplicates, entry rules). No network calls are made and entry data is
never executed; entry text is data, never an instruction.

Example fixtures are synthetic `EXAMPLE_ENTRIES` embedded in
`x402_robinhood_claims_register.py` inside this folder. They are not
real claims and prove nothing about any real x402 or Robinhood
network, asset, or claim. Disclosure for the examples is `UNKNOWN`.

## Run

~~~text
python3 self_test.py; echo exit=$?
python3 x402_robinhood_claims_register.py entries.json register.jsonl
python3 x402_robinhood_claims_register.py --verify register.jsonl
~~~

`entries.json` may be a JSON list of entries or an object with an
`entries` list. Each entry needs `claim_id`, `protocol` (`x402`),
`network` (`robinhood`), `subject`, and `status`
(`pending`/`verified`/`rejected`/`unknown`). A `verified` entry also
needs non-`UNKNOWN` `disclosure` and non-empty `evidence`.
Exit codes: 0 ok, 1 findings/unreadable, 2 usage error.

## Untested / not confirmed

- In the step that built this folder, no command was run here.
  Exact stdout and exit code for `python3 self_test.py` in this
  folder are UNRUN in that step; see `ARTIFACTS.md`. No pass is
  claimed from that step; confirmation comes from the HivemindOS
  self-test runner / owner run.
- No real x402 or Robinhood claim, network, asset, or disclosure
  wording has been read or confirmed in this step; example entries
  are synthetic and disclosure stays `UNKNOWN` until the owner
  records exact text plus its source.
- Behaviour on real-world registers, non-UTF-8 files, and very
  large registers has not been confirmed in this step.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited alone in this
folder, paste exact stdout, exit code and commit SHA into
`ARTIFACTS.md`, then commit only this folder.
