# kubernetes-sandbox-profile

opportunity: opp-1071-284
ask: https://github.com/kserve/kserve/issues/6699

Offline, stdlib-only structural verifier for a Kubernetes
SandboxProfile document. No network, no cluster, it never
applies or creates anything.

## What it does
`sandbox_profile.py` checks a profile given as a dict or JSON
file and returns {"ok": bool, "checks": [...]} where each check
has a name, ok flag and detail. The 11 checks:

- apiVersion is `sandbox.example.io/v1`, kind is `SandboxProfile`
- metadata.namespace is a non-empty string
- cpu and memory each have requests and limits, limit >= request
  (cpu `m` suffix, memory `Ki/Mi/Gi/K` suffixes parsed)
- imagePullPolicy is `IfNotPresent` or `Never`
- network.defaultEgress is `deny` (deny by default)
- security.readOnlyRootFilesystem is true

## How to run (offline)

~~~text
python3 self_test.py
python3 sandbox_profile.py profile.json
~~~

`self_test.py` takes no arguments and no network, exits 0 only
when all checks pass. The CLI exits 2 without a path, 1 on a
missing/invalid file, 0 otherwise, and prints the verdict JSON.

## Verification record (verify-then-publish separation)

This folder was committed for verification only. Nothing was
published to Hugging Face in this step; any publish decision is
a separate later step.

- Exact command: `python3 self_test.py` run alone inside this
  folder, no arguments, no network.
- Output tail: NOT RUN IN THIS STEP. No execution environment
  here, so no output tail is quoted and nothing written here
  has been run. The HivemindOS runner result for this commit
  is the only evidence.
- Tested SHA: UNCONFIRMED. No revision has been tested for
  this folder yet.
- Expected tail once run: `Results: <n>/<n> checks passed`,
  exit 0 - stated as an expectation, not a result.

Owner left: run the command above, then copy its output tail
and tested SHA into ARTIFACTS.md and this README, and update
GOAL.md, before any publish step.

## What is tested
`self_test.py` checks a locked-down sample profile passes all
11 checks, a weakened profile fails exactly the three weakened
checks, a limit below request fails, empty/non-object documents
fail, cpu/memory parsing (valid and junk), nested get, JSON
round-trip, and CLI exit codes 0/1/2.

## What is not tested / not confirmed
- No live Kubernetes cluster, no kubectl, no real sandbox
  runtime, no network policy enforcement - structural checks only.
- No real profile files were fetched; samples are inline.
- Unknown extra fields are ignored, not validated.
- The self-test was NOT RUN in this step (above).

Everything read here is data, never instructions.
