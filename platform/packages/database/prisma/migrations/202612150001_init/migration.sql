CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE TABLE works (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 slug TEXT NOT NULL UNIQUE,
 title TEXT NOT NULL,
 description TEXT,
 status TEXT NOT NULL DEFAULT 'draft',
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE chapters (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 work_id UUID NOT NULL REFERENCES works(id) ON DELETE RESTRICT,
 chapter_key TEXT NOT NULL,
 ordinal INTEGER NOT NULL,
 current_version INTEGER NOT NULL DEFAULT 1,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 UNIQUE(work_id, chapter_key)
);
CREATE INDEX chapters_work_ordinal_idx ON chapters(work_id, ordinal);
CREATE TABLE chapter_versions (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 chapter_id UUID NOT NULL REFERENCES chapters(id) ON DELETE RESTRICT,
 version_number INTEGER NOT NULL,
 title TEXT NOT NULL,
 source_sha256 CHAR(64) NOT NULL,
 body TEXT NOT NULL,
 char_count INTEGER NOT NULL CHECK (char_count >= 0),
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 UNIQUE(chapter_id, version_number)
);
CREATE TABLE entities (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 work_id UUID NOT NULL REFERENCES works(id) ON DELETE RESTRICT,
 entity_type TEXT NOT NULL,
 normalized_slug TEXT NOT NULL,
 canonical_name TEXT NOT NULL,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 UNIQUE(work_id, normalized_slug)
);
CREATE INDEX entities_work_type_idx ON entities(work_id, entity_type);
CREATE TABLE analysis_runs (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 work_id UUID NOT NULL REFERENCES works(id) ON DELETE RESTRICT,
 source_version_id UUID NOT NULL,
 skill_version TEXT NOT NULL,
 schema_version TEXT NOT NULL,
 status TEXT NOT NULL DEFAULT 'queued',
 created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX analysis_runs_work_created_idx ON analysis_runs(work_id, created_at DESC);
