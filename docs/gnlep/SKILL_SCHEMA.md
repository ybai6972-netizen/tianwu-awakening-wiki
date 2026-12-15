# GNLEP Skill Exchange Schema
Protocol: 1.0.0 | JSON Schema draft 2020-12 | Status: baseline

## Bundle layout
```
manifest.json
novel_metadata.json
chapter_metadata.json
chapter_summaries.json
entity_facts.json
relationship_facts.json
event_facts.json
timeline_facts.json
foreshadowing_facts.json
evidence_index.json
cross_chapter_analysis.json
quality_report.json
```

## Required manifest
- protocol_version, bundle_id, work_id, source_version_id
- skill_id, skill_version, schema_version
- model_provider, model_id, prompt_version
- created_at (UTC), chapter_coverage
- artifacts: path, media_type, bytes, sha256, record_count

## Canonical fact envelope
Every fact has: id, work_id, subject_entity_id (where applicable), predicate, value, assertion_kind, confidence (0..1), status, valid_time {start,end,precision,source_text}, recorded_at, source_chapter_version_id, evidence_refs[], provenance {skill_id,skill_version,model_id,prompt_version,analysis_run_id}.

assertion_kind: explicit | inference | hypothesis | unknown.
status: draft | needs_review | accepted | rejected | superseded.
A hypothesis must never be rendered as an established canon fact.

## Evidence reference
Evidence includes chapter_version_id, segment_id, start_offset, end_offset, quote_excerpt, quote_sha256 and locator. The importer verifies the quote/hash against immutable source content. Offsets are defined against a documented normalized text representation; raw byte offsets and normalized character offsets must not be conflated.

## Entity resolution
Entities use stable IDs. Mentions include surface_form, chapter_version_id, segment_id, offsets and candidate_entity_ids. Skill suggestions may propose merges, but merge/split operations require deterministic rules or editorial review and preserve an audit trail.

## Temporal semantics
Store publication/chapter order separately from in-world time. Unknown/relative time is represented explicitly with precision and source expression; do not fabricate calendar timestamps.

## Validation levels
- Structural: JSON Schema, required fields, type/enum/range checks.
- Referential: work/source/chapter/entity IDs exist and belong to the same work/version.
- Evidence: span offsets, quote excerpt and checksum match source.
- Semantic: duplicate IDs, impossible references, unresolved entity collisions, chronology contradictions and confidence/status policy.
- Publication: no blocking errors; warnings reviewed or explicitly waived by an authorized editor.

## Compatibility
Unknown optional fields may be retained in extension payloads; unknown required protocol versions are rejected. Schema migration must be explicit and reproducible.
