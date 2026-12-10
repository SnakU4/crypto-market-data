# Deep research: token burns and PoX-5 realization — 10 December 2026

**Observation cutoff:** 2026-12-10T05:38:58Z  
**Baseline gate cutoff:** 2026-12-09T19:28:56Z  
**Scope:** Three ranked CMC100 candidates: GateToken Q3 burn (CMC 4269), SHIB 3,005% burn-rate headline (CMC 5994), and the June Stacks PoX-5/SIP-045 draft (CMC 4847). This is a multi-source deepening of factual depth and novelty. It does not alter the 100-coin denominator, frozen candidate corpus, rubric, scorecard, or production gate. It does not start workflows.

## Executive findings

1. **GT:** The issuer's Q3 arithmetic is internally consistent, but its transaction could not be independently inspected. Q3 token volume fell 22.7% versus Q2 even though reported USD value rose. The headline value therefore does not show accelerating buybacks or revenue. The Q3 amount is 0.662% of initial supply and about 1.90% of Gate's reported circulating-supply snapshot.
2. **SHIB:** Three ledger rows sum to 97,149,981 SHIB, reproducing the article's rounded 97.15m. The transfers clustered over about 19 hours and amount to only 0.0000166% of reported circulating supply (about $321 at the article's quoted price). Two trackers' 30-day totals differ by about 59.14m SHIB or 15.3%, so the daily transaction cluster is better supported than the broader rate narrative.
3. **STX:** The candidate was a June draft; SIP-045 has since been ratified, PoX-5 activated, BTC bonds funded, and reward credits recorded. This confirms a proposal-to-use trajectory. The deeper mechanism includes paired STX demand, miner-funded BTC rewards, issuance restoration to 1,000 STX/block, bootstrap control by the Endowment, and an explicit reflexivity risk. Official sources disagree on Genesis Bond size (250 BTC at launch; 230 in recap/capacity; 225/220 later reported bonded), unresolved.

## 1. GateToken — Q3 2026 burn

Gate reports 1,987,321.243152 GT burned in Q3 and cumulative burns of 191,934,541 GT against 300m initial supply. Q2 reported 2,570,063.382955 GT, so Q3 volume fell **22.7% quarter over quarter**. Q1 was 2,557,729.381387 GT, about 22.3% above Q3.

- Q3 amount / original 300m = **0.662%**.
- Q3 amount / Gate's reported 104,739,123 circulating = **about 1.90%**. The second denominator is Gate's own supply classification, not a market-float audit.
- 191,934,541 / 300m = **63.98%**, consistent with the notice.
- Reported dollar value rose from >$17.75m in Q2 to >$22.35m in Q3 while token count declined. These valuation statements do not show that the buyback budget grew.

Gate's own educational explanation says the historic model allocates a portion of quarterly profits, mainly net trading-fee income, to buybacks and then burns repurchased GT; it describes roughly 20% as a historical share. This is issuer mechanism context, not evidence that the specific Q3 amount came from that quarter's profits. No Q3 revenue denominator or funding trail was found.

The Q3 notice names an Ethereum transaction and Gate publishes its burn address. The cited Etherscan page was inaccessible to the review reader, so receipt status, contract, logs and destination were not independently checked. This confirms the disclosure and arithmetic, not transaction execution. No price effect, holder payout or net deflation after issuance is inferred.

## 2. SHIB — “3,005% surge”

Shibburn's visible ledger lists three transfers:

| UTC time | SHIB |
|---|---:|
| 6 Dec, 16:19 | 13,029,951 |
| 6 Dec, 23:03 | 27,677,606 |
| 7 Dec, 11:25 | 56,442,424 |
| **Sum** | **97,149,981** |

The sum rounds to U.Today's 97.15m report. It arrived in a roughly 19-hour cluster. Relative to Shibburn's reported 30-day total of 387.15m at the 10 Dec observation, the cluster accounts for roughly **25.1%** of that month.

At a reported circulating supply of 585,616,709,647,908 SHIB, 97,149,981 is **0.0000166%**. At the article's quoted ~$0.0000033 price it is about **$321**. A 3,005% increase means the measured daily amount was about 31 times its preceding-window baseline; the prior 24-hour snapshot was not preserved or independently reconstructed. This is a low-base daily comparison, not a 3,005% reduction in supply or evidence of a sustained new rate.

The aggregate trackers do not match:

- Shibburn: **387.15m** over its live 30-day window on 10 Dec (U.Today's 7 Dec snapshot: 388.22m).
- Crypto Burn Tracker: **328.01m** from 10 Nov through 9 Dec, averaging 10.93m/day; 115.68m from 3–9 Dec.

The 30-day difference is approximately **59.14m (15.3% of Shibburn's figure)**. Crypto Burn Tracker says it counts finalized logs only to four reviewed dead destinations; window and destination coverage can explain a difference, but reviewed material does not reconcile it. The event-level cluster is better established than the headline's broader rate narrative.

## 3. Stacks — PoX-5 draft to deployed mechanism

The candidate ledger held a June forum post introducing the PoX-5 SIP draft. Formal SIP-045 is now ratified; Stacks reports PoX-5 activated on mainnet, and its explorer exposes confirmed bond enrollments and reward credits.

- A participant time-locks BTC on Bitcoin L1 and pairs it with locked STX.
- Stacks miners bid BTC through Proof of Transfer. Bonded participants receive BTC-denominated rewards; the waterfall allocates remaining bids to STX stakers and a reserve.
- SIP-045 restores the block coinbase reward to **1,000 STX** from **500 STX** under the preceding step-down schedule. This issuance change is distinct from BTC yield.
- During PoX-5, the Endowment sets capacity, target yield and pairing parameters. The 3% target is not guaranteed; PoX-6 is future work.
- The SIP itself identifies reflexivity: lower STX prices can weaken miner BTC bids and reduce available BTC rewards. Its long-run fee-funded flywheel is an objective, not evidence that fees already sustain the mechanism.

Stacks Labs' 25 Sep 14-day recap reports **230 BTC**, **3.57m STX** paired, and **0.28 BTC** rewards. The paired amount implies about **15,522 STX per BTC** in that observed cohort. The reward equals about **0.122% of BTC principal over 14 days**, or about **3.18% simple annualized** if mechanically extrapolated. That is an observation, not an APY forecast.

The time series is not cleanly reconciled in official material: the 10 Sep launch article says 250 BTC bonded; the 14-day recap says 230 BTC; the bond report says 230 BTC capacity sold out but reports 220 BTC bonded (a search-result version also showed 225 BTC). These may mix launch gross, capacity and later net balance, but no reviewed source establishes that explanation. Preserve the discrepancy.

At the 10 Dec explorer observation, the Stacks explorer showed **2,780.3 BTC across four active bonds** and **1,045 BTC in confirmed enrollments for the current bond**. Its activity table also showed Genesis reward credits and a 5 BTC early release. This demonstrates use beyond the first cohort, while not proving yield sustainability or protocol-wide economic success.

## Assessment impact

This work adds three claim-level, mechanism-rich reviews, transaction-level reconstruction for the SHIB burst, a quantitative GT quarter comparison, and a proposal-to-mainnet-to-reward timeline for STX. It materially improves evidence available for **factual depth** and **novelty** at these reviewed cases. It exposes limitations too: GT transaction not independently verified, SHIB aggregate-window discrepancy, and Stacks launch-size inconsistency.

The overall score remains **7.8/10** pending a comparable fixed-denominator evaluation under the unchanged rubric. This targeted follow-up does not establish the full-corpus source-quality threshold, close the 90% candidate-verification gate, or justify a 9.0 score. No workflow was started.
