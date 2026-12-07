"""Original-publisher selection and bounded excerpt enrichment."""
from __future__ import annotations
import collections, datetime as dt, urllib.parse
from .events import clip
from .pit import UTC, iso, parse_time

def publisher_excerpt_useful(title,text):
    """Reject obvious generic web-UI noise masquerading as article substance."""
    try:from discovery_quality import has_additional_information
    except ImportError:from src.discovery_quality import has_additional_information
    value=str(text or "").casefold()
    noise=("sorry, something went wrong","filter loading","loading uh oh",
           "sign in to view","enable javascript to continue")
    if sum(value.count(x) for x in noise)>=2:return False
    return has_additional_information(title,text)


def enrich_direct(events,budget=64,fetcher=None,skip_urls=()):
    """Try multiple publisher URLs per host; attach auditable short excerpts.

    Independent *content* is the goal, not raw URL volume. The full source
    remains linked, while only a bounded quotation/context is copied.
    """
    if budget<=0:return [],{"attempted":0,"succeeded":0,"substantive":0,"by_scope":{},
                          "selected_urls":[]}
    if fetcher is None:
        try:from discovery_quality import extract_article as fetcher
        except ImportError:from src.discovery_quality import extract_article as fetcher
    try:from discovery_quality import has_additional_information
    except ImportError:from src.discovery_quality import has_additional_information
    from concurrent.futures import ThreadPoolExecutor
    def article_priority(e):
        published=parse_time(e.get("published_utc") or e.get("first_observed_utc"))
        return (-e["priority"], -(published.timestamp() if published else 0), e["id"])
    ordered=sorted((e for e in events if e.get("url","").startswith("https://")
      and "news.google." not in urllib.parse.urlsplit(e["url"]).netloc
      and e["url"] not in skip_urls
      and not publisher_excerpt_useful(e["title"],e["excerpt"])),
      key=article_priority)
    # Select publisher links from UNCOVERED individual coins first. The old
    # scope-round-robin gave only ~1/3 of the 80 attempts to assets, although
    # a >50-coin context gap remained. Selection is not a semantic verification.
    already_rich={cid for e in events
        if has_additional_information(e["title"],e["excerpt"])
        for cid in e.get("candidate_cmc_ids") or []}
    by_coin=collections.defaultdict(list)
    groups=collections.defaultdict(list)
    for e in ordered:
        groups[e["scope"]].append(e)
        if e["scope"]=="ASSET_CANDIDATE":
            for cid in e.get("candidate_cmc_ids") or []:
                by_coin[cid].append(e)
    selected=[];host_counts=collections.Counter();used=set()
    selected_coin_ids=set()
    def take(e):
        host=urllib.parse.urlsplit(e["url"]).hostname
        if not host or host_counts[host]>=5 or e["url"] in used:
            return False
        host_counts[host]+=1;used.add(e["url"]);selected.append(e)
        selected_coin_ids.update(e.get("candidate_cmc_ids") or [])
        return True
    coin_order=sorted(by_coin, key=lambda cid:(cid in already_rich,len(by_coin[cid]),cid))
    asset_target=max(1,int(budget*.80))
    # Two passes: reach as many undercovered assets as possible, then deepen.
    for pass_id in (0,1):
        if len(selected)>=asset_target:break
        for cid in coin_order:
            if len(selected)>=asset_target:break
            if pass_id==0 and cid in selected_coin_ids:continue
            for e in by_coin[cid]:
                if take(e):break
    # Preserve cross-sector and global evidence, then use any spare capacity
    # for further coin-relevant publisher articles.
    for scope in ("SECTOR","GLOBAL_UNRESOLVED"):
        for e in groups[scope]:
            if len(selected)>=budget:break
            if len([x for x in selected if x["scope"]==scope])>=max(1,int(budget*.1)):break
            take(e)
    for e in ordered:
        if len(selected)>=budget:break
        take(e)
    def get(e):
        try:return fetcher(e["url"])
        except (OSError,ValueError,TimeoutError):return None
    with ThreadPoolExecutor(max_workers=6) as pool:
        retrieved=list(pool.map(get,selected))
    out=[];by_scope=collections.Counter()
    for e,raw in zip(selected,retrieved):
        if not raw or not publisher_excerpt_useful(e["title"],raw):continue
        excerpt=clip(raw,650)
        if not publisher_excerpt_useful(e["title"],excerpt):continue
        out.append({"evidence_id":e["id"],"url":e["url"],"scope":e["scope"],
            "source_excerpt":excerpt,"content_origin":"DIRECT_PUBLISHER_PUBLIC_ARTICLE",
            "verification":"TEXT_EXTRACTED_NOT_FACT_VERIFIED",
            "fetched_utc":iso(dt.datetime.now(UTC))})
        by_scope[e["scope"]]+=1
    mapped_substantive={cid for e in selected for cid in (e.get("candidate_cmc_ids") or [])
        if e["id"] in {x["evidence_id"] for x in out}}
    return out,{"attempted":len(selected),"succeeded":sum(bool(x) for x in retrieved),
                "substantive":len(out),"by_scope":dict(by_scope),
                "candidate_coins_targeted":len(selected_coin_ids),
                "candidate_coins_with_substantive_publisher_excerpt":len(mapped_substantive),
                "selection_policy":"PREFER_UNCOVERED_COINS_THEN_SECTOR_AND_GLOBAL",
                "selected_urls":[e["url"] for e in selected]}


