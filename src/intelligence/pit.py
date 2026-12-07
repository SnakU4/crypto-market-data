"""Point-in-time input loading and archive integrity checks for Free Open Intelligence."""
from __future__ import annotations
import datetime as dt
import gzip, hashlib, json, pathlib

UTC=dt.timezone.utc

def iso(t):
    return t.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00","Z")

def parse_time(x):
    if not x:return None
    try:
        v=dt.datetime.fromisoformat(str(x).replace("Z","+00:00"))
        return v.astimezone(UTC) if v.tzinfo else None
    except (ValueError,TypeError,OverflowError):return None

def read(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))

def write(path,obj):
    path=pathlib.Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False,sort_keys=True)+"\n",encoding="utf-8")

def digest(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()

def archive(root,status,domain):
    rel=status.get("archive_path")
    if not rel:raise ValueError(domain+": missing archive path")
    p=(root/rel).resolve()
    safe=(root/("docs/evidence_engine/archive" if domain=="engine" else "docs/expanded_discovery/archive")).resolve()
    if not p.is_relative_to(safe) or p.suffix!=".gz" or not p.exists():raise ValueError(domain+": bad or missing raw archive")
    if digest(p)!=status.get("archive_sha256"):raise ValueError(domain+": archive SHA mismatch")
    expected=int(status["records"] if domain=="engine" else status["full_archive_count"])
    rows=[]
    with gzip.open(p,"rt",encoding="utf-8") as f:
        for line in f:
            if line.strip():rows.append(json.loads(line))
    if len(rows)!=expected:raise ValueError(domain+": archive count mismatch")
    return rows,{"path":rel,"sha256":digest(p),"records":len(rows),"verified":True}

def load_full_research_events(root,research,status,cutoff):
    """Load EVERY direct source article from the SHA-checked source batches.

    Fails closed on incomplete/mismatched snapshots. Falls back to the old
    research read index only for historical repos / unit-test fixtures.
    """
    manifest_path=root/"docs/research/source_events_manifest.json"
    if not manifest_path.exists():
        return research.get("events") or [],{"mode":"LEGACY_READ_INDEX",
            "count":len(research.get("events") or [])}
    manifest=read(manifest_path)
    if manifest.get("capture_utc")!=status.get("capture_utc"):
        raise ValueError("research event batch capture does not match status")
    if parse_time(manifest["capture_utc"])>cutoff:
        raise ValueError("research batches after PIT cutoff")
    all_events=[]
    for entry in manifest.get("batches") or []:
        rel=entry.get("path")
        if not isinstance(rel,str) or not rel.startswith("docs/research/source_event_batches/"):
            raise ValueError("research source batch path unsafe")
        f=(root/rel).resolve()
        safe=(root/"docs/research/source_event_batches").resolve()
        if not f.is_relative_to(safe) or not f.is_file():
            raise ValueError("research source batch missing: "+str(rel))
        if digest(f)!=entry.get("sha256"):
            raise ValueError("research source batch SHA mismatch")
        batch=read(f)
        if batch.get("capture_utc")!=manifest["capture_utc"]:
            raise ValueError("research batch timestamp mismatch")
        events=batch.get("events") or []
        if len(events)!=entry.get("count"):
            raise ValueError("research event batch count mismatch")
        all_events+=events
    if len(all_events)!=manifest.get("total_events"):
        raise ValueError("research source batches total mismatch")
    if len(all_events)!=status.get("rss_events_stored"):
        raise ValueError("research status and full source events disagree")
    return all_events,{"mode":"FULL_SHA_VERIFIED_BATCHES","count":len(all_events),
        "batch_count":len(manifest["batches"])}


def is_before(event,cutoff):
    observed=parse_time(event.get("observed_utc") or event.get("first_observed_utc"))
    published=parse_time(event.get("published_utc"))
    return bool(observed and observed<=cutoff and (published is None or published<=cutoff))

def usable_json(root,rel,status_time,cutoff,required=True):
    p=root/rel
    if not p.exists():
        if required:raise ValueError("missing input: "+rel)
        return None
    if status_time and (not parse_time(status_time) or parse_time(status_time)>cutoff):
        if required:raise ValueError("post-cutoff input: "+rel)
        return None
    return read(p)

