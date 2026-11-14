#!/usr/bin/env python3
"""Evidence-first classification of actionable *event hypotheses* for CMC100.

Local deterministic audit. Does not call a model, invent a source, backdate
information, infer price direction, or call software releases token catalysts.
Source text is screened, not independently fact checked.
"""
from __future__ import annotations
import collections
import datetime as dt
import hashlib
import re
import urllib.parse

UTC = dt.timezone.utc
CATEGORIES = (
    "TOKENOMICS",
    "GOVERNANCE",
    "EXCHANGE_LISTING",
    "REGULATORY_LEGAL",
    "SECURITY_INCIDENT",
    "ONCHAIN_FLOW",
)
# Strong context-aware event clauses. Require actual action, NOT keyword mentions.
# Several are market reports, not first-party confirmation. Every accepted row
# retains source and exact description for manual review.
RULES = {
    "TOKENOMICS": [
        ("VESTING_UNLOCK",r"\b(?:token(?:s)?\s+)?(?:unlock(?:ed|ing|s)?|vesting\s+(?:schedule|cliff|release)|cliff\s+unlock)\b"),
        ("TOKEN_BURN",r"\b(?:token\s+)?burn(?:ed|ing|s)?\b|\bbuyback(?:s)?\b|\brepurchase(?:s|d)?\b"),
        ("SUPPLY_ISSUANCE",r"\b(?:token\s+)?(?:mint(?:ed|ing)?|issuance|emission\s+(?:rate|schedule)|supply\s+(?:increase|reduction|cap|change))\b"),
        ("ECONOMIC_PARAMETER_CHANGE",r"\b(?:tokenomics\s+(?:update|change|overhaul|proposal)|staking\s+reward\s+(?:reduction|increase|change)|revenue\s+sharing\s+(?:approved|introduced))\b"),
    ],
    "GOVERNANCE": [
        ("PROPOSAL_VOTE",r"\b(?:governance\s+proposal|(?:dao|on.?chain|token.?holder)\s+vote|(?:referendum|proposal)\s+(?:passed|rejected|approved|executed|opened|submitted)|snapshot\s+vote)\b"),
        ("GOVERNANCE_EXECUTION",r"\b(?:governance\s+(?:execution|decision)|(?:voting|vote)\s+(?:has\s+)?(?:passed|closed|concluded|started))\b"),
    ],
    "EXCHANGE_LISTING": [
        ("CEX_LISTING",r"\b(?:coinbase|binance|kraken|okx|bybit|bitget|kucoin|upbit|bithumb|gate\.io|bitfinex)\b.{0,75}\b(?:list(?:s|ed|ing)?|delist(?:ed|ing)?|(?:trading|spot)\s+pair|suspend(?:ed)?\s+trading)\b|\b(?:list(?:s|ed|ing)?|delist(?:ed|ing)?|trading\s+suspend(?:ed|s)?)\b.{0,75}\b(?:coinbase|binance|kraken|okx|bybit|bitget|kucoin|upbit|bithumb|gate\.io|bitfinex)\b"),
        ("EXCHANGE_TOKEN_STATUS",r"\b(?:token\s+(?:listed|delisted)|(?:spot|perpetual|futures)\s+(?:trading|market|pair)\s+(?:launch(?:ed)?|delist(?:ed)?|suspend(?:ed)?))\b")
    ],
    "REGULATORY_LEGAL": [
        ("ENFORCEMENT_OR_COURT",r"\b(?:sec|cftc|doj|fca|esma|bafin|court|judge|regulator)\b.{0,95}\b(?:sue(?:d)?|lawsuit|settlement|charges|charged|fine(?:d)?|penalt(?:y|ies)|enforc(?:ement|ed)|ruling|injunction|order|investigat(?:ion|ed)|approval|denial)\b|\b(?:lawsuit|settlement|court\s+ruling|regulatory\s+approval|enforcement\s+action)\b"),
        ("FILING_OR_APPROVAL",r"\b(?:etf|exchange.traded\s+fund|registration|license)\b.{0,75}\b(?:fil(?:es|ed|ing)|approv(?:al|ed)|reject(?:ed|ion)|withdraw(?:n|al)|receiv(?:ed|es)|granted)\b")
    ],
    "SECURITY_INCIDENT": [
        ("FUNDS_OR_SERVICE_COMPROMISE",r"\b(?:exploit(?:ed|s)?|hack(?:ed|ing)?|data\s+breach|wallet\s+drain(?:ed)?|private\s+key\s+(?:compromis|leak)|smart.?contract\s+(?:attack|exploit)|funds?\s+(?:stolen|drained)|suffered\s+(?:an?\s+)?attack)\b"),
        ("CRITICAL_SECURITY_DISCLOSURE",r"\b(?:critical\s+vulnerabilit(?:y|ies)|security\s+incident|unauthori[sz]ed\s+(?:withdrawal|access)|emergency\s+security\s+patch|vulnerability\s+(?:discovered|exploited|patched))\b")
    ],
    "ONCHAIN_FLOW": [
        ("WALLET_EXCHANGE_TRANSFER",r"\b(?:whale|wallet|address|treasury)\b.{0,95}\b(?:transferr?ed|moved|deposited|withdrew|sent)\b.{0,80}\b(?:exchange|on.?chain|wallet|million|billion|tokens|coins)\b|\b(?:exchange\s+(?:inflows?|outflows?)|large\s+on.?chain\s+transfer)\b"),
        ("NETWORK_FUNDAMENTALS",r"\b(?:on.?chain|protocol|network)\s+(?:revenue|fee\s+revenue|tvl|transaction\s+volume|active\s+addresses)\b.{0,60}\b(?:rose|fell|increas(?:ed|ing)|decreas(?:ed|ing)|surged|declined|reached|grew|dropped|record)\b|\b(?:tvl|locked\s+value|active\s+addresses)\b.{0,45}\b(?:hit|reached|dropped|fell|surged|rose|grew)\b")
    ]
}
COMPILED = {category:[(sub,re.compile(p,re.I|re.S)) for sub,p in rules]
            for category,rules in RULES.items()}
CAVEATS = ("not independently verified", "no token-price causality",
           "not automatically a trading signal")
AMBIGUOUS = {"M","PI","CC","FF","GT","LEO","SUN","SKY","JST","LIT","NIGHT","STABLE","BEAM","SUI"}
HEDGE = re.compile(r"\b(?:rumou?r(?:ed|s)?|speculat(?:ion|ive|e)|prediction|could|may|might|alleged|unconfirmed|potential|expected)\b",re.I)
DENIAL = re.compile(r"\b(?:fake news|false claim|not listed|denied listing|no exploit|no breach|debunked|never happened)\b",re.I)
SECURITY_FIX = re.compile(r"\b(?:security\s+(?:patch|fix|update)|bug\s+fix|vulnerabilit(?:y|ies)\s+(?:fixed|patched)|hardening)\b",re.I)
SOFTWARE = re.compile(r"\b(?:changelog|release\s+notes|(?:^|\W)v\d+\.\d+|node\s+operators|validator\s+software|dependency\s+upgrade)\b",re.I)
NOISE = re.compile(r"\b(?:price prediction|technical analysis|buy signal|RSI|moving average|long-term forecast|chatgpt price)\b",re.I)
# A single regex match in a long technical/governance publication is not proof
# of a specific changed token parameter. This is a screening ledger only.

def parse(s):
    try:
        t=dt.datetime.fromisoformat(str(s).replace("Z","+00:00"))
        return t.astimezone(UTC) if t.tzinfo else None
    except (ValueError,TypeError,OverflowError):return None

def iso(t):
    return t.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00","Z") if t else None

def norm(s):
    return re.sub(r"\s+"," ",str(s or "")).strip()

def domain(url):
    p=urllib.parse.urlsplit(str(url or ""))
    return (p.hostname or "").lower().removeprefix("www.")

def candidate_asset_identity(event,asset):
    """Strictly distinguish publisher-mapped project sources from search tags.

    A Google News title or "PI" substring cannot prove token identity.
    Exact project name in title, or a coin ticker in a finance/token context
    with a matching body, is needed for third-party claim promotion.
    """
    cid=int(asset["cmc_id"])
    ids=event.get("candidate_cmc_ids") or []
    if cid not in ids or event.get("scope")!="ASSET_CANDIDATE":
        return "UNCONFIRMED"
    mapped=(event.get("source_project_mapping")=="EXPLICIT_CURATED_PUBLISHER_TO_CMC_COIN"
            and event.get("project_mapped_cmc_id")==cid
            or event.get("source_plane") in {
                "linked_project_repository","direct_project_feed","direct_project_sitemap","snapshot_governance"
            })
    if mapped:return "PROJECT_SOURCE_ASSOCIATED"
    title=norm(event.get("title"))
    excerpt=norm(event.get("excerpt"))
    name=norm(asset.get("name"))
    name=re.sub(r"\s*(?:\[(?:New|Old)\]|\((?:prev\.|previously)[^)]*\))\s*$","",name,flags=re.I)
    symbol=norm(asset.get("symbol"))
    if name and len(name)>=4 and re.search(r"(?<!\w)"+re.escape(name)+r"(?!\w)",title,re.I):
        return "FULL_PROJECT_NAME_TITLE"
    if not symbol or len(symbol)<3 or not re.fullmatch(r"[A-Z0-9]+",symbol):
        return "AMBIGUOUS_SYMBOL"
    # Require explicit cashtag/parenthesized ticker for ticker collisions;
    # otherwise require the ticker in *both* title and body.
    strong=bool(re.search(r"(?<!\w)(?:\$"+re.escape(symbol)+r"|\("+re.escape(symbol)+r"\))(?!\w)",title))
    plain=bool(re.search(r"(?<![A-Za-z0-9])"+re.escape(symbol)+r"(?![A-Za-z0-9])",title))
    in_body=bool(re.search(r"(?<![A-Za-z0-9])"+re.escape(symbol)+r"(?![A-Za-z0-9])",excerpt))
    if strong and in_body:return "ASSET_TICKER_STRONG"
    if symbol in AMBIGUOUS:return "AMBIGUOUS_SYMBOL"
    if plain and in_body:return "ASSET_TICKER_TITLE_AND_BODY"
    return "UNCONFIRMED"

def direct_event_subject(category,event,asset,patterns,title,body):
    """Require the MATERIAL EVENT itself to concern this coin/network.

    Third-party headlines linking a coin price to another company's hack,
    lawsuit, or governance event are indirect spillovers, not token events.
    Project-owned release notes with generic titles may qualify only when
    the original body contains an explicit asset/issuer reference near the
    material clause. This is conservative triage, not semantic fact checking.
    """
    cid=int(asset["cmc_id"])
    owner=event.get("project_mapped_cmc_id")
    if owner is not None and int(owner)!=cid:
        return False,"OTHER_PROJECT_PUBLISHER_ECOSYSTEM_SPILLOVER"
    owned=(owner==cid or
           event.get("source_plane") in ("linked_project_repository",
              "direct_project_feed","direct_project_sitemap","snapshot_governance"))
    title_matches=any(p.search(title) for _,p in patterns)
    name=norm(asset.get("name"))
    name=re.sub(r"\s*(?:\[(?:New|Old)\]|\((?:prev\.|previously)[^)]*\))\s*$",
        "",name,flags=re.I)
    sym=norm(asset.get("symbol"))
    names=[name] if len(name)>=4 else []
    if len(sym)>=3 and sym not in AMBIGUOUS:
        names.append(sym)
    title_mention=any(re.search(r"(?<!\w)"+re.escape(x)+r"(?!\w)",title,re.I)
                      for x in names)
    body_mention=any(re.search(r"(?<!\w)"+re.escape(x)+r"(?!\w)",body,re.I)
                     for x in names)
    if not owned:
        if not title_matches:
            return False,"MATERIAL_CLAIM_NOT_EXPLICIT_IN_TITLE"
        if not title_mention:
            return False,"TITLE_EVENT_SUBJECT_NOT_THE_COIN"
    else:
        # A Snapshot proposal is already pinned to a verified DAO space and
        # carries its original proposal ID. Generic titles like "Ethena"
        # are still genuine governance records even when the body doesn't
        # repeat the token name. Count the proposal's EXISTENCE, never its
        # passage, execution or asset-price effect.
        snapshot_document=(category=="GOVERNANCE"
            and event.get("source_plane")=="snapshot_governance"
            and bool(event.get("snapshot_proposal_id"))
            and event.get("project_mapped_cmc_id")==cid)
        if not snapshot_document and not title_matches and not body_mention:
            return False,"PROJECT_TECH_DOC_WITHOUT_TOKEN_SPECIFIC_EVENT"
    # Category-specific *subject* filters: a forum mentioning tokens, a
    # software changelog mentioning votes, or settlement-of-payments should
    # never automatically become a market-material governance/legal event.
    if category=="REGULATORY_LEGAL":
        if not re.search(
            r"\b(?:SEC|CFTC|DOJ|FCA|BaFin|ESMA|court|judge|regulator|"
            r"regulatory|lawsuit|litigation|legal|enforcement|ETF)\b",
            title,re.I):
            return False,"NO_EXPLICIT_LEGAL_REGULATOR_ACTION_IN_HEADLINE"
        if re.search(r"\b(?:payment|atomic|transaction)\s+settlement\b",
                     title,re.I):
            return False,"PAYMENT_SETTLEMENT_NOT_LEGAL_SETTLEMENT"
    if category=="SECURITY_INCIDENT":
        if not re.search(
            r"\b(?:hack(?:ed|ing)?|exploit(?:ed)?|data\s+breach|"
            r"drain(?:ed)?|stolen|compromis(?:ed|e)|"
            r"unauthori[sz]ed|security\s+(?:incident|breach|vulnerabilit)|"
            r"cyberattack|attack)\b",title,re.I):
            return False,"NO_INCIDENT_IN_TITLE_SECURITY_ENGINEERING_ONLY"
    if category=="GOVERNANCE" and event.get("source_plane")!="snapshot_governance":
        if SOFTWARE.search(title) or not re.search(
            r"\b(?:vote|voting|proposal|referendum|governance|"
            r"executed|approved|rejected|defeated|AIP|RFC|"
            r"temp\s+check)\b",title,re.I):
            return False,"NOT_A_NAMED_GOVERNANCE_DECISION_OR_PROPOSAL"
    if category=="EXCHANGE_LISTING":
        if not re.search(r"\b(?:list(?:s|ed|ing)?|delist(?:ed|ing)?|"
             r"available\s+for\s+trading|trading\s+pair|"
             r"trading\s+suspend(?:ed|s|ing)?)\b",title,re.I):
            return False,"NO_LISTING_OR_DELISTING_IN_TITLE"
    if category=="TOKENOMICS":
        if re.search(r"\b(?:needs\s+(?:an?\s+)?tokenomics\s+overhaul|"
           r"discussion|debate|what\s+has\s+to\s+happen)\b",
           title,re.I):
            return False,"TOKEN_ECONOMIC_OPINION_NOT_ACTION"
        if not title_matches:
            # Body-only mention must be explicitly about the TARGET token,
            # not a third-party token inside a multi-project governance post.
            if len(names)==0:
                return False,"BODY_ONLY_TOKEN_ACTION_IDENTITY_AMBIGUOUS"
            action_positions=[m.start() for sub,p in patterns
                              for m in p.finditer(body)]
            name_positions=[m.start() for n in names
                            for m in re.finditer(r"(?<!\w)"+re.escape(n)+r"(?!\w)",body,re.I)]
            if not any(abs(a-n)<=110 for a in action_positions for n in name_positions):
                return False,"TOKENOMICS_CLAIM_CONCERNS_OTHER_ASSET_OR_BACKGROUND"
    # Other actors remain useful market news but are NOT a direct token
    # security or regulatory incident. Examples: Bitcoin in Binance hack
    # coverage; Stellar (XLM) reacting to XRP/Ripple's SEC settlement.
    if category in ("SECURITY_INCIDENT","REGULATORY_LEGAL"):
        other_actor=re.search(
            r"\b(?:binance|tsmc|nvidia|anthropic|bitget|coinbase|ftx|ripple|xrp)\b"
            r".{0,45}\b(?:hack|breach|compromis|settlement|lawsuit|sec\b)\b",
            title,re.I)
        if other_actor:
            label=other_actor.group(0).split()[0].casefold()
            self_aliases={name.casefold(),sym.casefold()}
            if label not in self_aliases:
                return False,"OTHER_ENTITY_SECURITY_OR_REGULATORY_EVENT"
        if re.search(r"\b(?:after|despite|amid|as\s+a\s+result\s+of)\b"
                     r".{0,85}\b(?:sec|lawsuit|settlement|hack|breach)\b",
                     title,re.I) and category=="REGULATORY_LEGAL":
            return False,"SECOND_ORDER_REACTION_NOT_DIRECT_LEGAL_EVENT"
    if category=="TOKENOMICS" and re.search(
        r"\b(?:price|narrative|prediction|debate|opinion|risks?)\b",title,re.I):
        return False,"TOKENOMICS_COMMENTARY_NOT_REPORTED_SUPPLY_CHANGE"
    # A tracked transfer must identify a lookup-able transaction or block,
    # not merely a reported whale move, percent change, or a vendor chart.
    if category=="ONCHAIN_FLOW" and not re.search(
        r"(?:0x[a-fA-F0-9]{40}\b|\b(?:tx(?:id|hash)?|transaction\s+hash)\s*[:#]?\s*[a-fA-F0-9]{32,}\b|\bblock\s*#?\s*\d{7,}\b)",
        title+" "+body,re.I):
        return False,"ONCHAIN_ASSERTION_WITHOUT_BLOCK_OR_TRANSACTION_EVIDENCE"
    return True,"DIRECT_ASSET_EVENT_SUBJECT_CANDIDATE"

def publication_window(published,cutoff):
    if not published:return "PUBLICATION_TIME_UNKNOWN"
    age=(cutoff-published).total_seconds()/3600
    if age<0:return "POST_CUTOFF_REJECTED"
    if age<=24:return "0_24H"
    if age<=72:return "24_72H"
    if age<=168:return "3_7D"
    return "OLDER"

def classify(event,asset,cutoff,check_depth=None):
    """One source may give multiple hypotheses; all retain explicit caveats."""
    if check_depth is None:
        try:from discovery_quality import has_additional_information as check_depth
        except ImportError:from src.discovery_quality import has_additional_information as check_depth
    if not check_depth(event.get("title"),event.get("excerpt")):return [],"NO_SUBSTANTIVE_TEXT"
    identity=candidate_asset_identity(event,asset)
    if identity in ("UNCONFIRMED","AMBIGUOUS_SYMBOL"):return [],"ASSET_IDENTITY_INSUFFICIENT"
    url=str(event.get("url") or "")
    host=domain(url)
    if not host or host.startswith("news.google.") or not url.startswith("https://"):
        return [],"NO_DIRECT_PUBLISHER_URL"
    pub=parse(event.get("published_utc"))
    if pub and pub>cutoff:return [],"PUBLISHED_AFTER_CUTOFF"
    observed=parse(event.get("first_observed_utc"))
    if observed and observed>cutoff:return [],"OBSERVED_AFTER_CUTOFF"
    title=norm(event.get("title"))
    body=norm(event.get("excerpt"))
    combined=title+" "+body
    if NOISE.search(title) and not any(x in body.casefold() for x in
                                      ("onchain","governance proposal","breach","court ruling","token unlock")):
        return [],"PRICE_OR_BOT_NOISE"
    if DENIAL.search(title+" "+body[:240]):
        return [],"EXPLICITLY_REFUTED_OR_NEGATED_NOT_POSITIVE_EVENT"
    found=[];subject_rejections=[]
    for category,patterns in COMPILED.items():
        matched=[sub for sub,pat in patterns if pat.search(combined)]
        if category=="GOVERNANCE" and event.get("source_plane")=="snapshot_governance" and event.get("snapshot_proposal_id"):
            matched.append("SOURCE_DOCUMENTED_SNAPSHOT_OFFCHAIN_PROPOSAL")
        if not matched:continue
        is_direct,reason=direct_event_subject(category,event,asset,patterns,title,body)
        if not is_direct:
            subject_rejections.append(reason)
            continue
        if category=="EXCHANGE_LISTING":
            # Trading-venue news, not NFTs, derivatives predictions or a
            # project's list of deployable features.
            if re.search(r"\b(?:nft|artwork|collection)\s+list(?:ed|ing)\b",combined,re.I):
                continue
        if (category=="SECURITY_INCIDENT" and SECURITY_FIX.search(combined) and
            not re.search(r"\b(?:hack|exploit|breach|drained|stolen|compromis)\b",combined,re.I)):
            # Security patch is documented software operations, not evidence
            # of an actually exploited security incident.
            continue
        if category=="ONCHAIN_FLOW" and not re.search(
            r"\b(?:[0-9][0-9,.]*\s*(?:m|bn|million|billion|%|tokens|coins|btc|eth|usd|usdt)|0x[a-f0-9]{12,}|tx(?:id|hash)|block\s+\d+)\b",combined,re.I):
            # Unquantified market commentary is not onchain flow evidence.
            continue
        # Generic software releases mention the words "mint" and "security":
        # only promote an explicit material clause in the title or concrete
        # named event detail in body; otherwise retain operational category.
        if (SOFTWARE.search(title) and category in ("TOKENOMICS","SECURITY_INCIDENT") and
            not re.search(r"\b(?:tokenomics|token\s+(?:unlock|burn|mint)|supply\s+(?:cap|change)|funds?\s+(?:stolen|drained)|exploit|data\s+breach)\b",combined,re.I)):
            continue
        asserted=("HYPOTHESIS_OR_PROPOSAL" if (HEDGE.search(title+" "+body[:180])
                    or category=="GOVERNANCE" and re.search(
                        r"\b(?:proposed|proposal|consultation|vote opened|voting begins)\b",
                        title+" "+body[:180],re.I))
                  else "PUBLISHER_ASSERTION_NOT_INDEPENDENTLY_VERIFIED")
        if event.get("source_plane")=="snapshot_governance":
            origin="SNAPSHOT_DIRECT_OFFCHAIN_GOVERNANCE_RECORD_NOT_ONCHAIN_EXECUTION"
        elif (event.get("project_mapped_cmc_id")==int(asset["cmc_id"])
            or event.get("source_plane")=="linked_project_repository"):
            origin="PROJECT_TECHNICAL_SOURCE_NOT_TOKEN_VERIFICATION"
        elif event.get("source_plane") in ("direct_project_feed","direct_project_sitemap"):
            origin="PUBLISHER_PROJECT_WEBSITE"
        elif str(event.get("source_id") or "") in ("sec","cftc_press"):
            origin="REGULATOR_PRESS_SOURCE_NOT_ASSET_ID_VERIFICATION"
        elif str(event.get("source_id") or "")=="coinbase_blog":
            origin="EXCHANGE_FIRST_PARTY_PUBLICATION_NOT_FACT_CHECKED"
        else:
            origin="THIRD_PARTY_OR_UNVERIFIED_NEWS"
        found.append({
          "event_id":"MC:"+hashlib.sha256((str(asset["cmc_id"])+":"+category+":"+url).encode()).hexdigest()[:22],
          "cmc_id":int(asset["cmc_id"]),"symbol":asset["symbol"],
          "category":category,"subtypes":matched,
          "source_event_id":event.get("id"),"source_url":url,"source_domain":host,
          "source_id":event.get("source_id"),
          "source_plane":event.get("source_plane"),
          "source_origin":origin,
          "coin_mapping_status":identity,
          "publication_utc":iso(pub),"first_observed_utc":iso(observed),
          "publication_window":publication_window(pub,cutoff),
          "claim_assertion_status":asserted,
          "source_evidence_status":"SOURCE_TEXT_CANDIDATE_NOT_FACT_CHECKED",
          "independent_corroboration":"NOT_ESTABLISHED",
          "onchain_transaction_verified":False,
          "token_price_mechanism_verified":False,
          "title":title[:230],"source_excerpt":body[:650],
          "reason":"Material event keyword context; requires claim-specific human/AI review",
        })
    return found,("CANDIDATES" if found else
                  (subject_rejections[0] if subject_rejections else "NO_MATERIAL_EVENT_CLAUSE"))

def followup_queue(ledger):
    """Research tasks are explicitly UNEXECUTED and not source evidence.

    Prioritize coins with zero substantive material-event candidates, then
    those without source-dated 24h events. The manual search is intentionally
    open-ended and the category/source gap is never marked as checked merely
    because it has been queued.
    """
    lanes={
      "TOKENOMICS":"issuer vesting schedules, escrow/unlocks, burn/mint transactions and token supply",
      "GOVERNANCE":"original governance forum, Snapshot/on-chain proposal, execution transaction",
      "EXCHANGE_LISTING":"official exchange listing/delisting and suspension notices",
      "REGULATORY_LEGAL":"regulator publication, court docket, issuer/exchange filing",
      "SECURITY_INCIDENT":"original security disclosure, incident response, exploit transaction",
      "ONCHAIN_FLOW":"chain explorer transaction IDs, exact contract/address, independent flow context"
    }
    items=[]
    for cid,row in ledger["by_coin"].items():
        existing=set(row["categories"])
        missing=[k for k in CATEGORIES if k not in existing]
        priority=0 if row["candidate_count"]==0 else (1 if row["recent_24h"]==0 else 2)
        items.append({
          "cmc_id":int(cid),"symbol":row["symbol"],"name":row["name"],
          "priority":priority,
          "source_evidence_status":"NOT_INDEPENDENTLY_VERIFIED",
          "known_event_candidate_count":row["candidate_count"],
          "has_material_candidate_published_24h":row["recent_24h"]>0,
          "still_uninvestigated_categories":missing,
          "investigation_not_performed_by_this_queue":True,
          "sources_to_investigate":[{"category":k,"research_direction":lanes[k],
              "status":"PENDING_DIRECT_SOURCE_RESEARCH"} for k in missing],
          "open_ended_new_sources_allowed":True,
          "no_new_event_found_is_not_equivalent_to_no_event_occurred":True,
        })
    items.sort(key=lambda r:(r["priority"],r["known_event_candidate_count"],r["cmc_id"]))
    return {
      "schema_version":"cmc100-material-event-followups-v1",
      "cutoff_utc":ledger["cutoff_utc"],
      "cases":items,
      "uncovered_coins":sum(x["priority"]==0 for x in items),
      "investigation_performed_by_queue":0,
      "notes":"Queue is a to-do list, NOT evidence of verified new 24h catalysts."
    }

def build(events,assets,cutoff,max_per_coin=12):
    """Compact, auditable 100-coin event triage; not a simulated trade book."""
    ids={int(x["cmc_id"]):x for x in assets}
    bycoin=collections.defaultdict(list)
    global_rejections=collections.Counter()
    scanned=0;source_matched=0
    seen=set()
    for e in events:
        if not isinstance(e,dict):continue
        # The underlying event list is already bounded and PIT-filtered.
        candidates=[cid for cid in e.get("candidate_cmc_ids") or [] if cid in ids]
        if not candidates:continue
        scanned+=1
        for cid in candidates:
            z,why=classify(e,ids[cid],cutoff)
            if z:source_matched+=1
            else:global_rejections[why]+=1
            for item in z:
                key=(cid,item["category"],item["source_domain"],
                     urllib.parse.urlsplit(item["source_url"]).path.rstrip("/"))
                if key in seen:continue
                seen.add(key)
                bycoin[cid].append(item)
    summary={}
    all_selected=[];full_categories=collections.Counter()
    for asset in assets:
        cid=int(asset["cmc_id"])
        matched=bycoin[cid]
        full_categories.update(set(x["category"] for x in matched))
        # Prominence is recency plus explicit title-level event, never price.
        matched.sort(key=lambda x:(
           ["0_24H","24_72H","3_7D","OLDER","PUBLICATION_TIME_UNKNOWN"].index(x["publication_window"])
           if x["publication_window"] in ("0_24H","24_72H","3_7D","OLDER","PUBLICATION_TIME_UNKNOWN") else 9,
           0 if x["source_origin"]=="PUBLISHER_PROJECT_WEBSITE" else 1,
           x["publication_utc"] or ""),)
        rows=matched[:max_per_coin]
        summary[str(cid)]={
           "cmc_id":cid,"symbol":asset["symbol"],"name":asset["name"],
           "candidate_count":len(matched),
           "categories":dict(collections.Counter(x["category"] for x in matched)),
           "recent_24h":sum(x["publication_window"]=="0_24H" for x in matched),
           "recent_72h":sum(x["publication_window"] in ("0_24H","24_72H") for x in matched),
           "undated":sum(x["publication_window"]=="PUBLICATION_TIME_UNKNOWN" for x in matched),
           "events":rows,
           "event_coverage_status":"MATERIAL_CANDIDATE_UNVERIFIED" if matched else "NO_MATERIAL_CANDIDATE_FOUND_NOT_PROOF_OF_NO_EVENT",
        }
        all_selected.extend(rows)
    return {
      "schema_version":"cmc100-material-claim-triage-v1",
      "cutoff_utc":iso(cutoff),
      "all_100_coins_checked":len(summary)==100,
      "research_purpose":"EVENT_DISCOVERY_NOT_PREDICTED_ALPHA",
      "source_events_with_coin_link_scanned":scanned,
      "source_coin_mappings_with_event_candidate":source_matched,
      "candidate_categories":list(CATEGORIES),
      "coins_with_any_material_event_candidate":sum(bool(c["candidate_count"]) for c in summary.values()),
      "coins_with_material_candidate_published_last_24h":sum(c["recent_24h"]>0 for c in summary.values()),
      "coins_with_material_candidate_published_last_72h":sum(c["recent_72h"]>0 for c in summary.values()),
      "coins_with_no_event_candidate":[{"cmc_id":a["cmc_id"],"symbol":a["symbol"]}
         for a in assets if not summary[str(a["cmc_id"])]["candidate_count"]],
      "coins_per_category":dict(full_categories),
      "rejections":dict(global_rejections),
      "by_coin":summary,
      "shortlisted_source_rows":len(all_selected),
      "limitations":[
         "All categories are source-backed claims, not independent event verification.",
         "Sitemap lastmod is never a publication date.",
         "Software upgrades and governance forums do not establish direct token price effects.",
         "Third-party attribution and cashtags may require manual identity confirmation.",
         "Absence of a candidate is not evidence of no actual event.",
         "Historical cutoff and source-first-observed timestamps must not be backdated."
      ]
    }
