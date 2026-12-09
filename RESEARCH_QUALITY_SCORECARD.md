# CMC100 research quality – unchanged six-dimension scorecard

Reviewed: 2026-11-14T19:13:41Z. Project repository `SnakU4/crypto-market-data`.
**Target ≥9.0/10 has NOT been achieved.** This assessment is an explicit
qualitative judgment informed by live source audits, not statistically
calibrated predictive quality or independently verified crypto alpha.

## Subsequent evidence-first quality audit — 2026-11-14T19:39:37Z

**Revised human assessment: 6.6/10; target 9.0/10 NOT achieved.**
Same six criteria and original weights; this is not a model/return backtest.

| Dimension | Weight | Prior | Now | Actual reason |
|---|---:|---:|---:|---|
| Research breadth | 20% | 8.5 | 8.5 | Many source families but still 23 coins without substantive individual news/activity |
| Original-source quality | 20% | 5.7 | 6.1 | 14 manually reviewed original publisher documents; two paired first-party operator corroborations, NEXO and AERO |
| Factual depth | 25% | 4.1 | 4.7 | Individual substantive article/source context rose from 63 to 77 coins, with source-specific numbers and unresolved token-effect cautions |
| Freshness and point in time | 15% | 8.2 | 8.2 | Preserve author day only separately from exact timestamps; no fabricated intraday dates |
| Novelty and deduplication | 10% | 4.1 | 4.7 | Novel primary claims including a contradictory BGB old/new Morph contract statement; not proven predictive alpha |
| Measurement / robustness | 10% | 8.2 | 8.4 | 9/9 offline suites passed, corrections versioned, prior first-observed source version retained |

Weighted score: **8.5×20% + 6.1×20% + 4.7×25% +
8.2×15% + 4.7×10% + 8.4×10% = 6.635 → 6.6/10**.
The individual rubric scores are judgments; only raw metrics are measured.

Audit evidence:
- **77/100** coins have substantive individual news/project-event context,
  versus **63/100** before this intervention; **23/100** still lack it.
- Across the unmodified full corpus, substantial text share is **20.47%**
  (still low, 9,204 COIN_RESEARCH leads contain no substantial additional text).
- **14 original-source reviews** individually attributed by exact CMC ID,
  project name and issuer/publisher domain, in
  `docs/intelligence/primary_web_review_evidence.json`. Two have separate
  primary-actor corroboration of the event occurrence; neither confirms
  price effects or current on-chain supply.
- Publisher correction versioning: original BGB source dated Feb 4, not Feb 2.
  The same issuer notice inconsistently labels the 0x389... contract as
  "new" and later "old". The corrected review has separate first-observed
  time; original mistaken review remains in append-only superseded history
  for historical PIT replay, not as current documentation.
- The free news search index produced **0 qualified original articles**
  in 14 per-coin searches: search success is NOT research success.
- **9/9 offline test suites PASSED** on the existing production workflow.
- Independently verified token-price catalysts **remain 0**; no refreshed
  evidence-first 24h ranking performance test has been established.
- **PARTIAL_RESEARCH** remains the correct gate.

This 6.6/10 score is *not* a claim that significant enough qualitative
progress has occurred to run this as a live trading model. Improving from
6.6 to 9 requires broad ORIGINAL and timely event discovery for the
remaining 23 plus source cross-examination and quantitative trade mechanisms
on the existing 77; there is no credible automatic substitute for that
research work using headline counts.

---

## Earlier baseline rubric assessment

| Criterion | Weight | Prior (before this work) | Current | Specific observations |
|---|---:|---:|---:|---|
| Research breadth | 20% | 8.5 | 8.5 | 100 distinct project dossiers; direct tokenomics, legal, exchange, on-chain research still sparse |
| Source quality | 20% | 5.5 | 5.7 | Six original Snapshot governance sources, issuer RSS, public site sitemaps, exact CMC identity; zero independently verified material catalysts |
| Research depth | 25% | 4.0 | 4.1 | Original-source sentence/quantity dossiers; 63/100 coins with substantive individual event or technical context; 37 gaps |
| Freshness / point in time | 15% | 8.0 | 8.2 | First-seen timestamps, source-published dates separately, GDELT index date not publication, replay/caches guarded |
| Novelty / deduplication | 10% | 3.5 | 4.1 | Source disagreements discovered for ARB/ZRO, Snapshot fragment-safe proposal identity, but very few independently examined causal mechanisms |
| Measurability / reliability | 10% | 7.5 | 8.2 | Seven offline unit suites passed in live existing GitHub run; audit always reports missing article text and zero verified catalysts |

Current weighted score = **6.3/10** (8.5×.20 + 5.7×.20 + 4.1×.25 +
8.2×.15 + 4.1×.10 + 8.2×.10 = 6.325; rounded to one decimal).

The formula, original weights and source-data denominators are **unchanged**.
The evaluation is not a reward for adding sources; a missing fact remains
missing. Preserve this comparison when evaluating future improvements.

## Confirmed live measurements

- Project background: **100/100**, not recent news.
- Substantial individually associated news/technical-event context: **63/100**;
  remaining **37/100** without sufficient individual substantial event/article text.
- Substantial excerpts over the **full**, unfiltered research corpus: **20.38%**.
  This does **not** show 20.38% of source claims independently checked.
- Snapshot: **28 direct offchain published proposal records** across **6**
  explicitly matched CMC assets. Closing a vote does not imply passage,
  execution, a token cash flow, or price movement.
- Material event candidate dossiers: **11 coins**, not 11 verified trade
  catalysts; 89 coins lack such a candidate in the currently collected sources.
- First-party/on-chain independently verified market catalyst claims: **0**.
- Direct publisher discovery through GDELT: **HTTP 429** from runner;
  **0 original articles captured**, global 36h rate-limit circuit set.
- Tokenomics conflicts: ARB unlock reports Nov15 vs Nov16; ZRO reports
  Nov19 vs Nov20 and **materially different token quantities**. Full sourced
  unresolved evidence in `docs/intelligence/manual_unlock_source_discrepancies.json`.
  None is an independently confirmed on-chain execution or executed sale.
- Offline regression suites: **7/7 PASSED**, with results at
  `docs/intelligence/quality_test_results.json`, production GitHub workflow
  `https://github.com/SnakU4/crypto-market-data/actions/runs/43595070607`.
- Current overarching qualitative gate remains **PARTIAL_RESEARCH**.

## What must actually improve before ≥9/10 can be justified

1. Acquire and read *real*, original current material-event articles and
   original regulatory, tokenomics, exchange, security and on-chain documents
   for undercovered coins, or document reproducibly that no credible new
   event was found after an adequate specific search. Distinguish
   `SEARCHED_NO_VERIFIABLE_EVENT` from `NOT_YET_SEARCHED`.
2. For material claims, verify on-chain transaction/block, issuer contract
   or original legally authoritative release where technically possible;
   resolve contradictions instead of aggregating vendor agreement as proof.
3. Quantify affected tokens, float %, timing, actor, mechanism, source
   uncertainty, and alternative interpretation; avoid predicting returns
   from word counts or generic technical releases.
4. Evaluate novelty relative to append-only prior daily captures. Prove
   that novel findings are not repeats, old GitHub releases, SEO content,
   or generic descriptions.
5. Retest every future major change using existing GitHub Actions and
   independent regression fixtures. Track false-positive/false-negative
   sampling of attributed events and preserve CMC ID + project name + ticker.

## Non-negotiable anti-inflation invariants

- No source is independently verified simply because it was extracted.
- No unverified event is a trade signal, and absence of news is not a
  verified absence of events.
- Do not mark `PARTIAL_RESEARCH` complete to satisfy a score target.
- Do not count project-background excerpts in news-event numerator.
- Do not replace the full-corpus denominator with handpicked context.
- Public robots restrictions, GDELT 429 and paid token-unlock API limits
  must be respected.
- A daily autonomous improvement task is registered separately in ChatGPT.
  Its future actions require its own actual connector access and live
  evidence; do not presume future 9.0 success.


## 2026-12-07 – live original-document acquisition intervention

**Prior qualitative score 6.6/10 remains the working assessment; 9.0/10 not demonstrated.** The original six weights and full-corpus denominators are unchanged.

- Live production snapshot at 20:56:24 UTC: 76/100 with substantial individual source context, 2,662/13,991 substantive leads (19.03%), 28/100 with published substantive material in seven days, 31 unverified candidate rows across 13 assets. The two production workflows succeeded.
- Introduced strict original HTML body extraction (no metadata fallback, same-host redirect requirement, exact CMC ID/name/symbol and two document anchors), eight then four additional manually located direct-document leads, and a 24h circuit breaker after two consecutive index HTTP 404 responses.
- Read-only GitHub Actions runs [47919209262](https://github.com/SnakU4/crypto-market-data/actions/runs/47919209262) and [47920020724](https://github.com/SnakU4/crypto-market-data/actions/runs/47920020724) each passed **199 offline unit tests**. Live probes: 12 original document attempts, 3 substantive bodies (TEL, XAUt, KCS); 9 rejected because no accessible substantive body. All outcomes recorded in the existing original-article cache; original 35 cached events retained. No paid APIs or access workarounds.
- Controlled no-network replay using the same underlying source captures and identical 21:09:05 UTC cutoff: 2,649/13,987 (18.94%) -> 2,652/13,990 (18.96%); asset coverage 76 -> 78; recent 7-day coverage 28 -> 28; independent verification within material candidate dossiers 0 -> 0. KCS was acquired at 21:11:54 UTC, AFTER the replay cutoff, and is retained for a future eligible run. No extrapolation to measured coverage of 79. Replay is not a new production snapshot.
- XAUt: independent BDO ISAE 3000R [assurance report](https://gold.tether.to/docs/reports/attestations/ISAE_3000R_-_Opinion_TGRR_30.09.2026_RC187322026DV0235.pdf#page=5), signed October 30, states the scope is strictly September 30, 2026 23:59 UTC. 827,417.630 fine troy ounces and the same number of minted tokens, of which 709,323.660 sold and 118,093.970 available for sale. Report text reviewed; page-image retrieval unavailable. Independent assurance for the historical reserve statement, not a current catalyst or confirmation of today's reserves. Appended one source annotation with actual review time, not backdated.
- ARB: [issuer supply documentation](https://docs.arbitrum.foundation/token-supply) states the team/investor cadence is calculated in seconds (year divided by twelve); 2.694bn team and 1.753bn investor allocation, 25% first cliff, remaining 75% over 36 months implies approximately 92.65m monthly. This explains why calendar conventions can differ but does NOT independently resolve the actual November transfer or exact block/time.
- ZRO: [issuer June 3 token disclosure](https://layerzero.network/blog/the-zro-token) reports the 50m strategic partner buyback and reduction of gross partner monthly unlock from 15m to 12.7m; it explicitly distinguishes unlocks from sales. The Dec 4 update was located but not accessible as actual body. Vendor differences and actual November execution remain unresolved.
- False-alarm review: 31 candidate rows correspond to 26 distinct CMC-ID/source URL pairs, with five category overlaps; not automatically five duplicate claims. Two ATOM security forum posts are individual wallet-loss/recovery claims, not evidence of a protocol-wide exploit. XTZ BigONE integration, INJ anniversary, DOT digest and old AAVE ecosystem articles do not establish new token-specific supply events. These examples remain raw candidates; no numerator or denominator was altered. Full claim-level review/false-negative sampling remains incomplete.
- FET Korean exchange termination notices located at Bithumb, Digital X and Coinone; original body probes all failed. No event execution asserted. The manual research pass was partial, not 100/100 independently reviewed.

**PARTIAL_RESEARCH** remains correct. The gate's existing targets (70% substantive fraction and 90% verified material claims) are far from met. Against the 13,990 replay lead denominator, reaching 70% would require at least 7,141 additional substantive existing leads at fixed denominator. This is not a new calibrated score or trading recommendation.


## 2026-12-07 – semantic evidence research rebuild

**Qualitative reassessment: 6.7/10; 9.0/10 not demonstrated.** Original six weights and full-corpus denominators unchanged.

The normal workflow now generates the snapshot-bound semantic research workbench. It separates actual search attempts, original body reads, excerpt screening, and independent claim corroboration. The first immutable review batch contains all 31 candidate rows, including five multi-category overlaps, and 24 targeted asset search records. Eight assets have body reads (three retained from earlier same-day acquisition, five read in this session); no asset has all six source families attempted. Candidate excerpt screens are not full original-body reviews or independent verification. Four historical original-source event findings are appended, not backdated; SUN mechanism documentation is retained only as a review observation and not promoted into the news corpus.

[Validation run 47923243713](https://github.com/SnakU4/crypto-market-data/actions/runs/47923243713): 204 offline tests passed, actual frozen-snapshot workbench validation passed, identical-input no-network replay passed. Replay at 2026-12-07T21:22:11Z: 2,653/13,991 (18.96%) -> 2,657/13,995 (18.99%), asset coverage 79 -> 83, recent seven-day coverage 28 -> 28, independent candidate confirmation 0 -> 0. Baseline includes the earlier same-day intervention; these are controlled replay results, not a new production capture. All 31 original candidate rows preserved; 26 distinct asset/source pairs. All six source-family attempts for all assets and independent exact-claim verification remain incomplete.

| Criterion | Weight | Judgment | Reason |
| --- | ---: | ---: | --- |
| Breadth | 20% | 8.5 | 83 assets with substantive context in replay; 17 gaps |
| Source quality | 20% | 6.1 | Four additional original historical documents, no new independent claim confirmation |
| Depth | 25% | 4.5 | Only 18.99% of full corpus substantive; no material depth breakthrough |
| Freshness / PIT | 15% | 8.6 | Strict snapshot and review time separation; fresh coverage unchanged |
| Novelty / redundancy | 10% | 4.7 | Actual row-level semantic classification and overlap audit; no inferred novelty premium |
| Robustness | 10% | 8.8 | 204 tests, exact identity and snapshot validation, same-capture replay |

Weighted 6.685, rounded 6.7. Qualitative judgments, not calibrated model performance. **PARTIAL_RESEARCH** remains. Production live workflow containing the new workbench has not yet been run; the frozen-input workbench has been executed and validated in CI. No automated price or return claim.


## 2026-12-08 – targeted evidence-gap closure

**Qualitative reassessment: 7.0/10; 9.0/10 not demonstrated. PARTIAL_RESEARCH remains.** Original six weights and full-corpus denominators unchanged.

- Frozen production source index (artifact 16139021109, run 47994076813): 10,954 canonical rows, 2,518 substantive (22.99%); 7,747 Google News aggregator rows in expanded/adjacent, zero substantive in those groups. Full artifact SHA checked. Title suffixes identify 2,615 X and 1,424 Reddit rows; this is a suffix classification, not a judgment of every source. Only 64 exact normalized title matches to direct rows with excerpts of at least 180 characters; not presumed independent confirmations. See docs/intelligence/manual_inputs/20261208_frozen_corpus_gap_audit.json. At fixed denominator 5,150 more substantive rows are necessary for the 70% threshold. Removing existing rows to improve the ratio is prohibited.
- Added 15 actual original-source findings across 13 assets, total 30 preserved findings; appended 17 targeted follow-up searches. All new observation times are after the production cutoff, not backdated.
- [Validation run 48047576834](https://github.com/SnakU4/crypto-market-data/actions/runs/48047576834): 204 offline tests passed. Identical frozen capture replay at 11:08:27 UTC: substantive context 85 -> 97 assets; 2,509/10,954 (22.90%) -> 2,524/10,969 (23.01%). Recent seven-day coverage 29 -> 29. Remaining RAY, SPX, ASTER gaps: mechanism without dated event, ambiguous identity, or no original source respectively. Workbench: 33/33 candidate excerpt screens, 28 distinct asset-source pairs, 5 overlaps, 23 assets with actual documented searches, 20 with body reads, zero assets with all six source families attempted. Legacy independent candidate count remains 0/33; 30 of 33 would be required for 90%. New verified historical events are not inserted into this denominator.
- Read-only TRON RPC independently returned successful BTT and JST contract Transfer logs to zero address, exact documented token amounts (21,621,611,510,729.6 BTT and 170,723,144 JST, respectively, 18 decimals). Public Ethereum endpoint returned governor state 7 for UNI proposals 96–101 at finalized block 0x195a7cb, consistent with reported execution state; second endpoint failed and exact UNI/GT receipts could not be verified. No downstream contract effects, actual circulating-supply reduction beyond the transfer evidence, or price effect claimed. See docs/intelligence/manual_inputs/20261208_chain_gap_evidence.json for extracted evidence and errors. Artifact ZIP hash and decoded amounts checked locally. These are scoped observations, not strict candidate-dossier verification.

| Criterion | Weight | Judgment | Reason |
| --- | ---: | ---: | --- |
| Breadth | 20% | 9.0 | 97 assets with substantive context in replay; comprehensive independent searches not completed |
| Source quality | 20% | 6.8 | Original documents and two exact historical transfer confirmations; candidate gate still zero |
| Depth | 25% | 4.7 | Full corpus only 23.01% substantive |
| Freshness / PIT | 15% | 8.6 | Strict cutoff preserved, 29 assets with recent dated context unchanged |
| Novelty / redundancy | 10% | 5.0 | Entire frozen corpus diagnosed, all candidate rows screened, overlap preserved |
| Robustness | 10% | 9.0 | 204 tests, controlled replay, raw RPC artifact inspected; second endpoint and receipts unresolved |

Weighted 7.025 rounded to 7.0. Qualitative judgments only. No new production run; enriched replay and manual findings after production cutoff remain distinct. The binding gap is original-source acquisition and independent exact-claim adjudication, not more pipeline modules.


## 2026-12-08 – independent occurrence integration audit

The last full research assessment is **7.375 → 7.4/10**, documented in
[the frozen full-universe report](docs/intelligence/manual_inputs/20261208_full_universe_research.md).
This is a qualitative assessment, not a new calibrated metric. No score increase is
claimed for the integration below. The six weights and 70% / 90% acceptance
thresholds are unchanged; **PARTIAL_RESEARCH** remains.

[Read-only validation run 48126450142](https://github.com/SnakU4/crypto-market-data/actions/runs/48126450142):
211 tests passed, including original frozen ledger and latest ledger replay,
workbench integration and negative controls for time, source independence,
candidate changes, contradictory reviews and invalid transfer logs.

| Source ledger | Verification cutoff UTC | Original candidate rows | Exact scoped occurrence confirmations |
| --- | --- | ---: | ---: |
| 05:30:08 frozen | 05:30:08 | 33 | 0 |
| 05:30:08 frozen | 18:02:54, retrospective only | 33 | 1 (ATOM proposal occurrence) |
| 17:13:11 production | 17:13:11 | 41 | 2 (JST/BTT transfer logs) |
| 17:13:11 production | 18:02:54, retrospective only | 41 | 3 (ATOM/JST/BTT) |

The independent ATOM review already existed; the new later scope adjudication
does not invent a new source read or backdate it. ATOM proposal existence is
not adoption or changed emissions. BTT and JST raw RPC artifact member has
been preserved losslessly and hash-checked against the downloaded Actions
artifact. Exact candidate fingerprints, asset and token contract, transaction
hash, successful receipt, zero-address destination and integer amounts match.
Only those transfer occurrences are counted, not funding, supply reduction or
price effects. UNI Governor state 7 remains partial evidence; downstream
execution and balances are not independently validated. The automatic
collector/dossier verification counters are still separate and unchanged.

Targeted follow-up: BNB and GT explorer receipts, the direct CRO proposal
explorer/REST response, and AAVE's original follow-up governance body could
not be independently retrieved. No new confirmations were promoted from
these searches. Kraken's public incident history provides a substantive,
exactly timestamped TEL migration-completion update (December 4 at 21:32 UTC)
and its support notice supplies the old/new Polygon contract identities.
One new source annotation is appended at 18:09:23 UTC, after the above
integration test; it is not included in the replay metrics. Same operator,
not independent confirmation or a chain-wide execution check.

Latest captured corpus (17:13:11): 2,803/6,993 substantive leads (40.08%),
100/100 contextualized assets, 31/100 with dated seven-day context. Different
capture and denominator from the full-universe replay (2,569/11,007; 30/100);
not a controlled quality improvement. At fixed latest denominator the
70% threshold still needs 2,093 more substantive existing rows; 90% of 41
requires 37 verified candidate rows. The new implementation has a supported
path for scoped non-execution external reviews and the two archived TRON
receipts; other execution evidence types require validated proof, not a
reviewer assertion alone. Broad original-source deepening and fresh material
evidence for the 69 other assets remain unfinished.


## 2026-12-09 – fixed-denominator mass-enrichment feasibility test

The last full research assessment remains the documented evening deepening
assessment (stored weighted result 7.645, rounded 7.6/10). This experiment is
not a new full-universe score. **PARTIAL_RESEARCH** remains.

[Benchmark evidence](docs/intelligence/manual_inputs/20261209_mass_enrichment_benchmark.json)
and [successful read-only test run](https://github.com/SnakU4/crypto-market-data/actions/runs/48237468376).
The original manifest-bound export contains 14,751 rows including 196 adaptive
rows. Using the unchanged canonical denominator of 14,555 and original
substance classifier, 2,918 are substantive and 11,637 are shallow.
A reproducible, unweighted hash-selected sample of 1,000 shallow rows was
screened against the frozen index; 941 were opaque Google links and 59 direct
URLs. All 1,000 outcomes are in the test artifact; hashes were validated.
211 regression tests passed.

The automated result was **2/1,000 (0.2%)** strict technical passes. The
existing Google resolution circuit was open (64 historical failures, 32 in the
last 36 hours); none of the 941 opaque links was retried live. Of 59 direct
URLs, 40 were attempted, 15 were withheld after host access/rate limits,
and four were images rather than articles. 21 release API attempts produced
two strict passes, 19 direct HTML attempts produced zero. Both strict passes
were release boilerplate (links/licensing), with zero new economically
substantive findings on manual review. This is a feasibility test under
actual access constraints, not a population-wide estimate of retrievability.

Twelve additional selected headline web searches produced no read target body;
13 existing-index match candidates were reviewed manually, identifying two
missed exact same-publisher archive links (Bank of England and TechCrunch).
The Bank of England original body was read, but the original direct row was
already substantive. These are source links, not independent information.
Examples of wrong coin mappings (Avalanche mapped to ATOM, UNI price
commentary also mapped to DOT) remain raw evidence; no numerator or
denominator change was made.

No production data, collection workflow schedule, scoring weight, threshold,
or historical timestamp changed. No score increase is asserted. Do not scale
this opaque-headline recovery method without a successful new controlled
trial. Existing-source linking and fact-level event research are separate
tasks from discovery-lead enrichment. The 70% full-corpus and 90% candidate
thresholds remain unmet.


## 2026-12-09 – reconciliation of the reported 7.7 and post-review reassessment

**Latest evidence-based qualitative score: 7.8/10. Target 9.0/10 is not achieved; status remains PARTIAL_RESEARCH.** The original six criteria, weights, full-corpus denominators and acceptance thresholds are unchanged. This is a human assessment, not a calibrated prediction or a claim of trading alpha.

### Score reconciliation

The 8 December evening report prints dimension scores of 9.3, 7.8, 5.4, 8.7, 6.6 and 9.1 against the original weights 20%, 20%, 25%, 15%, 10% and 10%. Those displayed values calculate to **7.645/10**, not 7.72/10. The older scorecard's 7.645 is reproducible from the displayed table; 7.7 in the prior chat was carried over from the report's inconsistent total. Using the displayed one-decimal component scores, 7.645 rounds to 7.6 at one decimal. The table does not disclose extra-precision component scores that would independently support 7.72.

The post-review scores below apply modest changes only to depth and novelty. Source quality is held flat because the new manual reviews are not promoted into the current exact-occurrence gate and do not consistently carry captured-document hashes and explicit gate-scope fields.

| Dimension | Weight | Previous displayed score | New score | Concrete new evidence | Remaining gap |
|---|---:|---:|---:|---|---|
| Research breadth | 20% | 9.3 | 9.3 | The 8 December full-universe session attempted all six source families for all 100 assets. The two latest Actions runs add a 100-card V8 pack and a current free-intelligence snapshot. | The current research round is targeted, not a new 100-asset six-family review. In the latest gate, 76 assets have no candidate in that ledger; this is not evidence that no event exists. |
| Original-source quality | 20% | 7.8 | 7.8 | Ten new append-only findings are supported by reviewed issuer, governance, exchange, regulator or protocol records, with independent comparisons on several claims: PENDLE, INJ, ARB, CAKE, Lido, Morpho and Cosmos. | The latest gate recognizes 4/48 candidate occurrences (8.3%) and reports 17 claim-level secondary checks. All 48 excerpts remain not quality-verified by the gate. New review files do not consistently contain source-body hashes or the explicit gate-match fields required for promotion. |
| Factual depth | 25% | 5.4 | 5.8 | The PENDLE review separates the 17–30 November $169K revenue epoch, 107,739 PENDLE buyback, staking reward path and unresolved 4.0x comparison; it does not call the buyback a burn. The INJ review compares one reported 21,375 INJ burn with estimated 344,117 issuance over 28 days and a dated SEC supply disclosure. ARB vote passage is separated from asset delivery; CAKE rollout is reported as partial. | These are selective deep dives. The fixed 8 December replay still had 0/6,994 pre-existing shallow rows deepened; its 40.32% substantive-text share is historical and is not a same-denominator measurement for the latest run. No market-price effect or net deflation is established. |
| Freshness and point in time | 15% | 8.7 | 8.7 | The latest run reports 20/100 assets with a substantive published item in 24 hours and 35/100 in seven days. The V8 manifest preserves its source cutoff and reports archive hashes as verified. | The prior evening replay counted 36 assets in seven days, but the capture and denominator differ. No comparable same-snapshot increase is established; review time is not publication time. |
| Novelty and deduplication | 10% | 6.6 | 6.9 | The new findings resolve event status and mechanisms that headlines blur: vote versus implementation, buyback versus burn, issuance versus burn, and proposal versus asset transfer. CAKE's two candidate categories are represented as one proposal occurrence, not two events. | The new reviews are selective and have no blinded false-positive/false-negative sample. The 4/48 verified-gate count remains low, and no causal price effect is shown. |
| Measurement and reliability | 10% | 9.1 | 9.1 | The run-19 V8 artifact reports all available archives parsed, 100 coin cards and verified archive hashes; the run-21 artifact records 9/9 offline suites passing and a SHA-verified evidence export. | Run 21 completed only the broad free-intelligence job; five other jobs were skipped. Unit tests and archive integrity establish reproducibility, not factual truth. |

**Weighted result:** 9.3×0.20 + 7.8×0.20 + 5.8×0.25 + 8.7×0.15 + 6.9×0.10 + 9.1×0.10 = **7.775/10 → 7.8/10**.

### Workflow and evidence basis

- [Run 48382922319](https://github.com/SnakU4/crypto-market-data/actions/runs/48382922319), manual dispatch, completed successfully. Its V8 evidence-pack artifact was 4,108,330 bytes. The artifact manifest reports 100 coin cards, 76 distinct CMC IDs anchored, both archives parsed and hash-verified, but explicitly says claim verification is partial and `verified_9_out_of_10=false`.
- [Run 48386181324](https://github.com/SnakU4/crypto-market-data/actions/runs/48386181324), scheduled update, completed successfully. Only the free open-intelligence job ran; the other five jobs were skipped. Its 5,236,145-byte evidence artifact contains 14,710 indexed records. The artifact's 9/9 offline suites passed.
- At the latest artifact cutoff, the event gate reports 48 candidate claims, 4 independently verified exact occurrences, 17 claim-level secondary checks, and 76 coins with no candidate in that ledger. Its `research_9_out_of_10_certified` flag is false. Four confirmed cases are CRO proposal occurrence, ATOM proposal occurrence, and scoped JST/BTT transfer observations; they do not prove downstream token or price effects.
- The append-only manual files contain ten new findings across eleven claim-review rows (the two CAKE candidate rows concern one proposal). They add useful source-specific economic detail, but remain separate from the gate's four accepted occurrences.

### Largest remaining quality gaps and next research priority

1. The unchanged 70% full-corpus substantive-text threshold is not demonstrated for the latest run on a comparable original denominator. Do not combine the older 7,021-row replay with the latest 14,710-record evidence index.
2. The latest 90% candidate-verification threshold would require at least 44 of 48 claims; only 4 are currently accepted. The main research bottleneck is claim-level source capture and exact occurrence matching, not more raw search leads.
3. Review the most material unresolved buyback, governance and unlock claims against original source bodies and execution records; store the captured evidence/hash and explicit scope needed by the validator. Keep a proposal, a vote, an execution and a token-market effect as separate claims.
4. Preserve unresolved quantities: issuer-reported aggregate INJ burns have not been independently rebuilt; PENDLE's 4.0x buyback/emissions ratio is unreconciled; no net-supply or price effect follows from either review.

The highest-value next step is a focused, reproducible source-and-occurrence audit of the existing 48 claims, prioritizing those with a direct primary record or accessible transaction receipt. Do not start another workflow automatically. These constraints preclude a 9.0 score.


### Retrospective source-capture follow-up after the latest run

After the 19:28:56Z workflow gate cutoff, a new hash-backed review was added at [20261209T194810Z_arbitrum_proposal_source_capture.json](docs/intelligence/manual_inputs/semantic_reviews/20261209T194810Z_arbitrum_proposal_source_capture.json). It captures the Binance-authored forum proposal, the Tally-linked on-chain proposal/vote record and independent BlockPinned reporting, with SHA-256 values for the exact extracted page-text captures and an explicit `PROPOSAL_OCCURRENCE` scope. The captured records show distinct forum (Nov 5), Snapshot (Nov 9) and on-chain (Nov 16) dates; the later Dec 4 vote/queue does not establish delivery. Because this review was observed at 19:48:10Z, it is excluded from the run's source cutoff and the reported 4/48 count. No workflow was rerun, and this post-assessment review does not change the 7.8 score above.
