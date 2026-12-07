"""Curated event-document leads. A URL is not evidence until the body is read.

Exact CMC ID/name/symbol, publisher URL, document title, source calendar date
(if known), two body identity/event anchors, publisher classification.
No generic project profiles. Search snippets are discovery only.
"""
DOCUMENTS = (
    (2394, "Telcoin", "TEL", "https://www.prnewswire.com/apac/news-releases/telcoin-network-mainnet-is-live-the-telecom-industrys-trust-layer-for-money-and-ai-302956004.html", "Telcoin Network mainnet genesis announcement", "2026-12-03", ("Telcoin Association", "restricted"), "ISSUER_PRESS_RELEASE"),
    (26997, "LayerZero", "ZRO", "https://layerzero.network/blog/reintroducing-zro", "LayerZero reintroducing ZRO tokenomics", "2026-12-04", ("ZRO", "unlock"), "ISSUER_DOCUMENT"),
    (5488, "JUST", "JST", "https://support.just.network/hc/en-us/articles/63549329069593-Announcement-Upgrade-to-the-JST-Buyback-Burn-Mechanism", "JUST JST buyback and burn mechanism upgrade", None, ("JST", "20.34 million"), "ISSUER_DOCUMENT"),
    (5176, "Tether Gold", "XAUt", "https://tether.io/news/tether-gold-reserves-grow-59-since-year-end-as-xaut-backing-reaches-record-us-3-44-billion/", "Tether Gold Q3 reserve disclosure", "2026-11-04", ("Tether Gold", "827,418"), "ISSUER_DOCUMENT"),
    (4269, "GateToken", "GT", "https://www.gate.com/it/announcements/article/102086", "GateToken on-chain burn Q3 2026", None, ("GateToken", "burn"), "EXCHANGE_DOCUMENT"),
    (39064, "Midnight", "NIGHT", "https://midnight.network/blog/ledger-9-upgrade-on-mainnet", "Midnight ledger 9 mainnet upgrade", "2026-11-06", ("ledger 9", "cNIGHT"), "PROJECT_TECHNICAL_ACTIVITY"),
    (10529, "Sun [New]", "SUN", "https://www.globenewswire.com/news-release/2026/10/28/3390285/0/en/sun-io-completes-52nd-buyback-and-burn-total-sun-burned-surpasses-685m-as-sunswap-accelerates-ecosystem-integrations.html", "SUN.io 52nd buyback and burn announcement", "2026-10-28", ("SUN.io", "685"), "ISSUER_PRESS_RELEASE"),
    (29814, "ether.fi", "ETHFI", "https://governance.ether.fi/t/ether-fi-dao-proposal-treasury-deployment-for-ethfi-buy-back-program/3178", "ether.fi treasury buyback proposal", None, ("ETHFI", "buy-back"), "GOVERNANCE_PROPOSAL"),
    (3773, "Artificial Superintelligence Alliance", "FET", "https://feed.bithumb.com/notice/1655523", "Bithumb FET trading support termination notice", "2026-11-05", ("페치", "거래지원"), "EXCHANGE_DOCUMENT"),
    (3773, "Artificial Superintelligence Alliance", "FET", "https://digitalx.miraeasset.com/notice/detail/?noticeId=pV2KAgfLPUgFv625flGLQ", "Digital X FET trading support termination notice", None, ("페치", "거래지원"), "EXCHANGE_DOCUMENT"),
    (3773, "Artificial Superintelligence Alliance", "FET", "https://coinone.co.kr/info/notice/5916", "Coinone FET trading support termination notice", None, ("페치", "거래지원"), "EXCHANGE_DOCUMENT"),
    (2087, "KuCoin Token", "KCS", "https://www.kucoin.com/announcement/en-announcement-of-kucoin-api-upgrade-2026-11-20", "KuCoin API upgrade for small-balance KCS conversions", "2026-11-20", ("KCS", "Small Balance"), "EXCHANGE_DOCUMENT"),
)
