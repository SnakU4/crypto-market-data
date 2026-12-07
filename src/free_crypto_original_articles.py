#!/usr/bin/env python3
"""CMC100 original-article deepening from a keyless multi-source news index.

The index is never itself the original publisher. Only publisher-hosted,
robots-permitted, extracted article text is promoted to substantive context.
Publisher dates marked estimated, absent or inconsistent are UNKNOWN.
No AI summaries, no third-party headline-only evidence inflation, no trades.
"""
from __future__ import annotations
import collections
import datetime as dt
import hashlib
import html
import json
import pathlib
import re
import time
import urllib.error
import urllib.parse
import urllib.request

UTC=dt.timezone.utc
if __package__:
    from .source_config.endpoints import ORIGINAL_NEWS_API as API
else:
    from source_config.endpoints import ORIGINAL_NEWS_API as API
CACHE="docs/intelligence/coin_original_article_deepening.json"
MAX_BYTES=380_000
MAX_SEARCH=14
MAX_ORIGINAL_FETCH=3
AMBIGUOUS={"M","PI","CC","FF","GT","LEO","SUN","SKY","JST","LIT","NIGHT","STABLE","BEAM","SUI"}
NOISE=re.compile(r"\b(?:price prediction|market forecast|technical analysis|"
    r"moving averages|RSI|meme price prediction)\b",re.I)

def iso(t):
    return t.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00","Z")

def parse(raw):
    if not raw:return None
    try:
        d=dt.datetime.fromisoformat(str(raw).replace("Z","+00:00"))
        return d.astimezone(UTC) if d.tzinfo else None
    except (TypeError,ValueError,OverflowError):return None

def safe_text(raw,maxlen=1000):
    return re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>"," ",str(raw or "")))).strip()[:maxlen]

def query(asset):
    name=safe_text(asset.get("name"),80).replace('"',"")
    if len(name)<3:return None
    return API+"?"+urllib.parse.urlencode({"q":name,"limit":12})

def fetch(url,opener=None):
    """Allowlisted news-index endpoint, no paid access/token or redirects."""
    u=urllib.parse.urlsplit(url)
    if u.scheme!="https" or u.hostname!="cryptocurrency.cv" or u.path!="/api/search":
        return [],"INVALID_ENDPOINT"
    req=urllib.request.Request(url,headers={"User-Agent":"CMC100-Free-Evidence-Research/1.0",
                                           "Accept":"application/json"})
    try:
        with (opener or urllib.request.urlopen)(req,timeout=11) as resp:
            dst=urllib.parse.urlsplit(resp.geturl())
            if dst.scheme!="https" or dst.hostname!="cryptocurrency.cv":
                return [],"INVALID_REDIRECT"
            raw=resp.read(MAX_BYTES+1)
            if len(raw)>MAX_BYTES:return [],"OVERSIZED_RESPONSE"
            content_type=resp.headers.get("Content-Type","")
            if content_type and "json" not in content_type.casefold():
                return [],"NON_JSON"
        data=json.loads(raw)
        articles=data.get("articles") if isinstance(data,dict) else None
        if not isinstance(articles,list):return [],"NO_ARTICLE_ARRAY"
        return articles[:12],"OK"
    except urllib.error.HTTPError as e:
        return [],"HTTP_"+str(e.code)
    except (OSError,TypeError,ValueError,TimeoutError):
        return [],"NETWORK_OR_PARSE_ERROR"

def verified_identity(title,body,asset):
    """Avoid accidental ticker overlap and other-asset narrative spillovers."""
    name=safe_text(asset.get("name"),100).strip()
    symbol=safe_text(asset.get("symbol"),20).upper()
    title=safe_text(title,300)
    body=safe_text(body,3000)
    if not title or not body:return False
    full=re.compile(r"(?<!\w)"+re.escape(name)+r"(?!\w)",re.I)
    if len(name)>=4 and full.search(title) and full.search(body):
        return True
    if (len(symbol)<3 or symbol in AMBIGUOUS or not symbol.isalnum()
        or not re.search(r"\b(?:crypto|blockchain|token|coin|network|"
                     r"protocol|exchange|listing|governance)\b",title+" "+body,re.I)):
        return False
    # A strong ticker tag in the title AND asset-specific publisher body.
    tick=re.compile(r"(?<![A-Za-z0-9])"+re.escape(symbol)+r"(?![A-Za-z0-9])")
    if tick.search(title) and tick.search(body):return True
    # Three-letter full project names need a context phrase to reduce
    # false positives, no single ordinary English word counts as evidence.
    if len(name)==3 and full.search(title) and full.search(body):
        return bool(re.search(r"\b(?:crypto|blockchain|token|protocol|coin)\b",title,re.I))
    return False

def original_article(asset,row,cutoff,fetcher,has_depth,observed):
    from discovery_quality import public_html_url
    if not isinstance(row,dict):return None,"INVALID_INDEX_ITEM"
    url=str(row.get("link") or row.get("url") or "")
    title=safe_text(row.get("title"),220)
    domain=(urllib.parse.urlsplit(url).hostname or "").lower().removeprefix("www.")
    if (not public_html_url(url) or not domain or domain in
        {"cryptocurrency.cv","news.google.com","google.com"}
        or not title or NOISE.search(title)):
        return None,"INDEX_LINK_NOT_SUITABLE_ORIGINAL_ARTICLE"
    estimate=bool(row.get("dateEstimated"))
    date=parse(row.get("pubDate") or row.get("date"))
    if date and date>cutoff:return None,"INDEX_DATE_AFTER_CUTOFF"
    # Article title must identify the specific crypto. Original article body
    # must independently confirm the same identity before promotion.
    if not verified_identity(title,title+" "+str(row.get("description") or ""),asset):
        return None,"TITLE_AND_INDEX_CONTEXT_ASSET_MISMATCH"
    try:full=fetcher(url)
    except (ValueError,OSError,TypeError,TimeoutError):full=None
    if not full:return None,"ORIGINAL_PUBLISHER_NOT_READABLE"
    text=safe_text(full,1400)
    if not verified_identity(title,text,asset):
        return None,"PUBLISHER_BODY_ASSET_IDENTITY_MISMATCH"
    if len(text)<220 or not has_depth(title,text):
        return None,"ORIGINAL_PUBLISHER_NOT_SUBSTANTIVE"
    # Provider's dateEstimate means inferred, NEVER known publication.
    # If source index supplies a plausible dated RSS publication, it is
    # explicitly labeled RSS-origin rather than original-article metadata.
    published=iso(date) if date and not estimate else None
    cid=int(asset["cmc_id"])
    key="NA:"+hashlib.sha256((str(cid)+":"+url.split("?")[0]).encode()).hexdigest()[:22]
    return {
        "id":key,"source_plane":"direct_news_publisher",
        "source_id":"COIN_NEWS_ORIGINAL_"+str(cid),
        "source_family":"INDEX_DISCOVERED_ORIGINAL_ARTICLE_TEXT",
        "title":title,"url":url,"excerpt":text[:850],
        "scope":"ASSET_CANDIDATE","candidate_cmc_ids":[cid],
        "published_utc":published,"first_observed_utc":iso(observed),
        "indexed_publication_utc":iso(date) if date else None,
        "indexed_date_estimated":estimate,
        "published_timestamp_origin":"RSS_INDEX_DATE_UNVERIFIED" if published else "UNKNOWN",
        "context_origin":"DIRECT_PUBLISHER_HTML_EXTRACTED_ROBOTS_RESPECTED",
        "claim_status":"ORIGINAL_ARTICLE_READ_NOT_INDEPENDENT_FACT_CHECK",
        "identity_status":"ASSET_NAME_OR_STRONG_TICKER_PRESENT_IN_TITLE_AND_PUBLISHER_BODY",
        "priority":63,"themes":[],
        "provenance_ids":[key],"source_index":"https://cryptocurrency.cv",
        "publisher_domain":domain,
        "not_independent_claim_verification":True,
    },None

def collect(root,assets,events,cutoff,network=False,max_coins=MAX_SEARCH,
            index_fetcher=None,article_fetcher=None,depth_checker=None,
            sleep=None):
    """Capped rotating searches for missing coins, then old-context coins."""
    root=pathlib.Path(root);path=root/CACHE
    try:past=json.loads(path.read_text(encoding="utf-8"))
    except (OSError,ValueError,TypeError):past={}
    checks=past.get("checks") or {}
    if not isinstance(checks,dict):checks={}
    allowed={int(a["cmc_id"]):a for a in assets}
    prior=[]
    for event in past.get("events") or []:
        if not isinstance(event,dict):continue
        ids=event.get("candidate_cmc_ids") or []
        first=parse(event.get("first_observed_utc"))
        pub=parse(event.get("published_utc"))
        if ids and ids[0] in allowed and first and first<=cutoff and (not pub or pub<=cutoff):
            prior.append(event)
    try:
        from discovery_quality import extract_article,has_additional_information
    except ImportError:
        from src.discovery_quality import extract_article,has_additional_information
    article_fetcher=article_fetcher or extract_article
    depth_checker=depth_checker or has_additional_information
    index_fetcher=index_fetcher or fetch
    sleep=sleep or time.sleep
    covered={cid for e in events if isinstance(e,dict)
        and depth_checker(e.get("title"),e.get("excerpt"))
        for cid in e.get("candidate_cmc_ids") or []}
    covered.update(e["candidate_cmc_ids"][0] for e in prior)
    chosen=[]
    current=dt.datetime.now(UTC)
    for a in sorted(assets,key=lambda a:(int(a["cmc_id"]) in covered,
                                            parse((checks.get(str(a["cmc_id"])) or {}).get("last_attempt")) or
                                            dt.datetime(2000,1,1,tzinfo=UTC),
                                            int(a["cmc_id"]))):
        cid=int(a["cmc_id"])
        last=parse((checks.get(str(cid)) or {}).get("last_attempt"))
        if last and dt.timedelta(0)<=current-last<dt.timedelta(hours=30):continue
        if query(a):chosen.append(a)
        if len(chosen)>=max_coins:break
    seen_urls={e["url"] for e in prior}
    new=[];audit=[];blocked=False;recently=0;attempted_pages=0
    if __package__:
        from .intelligence.primary_documents import acquire
    else:
        from intelligence.primary_documents import acquire
    direct_new,direct_checks,direct_audit=acquire(
        assets,seen_urls,past.get("primary_document_checks"),cutoff,network=network)
    index_pause=parse(past.get("index_endpoint_pause_utc"))
    index_404=0
    index_unavailable=False
    if network and (not index_pause or current-index_pause>=dt.timedelta(hours=24)):
        for a in chosen:
            if audit:sleep(1.5)
            rows,status=index_fetcher(query(a))
            audit_row={"cmc_id":a["cmc_id"],"symbol":a["symbol"],
                       "index_status":status,"index_articles":len(rows),
                       "pages_attempted":0,"publisher_substantive":0}
            if status in ("HTTP_429","HTTP_403","HTTP_401"):
                blocked=True
                audit_row["stopped_all_index_queries"]=True
            if status=="HTTP_404":
                index_404+=1
            else:
                index_404=0
            if index_404>=2:
                index_unavailable=True
                index_pause=dt.datetime.now(UTC)
                audit_row["endpoint_circuit_open"]=True
            reasons=collections.Counter()
            if status=="OK":
                for row in rows:
                    if audit_row["pages_attempted"]>=MAX_ORIGINAL_FETCH:break
                    if not isinstance(row,dict):continue
                    u=str(row.get("link") or row.get("url") or "")
                    if u in seen_urls:continue
                    # Avoid fetching unrelated stories when the index itself
                    # does not explicitly mention the exact asset.
                    t=safe_text(row.get("title"),230)
                    d=safe_text(row.get("description"),1000)
                    if not verified_identity(t,t+" "+d,a):
                        reasons["INDEX_IDENTITY_INSUFFICIENT"]+=1;continue
                    audit_row["pages_attempted"]+=1
                    attempted_pages+=1
                    found,reason=original_article(a,row,cutoff,article_fetcher,
                                                  depth_checker,dt.datetime.now(UTC))
                    if found:
                        new.append(found)
                        seen_urls.add(found["url"])
                        audit_row["publisher_substantive"]+=1
                    else:reasons[reason]+=1
            audit_row["rejections"]=dict(reasons)
            checks[str(a["cmc_id"])]={"last_attempt":iso(dt.datetime.now(UTC)),
                                     "last_status":status,
                                     "substantive":audit_row["publisher_substantive"]}
            audit.append(audit_row)
            if blocked or index_unavailable:break
    total={e["id"]:e for e in prior+new+direct_new}
    stored=list(total.values())[-1200:]
    # Keep checks made *during* this run: using the timestamp recorded at
    # function entry silently deleted every fresh attempt a few seconds later,
    # causing the same barren API searches on each scheduled execution.
    retention_now=dt.datetime.now(UTC)
    checks={k:v for k,v in checks.items() if isinstance(v,dict) and
           (t:=parse(v.get("last_attempt"))) and
           dt.timedelta(seconds=-2)<=retention_now-t<=dt.timedelta(days=65)}
    doc={"schema_version":"free-index-to-original-publisher-v1",
         "events":stored,"checks":checks,
         "primary_document_checks":direct_checks,
         "index_endpoint_pause_utc":iso(index_pause) if index_pause else None,
         "index_name":"cryptocurrency.cv",
         "index_url":"https://cryptocurrency.cv",
         "original_url_only_substantive_news":True,
         "no_API_key_no_LLM_API_cost":True,
         "index_date_estimated_does_not_mean_published":True,
         "source_not_a_verified_trading_signal":True}
    results={"coins_index_queried":len(audit),"publisher_pages_attempted":attempted_pages,
             "new_original_publisher_substantive_articles":len(new),
             "cached_original_publisher_articles":len(prior),
             "coins_with_new_original_article":len({x["candidate_cmc_ids"][0] for x in new}),
             "source_index_rate_limited":blocked,
             "source_index_endpoint_unavailable":index_unavailable,
             "source_index_endpoint_pause_active":bool(index_pause and current-index_pause<dt.timedelta(hours=24)),
             "pinned_document_pages_attempted":len(direct_audit),
             "pinned_document_substantive":len(direct_new),
             "pinned_document_new_coins":len({x["candidate_cmc_ids"][0] for x in direct_new}),
             "pinned_document_audit":direct_audit,
             "by_coin":audit,
             "failed_index_queries":sum(x["index_status"]!="OK" for x in audit),
             "no_content_is_not_no_news":True}
    return stored,doc,results
