#!/usr/bin/env python3
"""Bounded, keyless GDELT direct-publisher discovery for CMC100 event research.

GDELT DOC 2.0 provides direct publisher URLs, never article text or an
authenticated publication timestamp. Only extracted, substantive publisher
body text becomes a per-coin research source. GDELT seendate is recorded as
INDEX_SEEN, not claimed to be author publication time or actual first
observation by this repository. Honor robots, rate limits and no paid APIs.
"""
from __future__ import annotations
import collections
import datetime as dt
import hashlib
import json
import pathlib
import re
import time
import urllib.error
import urllib.parse
import urllib.request

UTC=dt.timezone.utc
PATH="docs/intelligence/gdelt_original_articles.json"
if __package__:
    from .source_config.endpoints import GDELT_API as API
else:
    from source_config.endpoints import GDELT_API as API
MAX_BYTES=520_000
MAX_PUBLISHER_PAGES=3
INVALID_NEWS=re.compile(r"\b(?:price prediction|technical analysis|rsi|"
    r"bullish target|bearish target|price forecast|airdrop guide)\b",re.I)
MATERIAL_TERMS=re.compile(r"\b(?:unlock|vesting|burn|governance|proposal|vote|"
    r"listing|delisting|regulat|lawsuit|lawsuit|exploit|hack|breach|"
    r"onchain|on.chain|treasury|adoption|token|funding|network)\b",re.I)

def iso(t):return t.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00","Z")
def parsed(s):
    try:
        d=dt.datetime.fromisoformat(str(s).replace("Z","+00:00"))
        return d.astimezone(UTC) if d.tzinfo else None
    except (ValueError,TypeError,OverflowError):return None

def gdelt_query(asset,cutoff):
    name=str(asset["name"]).replace('"',"").strip()
    if not name or len(name)<3:return None
    # No auto mapping from generic symbol/ticker to target coin. For
    # ambiguous asset labels, deliberately prefer an empty result.
    q='"'+name[:65]+'" (crypto OR blockchain OR token)'
    begin=cutoff-dt.timedelta(hours=72)
    params={
      "query":q,"mode":"ArtList","format":"json",
      "maxrecords":"8",
      "sort":"DateDesc",
      "startdatetime":begin.strftime("%Y%m%d%H%M%S"),
      "enddatetime":cutoff.strftime("%Y%m%d%H%M%S")
    }
    return API+"?"+urllib.parse.urlencode(params)

def download(url,opener=None):
    if urllib.parse.urlsplit(url).hostname!="api.gdeltproject.org":
        return [],"INVALID_ENDPOINT"
    try:
        req=urllib.request.Request(url,headers={
           "User-Agent":"CMC100-Evidence-Research/1.0",
           "Accept":"application/json"})
        with (opener or urllib.request.urlopen)(req,timeout=12) as r:
            dst=urllib.parse.urlsplit(r.geturl())
            if dst.scheme!="https" or dst.hostname!="api.gdeltproject.org":
                return [],"UNTRUSTED_REDIRECT"
            data=r.read(MAX_BYTES+1)
            if len(data)>MAX_BYTES:return [],"OVERSIZED"
            ct=(r.headers.get("Content-Type") or "").lower()
            if ct and "json" not in ct:return [],"NON_JSON_ERROR"
        parsed_data=json.loads(data)
        if not isinstance(parsed_data,dict):return [],"INVALID_JSON_ROOT"
        rows=parsed_data.get("articles")
        if not isinstance(rows,list):return [],"INVALID_ARTICLES_LIST"
        return rows[:8],"OK"
    except urllib.error.HTTPError as exc:
        return [],"HTTP_"+str(exc.code)
    except (OSError,ValueError,TimeoutError,TypeError):
        return [],"HTTP_OR_PARSE_ERROR"

def precise_index_date(seen):
    v=str(seen or "")
    if not re.fullmatch(r"\d{8}T\d{6}Z",v):return None
    try:return dt.datetime.strptime(v,"%Y%m%dT%H%M%SZ").replace(tzinfo=UTC)
    except ValueError:return None

def candidate(asset,entry,cutoff,article_fetcher,substantive):
    from coin_news_resolution import title_relevant
    from discovery_quality import public_html_url
    cid=int(asset["cmc_id"])
    url=str(entry.get("url") or "")
    title=re.sub(r"\s+"," ",str(entry.get("title") or "")).strip()[:230]
    host=(urllib.parse.urlsplit(url).hostname or "").lower()
    if (not public_html_url(url) or host.startswith("news.google.")
        or host in ("google.com","www.google.com","api.gdeltproject.org")
        or not title or INVALID_NEWS.search(title)):
        return None,"NO_PUBLIC_MATERIAL_PUBLISHER_URL"
    # Matching by full name or ticker in BOTH the article title and body
    # prevents GDELT mention/keyword false positives.
    if not title_relevant(title,asset):
        return None,"ASSET_NOT_IN_TITLE"
    index_seen=precise_index_date(entry.get("seendate"))
    if index_seen and index_seen>cutoff:
        return None,"POST_CUTOFF_INDEX_ROW"
    try:body=article_fetcher(url)
    except (OSError,TimeoutError,ValueError):body=None
    if not body or not substantive(title,body,asset):
        return None,"DIRECT_PUBLISHER_TEXT_NOT_SUBSTANTIVE_OR_UNAVAILABLE"
    # Independent identity guard: even if a mocked or future quality
    # classifier is overly permissive, the original text MUST mention
    # the target asset rather than an unrelated token with a shared ticker.
    if not title_relevant(str(body),asset):
        return None,"ASSET_NOT_IN_PUBLISHER_BODY"
    body=re.sub(r"\s+"," ",str(body)).strip()[:900]
    if not MATERIAL_TERMS.search(title+" "+body):
        return None,"NO_EVENT_OR_RESEARCH_CONTEXT_IN_SOURCE"
    found=iso(dt.datetime.now(UTC))
    key="GD:"+hashlib.sha256((str(cid)+":"+url.split("?")[0]).encode()).hexdigest()[:22]
    return {
        "id":key,"source_plane":"gdelt_direct_publisher",
        "source_id":"GDELT_DISCOVERY_"+str(cid),
        "source_family":"DIRECT_PUBLISHER_BODY_WITH_GDELT_INDEX_DISCOVERY",
        "url":url,"title":title,"excerpt":body[:680],
        "scope":"ASSET_CANDIDATE","candidate_cmc_ids":[cid],
        "context_origin":"PUBLIC_ORIGINAL_ARTICLE_EXTRACTED_WITH_ROBOTS",
        "published_utc":None,
        "first_observed_utc":found,
        "index_seen_utc":iso(index_seen) if index_seen else None,
        "index_seen_is_not_publication_time":True,
        "priority":49,"themes":[],
        "claim_status":"PUBLISHER_TEXT_NOT_INDEPENDENT_FACT_VERIFICATION",
        "identity_status":"CMC_ID_NAME_AND_SOURCE_TEXT_POSITIVE_MATCH",
        "provenance_ids":[key],"gdelt_attribution":"https://www.gdeltproject.org/",
        "source_date_note":"AUTHOR_PUBLICATION_TIMESTAMP_UNKNOWN_UNLESS_INDEPENDENTLY_ESTABLISHED"
    },None

def collect(root,assets,cutoff,network=False,max_coins=8,events=(),
            fetch_index=None,fetch_article=None,pause=None):
    path=pathlib.Path(root)/PATH
    try:previous=json.loads(path.read_text(encoding="utf-8"))
    except (OSError,ValueError,TypeError):previous={}
    checks=previous.get("checks") or {}
    if not isinstance(checks,dict):checks={}
    known={int(a["cmc_id"]):a for a in assets}
    cache=[]
    for row in previous.get("events") or []:
        if not isinstance(row,dict):continue
        ids=row.get("candidate_cmc_ids") or []
        observed=parsed(row.get("first_observed_utc"))
        if ids and ids[0] in known and observed and observed<=cutoff:
            cache.append(row)
    try:from coin_news_resolution import substantive_article
    except ImportError:from src.coin_news_resolution import substantive_article
    try:from discovery_quality import extract_article
    except ImportError:from src.discovery_quality import extract_article
    fetch_index=fetch_index or download
    fetch_article=fetch_article or extract_article
    pause=pause or time.sleep
    # Investigate truly undercovered coins first. A static project
    # description or a headline-only link does not count as news text.
    try:from discovery_quality import has_additional_information
    except ImportError:from src.discovery_quality import has_additional_information
    covered={cid for e in events if isinstance(e,dict)
        and has_additional_information(e.get("title"),e.get("excerpt"))
        for cid in (e.get("candidate_cmc_ids") or [])}
    global_block=parsed(previous.get("global_rate_limited_utc"))
    if global_block and dt.timedelta(0)<=dt.datetime.now(UTC)-global_block<dt.timedelta(hours=36):
        return cache,{"schema_version":"gdelt-original-articles-v1",
            "events":cache,"checks":checks,"global_rate_limited_utc":previous.get("global_rate_limited_utc"),
            "discovery_attribution":"https://www.gdeltproject.org/",
            "GDELT_index_seendate_not_publication_date":True}, {
            "source":"GDELT_DOC_2_0_DIRECT_PUBLISHER_LINKS",
            "queries_attempted":0,"direct_publisher_articles_new":0,
            "direct_publisher_articles_cached":len(cache),
            "rate_limit_circuit_open":True,"global_cooldown_hours":36,
            "per_coin_scans":[],"source_articles_not_claim_verified":True,
            "index_seen_never_presented_as_publication_time":True,
            "no_paid_api_or_authentication":True,
            "requests_spaced_at_least_6_seconds":True}
    chosen=[]
    for a in sorted(assets,key=lambda a:(int(a["cmc_id"]) in covered,int(a["cmc_id"]))):
        cid=int(a["cmc_id"])
        last=checks.get(str(cid)) or {}
        age=parsed(last.get("checked_utc"))
        hrs=36 if last.get("status")=="HTTP_429" else 12
        if age and dt.timedelta(0)<=dt.datetime.now(UTC)-age<dt.timedelta(hours=hrs):continue
        if gdelt_query(a,cutoff):chosen.append(a)
        if len(chosen)>=max_coins:break
    # Explicit rate-limit pacing; no retry storm from shared GitHub runner IP.
    scans=[];out=[];blocked=False
    if network:
        for idx,a in enumerate(chosen):
            if idx:pause(6)
            target=gdelt_query(a,cutoff)
            rows,status=fetch_index(target)
            audit={"cmc_id":int(a["cmc_id"]),"symbol":a["symbol"],
                   "status":status,"indexed_links_received":len(rows)}
            if status in ("HTTP_429","HTTP_403"):
                blocked=True
                previous["global_rate_limited_utc"]=iso(dt.datetime.now(UTC))
                audit["no_more_network_lookups_this_run"]=True
            extracted=[];rejected=collections.Counter()
            if status=="OK":
                for entry in rows[:MAX_PUBLISHER_PAGES]:
                    result,why=candidate(a,entry,cutoff,fetch_article,substantive_article)
                    if result:extracted.append(result)
                    else:rejected[why]+=1
            audit["substantive_original_publisher_articles"]=len(extracted)
            audit["rejection_reasons"]=dict(rejected)
            checks[str(a["cmc_id"])]={"checked_utc":iso(dt.datetime.now(UTC)),
                  "status":status}
            scans.append(audit)
            out+=extracted
            if blocked:break
    combined={e["id"]:e for e in cache+out}
    items=list(combined.values())[-450:]
    now=dt.datetime.now(UTC)
    checks={k:v for k,v in checks.items() if isinstance(v,dict) and parsed(v.get("checked_utc"))
       and dt.timedelta(0)<=now-parsed(v["checked_utc"])<=dt.timedelta(days=32)}
    audit={"source":"GDELT_DOC_2_0_DIRECT_PUBLISHER_LINKS",
           "queries_attempted":len(scans),"rate_limit_circuit_open":blocked,
           "direct_publisher_articles_new":len(out),
           "direct_publisher_articles_cached":len(cache),
           "per_coin_scans":scans,
           "source_articles_not_claim_verified":True,
           "index_seen_never_presented_as_publication_time":True,
           "no_paid_api_or_authentication":True,
           "requests_spaced_at_least_6_seconds":True}
    return items,{"schema_version":"gdelt-original-articles-v1",
         "events":items,"checks":checks,
         "global_rate_limited_utc":previous.get("global_rate_limited_utc"),
         "copyright_policy":"Limited short extracted attributed excerpts, not full articles",
         "discovery_attribution":"https://www.gdeltproject.org/",
         "GDELT_index_seendate_not_publication_date":True},audit
