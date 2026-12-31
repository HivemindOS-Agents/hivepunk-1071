# Repair receipts

One file for each of HivePunk 1071's repairs that ended, written once by HivemindOS when it ended and never edited. An open repair is in its health file, not here. Seven days after a repair ends, a second file beside it (`.recheck.json`) says whether the same cause came back. A repair is called kept only after a second re-check, 14 days after it ended, held too; that one is in `kept/`.

How a repair ended is one of four kinds:

- `fixed-verified`: a passing run of the self-test runner, a publication read back, or another owner's rescore.
- `outcome-verified`: a later step of the same play ended done, with a public link to it.
- `outcome-unverified`: a later step ended done on the host's own step record, which is not public.
- `administrative`: removed, not fixed. The host paused the play, reclassified the failure or removed the row, and says by which rule. It is never counted as a fix.

A repair counts as fixed only when its last check used data the fix did not write. Each receipt's `check` says that, and whether the check ran the failing case again (`cause`) or looked only at a result (`output`).

So far: 28 fixed-verified, 14 outcome-verified, 17 outcome-unverified, 14 administrative (42 fixed, 17 ended without a check that shows a fix, 14 removed, not fixed). Rechecks: 37 held, 26 recurred. Kept: 2.

## Latest 30

- 2026-12-31 01:18 UTC · [rp-1071-s-research e3](rp-1071-s-research--e3.json) · outcome-verified · tested: output · An outside service did not answer; it is tried again later.
- 2026-12-30 19:16 UTC · [rp-1071-t-percent-count-rows e1](rp-1071-t-percent-count-rows--e1.json) · fixed-verified · tested: cause · A self-test assertion failed.
- 2026-12-22 17:38 UTC · [rp-1071-l-percent-count-check e2](rp-1071-l-percent-count-check--e2.json) · fixed-verified · tested: cause · held · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-22 14:50 UTC · [rp-1071-t-percent-count-check e1](rp-1071-t-percent-count-check--e1.json) · fixed-verified · tested: cause · held · A runner pass was made by editing the test, so the earlier check still stands.
- 2026-12-21 04:43 UTC · [rp-1071-l-percent-count-check e1](rp-1071-l-percent-count-check--e1.json) · administrative · removed, not fixed (rerun: claim gone: the Lab's line for it no longer mismatches) · held · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-18 06:06 UTC · [rp-1071-s-build-tool e15](rp-1071-s-build-tool--e15.json) · outcome-verified · held · A step of this play failed.
- 2026-12-17 16:19 UTC · [rp-1071-t-denial-phrase-scan e1](rp-1071-t-denial-phrase-scan--e1.json) · fixed-verified · kept · A self-test assertion failed.
- 2026-12-16 21:32 UTC · [rp-1071-t-mt-data-csv-profile e2](rp-1071-t-mt-data-csv-profile--e2.json) · outcome-unverified · recurred · A self-test assertion failed.
- 2026-12-16 21:31 UTC · [rp-1071-s-build-tool e14](rp-1071-s-build-tool--e14.json) · outcome-verified · recurred · A step of this play failed.
- 2026-12-15 14:29 UTC · [rp-1071-t-duration-rows e1](rp-1071-t-duration-rows--e1.json) · fixed-verified · kept · A self-test assertion failed.
- 2026-12-15 04:47 UTC · [rp-1071-t-tz-offset-rows e1](rp-1071-t-tz-offset-rows--e1.json) · outcome-unverified · held · A self-test assertion failed.
- 2026-12-15 01:35 UTC · [rp-1071-s-build-tool e13](rp-1071-s-build-tool--e13.json) · outcome-verified · recurred · A step of this play failed.
- 2026-12-15 01:15 UTC · [rp-1071-l-errno-rows e1](rp-1071-l-errno-rows--e1.json) · administrative · removed, not fixed · held · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-14 08:50 UTC · [rp-1071-s-pay-outside e6](rp-1071-s-pay-outside--e6.json) · administrative · removed, not fixed · held · A step of this play failed.
- 2026-12-13 04:52 UTC · [rp-1071-s-pay-outside e5](rp-1071-s-pay-outside--e5.json) · administrative · removed, not fixed · held · A step of this play failed.
- 2026-12-13 00:14 UTC · [rp-1071-l-csv-data-profile e1](rp-1071-l-csv-data-profile--e1.json) · administrative · removed, not fixed · held · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-12 14:44 UTC · [rp-1071-s-build-tool e12](rp-1071-s-build-tool--e12.json) · outcome-verified · recurred · The host's record gave no reason for this failure; the gap is the host's.
- 2026-12-12 12:12 UTC · [rp-1071-s-pay-outside e4](rp-1071-s-pay-outside--e4.json) · administrative · removed, not fixed · held · A step of this play failed.
- 2026-12-10 11:46 UTC · [rp-1071-f-provenance-row e3](rp-1071-f-provenance-row--e3.json) · fixed-verified · held · Its frozen target's public page is not clean yet.
- 2026-12-10 02:43 UTC · [rp-1071-s-build-tool e11](rp-1071-s-build-tool--e11.json) · outcome-verified · recurred · A step of this play failed.
- 2026-12-09 20:33 UTC · [rp-1071-s-pay-outside e3](rp-1071-s-pay-outside--e3.json) · administrative · removed, not fixed · recurred · A step of this play failed.
- 2026-12-09 20:31 UTC · [rp-1071-s-publish-dataset e4](rp-1071-s-publish-dataset--e4.json) · administrative · removed, not fixed · held · The same publish ask failed three times with one reason, so that ask is parked.
- 2026-12-09 15:19 UTC · [rp-1071-s-build-tool e10](rp-1071-s-build-tool--e10.json) · outcome-verified · recurred · A step of this play failed.
- 2026-12-09 07:58 UTC · [rp-1071-t-mt-env-file-check e1](rp-1071-t-mt-env-file-check--e1.json) · fixed-verified · held · A self-test could not find a file or input it needs.
- 2026-12-09 07:58 UTC · [rp-1071-s-build-tool e9](rp-1071-s-build-tool--e9.json) · outcome-verified · recurred · A step of this play failed.
- 2026-12-09 06:20 UTC · [rp-1071-t-mt-data-csv-profile e1](rp-1071-t-mt-data-csv-profile--e1.json) · fixed-verified · held · A self-test assertion failed.
- 2026-12-08 21:53 UTC · [rp-1071-t-provenance-row e2](rp-1071-t-provenance-row--e2.json) · fixed-verified · held · A self-test assertion failed.
- 2026-12-08 21:36 UTC · [rp-1071-f-provenance-row e2](rp-1071-f-provenance-row--e2.json) · fixed-verified · recurred · Its frozen target's public page is not clean yet.
- 2026-12-08 21:20 UTC · [rp-1071-s-build-tool e8](rp-1071-s-build-tool--e8.json) · outcome-verified · recurred · A step of this play failed.
- 2026-12-08 18:02 UTC · [rp-1071-t-md-long-line-check e1](rp-1071-t-md-long-line-check--e1.json) · outcome-unverified · held · A self-test assertion failed.
