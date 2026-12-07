# Source module map

Production entry points remain at their original paths. Free Open Intelligence has an internal `intelligence/` package for the extracted configuration, PIT, event and adaptive-search helpers. Other modules still use the flat layout. Scripts are invoked as `python src/<module>.py`, several modules use dual direct-script/`src.*` import paths, and several resolve the repository root with `Path(__file__).resolve().parents[1]`. Do not move remaining modules without import and path tests.

## Production entry points

| Module | Responsibility | Main output |
| --- | --- | --- |
| [collector.py](collector.py) | Official universe and market features | `docs/latest.json`, market archive |
| [research_collector.py](research_collector.py) | Wide public-source capture | `docs/research/` |
| [adjacent_discovery.py](adjacent_discovery.py) | Cross-sector research | `docs/discovery/` |
| [expanded_discovery.py](expanded_discovery.py) | Expanded source capture | `docs/expanded_discovery/` |
| [crypto_evidence_engine.py](crypto_evidence_engine.py) | Structured evidence | `docs/evidence_engine/` |
| [free_open_intelligence.py](free_open_intelligence.py) | Integrated research, targeted source acquisition and dossiers | `docs/intelligence/` |
| [event_verification_gate.py](event_verification_gate.py) | Independent claim-verification gate | `docs/intelligence/event_verification_gate.json` |
| [build_research_pack.py](build_research_pack.py) | Separate V8 evidence export | `docs/research_pack/` |

All eight are used by the retained workflows. The following inspected modules support these production entry points; the map records their roles, not a claim that every dynamic import has been exhaustively resolved.

## Internal Free Open Intelligence package

| Module | Responsibility |
| --- | --- |
| [intelligence/config.py](intelligence/config.py) | Original research stop words, project-source hints, explicit QNT quarantine and user agent |
| [intelligence/pit.py](intelligence/pit.py) | UTC timestamps, JSON I/O, SHA-checked archives and full research batches |
| [intelligence/events.py](intelligence/events.py) | Lead normalization, manual findings, provenance-preserving deduplication |
| [intelligence/discovery.py](intelligence/discovery.py) | Deterministic research tasks and bounded public RSS follow-ups |

The original function bodies and configuration values are unchanged. `free_open_intelligence.py` imports and re-exports all extracted names, supporting direct script execution and `src.free_open_intelligence` imports. The build, publisher-enrichment logic, CLI, input/output paths and existing acceptance checks remain at the original entry point. The new [offline module tests](../tests/test_intelligence_modules.py) cover PIT, archive integrity, manual annotations, deduplication, package imports and mocked RSS. A complete repository regression run remains required before production acceptance.

## Shared collection and quality logic

| Module | Responsibility |
| --- | --- |
| [discovery_quality.py](discovery_quality.py) | Safe public-source retrieval and substantive context detection |
| [structured_evidence.py](structured_evidence.py) | Structured source collection for expanded discovery |
| [evidence_scorecard.py](evidence_scorecard.py) | Candidate fact metrics and earlier quality diagnostics |
| [evidence_extensions.py](evidence_extensions.py) | Additional structured-source definitions and parsers |
| [evidence_intelligence.py](evidence_intelligence.py) | Structured identity assignment, deltas and quality reports |
| [primary_source_discovery.py](primary_source_discovery.py) | Public feed discovery and source inspection |

## Coin-specific research

| Module | Responsibility |
| --- | --- |
| [coin_context_sources.py](coin_context_sources.py) | Source-backed project profiles |
| [targeted_primary_context.py](targeted_primary_context.py) | Curated issuer/exchange documentation |
| [coin_news_resolution.py](coin_news_resolution.py) | Safe source URL resolution |
| [coin_primary_feed_research.py](coin_primary_feed_research.py) | Project feeds |
| [coin_project_sitemap_news.py](coin_project_sitemap_news.py) | Project site article discovery |
| [coin_repository_releases.py](coin_repository_releases.py) | Linked repository releases |
| [gdelt_primary_news.py](gdelt_primary_news.py) | Public news discovery to original publisher |
| [free_crypto_original_articles.py](free_crypto_original_articles.py) | Original publisher research |
| [manual_primary_research.py](manual_primary_research.py) | Reviewed primary documents with versioned observations |
| [snapshot_governance_sources.py](snapshot_governance_sources.py) | Public governance proposals |

## Material event interpretation and verification

- [material_event_intelligence.py](material_event_intelligence.py): conservative candidate triage and follow-up queue.
- [event_evidence_dossiers.py](event_evidence_dossiers.py): dated source-specific dossiers; candidate presence is not independent verification.
- [event_verification_gate.py](event_verification_gate.py): fail-closed claim verification and explicit research limitations.

## Dependency and configuration ownership

- Expanded discovery uses `discovery_quality`, `structured_evidence`, `evidence_scorecard`.
- Structured evidence engine uses `evidence_extensions`, `evidence_intelligence`.
- Free Open Intelligence imports the coin-specific modules and material-event/dossier logic; some imports are local inside functions.
- Primary-source discovery reuses feed parsing from `research_collector` and safe retrieval from `discovery_quality`; the project-feed module uses both plus URL resolution.
- Source catalogs are embedded in `research_collector.SOURCE_CATALOG`, `adjacent_discovery.STATIC_FEEDS/GITHUB_RELEASE_REPOS`, `expanded_discovery.PROJECT_PRIMARY_FEEDS/COMMUNITY_FEEDS/ADDITIONAL_FEEDS`, `crypto_evidence_engine.SOURCES` and `evidence_extensions`.
- Identity and source overrides include `intelligence/config.py` (`SOURCE_PROJECT_CONTEXT`, `DENY_EXCHANGE`), `coin_context_sources.VERIFIED_PROVIDER_ALIASES`, and `targeted_primary_context.REGISTRY`. Do not merge these distinct semantics into one ticker map.
- Runtime schedules and the expanded-discovery budgets live in [the consolidated workflow](../.github/workflows/pipeline-audit.yml). Data-driven source histories and manual inputs stay in `docs/intelligence/`.

## Safe future refactoring

First establish a green full offline regression baseline and a complete tracked-file inventory, then isolate pure helpers and move them into packages with import/path tests. Preserve every original source registry entry and compare normalized outputs for identical inputs. Do not change data paths, archive hashes, CMC identity semantics, the quality rubric or PIT boundaries as part of structural cleanup.

The original inventory covered 26 inspected Python modules. Four helper modules are now grouped in the intelligence package (plus its initializer). A full checkout is still required to identify files not indexed by search and establish whether any remaining modules are unused. No existing production entry point or data path has been deleted.
