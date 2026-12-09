#!/usr/bin/env python3
"""Read-only, fixed-denominator enrichment experiment. No production changes.
The original classifier measures substance, not truth. Strict source identity,
body attribution and publication-time checks are reported separately.
"""
import argparse, collections, concurrent.futures, datetime as dt, hashlib, html
import json, pathlib, re, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request
from html.parser import HTMLParser
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/"src"))
import discovery_quality as dq

EXPECTED="04af003c55d78f95f83218d86c241c4f112e8c7b41d6bfb7227001f4e87e84f2"
SAMPLE_SHA="292239f65b5a2a6e622fb90f5622f18669f0c0657252102eb89456e0d3748175"
SEED="cmc100-mass-enrichment-v1:"
UTC=dt.timezone.utc
GOOGLE={"news.google.com","news.google.co.uk"}
BODY_ORIGINS={"DIRECT_PUBLISHER_PUBLIC_ARTICLE","DIRECT_PUBLISHER_HTML_EXTRACTED_ROBOTS_RESPECTED",
    "PROJECT_WEBSITE_SITEMAP_EXTRACTED_ARTICLE","PUBLIC_ARTICLE_EXTRACT",
    "ORIGINAL_SOURCE_MANUALLY_READ_PUBLIC_WEB","GITHUB_AUTHOR_SUPPLIED_RELEASE_OR_ADVISORY",
    "EXACT_CMC_ID_PROVIDER_LINKED_GITHUB_RELEASE","PUBLIC_GOVERNANCE_PROPOSAL_DIRECT_GRAPHQL"}
PUBLISHERS={"crypto briefing":"cryptobriefing.com","the block":"theblock.co","coindesk":"coindesk.com",
    "cointelegraph":"cointelegraph.com","decrypt":"decrypt.co","ambcrypto":"ambcrypto.com",
    "crypto news":"crypto.news","cryptonews":"cryptonews.com","u.today":"u.today",
    "blockworks":"blockworks.co","tradingview":"tradingview.com","binance":"binance.com",
    "the crypto times":"cryptotimes.io","coindoo":"coindoo.com","impakter":"impakter.com",
    "financefeeds":"financefeeds.com","quantisnow":"quantisnow.com","www.tokenpost.com":"tokenpost.com"}
def now():return dt.datetime.now(UTC)
def iso(t):return t.isoformat().replace("+00:00","Z")
def parse(s):
    try:
        x=dt.datetime.fromisoformat(str(s).replace("Z","+00:00"))
        return x.astimezone(UTC) if x.tzinfo else None
    except (TypeError,ValueError,OverflowError):return None
def host(u):return urllib.parse.urlsplit(u).hostname or ""
def norm(s):return " ".join(re.findall(r"\w+",unicodedata.normalize("NFKC",html.unescape(str(s or ""))).casefold()))
def headline(r):
    t=r["title"]
    return t.rsplit(" - ",1)[0] if host(r["url"]) in GOOGLE and " - " in t else t
def label(r):
    return r["title"].rsplit(" - ",1)[-1] if host(r["url"]) in GOOGLE and " - " in r["title"] else ""
def publisher_match(r,u):
    h=host(u)
    tag=label(r).casefold().strip()
    d=PUBLISHERS.get(tag)
    if d is None and re.fullmatch(r"(?:[a-z0-9-]+\.)+[a-z]{2,}",tag):
        d=tag.removeprefix("www.")
    return bool(d and (h==d or h.endswith("."+d)))
def date_match(a,b):
    x,y=parse(a),parse(b)
    return bool(x and y and abs((x-y).total_seconds())<=86400)
def body_ok(r,body):
    return len(body)>=180 and dq.has_additional_information(r["title"],body[:1600])
def identity_ok(r,body,assets):
    ids=r.get("candidate_cmc_ids") or []
    if not ids:return True
    # Deliberately conservative: short tickers alone do not prove identity.
    for cid in ids:
        name=assets.get(cid,{}).get("name","")
        if not name or len(name)<3 or not re.search(r"(?<!\w)"+re.escape(name)+r"(?!\w)",body,re.I):
            return False
    return True
def row_base(r):
    return {"id":r["id"],"source_plane":r["source_plane"],"scope":r["scope"],
            "cmc_ids":r.get("candidate_cmc_ids",[]),"lead_url":r["url"],
            "title":r["title"],"original_published_utc":r.get("published_utc"),
            "original_first_observed_utc":r.get("first_observed_utc"),
            "label":label(r),"original_row_sha256":hashlib.sha256(json.dumps(r,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest(),
            "strict_enriched":False}
def accepted(r,out,body,source_url,published,method,observed):
    out.update(status="STRICT_BODY_ENRICHMENT",method=method,strict_enriched=True,
        source_url=source_url,source_published_utc=published,body_observed_utc=observed,
        body_sha256=hashlib.sha256(body.encode()).hexdigest(),body_chars=len(body),
        excerpt=" ".join(body.split()[:24]),original_classifier_pass=True,
        note="Same source/title and dated body; does not establish claim truth or economic relevance.")
    return out
class Meta(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.titles=[];self.dates=[];self.in_title=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="title":self.in_title=True
        if tag=="meta":
            key=(a.get("property") or a.get("name") or a.get("itemprop") or "").lower()
            if key in ("og:title","twitter:title"):self.titles.append(a.get("content",""))
            if key in ("article:published_time","datepublished","date_published","pubdate","publish-date"):self.dates.append(a.get("content",""))
    def handle_endtag(self,tag):
        if tag=="title":self.in_title=False
    def handle_data(self,data):
        if self.in_title:self.titles.append(data)
class SameHost(dq.SafeRedirect):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        if host(req.full_url)!=host(newurl) or not dq.robots_permit(newurl):
            raise urllib.error.HTTPError(newurl,403,"Redirect not permitted",headers,fp)
        return super().redirect_request(req,fp,code,msg,headers,newurl)
def fetch_direct(r,out,assets):
    u=r["url"]
    h=host(u)
    if re.search(r"\.(png|jpe?g|gif|webp|svg)(?:$|\?)",u,re.I):
        out.update(status="NON_ARTICLE_IMAGE_URL",method="direct");return out
    if not dq.public_dns(u):
        out.update(status="DNS_OR_URL_REJECTED",method="direct");return out
    # Github release API is a documented original-author source. No token.
    m=re.fullmatch(r"/([^/]+)/([^/]+)/releases/tag/([^/]+)",urllib.parse.urlsplit(u).path)
    if h=="github.com" and m:
        owner,repo,tag=m.groups()
        api="https://api.github.com/repos/"+owner+"/"+repo+"/releases/tags/"+urllib.parse.quote(urllib.parse.unquote(tag),safe="")
        if not dq.public_dns(api):out.update(status="DNS_OR_URL_REJECTED",method="release_api");return out
        try:
            req=urllib.request.Request(api,headers={"User-Agent":dq.USER_AGENT,"Accept":"application/vnd.github+json"})
            with urllib.request.build_opener(dq.SafeRedirect()).open(req,timeout=7) as resp:
                if host(resp.geturl())!="api.github.com":raise ValueError("unexpected API host")
                raw=resp.read(350001)
                if len(raw)>350000:raise ValueError("oversized")
            doc=json.loads(raw)
            body=dq.normalized(doc.get("body",""));published=doc.get("published_at")
            out.update(method="release_api",source_url=u,response_sha256=hashlib.sha256(raw).hexdigest(),
                       body_chars=len(body),body_observed_utc=iso(now()))
            if doc.get("tag_name")!=urllib.parse.unquote(tag) or doc.get("html_url")!=u or not date_match(r.get("published_utc"),published):
                out["status"]="TITLE_IDENTITY_OR_DATE_MISMATCH";return out
            if not body_ok(r,body):out["status"]="NO_SUBSTANTIVE_BODY";return out
            if not identity_ok(r,body+" "+owner+" "+repo,assets):out["status"]="ASSET_IDENTITY_NOT_CONFIRMED";return out
            return accepted(r,out,body,u,published,"release_api",out["body_observed_utc"])
        except urllib.error.HTTPError as e:out.update(method="release_api",status="HTTP_"+str(e.code));return out
        except (OSError,ValueError,TypeError) as e:out.update(method="release_api",status="ACCESS_OR_PARSE_ERROR",error=type(e).__name__);return out
    if not dq.robots_permit(u):
        out.update(status="ROBOTS_DENIED_OR_UNAVAILABLE",method="direct");return out
    try:
        req=urllib.request.Request(u,headers={"User-Agent":dq.USER_AGENT,"Accept":"text/html"})
        with urllib.request.build_opener(SameHost()).open(req,timeout=7) as resp:
            if host(resp.geturl())!=h or "text/html" not in resp.headers.get("Content-Type","").lower():
                out.update(status="NOT_SAME_HOST_HTML",method="direct");return out
            raw=resp.read(dq.MAX_ARTICLE_BYTES+1)
            final=resp.geturl()
        if len(raw)>dq.MAX_ARTICLE_BYTES:out.update(status="BODY_SIZE_LIMIT",method="direct");return out
        decoded=raw.decode("utf8",errors="replace")
        meta=Meta();meta.feed(decoded)
        parser=dq.ArticleText();parser.feed(decoded)
        article=dq.normalized(" ".join(parser.parts))
        body=article if len(article)>=200 else dq.normalized(" ".join(parser.main_parts))
        out.update(method="direct",source_url=final,body_observed_utc=iso(now()),
                   body_chars=len(body),response_sha256=hashlib.sha256(raw).hexdigest())
        if not body_ok(r,body):out["status"]="NO_SUBSTANTIVE_BODY";return out
        # Exact title, not fuzzy semantic match or unrelated page.
        if norm(headline(r)) not in {norm(x) for x in meta.titles}:
            out["status"]="TITLE_IDENTITY_NOT_CONFIRMED";return out
        if not identity_ok(r,body,assets):out["status"]="ASSET_IDENTITY_NOT_CONFIRMED";return out
        dates=[d for d in meta.dates if date_match(r.get("published_utc"),d)]
        if not dates:out["status"]="PUBLISHER_TIME_NOT_CONFIRMED";return out
        return accepted(r,out,body,final,dates[0],"direct",out["body_observed_utc"])
    except urllib.error.HTTPError as e:out.update(method="direct",status="HTTP_"+str(e.code));return out
    except (OSError,ValueError,TypeError) as e:out.update(method="direct",status="ACCESS_OR_PARSE_ERROR",error=type(e).__name__);return out
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--artifact",type=pathlib.Path,required=True)
    p.add_argument("--market",type=pathlib.Path,required=True)
    p.add_argument("--out",type=pathlib.Path,required=True)
    p.add_argument("--network",action="store_true")
    a=p.parse_args()
    b=(a.artifact/"export/evidence_index.jsonl").read_bytes()
    assert hashlib.sha256(b).hexdigest()==EXPECTED
    full=[json.loads(l) for l in b.splitlines()]
    canonical=[r for r in full if r["source_plane"]!="adaptive"]
    flat=[r for r in canonical if not dq.has_additional_information(r["title"],r["excerpt"])]
    assert (len(full),len(canonical),len(flat))==(14751,14555,11637)
    sample=sorted(flat,key=lambda r:hashlib.sha256((SEED+r["id"]).encode()).hexdigest())[:1000]
    assert hashlib.sha256("\n".join(r["id"] for r in sample).encode()).hexdigest()==SAMPLE_SHA
    market=json.loads(a.market.read_text())
    assets={int(x["cmc_id"]):x for x in market["assets"]}
    assert len(assets)==100
    history=json.loads((a.artifact/"google_news_resolution_history.json").read_text())["attempts"]
    recent_failures=[v for v in history.values() if v.get("status")!="SUBSTANTIVE" and parse(v.get("attempted_utc")) and dt.timedelta(0)<=now()-parse(v["attempted_utc"])<=dt.timedelta(hours=36)]
    recent_successes=[v for v in history.values() if v.get("status")=="SUBSTANTIVE" and parse(v.get("attempted_utc")) and dt.timedelta(0)<=now()-parse(v["attempted_utc"])<=dt.timedelta(hours=36)]
    circuit=len(recent_failures)>=25 and not recent_successes
    # All rows are searched against the full immutable evidence index.
    rich=[r for r in canonical if dq.has_additional_information(r["title"],r["excerpt"]) and host(r["url"]) not in GOOGLE]
    by_title=collections.defaultdict(list);by_url=collections.defaultdict(list)
    for r in rich:by_title[norm(r["title"])].append(r);by_url[r["url"]].append(r)
    outcomes=[];live=collections.defaultdict(list)
    for r in sample:
        o=row_base(r);outcomes.append(o)
        google=host(r["url"]) in GOOGLE
        possible=by_url[r["url"]] if not google else by_title[norm(headline(r))]
        o["exact_title_or_url_rich_candidates"]=len(possible)
        qualified=[]
        for q in possible:
            if google and not publisher_match(r,q["url"]):continue
            if q.get("context_origin") not in BODY_ORIGINS:continue
            if not date_match(r.get("published_utc"),q.get("published_utc")):continue
            if not identity_ok(r,q["excerpt"],assets):continue
            if not body_ok(r,q["excerpt"]):continue
            qualified.append(q)
        if len({x["url"] for x in qualified})==1:
            q=qualified[0]
            accepted(r,o,q["excerpt"],q["url"],q["published_utc"],"archived_same_publisher_body",q.get("first_observed_utc"))
            o["matched_existing_evidence_id"]=q["id"];o["observed_time_basis"]="archived source observation; not a new body read"
            continue
        if google:
            direct=dq.direct_news_target(r["url"])
            if direct and publisher_match(r,direct):
                live[host(direct)].append(({**r,"url":direct},o))
            else:
                o.update(method="existing_index_and_explicit_link",status="OPAQUE_LINK_CIRCUIT_OPEN" if circuit else "OPAQUE_LINK_NOT_LIVE_TESTED")
            continue
        live[host(r["url"])].append((r,o))
    # No attempts to decode opaque Google IDs, no proxy/paywall bypass.
    # Run safe direct requests host-by-host, no retries after explicit 429.
    def group(tasks):
        blocked=False
        for i,(r,o) in enumerate(tasks):
            if not a.network:
                o.update(status="NETWORK_DISABLED",method="direct");continue
            if blocked or i>=24:
                o.update(status="HOST_CIRCUIT_OR_CAP",method="direct");continue
            fetch_direct(r,o,assets)
            if o["status"] in ("HTTP_429","HTTP_401","HTTP_403"):blocked=True
            time.sleep(.15)
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(group,live.values()))
    assert len(outcomes)==1000 and len({r["id"] for r in outcomes})==1000
    assert {r["id"] for r in outcomes}=={r["id"] for r in sample}
    strict=sum(x["strict_enriched"] for x in outcomes)
    summary={"frozen_sha256":EXPECTED,"sample_sha256":SAMPLE_SHA,"seed":SEED,"canonical_rows":14555,
             "baseline_substantive":2918,"flat_population":11637,"sample_rows":1000,
             "sample_google":sum(host(r["url"]) in GOOGLE for r in sample),
             "sample_direct":sum(host(r["url"]) not in GOOGLE for r in sample),
             "sample_scope_counts":dict(collections.Counter(r["scope"] for r in sample)),
             "google_label_counts":dict(collections.Counter(label(r) or "UNKNOWN" for r in sample if host(r["url"]) in GOOGLE)),
             "historical_resolution_status":dict(collections.Counter(v.get("status") for v in history.values())),
             "recent_failed_resolutions_36h":len(recent_failures),"google_circuit_open":circuit,
             "opaque_google_live_attempts":0,
             "status_counts":dict(collections.Counter(r["status"] for r in outcomes)),
             "method_status_counts":dict(collections.Counter(r["method"]+"|"+r["status"] for r in outcomes)),
             "cache_candidates":sum(r["exact_title_or_url_rich_candidates"]>0 for r in outcomes),
             "strict_enriched_existing_rows":strict,"strict_rate":strict/1000,
             "target":700,"target_met":strict>=700,
             "original_denominator_unchanged":True,"new_leads":0,
             "new_production_rows":0,"review_completed_utc":iso(now()),
             "limit":"Strict source/body/date match, not independent fact-check or proof of trading relevance. Opaque links not live-tested due existing access limits; no extrapolation."}
    a.out.mkdir(parents=True,exist_ok=True)
    (a.out/"summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n")
    (a.out/"rows.jsonl").write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in outcomes))
    print("MASS_ENRICHMENT_RESULT",json.dumps(summary,ensure_ascii=False))
if __name__=="__main__":main()
