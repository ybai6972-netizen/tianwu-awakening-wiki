-- GNLEP core schema v1. PostgreSQL 15+
BEGIN;
CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE TYPE work_status AS ENUM ('draft','published','archived');
CREATE TYPE epistemic_status AS ENUM ('explicit','inference','hypothesis','unknown','contradiction');
CREATE TYPE review_status AS ENUM ('candidate','accepted','rejected','needs_review');
CREATE TYPE job_status AS ENUM ('queued','running','succeeded','failed','cancelled');
CREATE TABLE works (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(), slug text NOT NULL UNIQUE,
 title text NOT NULL, author text, description text NOT NULL DEFAULT '',
 status work_status NOT NULL DEFAULT 'draft', license_status text NOT NULL DEFAULT 'unknown',
 source_metadata jsonb NOT NULL DEFAULT '{}'::jsonb,
 created_at timestamptz NOT NULL DEFAULT now(), updated_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE chapters (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 work_id uuid NOT NULL REFERENCES works(id) ON DELETE RESTRICT,
 source_order integer NOT NULL CHECK (source_order > 0),
 chapter_number_label text, title text NOT NULL, current_version_id uuid,
 created_at timestamptz NOT NULL DEFAULT now(),
 UNIQUE(work_id, source_order), UNIQUE(work_id, id)
);
CREATE INDEX chapters_work_order_idx ON chapters(work_id, source_order);
CREATE INDEX chapters_work_label_idx ON chapters(work_id, chapter_number_label);
CREATE TABLE chapter_versions (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(), work_id uuid NOT NULL, chapter_id uuid NOT NULL,
 version_no integer NOT NULL CHECK(version_no > 0), body_sha256 char(64) NOT NULL,
 body_storage_key text NOT NULL, char_count bigint NOT NULL CHECK(char_count >= 0),
 byte_count bigint NOT NULL CHECK(byte_count >= 0),
 source_metadata jsonb NOT NULL DEFAULT '{}'::jsonb, created_at timestamptz NOT NULL DEFAULT now(),
 FOREIGN KEY(work_id, chapter_id) REFERENCES chapters(work_id,id) ON DELETE RESTRICT,
 UNIQUE(chapter_id,version_no), UNIQUE(chapter_id,body_sha256), UNIQUE(id,chapter_id)
);
ALTER TABLE chapters ADD CONSTRAINT chapters_current_version_fk
 FOREIGN KEY(current_version_id,id) REFERENCES chapter_versions(id,chapter_id)
 DEFERRABLE INITIALLY DEFERRED;
CREATE TABLE chapter_segments (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 chapter_version_id uuid NOT NULL REFERENCES chapter_versions(id) ON DELETE RESTRICT,
 ordinal integer NOT NULL CHECK(ordinal > 0), start_offset bigint NOT NULL CHECK(start_offset >= 0),
 end_offset bigint NOT NULL CHECK(end_offset >= start_offset), text_sha256 char(64) NOT NULL,
 UNIQUE(chapter_version_id,ordinal)
);
CREATE INDEX chapter_segments_offsets_idx ON chapter_segments(chapter_version_id,start_offset,end_offset);
CREATE TABLE entities (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(), work_id uuid NOT NULL REFERENCES works(id) ON DELETE RESTRICT,
 entity_type text NOT NULL, canonical_name text NOT NULL, slug text NOT NULL,
 canon_status review_status NOT NULL DEFAULT 'candidate', profile jsonb NOT NULL DEFAULT '{}'::jsonb,
 created_at timestamptz NOT NULL DEFAULT now(), updated_at timestamptz NOT NULL DEFAULT now(),
 UNIQUE(work_id,slug), UNIQUE(work_id,id)
);
CREATE INDEX entities_work_type_idx ON entities(work_id,entity_type);
CREATE TABLE entity_aliases (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(), work_id uuid NOT NULL, entity_id uuid NOT NULL,
 alias text NOT NULL, first_seen_chapter_id uuid,
 FOREIGN KEY(work_id,entity_id) REFERENCES entities(work_id,id) ON DELETE RESTRICT,
 FOREIGN KEY(work_id,first_seen_chapter_id) REFERENCES chapters(work_id,id) ON DELETE RESTRICT,
 UNIQUE(entity_id,alias)
);
CREATE INDEX entity_aliases_alias_idx ON entity_aliases(work_id,alias);
CREATE TABLE entity_facts (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(), work_id uuid NOT NULL, entity_id uuid NOT NULL,
 predicate text NOT NULL, value jsonb NOT NULL, epistemic epistemic_status NOT NULL,
 review review_status NOT NULL DEFAULT 'candidate', confidence numeric(4,3) CHECK(confidence BETWEEN 0 AND 1),
 valid_from_chapter_id uuid, valid_to_chapter_id uuid, created_at timestamptz NOT NULL DEFAULT now(),
 FOREIGN KEY(work_id,entity_id) REFERENCES entities(work_id,id) ON DELETE RESTRICT,
 FOREIGN KEY(work_id,valid_from_chapter_id) REFERENCES chapters(work_id,id) ON DELETE RESTRICT,
 FOREIGN KEY(work_id,valid_to_chapter_id) REFERENCES chapters(work_id,id) ON DELETE RESTRICT
);
CREATE INDEX entity_facts_entity_idx ON entity_facts(entity_id,predicate);
CREATE TABLE evidence_spans (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(), work_id uuid NOT NULL,
 fact_id uuid NOT NULL REFERENCES entity_facts(id) ON DELETE RESTRICT,
 chapter_id uuid NOT NULL, chapter_version_id uuid NOT NULL,
 start_offset bigint NOT NULL CHECK(start_offset >= 0), end_offset bigint NOT NULL CHECK(end_offset > start_offset),
 quote text NOT NULL, quote_sha256 char(64) NOT NULL, evidence_kind text NOT NULL DEFAULT 'direct',
 FOREIGN KEY(work_id,chapter_id) REFERENCES chapters(work_id,id) ON DELETE RESTRICT,
 FOREIGN KEY(chapter_version_id,chapter_id) REFERENCES chapter_versions(id,chapter_id) ON DELETE RESTRICT
);
CREATE INDEX evidence_chapter_offset_idx ON evidence_spans(chapter_id,start_offset);
CREATE TABLE entity_relations (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(), work_id uuid NOT NULL,
 source_entity_id uuid NOT NULL, target_entity_id uuid NOT NULL,
 relation_type text NOT NULL, description text NOT NULL DEFAULT '',
 review review_status NOT NULL DEFAULT 'candidate',
 valid_from_chapter_id uuid, valid_to_chapter_id uuid, created_at timestamptz NOT NULL DEFAULT now(),
 FOREIGN KEY(work_id,source_entity_id) REFERENCES entities(work_id,id) ON DELETE RESTRICT,
 FOREIGN KEY(work_id,target_entity_id) REFERENCES entities(work_id,id) ON DELETE RESTRICT,
 FOREIGN KEY(work_id,valid_from_chapter_id) REFERENCES chapters(work_id,id) ON DELETE RESTRICT,
 FOREIGN KEY(work_id,valid_to_chapter_id) REFERENCES chapters(work_id,id) ON DELETE RESTRICT,
 CHECK(source_entity_id <> target_entity_id)
);
CREATE INDEX entity_relations_source_idx ON entity_relations(source_entity_id,relation_type);
CREATE INDEX entity_relations_target_idx ON entity_relations(target_entity_id,relation_type);
CREATE TABLE analysis_runs (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(), work_id uuid NOT NULL REFERENCES works(id) ON DELETE RESTRICT,
 skill_id text NOT NULL, skill_version text NOT NULL, schema_version text NOT NULL, prompt_version text NOT NULL,
 input_fingerprint char(64) NOT NULL, status job_status NOT NULL DEFAULT 'queued',
 started_at timestamptz, finished_at timestamptz, error jsonb, created_at timestamptz NOT NULL DEFAULT now(),
 UNIQUE(work_id,input_fingerprint)
);
CREATE TABLE analysis_artifacts (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(), run_id uuid NOT NULL REFERENCES analysis_runs(id) ON DELETE RESTRICT,
 artifact_type text NOT NULL, storage_key text NOT NULL, sha256 char(64) NOT NULL,
 size_bytes bigint NOT NULL CHECK(size_bytes >= 0), created_at timestamptz NOT NULL DEFAULT now(),
 UNIQUE(run_id,artifact_type,sha256)
);
CREATE TABLE users (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(), email_normalized text NOT NULL UNIQUE,
 password_hash text, status text NOT NULL DEFAULT 'active', created_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE reading_progress (
 user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 chapter_id uuid NOT NULL REFERENCES chapters(id) ON DELETE CASCADE,
 position jsonb NOT NULL DEFAULT '{}'::jsonb, updated_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY(user_id,chapter_id)
);
CREATE TABLE bookmarks (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(), user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 chapter_id uuid NOT NULL REFERENCES chapters(id) ON DELETE CASCADE,
 anchor jsonb NOT NULL, note text NOT NULL DEFAULT '', created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX bookmarks_user_chapter_idx ON bookmarks(user_id,chapter_id);
CREATE TABLE import_jobs (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(), work_id uuid REFERENCES works(id) ON DELETE RESTRICT,
 idempotency_key text NOT NULL UNIQUE, package_sha256 char(64) NOT NULL,
 status job_status NOT NULL DEFAULT 'queued', report jsonb NOT NULL DEFAULT '{}'::jsonb,
 created_at timestamptz NOT NULL DEFAULT now(), updated_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE outbox_events (
 id bigserial PRIMARY KEY, event_type text NOT NULL, aggregate_type text NOT NULL,
 aggregate_id uuid NOT NULL, payload jsonb NOT NULL, created_at timestamptz NOT NULL DEFAULT now(),
 published_at timestamptz
);
CREATE INDEX outbox_unpublished_idx ON outbox_events(created_at) WHERE published_at IS NULL;
CREATE TABLE audit_logs (
 id bigserial PRIMARY KEY, actor_id uuid REFERENCES users(id) ON DELETE SET NULL,
 action text NOT NULL, target_type text NOT NULL, target_id text NOT NULL,
 request_id text, metadata jsonb NOT NULL DEFAULT '{}'::jsonb, created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX audit_logs_target_idx ON audit_logs(target_type,target_id,created_at DESC);
COMMIT;
