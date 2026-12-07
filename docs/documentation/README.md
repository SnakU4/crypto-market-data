# Documentation index

Start with the [repository README](../../README.md) for the three operational workflows and the primary outputs. This directory separates maintained operating references from historical design notes. The historical notes are preserved as written and may describe retired workflow names, old settings, and obsolete acceptance estimates; they are not current operating instructions.

## Current references

- [Research procedure](../../EVENT_RESEARCH_MANUAL_PROMPT.md) — manual source-enrichment prompt.
- [Original quality scorecard](../../RESEARCH_QUALITY_SCORECARD.md) — historical assessment, unchanged criteria, weights and limitations.
- [Python module map](../../src/README.md) — code ownership, dependencies, and configuration locations.
- [Coin context sources](COIN_CONTEXT_SOURCES.md) — component design and research evolution; historical measurements inside are dated.

## Historical implementation notes

| Document | Scope |
| --- | --- |
| [Collector v0.2](history/COLLECTOR_V02.md) | Original market collector and Pages setup |
| [Forecast prompt after deployment](history/CHATGPT_PROMPT_NACH_DEPLOYMENT.md) | Original V6 prompt supplement, with placeholders |
| [Wide research pipeline](history/RESEARCH_PIPELINE.md) | Broad-source intake |
| [Cross-sector discovery v1](history/CROSS_SECTOR_DISCOVERY.md) | Initial cross-industry discovery |
| [Cross-sector discovery v2](history/CROSS_SECTOR_DISCOVERY_V2.md) | Revised discovery |
| [Expanded discovery v3](history/EXPANDED_DISCOVERY_V3.md) | Historical design |
| [Expanded discovery v4](history/EXPANDED_DISCOVERY_V4.md) | Content-depth iteration |
| [Expanded discovery v4.1](history/EXPANDED_DISCOVERY_V41.md) | Novelty and quality iteration |
| [Structured evidence engine](history/CRYPTO_EVIDENCE_ENGINE.md) | Structured source design |
| [Stage 1 quality target](history/STAGE1_QUALITY_9_TARGET.md) | Earlier experimental quality gate, not the current six-criterion assessment |

## Generated data versus documentation

All data contracts remain at their existing paths. Do not relocate `docs/latest.json`, `docs/status.json`, the market archive, source batches, evidence archives, research pack, or intelligence outputs to this folder. Documents here explain how to use the project; they are not event evidence or training data.

All ten relocated root documents were copied and checked for identical Git blob SHA before the root copies were removed. The embedded original collector README was preserved in full as its own historical document.
