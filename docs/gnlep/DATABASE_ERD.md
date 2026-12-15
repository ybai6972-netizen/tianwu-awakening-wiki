# GNLEP Database ERD Baseline
Status: Phase 1 logical model; physical migrations pending

## Core ownership and keys
All tables use UUID primary keys unless a natural composite key is explicitly stated. Every work-scoped record includes `work_id`. Use UTC timestamptz. Soft deletion is limited to user-generated/admin-managed records; immutable source and audit history is retained.

## Entity groups and principal relations
- works (1) -> work_versions (N), source_files (N), chapters (N), entities (N), analysis_runs (N), publication_snapshots (N).
- source_files (1) -> source_file_versions (N); each source version has SHA-256, size, media type, object key, license/authorization metadata and import provenance.
- chapters (1) -> chapter_versions (N) -> chapter_segments (N). Chapter identity/order is distinct from chapter version; chapter version stores title, ordinal, source hash, body object key and exact character/byte counts.
- chapter_segments (N) -> evidence_spans (N). Evidence span references chapter_version + segment and stores normalized offsets plus a short quote/checksum for verification.
- entities (1) -> entity_aliases (N), entity_profiles (N), entity_mentions (N), entity_facts (N), entity_relationships (N).
- entity subtype/category is typed: character, race/species, profession, ability, technique, item, equipment, faction, location, event, world_rule, concept.
- entity_facts (N) -> evidence_links (N) -> evidence_spans (1). Facts carry assertion_kind (explicit/inference/hypothesis/unknown), confidence, valid-time range, recorded-time range, status and provenance.
- entity_relationships link source_entity_id and target_entity_id, relationship_type, valid-time range, evidence and provenance; no untyped free-form edges in canonical graph.
- events (entity subtype) -> event_participants (N), event_locations (N), timeline_assertions (N); event order is not inferred from chapter ordinal.
- foreshadowing_threads (1) -> foreshadowing_clues (N) -> evidence spans; resolution state is versioned and may be unresolved/partial/confirmed/invalidated/disputed.
- skills (1) -> skill_versions (N); schemas (1) -> schema_versions (N); prompts/models are separately versioned.
- analysis_runs (1) -> analysis_artifacts (N), quality_reports (N), import_jobs (N). Each run pins source version, skill version, schema version, prompt version and model identifier.
- import_jobs (1) -> import_job_events (N), import_artifacts (N); idempotency key unique per destination work and operation.
- publication_snapshots (1) -> published_fact_versions (N); active snapshot pointer per work.
- users -> roles/user_roles, user_settings, reading_progress, reading_history, bookmarks, favorites, comments.
- audit_logs are append-only and record actor, action, target, before/after digest, request ID and timestamp.
- outbox_events are written in the same transaction as canonical changes and consumed asynchronously.

## Required tables (initial migration groups)
Identity/content: works, work_versions, source_files, source_file_versions, chapters, chapter_versions, chapter_segments.
Evidence/knowledge: evidence_spans, entities, entity_aliases, entity_mentions, entity_facts, evidence_links, entity_relationships, character_states, ability_states, event_participants, timeline_assertions, foreshadowing_threads, foreshadowing_clues.
AI/import: skills, skill_versions, schema_versions, analysis_runs, analysis_artifacts, quality_reports, import_jobs, import_job_events, publication_snapshots, published_fact_versions.
Platform: users, roles, permissions, user_roles, user_settings, reading_progress, reading_history, bookmarks, favorites, audit_logs, outbox_events.

## Integrity constraints
- Unique (work_id, normalized_slug) for canonical entities; aliases have scoped uniqueness with collision review.
- Unique (work_id, chapter_key, version_number); chapter ordinal is indexed but not globally unique where source uses multipart/duplicate labels.
- Evidence span must reference a valid chapter version and segment; offsets must be within segment length.
- Entity fact/relationship cannot be published as confirmed without evidence or an explicit reviewed exception.
- Valid time (story-world time) and transaction time (when platform learned/recorded it) are separate.
- Foreign keys use RESTRICT for immutable history; cascading deletion is not allowed for source/evidence/audit tables.
- JSONB is reserved for versioned extension payloads, not used to hide core relational fields.

## Indexing baseline
B-tree: work_id + normalized_slug, chapter_key/version, entity_id + valid-time, relationship endpoints/type, job status/created_at, audit target/time.
GIN: selectively on JSONB metadata and PostgreSQL text search where justified.
Vector: pgvector HNSW/IVFFlat index selected after corpus-size benchmarks.
All indexes require EXPLAIN ANALYZE evidence; avoid blanket indexing.
