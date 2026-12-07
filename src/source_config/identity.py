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


