"""Research matching hints and explicit identity quarantine; not verified token catalysts."""

UA="CMC100-Free-Open-Intelligence/1.0 public research"
STOP=set("""about after again ahead also among been before being bitcoin blockchain breaking
could crypto cryptocurrency cryptocurrencies despite during finally first from have
inside into latest market markets more news over price prices since their there these
those through today under update updated when where which while will with would
world year years says said token tokens coin coins just next says what yesterday
news new crypto funds data research analysis report reports this that they them
than only some seen much make made main still more last current change""".split())
QNT_ID=3155
# Explicit quarantine prompted by primary-documentation conflict identified during V8.2 audit.
# It is deliberately *not* interpreted as evidence for any other product mapping.
DENY_EXCHANGE={(QNT_ID,"QNT-USDT-SWAP"):"QNT instrument identity disputed: Quant vs Quantinuum; no crypto instrument metrics until independently verified"}

# Curated PROJECT-context hints, never proof of token economics or price impact.
# Source ID belongs to a known project repository or governance forum; verify
# each relationship before treating it as a direct token catalyst.
SOURCE_PROJECT_CONTEXT={
    "aave_blog":"AAVE",
    "aave_governance":"AAVE",
    "aave_v3_releases":"AAVE",
    "algorand_releases":"ALGO",
    "arbitrum_blog":"ARB",
    "arbitrum_governance":"ARB",
    "arbitrum_releases":"ARB",
    "arweave_releases":"AR",
    "axelar_releases":"AXL",
    "bnb_chain_releases":"BNB",
    "btc_core_notices":"BTC",
    "btc_core_releases":"BTC",
    "cardano_node_releases":"ADA",
    "celestia_releases":"TIA",
    "celo_releases":"CELO",
    "compound_releases":"COMP",
    "cosmos_blog":"ATOM",
    "cosmos_governance":"ATOM",
    "cosmos_releases":"ATOM",
    "cronos_releases":"CRO",
    "doge_releases":"DOGE",
    "eigenlayer_releases":"EIGEN",
    "ens_releases":"ENS",
    "eth_consensus_releases":"ETH",
    "eth_geth_releases":"ETH",
    "ethereum_blog":"ETH",
    "ethereum_governance":"ETH",
    "filecoin_releases":"FIL",
    "flare_releases":"FLR",
    "frax_releases":"FRAX",
    "graph_releases":"GRT",
    "hedera_releases":"HBAR",
    "helium_releases":"HNT",
    "icp_releases":"ICP",
    "injective_releases":"INJ",
    "iota_releases":"IOTA",
    "jupiter_releases":"JUP",
    "kaspa_releases":"KAS",
    "lido_governance":"LDO",
    "lido_releases":"LDO",
    "litecoin_releases":"LTC",
    "maker_governance":"SKY",
    "monero_releases":"XMR",
    "near_releases":"NEAR",
    "ondo_releases":"ONDO",
    "op_stack_releases":"OP",
    "optimism_blog":"OP",
    "optimism_governance":"OP",
    "optimism_releases":"OP",
    "osmosis_releases":"OSMO",
    "pancake_releases":"CAKE",
    "polkadot_blog":"DOT",
    "polkadot_governance":"DOT",
    "polkadot_releases":"DOT",
    "polygon_bor_releases":"POL",
    "polygon_core_releases":"POL",
    "polygon_heimdall_releases":"POL",
    "pyth_releases":"PYTH",
    "radix_releases":"XRD",
    "sei_releases":"SEI",
    "sky_governance":"SKY",
    "sol_agave_releases":"SOL",
    "solana_blog":"SOL",
    "solana_firedancer_releases":"SOL",
    "stacks_core_releases":"STX",
    "stacks_governance":"STX",
    "stellar_releases":"XLM",
    "synthetix_releases":"SNX",
    "tezos_releases":"XTZ",
    "ton_releases":"TON",
    "tron_releases":"TRX",
    "uniswap_blog":"UNI",
    "uniswap_governance":"UNI",
    "uniswap_v3_releases":"UNI",
    "uniswap_v4_releases":"UNI",
    "vechain_releases":"VET",
    "xrp_releases":"XRP",
    "zcash_governance":"ZEC",
    "zcash_releases":"ZEC",
    "zilliqa_releases":"ZIL",
    "zksync_releases":"ZK",
}

