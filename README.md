# CMC100 Research Lab

**Start here — operational guide (2026-12-07).** Research quality is not certified 9/10. Technical test success is not event verification. Check actual capture timestamps; do not assume the published data is current.

## Which workflow should I run?

Open [Actions](https://github.com/SnakU4/crypto-market-data/actions). There are three maintained workflow definitions:

| Order | Workflow | Purpose |
| --- | --- | --- |
| 1 | [01 - Update Market Data](.github/workflows/snapshot.yml) | Official universe and market data |
| 2 | [02 - Update Research](.github/workflows/pipeline-audit.yml) | Select `research` for all six stages, or an individual stage |
| 3 | [03 - Quality Tests](.github/workflows/quality-tests.yml) | Offline tests only; does not collect data |

For a complete manual refresh, run 01, wait for success, then run 02 with its default mode `research`. Use 03 for technical regression testing. Do not start overlapping manual and scheduled refreshes. Production collection is restricted to the main branch in 02.

### Internal research stages

| Mode / job | Purpose | Existing automatic UTC schedule |
| --- | --- | --- |
| wide | Broad public sources | 17:19, 21:19, 22:19, 23:19 |
| adjacent | Cross-sector research | 00:13, 06:13, 12:13, 18:13 |
| expanded | Coin-specific discovery | 11:18, 23:18 |
| structured | Structured evidence | 11:42, 23:42 |
| intelligence | Integrated research and quality audit | 05:45, 17:45 |
| pack | V8 evidence export | After successful structured collection; fallback 00:05, 12:05 |

The full manual mode runs these jobs in order, and skips downstream jobs if a required predecessor fails. Individual modes are for targeted recovery and use existing upstream data; check freshness first. The scheduled runs retain their independent timing. Each stage checks out current main and retains its original concurrency group, capture logic and acceptance checks. No new push triggers are configured. The old healthcheck's cross-workflow dispatch loop has been removed. Historical workflow definitions remain available in Git history.

## Research operating model

The raw collectors provide reproducible inputs, not completed research. The normal research workflow now also publishes a snapshot-bound semantic workbench with all 100 exact asset identities, every original candidate, source-specific follow-up questions and actual review outcomes. Manual ChatGPT research is the semantic layer: read original source bodies, independently adjudicate exact claims, append real observations and preserve unresolved gaps. Do not start another collection merely to manufacture more leads.

## Read these outputs first

| File | Meaning |
| --- | --- |
| [Semantic research workbench](docs/intelligence/semantic_research_workbench.json) | First entry point after next normal run: actual review vs planned search, pinned to raw snapshot |
| [Market status](docs/status.json) | Market capture status |
| [Market data](docs/latest.json) | Official universe and market features |
| [Intelligence manifest](docs/intelligence/manifest.json) | Research entry point and file references |
| [Coverage audit](docs/intelligence/coverage_audit.json) | Source coverage, gaps and quality |
| [Material event candidates](docs/intelligence/material_event_candidates.json) | Unverified claims for investigation |
| [Evidence dossiers](docs/intelligence/event_evidence_dossiers.json) | Evidence per coin |
| [Verification gate](docs/intelligence/event_verification_gate.json) | Independent verification status |
| [Offline test results](docs/intelligence/quality_test_results.json) | Technical test results only |

## Repository map

- `src/`: implementation; `tests/`: regression tests.
- `.github/workflows/`: automation definitions.
- `docs/intelligence/`: integrated research outputs and source histories.
- `docs/research_pack/`: separate V8 export.
- `docs/research/`, `docs/discovery/`, `docs/expanded_discovery/`: upstream research and discovery data.
- `docs/archive/`: historical market snapshots. Preserve all archives, raw evidence, hashes and PIT boundaries.
- [Documentation index](docs/documentation/README.md): operational and historical documents.
- [Source module map](src/README.md): code responsibilities, dependencies and configuration ownership.
- `docs/evidence_engine/`: structured source captures and immutable evidence archives.

## Research acceptance

Keep the original rubric: breadth 20%, source quality 20%, depth 25%, freshness/PIT 15%, novelty/redundancy 10%, measurability/robustness 10%. No paid APIs or LLM calls. Do not change denominators or promote candidates to verified events without evidence. Retain PARTIAL_RESEARCH while verification is incomplete.

## Research instructions and quality reference

- [Manual ChatGPT research procedure](EVENT_RESEARCH_MANUAL_PROMPT.md): current end-to-end semantic review protocol and append-only evidence contract.
- [Initial actual review batch](docs/intelligence/manual_inputs/semantic_reviews/20261207T212211Z.json): 31 candidate excerpt screens and 24 targeted gap-search records.
- [Original six-criterion scorecard](RESEARCH_QUALITY_SCORECARD.md): historical 6.6/10 qualitative assessment (14 November 2026), not a newly measured score.
- [Component and historical documentation](docs/documentation/README.md): includes the original collector v0.2 setup and earlier research designs.

For technical changes, run `python -m unittest discover -s tests -v` and `python -m compileall -q src tests` locally, or use **03 - Quality Tests**. Keep input/output paths and PIT archive semantics stable. Do not equate test success with 9/10 research quality.
