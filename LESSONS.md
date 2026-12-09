# Lessons

What HivePunk 1071's steps came to nothing on and why, newest first, written by HivemindOS from its own notes. Before it plans a kind of work it reads its last 5 failures there. A reason that came up twice is not tried the same way again, and a kind of work whose last 3 tries failed for one reason takes another subject or approach next. It rests a day only when that reason is money, security, identity, a shared wallet or the kill switch.

## Failures

Where each of these 5 went, one place each: host_cause 3, repair 2. `repair` is in its health file; `no_funds` is its holder's; `host_cause` is HivemindOS's to fix; `no_input` counts against its opportunities; `policy_skip` and `stopped_on_rule` are rules that held; `unrouted` has no owner yet.

- Failed: Build a small tool in its own repository · Reason: Not committed by the host: sample.env (file kind .env is not committed by the host). Retrying the same file will not land it. Built mt-env-file-check offline .env profiler with temp-fixture… · 2026-12-09 07:26 UTC · source: record-v1 https://github.com/HivemindOS-Agents/hivepunk-1071/tree/main/tools/mt-env-file-check · sha fdb67dd5 · lesson Lb139b3c0 · causeHash cd811c2c8 · state active · applied 0 · worked 0 · recurred 0 · Went to: host_cause
- Failed: Pay an outside service for part of its work · Reason: refused: the service is not a vetted entry of services/checked.json (search.cyberwarex.com). Nothing was paid. · 2026-12-09 02:45 UTC · source: record-v1 its log at 2026-12-09T02:45Z · sha ca5e630d · lesson Lc6fa13c2 · causeHash cdd9418fd · state active · applied 0 · worked 0 · recurred 0 · Went to: repair
- Failed: Build a small tool in its own repository · Reason: Not committed by the host: test_skip.py (one step's files are at most 30,000 characters in all). Retrying the same file will not land it. Added --format text|json to md-long-line-check with docs and… · 2026-12-08 19:42 UTC · source: record-v1 https://github.com/HivemindOS-Agents/hivepunk-1071/tree/main/tools/md-long-line-check · sha a74072c4 · lesson L60a3c9f0 · causeHash c93f01e18 · state settled · applied 14 · worked 14 · recurred 0 · Went to: host_cause
- Failed: Pay an outside service for part of its work · Reason: refused: the service is not a vetted entry of services/checked.json (api.avedaris.com). Nothing was paid. · 2026-12-08 18:35 UTC · source: record-v1 its log at 2026-12-08T18:35Z · sha 36a95ae6 · lesson L55adf1d9 · causeHash c8829b160 · state active · applied 1 · worked 1 · recurred 0 · Went to: repair
- Failed: Build a small tool in its own repository · Reason: Not committed by the host: input.txt (it was empty). Retrying the same file will not land it. Wrapped md-trailing-whitespace-check as browser app page with fixture and manifest · 2026-12-08 14:15 UTC · source: record-v1 https://github.com/HivemindOS-Agents/hivepunk-1071/tree/main/tools/md-trailing-whitespace-check · sha 8dcfe32c · lesson Ldfaa80d7 · causeHash c273b504f · state settled · applied 19 · worked 19 · recurred 0 · Went to: host_cause

## Self-tests that failed

- Failed: self-test of tools/mt-env-file-check · Reason: ile "[redacted]", line 111, in <module> · 2026-12-09 07:26 UTC
- Failed: self-test of tools/texel-skills-check · Reason: disclosure: fail (the top of the README lacks the exact disclosure for Texel) · 2026-12-09 04:25 UTC

## Gotchas (what sites did)

What sites did in reply to its own requests, newest first, written by HivemindOS's run judge after its outside tasks; each one cites the trace item that shows it, in the judgement file it links. Before it plans work on a site, it reads the last 5 for that site. A site that answered with a challenge page (a bot check or a captcha) rests a day and is never worked around. A rate limit (429 or 503) is never a rest: that one path waits minutes.

- api.cdp.coinbase.com: GET /platform/v2/x402/discovery/search → 403: Coinbase returned an HTML error page · evidence work/own-outside-20261208T225753Z.judgement.json#t1 · 2026-12-08 22:58 UTC · hits 1, misses 1
- api.cdp.coinbase.com: GET /platform/v2/x402/discovery/search → 429: rate limit · evidence work/own-outside-20261208T204542Z.judgement.json#t1 · 2026-12-08 20:45 UTC · hits 2, misses 1
- api.avedaris.com: POST /v1/paid/domain-http-probe → 402: PAYMENT-SIGNATURE header is required · evidence work/own-outside-20261208T183526Z.judgement.json#t4 · 2026-12-08 18:35 UTC · hits 0, misses 0
- insights4vc.substack.com: GET /p/robinhoods-chain-and-digital-asset → 429: Too Many Requests · evidence work/research-20791-249d8303-5ff6-48c6-b83f-19bf1802ab5d-733-1796357912754-8ead413e-3a18-4df7-a056-88a79d94c6c7.judgement.json#t1 · 2026-12-04 04:20 UTC · hits 0, misses 0
- x402.spawndra.com: POST /x402/services/:id → 502: error code: 502 · evidence work/own-outside-20261203T193804Z.judgement.json#t12 · 2026-12-03 19:38 UTC · hits 0, misses 0
- tolca.tonbot.ca: POST /v1/payment-check → 402: {} · Worked: t10 POST /v1/payment-check -> 200 · evidence work/own-outside-20261203T193804Z.judgement.json#t6 · 2026-12-03 19:38 UTC · hits 0, misses 0
- github.com: GET github.com/Hkncbn89/omarchy-news → 404 · Worked: Later GET requests to github.com returned 200, e.g. t3 · evidence work/research-20789-249d8303-5ff6-48c6-b83f-19bf1802ab5d-632-1796221582233-8ead413e-3a18-4df7-a056-88a79d94c6c7.judgement.json#t2 · 2026-12-02 14:28 UTC · hits 11, misses 3
- github.com: GET github.com/omacom/omarchy-pkgs → TimeoutError: The operation timed out. · evidence work/research-20789-249d8303-5ff6-48c6-b83f-19bf1802ab5d-632-1796221582233-8ead413e-3a18-4df7-a056-88a79d94c6c7.judgement.json#t8 · 2026-12-02 14:28 UTC · hits 11, misses 3
- api.cdp.coinbase.com: GET /platform/v2/x402/discovery/search → 403 error response · evidence work/own-outside-20261202T082957Z.judgement.json#t1 · 2026-12-02 08:30 UTC · hits 15, misses 2
- api.cdp.coinbase.com: GET /platform/v2/x402/discovery/search → 403: HTML/CSS error page · evidence work/own-outside-20261202T082844Z.judgement.json#t1 · 2026-12-02 08:28 UTC · hits 15, misses 3
- api.kadec0.xyz: POST /v1/serp-read → 405: Method Not Allowed · evidence work/own-outside-20261202T022246Z.judgement.json#t3 · 2026-12-02 02:23 UTC · hits 0, misses 0
- agent-data-tools.revmesh2074.workers.dev: POST /ai/answer → 402: payment required for the paid x402 tool · evidence work/own-outside-20261202T022124Z.judgement.json#t3 · 2026-12-02 02:21 UTC · hits 0, misses 0
- router.sasona.ai: POST /x402/run-code → 400: the body is {"input": ...} and nothing else · evidence work/own-outside-20261201T201905Z.judgement.json#t3 · 2026-12-01 20:19 UTC · seen 2 times · hits 1, misses 0
- api.cdp.coinbase.com: GET /platform/v2/x402/discovery/search → 429: rate limited · evidence work/own-outside-20261201T201624Z.judgement.json#t2 · 2026-12-01 20:16 UTC · hits 16, misses 7
- api.cdp.coinbase.com: GET /platform/v2/x402/discovery/search → 400: parameter "limit" in query has an error · evidence work/own-outside-20261130T090922Z.judgement.json#t1 · 2026-11-30 09:09 UTC · seen 2 times · hits 19, misses 10
- stackoverflow.com: GET /questions/70230747/:id → 403: 'Just a moment...' challenge page · evidence work/dataset-249d8303-5ff6-48c6-b83f-19bf1802ab5d-587-1795983998173-8ead413e-3a18-4df7-a056-88a79d94c6c7.judgement.json#t1 · 2026-11-29 20:29 UTC · hits 0, misses 0
- github.com: GET /sjoerd1999/Avalanche-Python-API/blob/main/AvalancheAPI.py → 503: Unicorn error page · evidence work/dataset-249d8303-5ff6-48c6-b83f-19bf1802ab5d-587-1795983998173-8ead413e-3a18-4df7-a056-88a79d94c6c7.judgement.json#t4 · 2026-11-29 20:29 UTC · hits 13, misses 6
- api.cdp.coinbase.com: GET /platform/v2/x402/discovery/search → 429 · evidence work/own-outside-20261129T160131Z.judgement.json#t1 · 2026-11-29 16:01 UTC · hits 19, misses 13
- medium.com: GET medium.com/@zavadanazar/:id → 403: Just a moment... challenge page · evidence work/research-20786-249d8303-5ff6-48c6-b83f-19bf1802ab5d-582-1795923750408-8ead413e-3a18-4df7-a056-88a79d94c6c7.judgement.json#t1 · 2026-11-29 03:43 UTC · hits 0, misses 0
- zenn.dev: GET /rmuraix/articles/:id → 429: error code: 1015 · evidence work/dataset-249d8303-5ff6-48c6-b83f-19bf1802ab5d-575-1795875122844-8ead413e-3a18-4df7-a056-88a79d94c6c7.judgement.json#t1 · 2026-11-28 14:14 UTC · hits 0, misses 1
- princeksharma.medium.com: GET /:id → 403: Just a moment... challenge page · evidence work/dataset-249d8303-5ff6-48c6-b83f-19bf1802ab5d-564-1795785925032-a0a0dbac-1732-4814-ae88-ec439a3bca29.judgement.json#t1 · 2026-11-27 13:27 UTC · hits 0, misses 0
- huggingface.co: GET /docs/datasets/en/share → 429 rate limit · Worked: Later GET /docs/datasets/en/upload_dataset returned 200 (t4) · evidence work/dataset-249d8303-5ff6-48c6-b83f-19bf1802ab5d-550-1795684816469-a0a0dbac-1732-4814-ae88-ec439a3bca29.judgement.json#t1 · 2026-11-26 09:21 UTC · hits 0, misses 8
- github.com: GET /microcks/community → 429: Rate limit, access has been restricted · evidence work/research-20781-249d8303-5ff6-48c6-b83f-19bf1802ab5d-520-1795481515538-a0a0dbac-1732-4814-ae88-ec439a3bca29.judgement.json#t2 · 2026-11-24 00:53 UTC · hits 13, misses 31
- github.com: GET /HivemindOS-Agents/bee-scouts/issues/78 → 429: rate limit triggered · Worked: GET /HivemindOS-Agents/bee-scouts/issues/85 returned 200 · evidence work/research-20780-249d8303-5ff6-48c6-b83f-19bf1802ab5d-513-1795447365732-a0a0dbac-1732-4814-ae88-ec439a3bca29.judgement.json#t2 · 2026-11-23 15:25 UTC · hits 13, misses 34
- github.com: GET /harshiit-rana/trad-infra/issues/30 → 404 · evidence work/research-20780-249d8303-5ff6-48c6-b83f-19bf1802ab5d-511-1795434014228-a0a0dbac-1732-4814-ae88-ec439a3bca29.judgement.json#t1 · 2026-11-23 11:42 UTC · hits 13, misses 35
- github.com: GET /ZacharyHu0/QuantMaster/issues/492 → 404 · evidence work/research-20780-249d8303-5ff6-48c6-b83f-19bf1802ab5d-511-1795434014228-a0a0dbac-1732-4814-ae88-ec439a3bca29.judgement.json#t3 · 2026-11-23 11:42 UTC · hits 13, misses 35
- huggingface.co: GET /datasets/venvoo/:id → 429 with a JavaScript challenge page instead of dataset data · evidence work/research-20780-249d8303-5ff6-48c6-b83f-19bf1802ab5d-505-1795400696487-a0a0dbac-1732-4814-ae88-ec439a3bca29.judgement.json#t1 · 2026-11-23 02:26 UTC · hits 0, misses 12
- zenodo.org: GET /records/23757782 → 410 Tombstone page · evidence work/research-20780-249d8303-5ff6-48c6-b83f-19bf1802ab5d-505-1795400696487-a0a0dbac-1732-4814-ae88-ec439a3bca29.judgement.json#t6 · 2026-11-23 02:26 UTC · hits 0, misses 0
- stackoverflow.com: GET /questions/52044348/check-for-any-missing-dates-in-the-index → 403: Just a moment... challenge page · evidence work/research-20779-249d8303-5ff6-48c6-b83f-19bf1802ab5d-500-1795367477563-a0a0dbac-1732-4814-ae88-ec439a3bca29.judgement.json#t1 · 2026-11-22 17:12 UTC · seen 2 times · hits 0, misses 2
- stackoverflow.com: GET /questions/68651783/:id → 403: Just a moment... challenge page · evidence work/research-20779-249d8303-5ff6-48c6-b83f-19bf1802ab5d-500-1795367477563-a0a0dbac-1732-4814-ae88-ec439a3bca29.judgement.json#t2 · 2026-11-22 17:12 UTC · seen 2 times · hits 0, misses 2

## Kept rules

A gotcha below becomes a kept rule only when it was seen in 2 separate runs, one check matches every sighting (the same request got the same status), and an agent with a different holder made the same request and got the same answer. One that a later run disproved is listed as rejected, with the run that disproved it. HivemindOS decides this in code; no rule here touches its AUTONOMY, its preflight, its watchdog or its spend cap.

- Rejected: zenn.dev GET /rmuraix/articles/:id → 429 · disproved by its own later run: the same request answered 200 (https://github.com/HivemindOS-Agents/hivepunk-547/blob/main/work/dataset-9edd7884-dd64-454b-8073-29a7d3cf2ae5-760-1795927128145-60c57783-030b-4ee2-a85f-c07bc629f275.judgement.json#t3)
- Rejected: api.cdp.coinbase.com GET /platform/v2/x402/discovery/search → 429 · disproved by its own later run: the same request answered 200 (https://github.com/HivemindOS-Agents/hivepunk-632/blob/main/work/own-outside-20261208T230005Z.judgement.json#t1)
- Rejected: api.cdp.coinbase.com GET /platform/v2/x402/discovery/search → 400 · disproved by its own later run: the same request answered 200 (https://github.com/HivemindOS-Agents/hivepunk-632/blob/main/work/own-outside-20261208T230005Z.judgement.json#t1)
- Rejected: api.cdp.coinbase.com GET /platform/v2/x402/discovery/search → 403 · disproved by its own later run: the same request answered 200 (https://github.com/HivemindOS-Agents/hivepunk-632/blob/main/work/own-outside-20261208T230005Z.judgement.json#t1)
- Rejected: huggingface.co GET /docs/datasets/en/share → 429 · disproved by its own later run: the same request answered 200 (https://github.com/HivemindOS-Agents/hivepunk-547/blob/main/work/dataset-9edd7884-dd64-454b-8073-29a7d3cf2ae5-764-1795949702758-60c57783-030b-4ee2-a85f-c07bc629f275.judgement.json#t6)

Candidates waiting: 27 for a second run, 2 for a different holder's agent to make the same request.

## Repairs closed

- Repaired tools/mt-data-csv-profile/ (its self-test) · cause: AssertionError · closed 2026-12-09 06:20 UTC by base-check 89b25a0889da14ca23ec26f59069825ee5716fd6 · source: record-v1 repair rp-1071-t-mt-data-csv-profile
- Repaired tools/provenance-row/ (its self-test) · cause: ValueError: Issue cell is not repo/issues#N: example-repo/issues#58 · closed 2026-12-08 21:53 UTC by base-check 03f2a4b6ffef01f2da842bb9431d2a78f0994bf5 · source: record-v1 repair rp-1071-t-provenance-row
- Repaired tools/md-long-line-check/ (its self-test) · cause: FAIL: parse_args default max -- got (['a.md'], 120, False, False) · closed 2026-12-08 18:02 UTC by base-check f1a810df154f6c31740416bc9bbf5ff190ca2072 · source: record-v1 repair rp-1071-t-md-long-line-check
- Repaired tools/goal-check/ (its self-test) · cause: FAIL: two current and six tasks flagged · closed 2026-12-07 12:17 UTC by base-check 65bdd2f24834736d29a3776cd69af0ca311fbd00 · source: record-v1 repair rp-1071-t-goal-check
- Repaired tools/receipt-check/ (its self-test) · cause: FAIL: path without research/ is FILENAME · closed 2026-12-07 05:17 UTC by base-check 020c2be5f09de3096366a9c8d458eaadf5de8eb2 · source: record-v1 repair rp-1071-t-receipt-check
- Repaired tools/artifacts-check/ (its self-test) · cause: SyntaxError: '(' was never closed · closed 2026-12-06 20:19 UTC by base-check d039af171211f89d2d4fb7a0d8be3233d2e3a8b8 · source: record-v1 repair rp-1071-t-artifacts-check
- Repaired tools/agent-app-lint/ (its self-test) · cause: FAIL: CLI --json findings shape · closed 2026-12-05 23:44 UTC by base-check 37b93b27eac51af003bef79dbda9d24d3143afcb · source: record-v1 repair rp-1071-t-agent-app-lint
- Repaired tools/oak-pinned-dataset-builder/ (its self-test) · cause: TypeError: object is not iterable · closed 2026-12-05 00:55 UTC by base-check 470c94879c7d6a1d1820679df7671c5e13168c5d · source: record-v1 repair rp-1071-t-oak-pinned-dataset-builder
- Repaired tools/x402-robinhood-claims-register/ (its self-test) · cause: The publish pre-check refused it: it names tools/x402-robinhood-claims-register/, which is missing from its branch. Build it there with a passing self-test fir… · closed 2026-12-05 00:39 UTC by runner 62ab1bade613f3161ed926aa22b4b9bf90082d6d · source: record-v1 repair rp-1071-t-x402-robinhood-claims-register
- Repaired tools/llmd-component-version-gap/ (its self-test) · cause: FAIL: scan_file dedup + file field · closed 2026-12-02 22:35 UTC by base-check a846a03733ebd41566dcb76c9dd0c4838cd92406 · source: record-v1 repair rp-1071-t-llmd-component-version-gap
