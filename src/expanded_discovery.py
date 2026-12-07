#!/usr/bin/env python3
"""100-CMC-ID research expansion: discovery provenance, NOT token relevance.

A public-source lead harvester, not a forecast. IDs on search requests mean only
'queried for', never that an article was correctly matched to or benefits a coin.
All fetched records are retained in compressed, immutable per-run archives.
"""
from __future__ import annotations
import concurrent.futures as cf
import csv
import datetime as dt
import gzip
import hashlib
import html
import io
import json
import os
import pathlib
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict, deque
from email.utils import parsedate_to_datetime
try:
    from discovery_quality import enrich
except ModuleNotFoundError:  # when imported as a module from the repo root
    from src.discovery_quality import enrich
try:
    from structured_evidence import collect_structured
    from evidence_scorecard import candidate_facts, evaluate
except ModuleNotFoundError:
    from src.structured_evidence import collect_structured
    from src.evidence_scorecard import candidate_facts, evaluate

UTC = dt.timezone.utc
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs' / 'expanded_discovery'
MARKET = ROOT / 'docs' / 'latest.json'
USER_AGENT = 'CMC100-Evidence-Research/3.0 (+https://github.com/SnakU4/crypto-market-data)'
MAX_BYTES = 5_000_000
TARGET_UNIQUE = 10_000  # report gap, NEVER pad to target
INDEX_LIMIT = 1_000
FRESH_HOURS = 48
HISTORICAL_HOURS = 7*24
MAX_RSS_ITEMS = 100

if __package__:
    from .source_config.expanded import COIN_LENSES, WIDE_LENSES, COMMUNITY_FEEDS, PROJECT_PRIMARY_FEEDS, ADDITIONAL_FEEDS, ACCESS_GAPS
else:
    from source_config.expanded import COIN_LENSES, WIDE_LENSES, COMMUNITY_FEEDS, PROJECT_PRIMARY_FEEDS, ADDITIONAL_FEEDS, ACCESS_GAPS

def iso(x):
    return x.astimezone(UTC).isoformat(timespec='seconds').replace('+00:00','Z')


def parse_time(x):
    if x is None: return None
    try:
        if isinstance(x,(int,float)):
            return dt.datetime.fromtimestamp(float(x)/(1000 if x>1e11 else 1),UTC)
        s=str(x).strip()
        if re.fullmatch(r'\d{8}T\d{6}Z',s):
            return dt.datetime.strptime(s,'%Y%m%dT%H%M%SZ').replace(tzinfo=UTC)
        return dt.datetime.fromisoformat(s.replace('Z','+00:00')).astimezone(UTC)
    except (ValueError,OverflowError,TypeError):
        try:return parsedate_to_datetime(str(x)).astimezone(UTC)
        except (TypeError,ValueError,OverflowError):return None


def strip_html(s,limit=800):
    x=re.sub(r'<[^>]+>',' ',str(s or ''))
    return re.sub(r'\s+',' ',html.unescape(x)).strip()[:limit]


def canonical_url(u):
    if not isinstance(u,str) or not u.startswith(('https://','http://')):return None
    p=urllib.parse.urlsplit(u)
    if not p.netloc:return None
    # Google News opaque articles retain path. Ignore ordinary tracking params.
    # IMPORTANT: Snapshot routes in the URL fragment and CVERecord IDs in ?id=.
    # Dropping them would collapse every proposal or CVE into ONE event.
    host=p.netloc.lower().removeprefix('www.')
    fragment=p.fragment if host=='snapshot.box' and p.fragment.startswith('/') else ''
    q=urllib.parse.parse_qs(p.query)
    if host=='cve.org' and 'id' in q:
        query=urllib.parse.urlencode({'id':q['id'][0]})
    elif host=='binance.com' and 'fundingTime' in q:
        query=urllib.parse.urlencode({'fundingTime':q['fundingTime'][0]})
    else:
        query=''
    return urllib.parse.urlunsplit((p.scheme.lower(),host,p.path.rstrip('/'),query,fragment))


def event_id(u):
    return hashlib.sha256(canonical_url(u).encode()).hexdigest()[:24]


def story_title_id(title):
    # Only strict near-exact normalization: do not conflate genuinely distinct articles.
    s=re.sub(r'\s+-\s+[^-]{3,60}$','',strip_html(title,500).casefold())
    s=re.sub(r'[^\w]+',' ',s).strip()
    return hashlib.sha256(s.encode()).hexdigest()[:20]


def qurl(endpoint, params):return endpoint+'?'+urllib.parse.urlencode(params)


def market_assets(market):
    a=market.get('assets') or []
    if market.get('index',{}).get('verified_constituents')!=100 or len(a)!=100 or len(set(int(x['cmc_id']) for x in a))!=100:
        raise ValueError('Official CMC100 100 unique constituents required')
    return a


def query_name(asset):
    # Names are quoted in search syntax; ticker provided for ambiguity reduction.
    name=str(asset['name']).replace('"','').strip()
    symbol=str(asset['symbol']).replace('"','').strip()
    return '"'+name+'" '+symbol


def plan(market,previous=None):
    a=market_assets(market);jobs=[]
    for c in a:
        phrase=query_name(c)
        for lens,template in COIN_LENSES:
            query=template.format(asset=phrase)
            jobs.append({'id':f'coin_{c["cmc_id"]}_{lens}', 'family':'COIN_RESEARCH', 'kind':'rss',
                         'endpoint':'GOOGLE_NEWS','target':qurl('https://news.google.com/rss/search',{'q':query,'hl':'en-US','gl':'US','ceid':'US:en'}),
                         'query_cmc_id':int(c['cmc_id']),'query_symbol':c['symbol'], 'lens':lens})
    for tag,(q1,q2) in WIDE_LENSES.items():
        for k,query in enumerate((q1,q2)):
            jobs.append({'id':f'wide_{tag}_{k}', 'family':'CROSS_SECTOR', 'kind':'rss', 'endpoint':'GOOGLE_NEWS',
                         'target':qurl('https://news.google.com/rss/search',{'q':query+' when:7d','hl':'en-US','gl':'US','ceid':'US:en'}),
                         'lens':tag})
    for name,url in COMMUNITY_FEEDS:
        jobs.append({'id':f'community_{name}','family':'PUBLIC_COMMUNITY','kind':'rss','endpoint':'COMMUNITY_RSS','target':url,'lens':'COMMUNITY'})
    for name,url in PROJECT_PRIMARY_FEEDS:
        jobs.append({'id':f'primary_{name}','family':'PROJECT_PRIMARY','kind':'rss','endpoint':'PROJECT_DIRECT_RSS','target':url,'lens':'PRIMARY'})
    for name,url in ADDITIONAL_FEEDS:
        jobs.append({'id':f'additional_{name}','family':'TECH_SECURITY_RESEARCH','kind':'rss','endpoint':'PUBLIC_RSS','target':url,'lens':'ADJACENT'})
    # HN time filter is essential; prior version returned posts from 2018!
    cutoff=int((dt.datetime.now(UTC)-dt.timedelta(days=7)).timestamp())
    for tag,(_,q2) in WIDE_LENSES.items():
        jobs.append({'id':f'hn_{tag}','family':'DEVELOPER_COMMUNITY','kind':'hn','endpoint':'HN_ALGOLIA',
                     'target':qurl('https://hn.algolia.com/api/v1/search_by_date',{'query':q2,'tags':'story','hitsPerPage':100,'numericFilters':f'created_at_i>{cutoff}'}),
                     'lens':tag})
    return jobs


class HTTP:
    """Conservative bounded parallelism; dampens 403/429 host-wide floods."""
    def __init__(self,opener=None,sleeper=time.sleep,clock=time.monotonic):
        self.opener=opener or urllib.request.urlopen
        self.sleeper=sleeper
        self.clock=clock
        self.lock=threading.Lock()
        self.last={};self.failures=Counter();self.calls=[]
    def get(self,job):
        host=urllib.parse.urlsplit(job['target']).netloc
        with self.lock:
            if self.failures[host]>=8:
                rec={'id':job['id'],'family':job['family'],'endpoint':job['endpoint'],'status':'HOST_CIRCUIT_OPEN','count':0,'error':'REPEATED_HTTP_403_OR_429'}
                self.calls.append(rec);return None
            gap=.12 if host=='news.google.com' else .25
            hold=max(0,self.last.get(host,0)+gap-self.clock())
            self.last[host]=self.clock()+hold
        if hold:self.sleeper(hold)
        output=None;err=None;status='ERROR'
        for attempt in range(2):
            try:
                req=urllib.request.Request(job['target'],headers={'User-Agent':USER_AGENT,
                    'Accept':'application/rss+xml, application/xml, application/json, */*'})
                with self.opener(req,timeout=16) as response:
                    raw=response.read(MAX_BYTES+1)
                    if len(raw)>MAX_BYTES:raise ValueError('RESPONSE_TOO_LARGE')
                output=json.loads(raw) if job['kind']=='hn' else raw
                status='OK';break
            except (urllib.error.HTTPError,urllib.error.URLError,OSError,ValueError,TimeoutError,TypeError) as e:
                err=type(e).__name__+': '+str(e)[:140]
                code=getattr(e,'code',None)
                if code in (403,429):
                    with self.lock:self.failures[host]+=1
                    break  # do not hammer rate-limited services
                if attempt==0:self.sleeper(.35)
        with self.lock:self.calls.append({'id':job['id'],'family':job['family'],'endpoint':job['endpoint'],
            'status':status,'count':None,'error':err,'target':job['target']})
        return output


def rss_records(body,job,observed,max_items=MAX_RSS_ITEMS):
    if not isinstance(body,bytes):return []
    try:root=ET.fromstring(body)
    except ET.ParseError:return []
    rows=[]
    for item in root.iter():
        if item.tag.rsplit('}',1)[-1] not in ('item','entry'):continue
        fields={};link=None
        for child in item:
            k=child.tag.rsplit('}',1)[-1]
            if k=='link':link=link or child.get('href') or (child.text or '').strip()
            if k in ('title','pubDate','published','updated','description','summary','subtitle','guid','id','encoded','content'):
                fields[k]=''.join(child.itertext()).strip()
        title=strip_html(fields.get('title'),300)
        url=link or fields.get('guid') or fields.get('id')
        if not title or not canonical_url(url):continue
        publication=parse_time(fields.get('published') or fields.get('pubDate') or fields.get('updated'))
        summary=strip_html(fields.get('content') or fields.get('encoded') or fields.get('summary') or fields.get('description') or fields.get('subtitle'),1600)
        rows.append({'url':url,'title':title,'excerpt':summary,'published_utc':iso(publication) if publication else None,
                     'publication_time_status':'RSS_DATE' if publication else 'UNKNOWN',
                     'source_type':'RSS','observed_utc':observed,'context_origin':'FEED_EXCERPT' if summary else 'TITLE_ONLY'})
        if len(rows)>=max_items:break
    return rows


def hn_records(obj,job,observed,max_items=100):
    if not isinstance(obj,dict):return []
    rows=[]
    for h in (obj.get('hits') or [])[:max_items]:
        if not isinstance(h,dict):continue
        title=strip_html(h.get('title') or h.get('story_title'),300)
        url=h.get('url') or ('https://news.ycombinator.com/item?id='+str(h.get('objectID'))) if h.get('objectID') else None
        if not title or not canonical_url(url):continue
        date=parse_time(h.get('created_at_i') or h.get('created_at'))
        rows.append({'url':url,'title':title,'excerpt':strip_html(h.get('story_text'),800),
                     'published_utc':iso(date) if date else None,
                     'publication_time_status':'HN_PLATFORM_DATE' if date else 'UNKNOWN',
                     'source_type':'HACKER_NEWS','observed_utc':observed,
                     'context_origin':'HN_TEXT' if h.get('story_text') else 'TITLE_ONLY',
                     'engagement':{'points':h.get('points'),'comments':h.get('num_comments')},
                     'discussion_url':'https://news.ycombinator.com/item?id='+str(h.get('objectID'))})
    return rows


def merge_records(records,first_seen,cutoff,now_utc):
    """No inferred price impact; all search-to-event relations are QUERY PROVENANCE."""
    all_by_url={};future=0;dropped=0
    for rec,job in records:
        u=canonical_url(rec.get('url'))
        if u is None:continue
        published=parse_time(rec.get('published_utc'))
        if published and published>now_utc+dt.timedelta(minutes=2):
            future+=1;continue
        if published and published<cutoff:
            dropped+=1;continue
        k=event_id(rec['url']); item=all_by_url.get(k)
        search_origin={'source_id':job['id'],'family':job['family'],'lens':job['lens'],
                       'queried_cmc_id':job.get('query_cmc_id'),
                       'identity_status':'QUERY_ORIGIN_NOT_COIN_MATCH' if job.get('query_cmc_id') else 'NO_COIN_SCOPE'}
        if item is None:
            item={**rec,'event_id':k,'story_title_hash':story_title_id(rec['title']),
                  'first_observed_utc':first_seen.get(k) or rec['observed_utc'],
                  'search_origins':[search_origin],
                  'coin_relevance_status':'NOT_ASSESSED', 'price_direction':'NOT_ASSESSED'}
            all_by_url[k]=item
        else:
            scopes={(o['source_id'],o.get('queried_cmc_id')) for o in item['search_origins']}
            if (search_origin['source_id'],search_origin.get('queried_cmc_id')) not in scopes:
                item['search_origins'].append(search_origin)
            if len(rec.get('excerpt',''))>len(item.get('excerpt','')):
                item['excerpt']=rec['excerpt'];item['context_origin']=rec['context_origin']
            if not item['published_utc'] and rec.get('published_utc'):item['published_utc']=rec['published_utc']
    for item in all_by_url.values():
        item['source_families']=sorted({o['family'] for o in item['search_origins']})
        item['query_scoped_ids']=sorted({o['queried_cmc_id'] for o in item['search_origins'] if o['queried_cmc_id'] is not None})
    return list(all_by_url.values()),future,dropped


def index_select(events,cap=INDEX_LIMIT,now_utc=None):
    """Recency-first with guaranteed family & source diversity; never coin-match-based scoring."""
    if cap<0:raise ValueError('cap cannot be negative')
    if not events or cap==0:return []
    now_utc=now_utc or dt.datetime.now(UTC)
    # Use a stable primary family, and source, for balancing; do not imply relevance.
    groups=defaultdict(lambda:defaultdict(list))
    for e in events:
        primary=sorted(e['search_origins'],key=lambda o:(o['family'],o['source_id']))[0]
        family=primary['family'];source=primary['source_id']
        groups[family][source].append(e)
    fresh=lambda e:((now_utc-(parse_time(e.get('published_utc')) or parse_time(e['first_observed_utc']))).total_seconds()<=FRESH_HOURS*3600)
    for m in groups.values():
        for a in m.values():a.sort(key=lambda e:(fresh(e),e['published_utc'] or e['first_observed_utc'],e['event_id']),reverse=True)
    families=sorted(groups)
    sources={f:deque(sorted(groups[f])) for f in families}
    selected=[];seen=set()
    while len(selected)<cap:
        changed=False
        for f in families:
            q=sources[f]
            if not q:continue
            for _ in range(len(q)):
                key=q.popleft();rows=groups[f][key]
                if rows:
                    rec=rows.pop(0)
                    if rows:q.append(key)
                    if rec['event_id'] not in seen:
                        seen.add(rec['event_id']);selected.append(rec);changed=True
                    break
            if len(selected)>=cap:break
        if not changed:break
    return selected


def collect(market,network,previous_seen=None,max_workers=5,now_utc=None):
    assets=market_assets(market)
    now_utc=now_utc or dt.datetime.now(UTC)
    jobs=plan(market)
    cutoff=now_utc-dt.timedelta(days=7)
    findings=[];by_source=Counter();observed_by_source=Counter()
    def work(job):
        raw=network.get(job)
        observed=iso(now_utc) # freeze run time; network actual request status separately audited
        rows=(hn_records(raw,job,observed) if job['kind']=='hn' else rss_records(raw,job,observed))
        return job,rows
    with cf.ThreadPoolExecutor(max_workers=max_workers) as ex:
        for job,rows in ex.map(work,jobs):
            by_source[job['id']]=len(rows)
            findings.extend((r,job) for r in rows)
    structured_audit=[]
    if isinstance(network,HTTP):
        # Independently audited data: NOT a claim of 100-coin linkage.
        structured_rows,structured_audit=collect_structured(now_utc)
        findings.extend(structured_rows)
        for row,source in structured_rows:
            by_source[source['id']]+=1
        for item in structured_audit:
            network.calls.append(item)
    seen=previous_seen or {}
    all_events,future,old=merge_records(findings,seen,cutoff,now_utc)
    all_events.sort(key=lambda e:(e['published_utc'] or e['first_observed_utc'],e['event_id']),reverse=True)
    new_events=[e for e in all_events if e['event_id'] not in seen]
    for e in all_events:
        e['previously_seen'] = e['event_id'] in seen
    quality=enrich(
        all_events,
        max_articles=(max(0,min(450,int(os.environ.get('DISCOVERY_ARTICLE_BUDGET','320')))) if isinstance(network,HTTP) else 0),
        max_resolutions=(max(0,min(300,int(os.environ.get('DISCOVERY_RESOLUTION_BUDGET','240')))) if isinstance(network,HTTP) else 0))
    for e in all_events:
        e['candidate_fact_spans']=candidate_facts(e)
    # Distinguish newly observed URLs from distinct headlines and information.
    historic_titles={e['story_title_hash'] for e in all_events if e['event_id'] in seen}
    new_title_clusters={e['story_title_hash'] for e in new_events if e['story_title_hash'] not in historic_titles}
    novel_substantive=sum(e['excerpt_adds_information'] for e in new_events)
    index=index_select(all_events,INDEX_LIMIT,now_utc)
    merged_first={e['event_id']:e['first_observed_utc'] for e in all_events}
    # Keep only ~14 days of seen URLs; older immutably archived in compressed deltas.
    for k,t in seen.items():
        parsed=parse_time(t)
        if parsed and parsed>=now_utc-dt.timedelta(days=14):merged_first.setdefault(k,t)
    fams=Counter();raw_per_coins=Counter();unique_queries_per_coin=Counter();fresh=0;old7=0
    successful_coin_queries=Counter();nonempty_coin_queries=Counter()
    for j in jobs:
        if j.get('query_cmc_id') is None:continue
        if any(r['id']==j['id'] and r['status']=='OK' for r in network.calls):successful_coin_queries[str(j['query_cmc_id'])]+=1
        if by_source[j['id']]>0:nonempty_coin_queries[str(j['query_cmc_id'])]+=1
    for e in all_events:
        for fam in e['source_families']:fams[fam]+=1
        for cid in e['query_scoped_ids']:raw_per_coins[str(cid)]+=1
        p=parse_time(e['published_utc'])
        fresh+=bool(p and p>=now_utc-dt.timedelta(hours=24))
    for job in jobs:
        if 'query_cmc_id' in job:unique_queries_per_coin[str(job['query_cmc_id'])]+=1
    audit=network.calls
    blocked=[r for r in audit if r['status']!='OK']
    stats={'schema_version':'expanded-discovery-v5','capture_utc':iso(now_utc),
        'market_snapshot_utc':market.get('snapshot_completed_utc'),'official_cmc100_verified':100,
        'requests_planned':len(jobs)+len(structured_audit),'requests_executed':len(audit),'requests_ok':sum(r['status']=='OK' for r in audit),
        'requests_blocked':len(blocked),'requests_with_leads':sum(bool(v) for v in by_source.values()),
        'raw_leads':len(findings),'distinct_url_leads':len(all_events), 'new_since_prior':len(new_events),
        'incremental_new_url_leads':len(new_events),
        'incremental_new_title_clusters_within_run':len(new_title_clusters),
        'incremental_new_urls_with_substantive_context':novel_substantive,
        'incremental_baseline':'ROLLING_14_DAY_URL_REGISTRY_NOT_GLOBAL_ALL_TIME',
        'first_run_baseline':not bool(seen),
        'new_urls_by_source_family':dict(Counter(f for e in new_events for f in e['source_families'])),
        'information_quality':quality,
        'full_text_acquisition_performed':False,
        'secondary_enrichment_policy':'ROBOTS_RESPECTING_BOUNDED_EXCERPT',
        'distinct_story_title_hashes':len({x['story_title_hash'] for x in all_events}),
        'target_unique_per_run':TARGET_UNIQUE,'target_met':len(all_events)>=TARGET_UNIQUE,
        'target_shortfall':max(0,TARGET_UNIQUE-len(all_events)),
        'unique_urls_published_last_24h':fresh,'all_100_coins_planned':len(unique_queries_per_coin)==100,
        'coins_with_successful_query':len(successful_coin_queries),
        'successful_queries_per_coin':dict(successful_coin_queries),
        'coins_with_nonempty_query':len(nonempty_coin_queries),
        'query_count_per_coin':dict(unique_queries_per_coin), 'search_results_per_queried_coin':dict(raw_per_coins),
        'zero_result_coin_queries':[j['id'] for j in jobs if j.get('query_cmc_id') is not None and not by_source[j['id']]],
        'zero_result_coins':[x['cmc_id'] for x in assets if not raw_per_coins[str(x['cmc_id'])]],
        'family_unique_url_counts':dict(fams),'read_index_count':len(index),
        'full_archive_count':len(all_events),'full_archive_excerpts':sum(bool(e.get('excerpt')) for e in all_events),
        'archive_is_complete':'ALL_DISTINCT_VALID_ITEMS',
        'future_dated_excluded':future,'older_than_7days_excluded':old,
        'query_origin_is_relevance_verdict':False, 'coin_matching_performed':False,
        'source_error_examples':blocked[:40],
        'structured_source_audit':structured_audit,
        'access_gaps':ACCESS_GAPS,
        'limits':['GOOGLE_NEWS_RSS_IS_NOT_ALL_NEWS','SEARCH_ENGINE_COVERAGE_VARIABLE',
                  'NETWORK_RATE_LIMITS_AND_SCHEDULE_DELAYS','BOUNDED_PUBLIC_ARTICLE_EXCERPTS_ONLY',
                  'QUERY_ORIGIN_NOT_COIN_MATCH','NUMBER_OF_LEADS_NOT_ALPHA_QUALITY']}
    stats['stage1_quality_scorecard']=evaluate(all_events,stats)
    return {'status':stats,'events':all_events,'new_events':new_events,'index':index,
            'first_seen':merged_first,'audit':audit,'jobs':jobs}


def write_bundle(bundle,out=OUT):
    out.mkdir(parents=True,exist_ok=True)
    stamp=bundle['status']['capture_utc'].replace(':','').replace('-','')
    date=stamp[:8]
    archive=out/'archive'/date/(stamp+'_all.jsonl.gz')
    delta=out/'archive'/date/(stamp+'_new.jsonl.gz')
    archive.parent.mkdir(parents=True,exist_ok=True)
    if archive.exists() or delta.exists():raise FileExistsError('Immutable PIT research archive already exists')
    def write_gz(path,events):
        with path.open('wb') as f:
            with gzip.GzipFile(filename='',mode='wb',fileobj=f,compresslevel=6,mtime=0) as gz:
                for e in events:gz.write((json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf8'))
    write_gz(archive,bundle['events']);write_gz(delta,bundle['new_events'])
    status=dict(bundle['status'],archive_path=str(archive.relative_to(ROOT) if archive.is_relative_to(ROOT) else archive.relative_to(out)),new_archive_path=str(delta.relative_to(ROOT) if delta.is_relative_to(ROOT) else delta.relative_to(out)),
                archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
                new_archive_sha256=hashlib.sha256(delta.read_bytes()).hexdigest())
    def write_json(p,obj):
        p.write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n',encoding='utf8')
    # Append run-level novelty and maintain daily sums. Historical first-run
    # baseline is distinct from later incremental acquisition.
    metrics_path=out/'daily_metrics.json'
    try:
        previous_metrics=json.loads(metrics_path.read_text(encoding='utf8')) if metrics_path.exists() else {'runs':[]}
    except (ValueError,OSError):
        previous_metrics={'runs':[]}
    runs=[r for r in previous_metrics.get('runs',[]) if r.get('capture_utc')!=status['capture_utc']]
    runs.append({
        'capture_utc':status['capture_utc'],
        'date_utc':status['capture_utc'][:10],
        'first_run_baseline':status.get('first_run_baseline',False),
        'new_url_leads':status.get('incremental_new_url_leads',0),
        'new_title_clusters_within_run':status.get('incremental_new_title_clusters_within_run',0),
        'new_urls_with_substantive_context':status.get('incremental_new_urls_with_substantive_context',0),
        'distinct_url_leads':status.get('distinct_url_leads',0),
        'quality_score_out_of_10':status.get('stage1_quality_scorecard',{}).get('score_out_of_10'),
        'eligible_for_9_out_of_10':status.get('stage1_quality_scorecard',{}).get('eligible_for_9_out_of_10',False),
        'substantive_excerpts':status.get('information_quality',{}).get('substantive_excerpts',0),
        'article_fetch_attempted':status.get('information_quality',{}).get('article_fetch_attempted',0),
        'google_news_resolution_attempted':status.get('information_quality',{}).get('google_news_resolution_attempted',0),
        'google_news_resolution_succeeded':status.get('information_quality',{}).get('google_news_resolution_succeeded',0),
    })
    runs=sorted(runs,key=lambda r:r['capture_utc'])[-120:]
    days={}
    for item in runs:
        day=days.setdefault(item['date_utc'],{'runs':0,'new_url_leads':0,'new_urls_with_substantive_context':0,'initial_baseline_runs':0})
        day['runs']+=1
        day['new_url_leads']+=item['new_url_leads']
        day['new_urls_with_substantive_context']+=item['new_urls_with_substantive_context']
        day['initial_baseline_runs']+=int(item['first_run_baseline'])
    write_json(metrics_path,{'schema_version':'expanded-daily-metrics-v1','runs':runs,'days':days,
        'caveat':'URL novelty only versus rolling 14-day registry; initial baseline not organic daily flow'})
    status['daily_metrics_path']=str((metrics_path.relative_to(ROOT) if metrics_path.is_relative_to(ROOT) else metrics_path.relative_to(out)))
    # Compact evidence-oriented triage subset; NOT a verified coin/event corpus.
    qualified=[e for e in bundle['events'] if e.get('excerpt_adds_information') or
               e.get('evidence_class') in ('PRIMARY_GOVERNANCE_EVENT',
                                            'PRIMARY_SECURITY_CATALOG_ENTRY',
                                            'DERIVATIVE_MARKET_OBSERVATION')]
    qualified.sort(key=lambda e:(
        e.get('previously_seen',False),
        not bool(e.get('direct_primary')),
        not bool(e.get('candidate_fact_spans')),
        -(parse_time(e.get('published_utc') or e.get('first_observed_utc')).timestamp()
          if parse_time(e.get('published_utc') or e.get('first_observed_utc')) else 0),
        e['event_id']))
    write_json(out/'evidence_candidates.json',{
        'schema_version':'stage1-evidence-candidates-v1',
        'capture_utc':status['capture_utc'],
        'selection':'SUBSTANTIVE_EXCERPT_OR_PRIMARY_STRUCTURED_EVENT; NOT VERIFIED',
        'total_qualifying':len(qualified),
        'events':qualified[:600]})
    write_json(out/'quality_scorecard.json',status.get('stage1_quality_scorecard',{}))
    status['evidence_candidates_count']=len(qualified)
    status['evidence_candidates_index_count']=min(600,len(qualified))
    status['stage1_quality_scorecard_path']='docs/expanded_discovery/quality_scorecard.json'
    write_json(out/'status.json',status)
    write_json(out/'latest.json',{'schema_version':'expanded-discovery-v5','status':{k:v for k,v in status.items() if k not in ('query_count_per_coin','search_results_per_queried_coin','zero_result_coin_queries','source_error_examples')},
                                  'events':bundle['index']})
    # Human- and connector-readable shards (not a substitute for the immutable gzip).
    shard_dir=out/'latest_shards';shard_dir.mkdir(exist_ok=True)
    for idx in range(20):
        rows=bundle['events'][idx::20]
        write_json(shard_dir/f'shard_{idx:02}.json',{'capture_utc':status['capture_utc'],'events':rows})
    with (out/'source_audit.csv').open('w',encoding='utf8',newline='') as f:
        fieldnames=['id','family','endpoint','status','error','target']
        w=csv.DictWriter(f,fieldnames=fieldnames,extrasaction='ignore');w.writeheader();w.writerows(bundle['audit'])
    # bounded persisted first-seen registry, avoids pretending old articles are new on next pass.
    write_json(out/'seen_registry.json',bundle['first_seen'])
    return status


def main():
    if not MARKET.exists():raise SystemExit('Missing official market snapshot docs/latest.json')
    market=json.loads(MARKET.read_text(encoding='utf8'))
    previous={}; seen_path=OUT/'seen_registry.json'
    if seen_path.exists():previous=json.loads(seen_path.read_text(encoding='utf8'))
    max_workers=max(1,min(8,int(os.environ.get('DISCOVERY_WORKERS','5'))))
    data=collect(market,HTTP(),previous,max_workers)
    result=write_bundle(data)
    print(json.dumps({key:result[key] for key in ('requests_planned','requests_ok','distinct_url_leads',
        'distinct_story_title_hashes','target_met','target_shortfall','new_since_prior','information_quality','archive_path')} ,indent=2))
    return 0

if __name__=='__main__':raise SystemExit(main())