# TASK: Sprint 1 — Data Foundation (Address vs Rest)

## CONTEXT
Build the Phase-1 data foundation for a Sofia sale-listings intelligence pipeline focused on Address vs top-5 competitors + market baseline. This task sets up ingestion, normalization, and dedupe readiness so daily MVP outputs can be generated in Sprint 2.

## REPO
/home/node/.openclaw/workspace/projects/real-estate-agency-brief

## CRITICAL — READ BEFORE WRITING CODE
- /home/node/.openclaw/workspace/projects/real-estate-agency-brief/docs/PROBLEM.md
- /home/node/.openclaw/workspace/projects/real-estate-agency-brief/docs/SCOPE.md
- /home/node/.openclaw/workspace/projects/real-estate-agency-brief/docs/ARCHITECTURE.md
- /home/node/.openclaw/workspace/projects/real-estate-agency-brief/docs/DATA_MODEL.md
- /home/node/.openclaw/workspace/projects/real-estate-agency-brief/docs/CALL_NOW_OPTIONS.md

## SOURCES (PHASE 1)
- Address: https://address.imot.bg/
- Олимп-ЮВ: https://olimp-uv.imot.bg/
- Луксиммо: https://luximmo.imot.bg/
- Юник Естейтс: https://uniqueestates.imot.bg/
- Имотен Център: https://home_center.imot.bg/
- Стоунхард София: https://stonehard.imot.bg/
- Market baseline: generic imot.bg query path for Sofia sale benchmark

## IMPLEMENTATION NOTES
- Build one adapter pattern with per-source config.
- Persist raw payload for each listing snapshot (`raw_payload_json`) and source hash if available.
- Capture and persist all contact/agent metadata when present.
- Store canonical rows in a normalized table/file per DATA_MODEL.
- Implement dedupe v1 signals (address/price/sqm/phone/title similarity) and assign `dedupe_cluster_id`.
- Add deterministic run entrypoint script for a full daily ingest.
- Include tests for parser + normalization invariants.

## ACCEPTANCE CRITERIA
- [ ] Project skeleton + ingest pipeline code exists under project directory
- [ ] Full run ingests all 6 agency endpoints + market baseline for Sofia sale
- [ ] Raw and canonical stores are both written in one run
- [ ] Canonical schema includes source_website, raw_payload_json, contact/agent fields
- [ ] Dedupe v1 outputs `dedupe_cluster_id` and confidence values
- [ ] Source-level health status produced (success/failure per source)
- [ ] Basic tests for parsing/normalization pass
- [ ] Clear README/run instructions included

## MODEL PREFERENCE
Use Sonnet (anthropic/claude-sonnet-4-5) for coding in this run when workflow permits.
