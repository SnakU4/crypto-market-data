"""Original structured source configuration; source IDs and values retained verbatim."""

EXTRA_SOURCES = (
    {"key":"okx_swap_tickers","family":"DERIVATIVES_MARKET",
     "url":"https://www.okx.com/api/v5/market/tickers?instType=SWAP","max_bytes":6_000_000},
    {"key":"okx_swap_open_interest","family":"DERIVATIVES_OI",
     "url":"https://www.okx.com/api/v5/public/open-interest?instType=SWAP","max_bytes":6_000_000},
    {"key":"coingecko_supply","family":"TOKENOMICS_SUPPLY_PROXY",
     "url":"https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=market_cap_desc&per_page=250&page=1&sparkline=false","max_bytes":5_000_000},
    {"key":"btc_mempool","family":"DIRECT_ONCHAIN_NETWORK",
     "url":"https://mempool.space/api/mempool","max_bytes":150_000},
    {"key":"btc_fee_estimates","family":"DIRECT_ONCHAIN_NETWORK",
     "url":"https://mempool.space/api/v1/fees/recommended","max_bytes":150_000},
    {"key":"ethereum_blockscout_stats","family":"DIRECT_ONCHAIN_NETWORK",
     "url":"https://eth.blockscout.com/api/v2/stats","max_bytes":350_000},
    {"key":"geckoterminal_trending_pools","family":"DEX_ONCHAIN_MARKET",
     "url":"https://api.geckoterminal.com/api/v2/networks/trending_pools?page=1","max_bytes":2_000_000},
    {"key":"btc_recent_transactions","family":"DIRECT_WALLET_ACTIVITY_SAMPLE",
     "url":"https://mempool.space/api/mempool/recent","max_bytes":200_000},
    {"key":"ethereum_recent_transactions","family":"DIRECT_WALLET_ACTIVITY_SAMPLE",
     "url":"https://eth.blockscout.com/api/v2/transactions","max_bytes":1_500_000},
    {"key":"patternplus_unlocks","family":"TOKEN_UNLOCK_SCHEDULE_CANDIDATE",
     "url":"https://pattern.plus/api/v1/unlocks.json","max_bytes":5_000_000},
    {"key":"patternplus_calendar","family":"EXTERNAL_EVENT_CALENDAR",
     "url":"https://pattern.plus/api/v1/calendar.json","max_bytes":5_000_000},
    {"key":"defillama_dex_volume","family":"DEFI_PROTOCOL_ACTIVITY",
     "url":"https://api.llama.fi/overview/dexs?excludeTotalDataChart=true&excludeTotalDataChartBreakdown=true","max_bytes":5_000_000},
    {"key":"defillama_fees","family":"DEFI_PROTOCOL_ACTIVITY",
     "url":"https://api.llama.fi/overview/fees?excludeTotalDataChart=true&excludeTotalDataChartBreakdown=true","max_bytes":11_000_000},
)

SOURCES=(
    {"key":"defillama_chains","family":"ONCHAIN_AGGREGATE_PROXY",
     "url":"https://api.llama.fi/v2/chains","max_bytes":2_500_000},
    {"key":"defillama_stablecoins","family":"STABLECOIN_SUPPLY",
     "url":"https://stablecoins.llama.fi/stablecoinchains","max_bytes":2_500_000},
    {"key":"kraken_futures_tickers","family":"DERIVATIVES_MARKET",
     "url":"https://futures.kraken.com/derivatives/api/v3/tickers","max_bytes":5_000_000},
    {"key":"bybit_linear_tickers","family":"DERIVATIVES_MARKET","enabled":False,
     "disable_reason":"GITHUB_ACTIONS_HTTP_403_PREVIOUS_LIVE_RUN",
     "url":"https://api.bybit.com/v5/market/tickers?category=linear","max_bytes":5_000_000},
    {"key":"bybit_instruments","family":"DERIVATIVES_INSTRUMENTS","enabled":False,
     "disable_reason":"GITHUB_ACTIONS_HTTP_403_PREVIOUS_LIVE_RUN",
     "url":"https://api.bybit.com/v5/market/instruments-info?category=linear&limit=1000","max_bytes":5_000_000},
) + EXTRA_SOURCES


