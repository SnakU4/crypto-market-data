"""Original identity source configuration; source IDs and values retained verbatim."""

# Verify exact project/token association manually before adding a mapping.
# Prefer the token's issuer/project docs. Exchange announcements are explicitly
# secondary, not invented issuer documentation (notably the community memecoin).
# Format: CMC_ID: (EXACT_CMC_NAME, TOKEN_SYMBOL, [(URL, identity phrase, class),...])
REGISTRY = {
  3957: ("UNUS SED LEO","LEO", [
      ("https://support.bitfinex.com/hc/en-us/articles/360023342674-Unus-Sed-LEO-LEO","UNUS SED LEO","ISSUER_DOCUMENTATION")]),
  28321: ("Polygon (prev. MATIC)","POL", [
      ("https://support.polygon.technology/support/solutions/articles/82000906989-information-related-to-pol-contract-and-migration","POL","ISSUER_DOCUMENTATION")]),
  29270: ("Aero","AERO", [
      ("https://aerodrome.finance/docs","AERO","ISSUER_DOCUMENTATION")]),
  33251: ("World Liberty Financial","WLFI", [
      ("https://docs.worldlibertyfinancial.com/wlfi-token/tokenomics","WLFI","ISSUER_DOCUMENTATION"),
      ("https://worldlibertyfinancial.com/governance","WLFI","ISSUER_DOCUMENTATION")]),
  35697: ("Pi","PI", [
      ("https://minepi.com/white-paper/","Pi","ISSUER_DOCUMENTATION"),
      ("https://minepi.com/about/","Pi Network","ISSUER_DOCUMENTATION")]),
  36341: ("Aster","ASTER", [
      ("https://docs.asterdex.com/usdaster-token/tokenomics","ASTER","ISSUER_DOCUMENTATION")]),
  36507: ("Pump.fun","PUMP", [
      ("https://pump.fun/pump-token","PUMP","ISSUER_DOCUMENTATION")]),
  36645: ("Plasma","XPL", [
      ("https://www.plasma.org/company/blog/xpl-the-public-sale-and-its-role-in-the-plasma-ecosystem","XPL","ISSUER_DOCUMENTATION")]),
  37263: ("Canton","CC", [
      ("https://www.canton.network/faq","Canton Coin","ISSUER_DOCUMENTATION")]),
  38482: ("Falcon Finance","FF", [
      ("https://docs.falcon.finance/ff-token/","FF","ISSUER_DOCUMENTATION"),
      ("https://docs.falcon.finance/ff-token/ff-tokenomics/","FF","ISSUER_DOCUMENTATION")]),
  38590: ("币安人生","币安人生", [
      ("https://www.binance.com/de/support/announcement/detail/51881f9d018242ce80bed6ce015de2a7","币安人生","EXCHANGE_ANNOUNCEMENT_NOT_ISSUER")]),
  38828: ("Kite","KITE", [
      ("https://docs.gokite.ai/about/tokenomics","KITE","ISSUER_DOCUMENTATION")]),
  38849: ("Pieverse","PIEVERSE", [
      ("https://www.pieverse.io/whitepaper","PIEVERSE","ISSUER_DOCUMENTATION")]),
  38892: ("Stable","STABLE", [
      ("https://docs.stable.xyz/","STABLE","ISSUER_DOCUMENTATION"),
      ("https://support.bitfinex.com/hc/en-us/articles/53072258514073-Stable-STABLE","STABLE","EXCHANGE_ANNOUNCEMENT_NOT_ISSUER")]),
  39064: ("Midnight","NIGHT", [
      ("https://midnight.network/night","NIGHT","ISSUER_DOCUMENTATION")]),
  39125: ("Lighter","LIT", [
      ("https://docs.lighter.xyz/","LIT","ISSUER_DOCUMENTATION"),
      ("https://lighter.xyz/","Lighter","ISSUER_DOCUMENTATION")])
}

# Narrow, manually corroborated ticker/name aliases. Every mapping still requires
# the published provider ID, expected name, and exact ticker to match. These
# are not heuristic aliases and MUST NEVER be inferred for arbitrary tickers.
# Public corroboration: Bitfinex LEO issuer, minepi.com PI, midnight.network
# NIGHT supply and CoinPaprika night-midnight2 (not unrelated night-midnight),
# CoinPaprika's community meme listing for 币安人生.
VERIFIED_PROVIDER_ALIASES = {
    ("coinpaprika",3957): ("leo-leo-token","LEO Token"),
    ("coingecko",3957): ("leo-token","LEO Token"),
    ("coingecko",35697): ("pi-network","Pi Network"),
    ("coinpaprika",35697): ("pi2-pi-network","Pi Network"),
    ("coinpaprika",39064): ("night-midnight2","Midnight"),
    ("coinpaprika",38590): ("bianrensheng-bianrensheng","币安人生 (BinanceLife)"),
    ("coingecko",38590): ("bianrensheng","币安人生 (BinanceLife)"),
    ("coingecko",39064): ("midnight-3","Midnight")
}



# CMC #28298 BEAM is the gaming/Beam Network asset, while BeamMW/beam is
# the unrelated Mimblewimble Beam chain sharing its name and ticker.
REPOSITORY_QUARANTINE={
    (28298,"beammw/beam"):"OTHER_PROJECT_BEAM_MIMBLEWIMBLE_NOT_CMC28298_GAMING"
}


MULTI_ASSET_PUBLISHERS={"binance.com","kucoin.com","bitfinex.com",
    "bitget.com","okx.com","okex.com","gate.io","coinbase.com","paxos.com"}
# The CMC100 #28298 gaming BEAM is not the older Beam Mimblewimble chain.
PROJECT_WEBSITE_QUARANTINE={(28298,"beam.mw")}


EXCLUDED_WEBSITES={(28298,"beam.mw")}


# Project/CMC identities corroborated by official governance documents and
# public Snapshot space references. Runtime checks compare space.id and name.
SNAPSHOT_PROJECT_SPACES={
  7083:("UNI","uniswapgovernance.eth","uniswap"),
  8000:("LDO","lido-snapshot.eth","lido"),
  11841:("ARB","arbitrumfoundation.eth","arbitrum"),
  7278:("AAVE","aavedao.eth","aave"),
  7186:("CAKE","cakevote.eth","pancake"),
  34104:("MORPHO","morpho.eth","morpho")
}


STRUCTURED_QUERY_SPACES=("aave.eth","uniswapgovernance.eth","ens.eth","arbitrumfoundation.eth",
        "opcollective.eth","lido-snapshot.eth","stgdao.eth","balancer.eth")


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

