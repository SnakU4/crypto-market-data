"""Research reporting metrics; full-corpus denominators and original quality semantics retained."""
import collections, datetime as dt, hashlib, re, urllib.parse
from .pit import iso, parse_time


def build_news_coverage(assets, rich, cutoff):
    # Track genuine, source-linked coin event context separately from static
    # project descriptions. No event observed != proof that none happened.
    per_coin_news={}
    for asset in assets:
        cid=int(asset["cmc_id"])
        source_items=[e for e in rich if e["scope"]=="ASSET_CANDIDATE"
                      and cid in e.get("candidate_cmc_ids",[])]
        dated=[]
        for e in source_items:
            published=parse_time(e.get("published_utc"))
            if published and published<=cutoff:
                dated.append((published,e))
        dated.sort(key=lambda x:x[0],reverse=True)
        counter={}
        for hours in (24,72,168,720):
            counter[str(hours)+"h"]=sum(dt.timedelta(0)<=cutoff-date<=dt.timedelta(hours=hours)
                for date,_ in dated)
        source_types=collections.Counter()
        for e in source_items:
            if e.get("source_project_mapping") or e.get("source_plane")=="linked_project_repository":
                source_types["PROJECT_SOFTWARE_OR_GOVERNANCE_ACTIVITY"]+=1
            elif e.get("source_plane")=="manual_original_research":
                source_types["ORIGINAL_DOCUMENT_MANUALLY_REVIEWED_NOT_FACT_VERIFIED"]+=1
            elif e.get("source_plane")=="direct_project_feed":
                source_types["PROJECT_WEBSITE_PUBLICATION"]+=1
            else:
                source_types["THIRD_PARTY_OR_UNVERIFIED_NEWS"]+=1
        per_coin_news[str(cid)]={
            "cmc_id":cid,"symbol":asset["symbol"],"name":asset["name"],
            "substantive_mapped_source_items":len(source_items),
            "substantive_with_known_published_time":len(dated),
            "newest_published_utc":iso(dated[0][0]) if dated else None,
            "substantive_dated_items_by_window":counter,
            "source_classes_not_verified_price_catalysts":dict(source_types),
            "recent_items":[{"title":e["title"],"url":e["url"],"published_utc":iso(date),
                  "claim_status":e["claim_status"],"source_plane":e["source_plane"]}
                  for date,e in dated[:5]],
            "no_fresh_7d_evidence_observed":counter["168h"]==0,
            "data_sufficiency":"SUBSTANTIVE_COIN_SOURCE_OBSERVED" if source_items
                else "NO_SUBSTANTIVE_COIN_EVENT_TEXT_FOUND_NOT_PROOF_OF_NO_EVENTS"
        }
    news_coverage={
        "coins":per_coin_news,
        "coins_with_any_substantive_source_item":sum(bool(x["substantive_mapped_source_items"])
            for x in per_coin_news.values()),
        "coins_with_substantive_published_item_24h":sum(x["substantive_dated_items_by_window"]["24h"]>0
            for x in per_coin_news.values()),
        "coins_with_substantive_published_item_72h":sum(x["substantive_dated_items_by_window"]["72h"]>0
            for x in per_coin_news.values()),
        "coins_with_substantive_published_item_7d":sum(x["substantive_dated_items_by_window"]["168h"]>0
            for x in per_coin_news.values()),
        "coins_without_substantive_article_or_event_text":[{"cmc_id":a["cmc_id"],"symbol":a["symbol"]}
            for a in assets if not per_coin_news[str(a["cmc_id"])]["substantive_mapped_source_items"]],
        "measurement_semantics":"PROJECT_RELEASE_IS_NOT_TOKEN_PRICE_CATALYST; SOURCE_ITEM_IS_NOT_FACT_CHECKED; ABSENCE_IS_NOT_PROOF",
        "news_time_basis":"PUBLISHED_UTC_ONLY_IF_PRESENT; NEVER_FIRST_OBSERVED_AS_PUBLICATION_TIME"}
    return news_coverage

def build_manual_context(assets, rich, cutoff, profile_audit, profile_doc, primary_doc):
    rich_by_scope=collections.defaultdict(list)
    for e in rich:rich_by_scope[e["scope"]].append(e)
    for group in rich_by_scope.values():
        def order_key(e):
            t=parse_time(e["published_utc"] or e["first_observed_utc"])
            age=(cutoff-t).total_seconds()/3600 if t else 99999
            # Prioritize new substantive material, not obsolete releases.
            return (0 if age<=72 else 1 if age<=168 else 2,
                    -e["priority"],-t.timestamp() if t else 0,e["id"])
        group.sort(key=order_key)
    selected_context=[];source_counters=collections.Counter()
    while len(selected_context)<300:
        moved=False
        for scope in ("GLOBAL_UNRESOLVED","SECTOR","ASSET_CANDIDATE"):
            group=rich_by_scope[scope]
            for i,e in enumerate(group):
                src=e["source_id"] or e["source_plane"]
                if source_counters[str(src)]>=18:continue
                group.pop(i)
                selected_context.append(e);source_counters[str(src)]+=1
                moved=True
                break
            if len(selected_context)>=300:break
        if not moved:break
    manual_context={
      "selection_size":len(selected_context),
      "selection_is_not_full_corpus":True,
      "global_sector_coins_all_preserved_in_full_archive":True,
      "notes":"Short original-source passages for guided research, NOT verified factual claims.",
      "items":[{k:e.get(k) for k in ("id","source_plane","source_id","title",
               "url","excerpt","scope","candidate_cmc_ids","themes",
               "published_utc","first_observed_utc","claim_status","identity_status",
               "provenance_ids","context_origin")} for e in selected_context],
      "background_profile_gaps":profile_audit["profile_gaps"],
      "background_context_is_not_fresh_news":True,
      "undercovered_coins":[{"cmc_id":a["cmc_id"],"symbol":a["symbol"],
            "reason":"No substantively contextual asset-specific source in current collection"}
            for a in assets if not any(e["candidate_cmc_ids"] and a["cmc_id"] in e["candidate_cmc_ids"]
                    for e in rich)]
    }

    effective_project_gaps=[{"cmc_id":x["cmc_id"],"symbol":x["symbol"],"name":x["name"]}
        for x in assets if not (
            profile_doc["profiles"].get(str(x["cmc_id"]),{}).get("has_substantive_descriptive_context")
            or primary_doc["profiles"].get(str(x["cmc_id"]),{}).get("source_kind")=="ISSUER_DOCUMENTATION"
            and primary_doc["profiles"].get(str(x["cmc_id"]),{}).get("substantive"))]
    return selected_context, manual_context, effective_project_gaps

def audit_context_fingerprints(cards):
    # All 100 narrative accounts must be individually distinct and substantive.
    # A copied generic template must never satisfy the coverage target.
    context_hash_to_symbols=collections.defaultdict(list)
    context_weak=[]
    for x in cards:
        profile=x.get("source_backed_project_profile") or {}
        primary=x.get("targeted_project_primary_context") or {}
        if profile.get("has_substantive_descriptive_context"):
            narrative=profile.get("description_excerpt") or ""
        elif x.get("substantive_original_issuer_context"):
            narrative=primary.get("description_excerpt") or ""
        else:
            narrative=""
        normalized=re.sub(r"\s+"," ",narrative).casefold().strip()
        if len(normalized)<120:
            context_weak.append({"cmc_id":x["cmc_id"],"symbol":x["symbol"],
                                  "description_characters":len(normalized)})
        if normalized:
            context_hash_to_symbols[hashlib.sha256(normalized.encode("utf-8")).hexdigest()].append(x["symbol"])
    repeated_contexts=[symbols for symbols in context_hash_to_symbols.values()
                       if len(symbols)>1]
    context_fingerprint_audit={"individual_coins":len(cards),
       "distinct_substantive_context_texts":len(context_hash_to_symbols),
       "duplicate_narrative_groups":repeated_contexts,
       "blank_or_weak_context":context_weak,
       "no_fabricated_text_counted":True,
       "all_100_unique_nontrivial_context":len(context_hash_to_symbols)==100
           and not repeated_contexts and not context_weak}
    return context_fingerprint_audit

def audit_source_context(events, cutoff, has_additional_information):
    # Observe the true information quality by access type. Do NOT improve
    # the full-corpus rate merely by excluding low-context headlines.
    source_depth=collections.defaultdict(lambda:{"total":0,"substantive":0,
        "feed_summary_count":0,"article_extract_count":0,"domains":set(),
        "published_last_24h":0,"published_last_72h":0,"substantive_published_last_72h":0,
        "published_date_missing":0})
    by_source_id=collections.defaultdict(lambda:{"total":0,"substantive":0})
    for e in events:
        host=(urllib.parse.urlsplit(e.get("url") or "").hostname or "").lower()
        typ="GOOGLE_NEWS_AGGREGATOR" if host.startswith("news.google.") else "DIRECT_SOURCE"
        key=e["source_plane"]+":"+typ
        d=source_depth[key]
        d["total"]+=1
        is_sub=has_additional_information(e["title"],e["excerpt"])
        d["substantive"]+=int(is_sub)
        when=parse_time(e.get("published_utc"))
        if when is None:
            d["published_date_missing"]+=1
        else:
            age=(cutoff-when).total_seconds()
            if 0<=age<=86400:d["published_last_24h"]+=1
            if 0<=age<=72*3600:
                d["published_last_72h"]+=1
                d["substantive_published_last_72h"]+=int(is_sub)
        d["feed_summary_count"]+=int(e.get("context_origin")=="PUBLISHER_FEED_SUMMARY")
        d["article_extract_count"]+=int(e.get("context_origin")=="DIRECT_PUBLISHER_PUBLIC_ARTICLE")
        if host:d["domains"].add(host)
        z=by_source_id[str(e.get("source_id") or e.get("source_family") or "UNSPECIFIED")]
        z["total"]+=1
        z["substantive"]+=int(is_sub)
    research_base=source_depth["research:DIRECT_SOURCE"]
    source_context_audit={
        "by_plane_and_access_type":{
            k:{**{a:v for a,v in x.items() if a!="domains"},
               "distinct_source_domains":len(x["domains"])}
            for k,x in sorted(source_depth.items())},
        "by_source_id":dict(sorted(by_source_id.items(),
            key=lambda x:(-x[1]["substantive"],-x[1]["total"],x[0]))),
        "direct_research_substantive_ratio":round(
            research_base["substantive"]/research_base["total"],4)
            if research_base["total"] else None,
        "direct_research_substantive_count":research_base["substantive"],
        "direct_research_total":research_base["total"],
        "disclaimer":"Substantive source text, not verified 24h causal evidence."}
    return source_context_audit
