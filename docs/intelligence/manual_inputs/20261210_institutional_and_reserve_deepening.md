# Institutional filings and CRO reserve deepening — 10 December 2026

Review cutoff: 2026-12-10T05:27:08Z. This is a targeted follow-up to the 8 December full-universe report. It deepens three identified omission/under-review cases without changing the 100-asset denominator, candidate ledger, scorecard, or production gate.

## Main result

Two SEC registration statements filed by Fidelity on 4 December 2026—the NEAR Fund and the Hyperliquid Fund—were absent from the current material-event candidate ledger for CMC IDs 6535 (NEAR) and 32196 (HYPE). Both are proposed products, not launched ETFs. A separate Cronos review cross-checks Proposal 38 against chain-state reporting and exposes an unresolved reserve-funding reconciliation.

These findings add source-specific mechanism and counterevidence. They establish no ETF inflows, token purchases, approval, launch, CRO burn, reduced circulating float, or price effect.

## NEAR — Fidelity NEAR Fund S-1

**Primary record.** Fidelity's preliminary S-1 was filed with the SEC on 4 December. It proposes a Nasdaq-traded trust tracking NEAR, adjusted for expenses and staking rewards. The sponsor may stake up to 100% in normal conditions, but there is no minimum; it can retain NEAR for redemptions and liquidity. The filing describes a four-epoch unbonding delay and brackets an expected one-to-two-day return time, with epochs generally about seven hours. It also says slashing was not enabled on NEAR mainnet as described in that filing; this review did not independently refresh that protocol status.

**Independent check.** The Block independently reported the two filings and their proposed Nasdaq venue. The filing itself states it is preliminary and no securities may be sold before registration becomes effective.

**Mechanism and limits.** If the trust became effective, attracted subscriptions, and acquired NEAR, staking could lock part of its holdings and direct protocol rewards to the trust and service providers. The filing's discretionary reserve, unbonding delay and possible extension of redemption settlement show the liquidity trade-off. The S-1 alone shows no issued shares, fund assets, NEAR acquisitions, or staking.

## HYPE — Fidelity Hyperliquid Fund S-1

**Primary record.** The HYPE S-1 was filed on 4 December and is also preliminary. It proposes tracking HYPE plus staking rewards and expects a Nasdaq listing if the product launches. Normal-condition staking may reach 100% of holdings, but there is no minimum and the sponsor may hold a liquidity reserve. The filing describes a seven-day, non-shortenable unstaking period and a maximum of five pending withdrawals per address. It also says delegated HYPE would add to selected validators' consensus stake and governance voting power, although the trust itself would not vote directly. Staking-fee percentages remain blank in the preliminary filing.

**Independent check.** The Block reported the same filing and venue. The SEC document says securities cannot be sold until the registration statement is effective.

**Mechanism and limits.** A future product could create HYPE demand only through subscriptions and token acquisition; neither has happened merely because an S-1 was filed. If it later stakes HYPE, the delegation would have a governance effect through validator voting power as well as a seven-day liquidity cost. No launch, subscriptions, HYPE purchases, validator delegation, assets under management or fee split is established.

## CRO — Proposal 38: reserve burn and end of new minting

**Primary record.** Cronos describes an on-chain vote running from 3 December 18:25 UTC to 17 December 18:25 UTC. Proposal 38 would remove the CRO minting module and burn 1.25 billion CRO monthly from the Strategic Reserve through 17 March 2030, with a stated total of 50 billion CRO. The page also describes a Day-1 catch-up burn of vested CRO and says 20 billion CRO would remain in reserve for ecosystem and staking rewards. Nothing changes if the proposal fails.

**Independent chain check.** OnChainBeat reports that the Strategic Reserve wallet held 46.67 billion CRO on 5 December, while total chain supply was 99.07 billion CRO, including 428 million CRO at the burn address. It reports a projected change in *effective supply* from 98.64 billion to about 48.71 billion. That effective-supply figure is not circulating supply. Validator.info's governance index, when read at this review cutoff, displayed 1.14 billion CRO yes, 0.12 million no and turnout of 7.81% against a 33.40% quorum: quorum was not reached, despite the pass-threshold field being reached. This is a time-stamped index snapshot, not a final vote result.

**Unresolved quantity and mechanism.** The reported 46.67 billion reserve balance is 3.33 billion below the stated 50 billion burn plan (about 6.7% of the target). The proposed Day-1 catch-up burn of vested CRO may be intended to bridge the difference, but the reviewed records do not reconcile the exact eligible amount, source addresses, transfer path, or whether the catch-up is included in the 50-billion total. Because the reserve is not equivalent to circulating float, a 50-billion reserve burn would not itself prove a 50-billion reduction in market-available supply. Ending future minting and lowering the cap are distinct effects from an immediate circulating-supply reduction.

## Source capture provenance

Hashes below cover the exact page-text excerpts returned by the web reader at the cited sections, not raw HTML or the entire source document. The body text was read; the hash is for the preserved reader capture.

| Source | URL | SHA-256 |
|---|---|---|
| SEC — Fidelity Hyperliquid S-1 | https://www.sec.gov/Archives/edgar/data/2166612/000119312526488243/d158538ds1.htm | bf97a40cfa5d5b7282e95ab576edb0d017487a627ae9a1c617bd9f07a56cfe00 |
| SEC — Fidelity NEAR S-1 | https://www.sec.gov/Archives/edgar/data/2166606/000119312526488249/d195049ds1.htm | a1e241f8eb91a94b77357c1450ecbf4823520f8fbeaf6afcf4d7c8401febb542 |
| The Block — both Fidelity filings | https://www.theblock.co/news/regulation/2026-12-04-wall-street-giant-fidelity-files-for-near-and-hyperliquid-etfs-450740 | 87463a79b527145c692e38e69649abd9ff080485a9b1b834a7b68a2aaf9048dd |
| Cronos — CRO proposal | https://cronos.com/about-cro/ | 67f8df4792ec6bf0da3c17313ac560aac77ebaf49f36c0aa87b7ee877e8c8e99 |
| OnChainBeat — reserve/supply cross-check | https://onchainbeat.com/news/2026/12/cronos-50-billion-cro-burn-vote-reserve-holds-46-7-billion/ | 4150ba89681821d8362fa3c61636c0cef530d0bb439774cb9f62a0caf80a890b |
| Validator.info — Proposal 38 tally snapshot | https://validator.info/cronos-pos/governance/38 | 835196d05436531bc899373537f94fe3bc80059a935b7cfe64205717aa4c42c7 |

## Assessment limits

This research materially improves factual detail and novelty by adding two independently reported omissions and by quantifying a reserve-funding question on an existing high-priority candidate. It also strengthens primary-source coverage. It does not repair the 70% full-corpus test, which still needs a same-export, same-denominator replay, and it does not close the 90% candidate gate. No score is raised here: the current 7.8/10 is from the prior comparable assessment; a new overall score requires the same fixed metric run and the unchanged rubric.
