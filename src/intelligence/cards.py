"""Assemble source-backed asset cards, global evidence and quarantines."""
import collections
from .config import QNT_ID, DENY_EXCHANGE, SOURCE_PROJECT_CONTEXT
from .events import clip
from .pit import is_before


def build_cards(research, valid_ids, er, cutoff, assets, direct_events, events, profile_doc, primary_doc):
    features={int(x["cmc_id"]):x for x in research.get("coins") or []}
    fam=research.get("families") or {}
    family_by_coin=collections.defaultdict(list)
    for name,rows in fam.items():
        if not isinstance(rows,list):continue
        for row in rows:
            if not isinstance(row,dict):continue
            cid=row.get("cmc_id")
            if cid in valid_ids:
                family_by_coin[cid].append({"family":name,"observation":row})
    structured=collections.defaultdict(lambda:collections.Counter())
    struct_references=collections.defaultdict(list)
    quarantined_structured=0
    global_structured_counts=collections.Counter()
    global_structured_samples=collections.defaultdict(list)
    for e in er:
        cid=e.get("cmc_id") or e.get("candidate_cmc_id")
        if not is_before(e,cutoff):continue
        if cid not in valid_ids:
            family=str(e.get("source") or "UNSPECIFIED")
            global_structured_counts[family]+=1
            if len(global_structured_samples[family])<8:
                global_structured_samples[family].append({
                    "evidence_id":e.get("observation_id"),
                    "source":family,
                    "observed_utc":e.get("observed_utc"),
                    "network_context_cmc_id":e.get("network_context_cmc_id"),
                    "network_context_is_not_verified_token_flow":True,
                    "metrics":e.get("metrics") or {}})
            continue
        if cid==QNT_ID and str(e.get("source") or "").startswith("okx_"):
            quarantined_structured+=1
            continue
        structured[cid][str(e.get("source") or "UNSPECIFIED")]+=1
        if len(struct_references[cid])<12:
            struct_references[cid].append({"ref":e.get("observation_id"),
               "source":e.get("source"),"identity_status":e.get("coin_identity_status")})
    # Expose directly collected protocol publications to corresponding
    # project dossiers WITHOUT converting project activity into token alpha.
    symbol_to_id={str(a["symbol"]):int(a["cmc_id"]) for a in assets}
    project_context=collections.defaultdict(list)
    seen_project_urls=collections.defaultdict(set)
    try:from discovery_quality import has_additional_information
    except ImportError:from src.discovery_quality import has_additional_information
    for row in direct_events:
        symbol=SOURCE_PROJECT_CONTEXT.get(row.get("source_id"))
        cid=symbol_to_id.get(symbol)
        if cid is None or not is_before(row,cutoff):continue
        url=str(row.get("url") or "")
        if not url or url in seen_project_urls[cid]:continue
        seen_project_urls[cid].add(url)
        project_context[cid].append({
            "title":clip(row.get("headline"),230),"url":url,
            "source_id":row.get("source_id"),
            "published_utc":row.get("published_utc"),
            "first_observed_utc":row.get("first_observed_utc"),
            "excerpt":clip(row.get("excerpt"),850),
            "has_substantive_context":has_additional_information(
                row.get("headline"),row.get("excerpt")),
            "relation_status":"CURATED_PROJECT_CONTEXT_NOT_VERIFIED_TOKEN_EFFECT"})
    for rows in project_context.values():
        rows.sort(key=lambda x:x.get("published_utc") or "",reverse=True)
    by_asset=collections.defaultdict(list);glob=[];sector=collections.defaultdict(list)
    for e in events:
        if e["scope"]=="SECTOR":
            for theme in e["themes"]:sector[theme].append(e)
        elif e["scope"]=="ASSET_CANDIDATE":
            for cid in e["candidate_cmc_ids"]:by_asset[cid].append(e)
        else:glob.append(e)
    cards=[]
    quarantined=[]
    for a in assets:
        cid=int(a["cmc_id"]);q=a.get("cmc_quote") or {};perp=a.get("perpetual") or {}
        instr=str(perp.get("symbol") or "")
        denied=DENY_EXCHANGE.get((cid,instr))
        valid_perp=bool(perp.get("symbol") and perp.get("mapping")=="EXACT_BASE_ASSET_OKX" and not denied)
        if denied:quarantined.append({"cmc_id":cid,"instrument":instr,"reason":denied})
        original=features.get(cid) or {}
        ff=[]
        for entry in family_by_coin[cid]:
            ob=entry["observation"]
            instrument=ob.get("instrument_id")
            if denied and (entry["family"]=="okx_orderbooks" or instrument==instr):
                continue
            ff.append(entry)
        select=sorted(by_asset[cid],key=lambda x:(-x["priority"],x["id"]))[:10]
        background=profile_doc["profiles"].get(str(cid))
        primary_source=primary_doc["profiles"].get(str(cid))
        issuer_source=bool(primary_source and primary_source.get("substantive") and
            primary_source.get("source_kind")=="ISSUER_DOCUMENTATION")
        context_origins=[]
        if background and background.get("has_substantive_descriptive_context"):
            context_origins.append("EXACT_MATCH_PUBLIC_COIN_PROFILE")
        if issuer_source:
            context_origins.append("EXACT_CURATED_PROJECT_ORIGINAL_DOCUMENTATION")
        elif primary_source and primary_source.get("substantive"):
            context_origins.append("EXACT_CURATED_EXCHANGE_LISTING_NOT_ISSUER_DOCUMENTATION")
        if background and any(e.get("has_substantive_event_details")
                              for e in background.get("coin_events",[])):
            context_origins.append("EXACT_MATCH_THIRD_PARTY_DATED_EVENT_DESCRIPTION")
        if any(row.get("has_substantive_context") for row in project_context[cid]):
            context_origins.append("CURATED_PROJECT_PUBLICATION_NOT_TOKEN_EFFECT_VERIFIED")
        card={
            "source_backed_project_profile":background,
            "targeted_project_primary_context":primary_source,
            "substantive_original_issuer_context":issuer_source,
            "substantive_coin_specific_context_present":bool(context_origins),
            "substantive_coin_specific_context_origins":context_origins,
            "source_backed_project_profile_substantive":bool(
                background and background.get("has_substantive_descriptive_context")),
            "cmc_id":cid,"name":a["name"],"symbol":a["symbol"],
            "cmc100_weight":a.get("cmc100_weight"),"spot_quote":q,
            "perpetual":perp if valid_perp else None,
            "perp_market":a.get("perp_market") if valid_perp else None,
            "perp_identity_status":"QUARANTINED" if denied else
               "EXCHANGE_SYMBOL_MATCH_NOT_INDEPENDENT_CONTRACT_VERIFICATION" if valid_perp else "NOT_MATCHED_OR_UNVERIFIED",
            "research_coin_features":{k:v for k,v in original.items()
                if k not in (("research_event_candidate_ids","perp_oi_usd",
                             "perp_funding_estimate","okx_orderbook_spread_bps",
                             "okx_orderbook_top5_ask_usd","okx_orderbook_top5_bid_usd",
                             "perp_exchange","perp_oi_change_24h_pct") if denied else
                            ("research_event_candidate_ids","perp_oi_usd",
                             "perp_funding_estimate","okx_orderbook_spread_bps",
                             "okx_orderbook_top5_ask_usd","okx_orderbook_top5_bid_usd"))},
            "quantitative_research_families":ff,
            "engine_record_counts_by_source":dict(structured[cid]),
            "engine_provenance_sample":struct_references[cid],
            "project_protocol_context_total":len(project_context[cid]),
            "project_protocol_context_substantive_count":sum(
                bool(x["has_substantive_context"]) for x in project_context[cid]),
            "project_protocol_context_NOT_TOKEN_SIGNAL":project_context[cid][:12],
            "candidate_event_count":len(by_asset[cid]),
            "candidate_events_NOT_VERIFIED":[{k:e[k] for k in
                ("id","title","url","excerpt","published_utc","claim_status","identity_status")}
                for e in select],
            "missing_data":[key for key,ok in (("cmc_spot",bool(q.get("price_usd"))),
                            ("mapped_perp_research_proxy",valid_perp),
                            ("mapped_protocol_fundamentals",bool(ff)),
                            ("coin_relevant_article_text",any(len(e["excerpt"])>=150 for e in by_asset[cid])),
                            ("source_backed_coin_description",bool(
                                (background and background.get("has_substantive_descriptive_context"))
                                or issuer_source)))
                             if not ok]
        }
        cards.append(card)
    return (fam, family_by_coin, quarantined_structured, global_structured_counts, global_structured_samples, project_context, by_asset, glob, sector, cards, quarantined)
