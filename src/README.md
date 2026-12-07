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
| [intelligence/config.py](intelligence/config.py) | Research stop words, user agent and compatibility exports for identity configuration |
| [intelligence/pit.py](intelligence/pit.py) | UTC timestamps, JSON I/O, SHA-checked archives and full research batches |
| [intelligence/inputs.py](intelligence/inputs.py) | Validate the five input planes and their PIT boundaries |
| [intelligence/events.py](intelligence/events.py) | Lead normalization, manual findings and provenance-preserving deduplication |
| [intelligence/discovery.py](intelligence/discovery.py) | Deterministic research tasks and bounded RSS follow-ups |
| [intelligence/publisher.py](intelligence/publisher.py) | Bounded original-publisher selection and excerpt acquisition |
| [intelligence/cards.py](intelligence/cards.py) | Asset cards, structured evidence partition and identity quarantine |
| [intelligence/audit.py](intelligence/audit.py) | News coverage, manual selection, context fingerprints and full-corpus quality metrics |

The original production entry point `free_open_intelligence.py` remains stable. It coordinates the collection and output steps and re-exports its prior public functions. Existing PIT input/output paths and acceptance gates are unchanged.

## Central source configuration

The [source_config/](source_config/) package owns the static provider and identity registers. It deliberately keeps differing meanings, provenance IDs and collection scopes separate; duplicate URLs across collectors are not automatically deleted.

| File | Content |
| --- | --- |
| [wide.py](source_config/wide.py) | Wide source catalog, event terms and ambiguous tickers |
| [adjacent.py](source_config/adjacent.py) | Cross-sector themes, feeds and repository lists |
| [expanded.py](source_config/expanded.py) | Query lenses, project/community feeds and access gaps |
| [structured.py](source_config/structured.py) | Base and extended structured-source catalogs |
| [identity.py](source_config/identity.py) | Exact curated CMC mappings, provider aliases, governance scopes and quarantine records |
| [endpoints.py](source_config/endpoints.py) | Public provider URLs by consuming module |

Existing module-level names are re-exported for compatibility. Source IDs, URLs, source ordering, scope distinctions and all original values are preserved. Runtime budgets, cache paths, endpoint-specific request logic and parsing remain with their consumers; schedules remain in the workflows.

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

## Dependencies and regression checks

- Expanded discovery uses the shared retrieval, structured evidence and scorecard helpers.
- The structured engine uses extension parsers and identity/delta logic.
- The integration entry point imports the coin-specific source collectors and material-event/dossier logic.
- Source registers and provider endpoints live in `source_config/`; collectors retain their own execution and parsing.
- Test the complete repository with `python -m unittest discover -s tests -v`.
- [Consolidation regressions](../tests/test_consolidated_architecture.py) check imports, configuration identity, quarantine semantics and audit denominators.
- [Offline equivalence check](../tests/check_refactor_equivalence.py) compares manifests, coverage and every generated fixture output byte-for-byte against a locally available baseline revision.

## Maintenance boundary

Keep stable production entry points and data paths. Do not remove collectors solely because they share source URLs: their provenance, timing and schemas differ. Physical movement of remaining independent entry points is not needed for normal operation. A full checkout is required to prove that there are no other unused tracked files. Retain the six-criterion scorecard and PARTIAL_RESEARCH until the original evidence requirements are met.
