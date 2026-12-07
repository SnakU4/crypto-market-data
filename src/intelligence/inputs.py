"""Load the verified five-plane research inputs without changing PIT checks."""
from .pit import read, parse_time, archive, usable_json, load_full_research_events, digest


def load_inputs(root, cutoff):
    market=read(root/"docs/latest.json")
    assets=market.get("assets") or []
    ids=[int(a["cmc_id"]) for a in assets]
    if len(ids)!=100 or len(set(ids))!=100 or market.get("index",{}).get("verified_constituents")!=100:
        raise ValueError("CMC100 universe not verified 100/100")
    if not parse_time(market.get("snapshot_completed_utc")) or parse_time(market["snapshot_completed_utc"])>cutoff:
        raise ValueError("market snapshot after cutoff")
    es=read(root/"docs/evidence_engine/status.json")
    xs=read(root/"docs/expanded_discovery/status.json")
    rs=read(root/"docs/research/status.json")
    ds=read(root/"docs/discovery/status.json")
    caps={"market":market["snapshot_completed_utc"],"engine":es["capture_utc"],
          "expanded":xs["capture_utc"],"research":rs["capture_utc"],
          "adjacent":ds["capture_completed_utc"]}
    for k,v in caps.items():
        if not parse_time(v) or parse_time(v)>cutoff:raise ValueError("source capture after cutoff: "+k)
    er,ea=archive(root,es,"engine")
    xr,xa=archive(root,xs,"expanded")
    research=usable_json(root,"docs/research/latest.json",rs["capture_utc"],cutoff)
    direct_events,direct_events_audit=load_full_research_events(root,research,rs,cutoff)
    adjacent=usable_json(root,"docs/discovery/latest.json",ds["capture_completed_utc"],cutoff)
    # The adjacent /discovery/latest.json is only a 500-event read index.
    # Preserve the entire immutable archive (~938 events) when available.
    adjacent_source={"mode":"READ_INDEX_ONLY","records":len(adjacent.get("events") or [])}
    raw_adj=ds.get("full_archive_path")
    if raw_adj:
        ap=(root/raw_adj).resolve()
        safe=(root/"docs/discovery/archive").resolve()
        if not ap.is_relative_to(safe) or not ap.is_file():
            raise ValueError("adjacent immutable archive missing or path escaped")
        adjacent_full=read(ap)
        full_count=len(adjacent_full.get("events") or [])
        if full_count!=int(ds.get("full_archive_leads",full_count)):
            raise ValueError("adjacent archive count mismatch")
        adjacent=adjacent_full
        adjacent_source={"mode":"FULL_ARCHIVE","records":full_count,
                         "path":raw_adj,"sha256":digest(ap)}
    valid_ids=set(ids)
    return (market, assets, ids, es, xs, rs, ds, caps, er, ea, xr, xa, research, direct_events, direct_events_audit, adjacent, adjacent_source, valid_ids)
