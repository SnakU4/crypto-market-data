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
