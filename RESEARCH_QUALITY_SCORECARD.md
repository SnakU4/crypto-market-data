# CMC100 research quality – unchanged six-dimension scorecard

Reviewed: 2026-11-14T19:13:41Z. Project repository `SnakU4/crypto-market-data`.
**Target ≥9.0/10 has NOT been achieved.** This assessment is an explicit
qualitative judgment informed by live source audits, not statistically
calibrated predictive quality or independently verified crypto alpha.

## Frozen rubric and current assessment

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
