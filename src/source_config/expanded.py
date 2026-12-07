"""Original expanded source configuration; source IDs and values retained verbatim."""

# 6 different questions for EVERY official coin, independent of volatility or rank.
# A scoped query is a research direction, never an asset-to-event assertion.
COIN_LENSES = (
    ('NEWS', '{asset} cryptocurrency OR blockchain when:2d'),
    ('DEVELOPMENT', '{asset} blockchain protocol upgrade developers release when:7d'),
    ('SECURITY', '{asset} crypto exploit incident outage vulnerability when:7d'),
    ('TOKENOMICS', '{asset} token unlock staking governance burn supply when:7d'),
    ('ECOSYSTEM', '{asset} adoption partnership integrations ecosystem when:7d'),
    ('MARKETS', '{asset} crypto exchange listing liquidity institutional ETF when:2d'),
    ('COMMUNITY_INDEX', '{asset} site:reddit.com OR site:bitcointalk.org OR site:forum when:7d'),
    ('SOCIAL_INDEX', '{asset} site:x.com OR site:bsky.app when:7d'),
)
# Cross-sector lenses are NOT assumed to have a token connection.
WIDE_LENSES = {
    'AI_COMPUTE':('new inference AI agent accelerator datacenter decentralized GPU','AI chip cloud compute economics'),
    'SECURITY':('zero day cryptography software supply chain compromise','security cloud infrastructure outage'),
    'QUANTUM':('quantum resistant cryptography standard algorithm breakthrough','post quantum blockchain signatures'),
    'PAYMENTS':('cross border payment rails settlement banking real time','stablecoin infrastructure payment regulation'),
    'ROBOTICS':('autonomous robotics machine payments identity agents','machine to machine micropayments'),
    'ENERGY':('power grid datacenter mining electricity tariffs','energy demand battery supply'),
    'CHIPS':('semiconductor GPU export sanctions foundry capacity','NVIDIA AI GPU cloud price'),
    'IDENTITY':('biometric identity cybersecurity authentication zk','privacy identity proof personhood'),
    'REGULATORY':('securities legislation digital assets government enforcement','central bank crypto custody'),
    'RESEARCH':('distributed systems ZK privacy cryptographic breakthrough','distributed consensus security research'),
    'NETWORK':('cloud outage internet routing DNS infrastructure','software protocol vulnerability'),
    'FINANCE':('global liquidity credit spreads treasury yields funding','finance dollar market flows'),
}
# Author-controlled and community-published RSS: public availability checked per run.
COMMUNITY_FEEDS = (
    ('ethresearch','https://ethresear.ch/latest.rss'),
    ('ethmagicians','https://ethereum-magicians.org/latest.rss'),
    ('uniswapgov','https://gov.uniswap.org/latest.rss'),
    ('aavegov','https://governance.aave.com/latest.rss'),
    ('arbitrumgov','https://forum.arbitrum.foundation/latest.rss'),
    ('optimismgov','https://gov.optimism.io/latest.rss'),
    ('polkadotgov','https://forum.polkadot.network/latest.rss'),
    ('cosmoshub','https://forum.cosmos.network/latest.rss'),
    ('lido','https://research.lido.fi/latest.rss'),
    ('maker','https://forum.sky.money/latest.rss'),
    ('zcash','https://forum.zcashcommunity.com/latest.rss'),
    ('stacks','https://forum.stacks.org/latest.rss'),
)
# Direct project and developer primary sources, audited independently.
PROJECT_PRIMARY_FEEDS = (
    ('bitcoin_core','https://bitcoincore.org/en/releases.atom'),
    ('ethereum_foundation','https://blog.ethereum.org/feed.xml'),
    ('solana','https://solana.com/news/rss.xml'),
    ('chainlink','https://blog.chain.link/feed/'),
    ('uniswap','https://blog.uniswap.org/rss.xml'),
    ('aave','https://aave.com/blog/rss.xml'),
    ('polkadot','https://polkadot.com/blog/rss.xml'),
    ('arbitrum','https://blog.arbitrum.io/rss/'),
    ('optimism','https://www.optimism.io/blog/rss.xml'),
    ('cosmos','https://blog.cosmos.network/feed/'),
    ('github_bitcoin','https://github.com/bitcoin/bitcoin/releases.atom'),
    ('github_goethereum','https://github.com/ethereum/go-ethereum/releases.atom'),
    ('github_solana','https://github.com/anza-xyz/agave/releases.atom'),
    ('github_aave','https://github.com/aave/aave-v3-core/releases.atom'),
    ('github_uniswap','https://github.com/Uniswap/v4-core/releases.atom'),
    ('github_polkadot','https://github.com/paritytech/polkadot-sdk/releases.atom'),
    ('github_cosmos','https://github.com/cosmos/gaia/releases.atom'),
    ('github_optimism','https://github.com/ethereum-optimism/optimism/releases.atom'),
    ('github_chainlink','https://github.com/smartcontractkit/chainlink/releases.atom'),
    ('github_avalanchego','https://github.com/ava-labs/avalanchego/releases.atom'),
    ('github_cardano','https://github.com/IntersectMBO/cardano-node/releases.atom'),
    ('github_stellar','https://github.com/stellar/stellar-core/releases.atom'),
    ('github_rippled','https://github.com/XRPLF/rippled/releases.atom'),
    ('github_near','https://github.com/near/nearcore/releases.atom'),
    ('github_sui','https://github.com/MystenLabs/sui/releases.atom'),
    ('github_aptos','https://github.com/aptos-labs/aptos-core/releases.atom'),
    ('github_litecoin','https://github.com/litecoin-project/litecoin/releases.atom'),
    ('github_dogecoin','https://github.com/dogecoin/dogecoin/releases.atom'),
    ('github_zcash','https://github.com/zcash/zcash/releases.atom'),
    ('github_monero','https://github.com/monero-project/monero/releases.atom'),
    ('github_polygon','https://github.com/0xPolygon/bor/releases.atom'),
    ('github_stacks','https://github.com/stacks-network/stacks-core/releases.atom'),
    ('github_sei','https://github.com/sei-protocol/sei-chain/releases.atom'),
    ('github_injective','https://github.com/InjectiveLabs/injective-core/releases.atom'),
    ('github_celestia','https://github.com/celestiaorg/celestia-node/releases.atom'),
    ('github_helium','https://github.com/helium/gateway-rs/releases.atom'),
    ('github_ondo','https://github.com/ondoprotocol/ondo-v1/releases.atom'),
    ('github_ethconsensus','https://github.com/ethereum/consensus-specs/releases.atom'),
)
# Public issuer/standards/security feeds and non-crypto technology sources.
ADDITIONAL_FEEDS = (
    ('nist_cyber','https://www.nist.gov/news-events/cybersecurity/rss.xml'),
    ('cisa_advisories','https://www.cisa.gov/cybersecurity-advisories/all.xml'),
    ('krebsonsecurity','https://krebsonsecurity.com/feed/'),
    ('github_blog','https://github.blog/feed/'),
    ('linuxfoundation','https://www.linuxfoundation.org/blog/rss.xml'),
    ('the_register','https://www.theregister.com/headlines.atom'),
    ('arxiv_networks','https://rss.arxiv.org/rss/cs.NI'),
    ('arxiv_security','https://rss.arxiv.org/rss/cs.CR'),
)
# Explicit, separately labelled authorization gaps; no scraping workarounds.
ACCESS_GAPS = {
    'X_TWITTER':'NO_VERIFIED_FREE_BULK_OFFICIAL_ACCESS',
    'REDDIT':'APP_AUTHORIZATION_NEEDED;RSS_SUNSETS_2026-11-13',
    'BLUESKY_SEARCH':'PREVIOUS_GITHUB_ACTIONS_SEARCHPOSTS_RETURNED_HTTP_403',
    'GDELT_BULK':'PREVIOUS_GITHUB_ACTIONS_RETURNED_HTTP_429',
    'CLOSED_COMMUNITIES':'NO_AUTHORIZED_PUBLIC_ACCESS',
}


