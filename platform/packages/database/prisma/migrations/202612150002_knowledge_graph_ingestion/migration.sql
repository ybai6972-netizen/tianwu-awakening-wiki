-- Evidence-backed, versioned ingestion and knowledge graph foundation.
CREATE TABLE work_source_versions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  work_id UUID NOT NULL REFERENCES works(id) ON DELETE RESTRICT,
  version_number INTEGER NOT NULL CHECK (version_number > 0),
  source_name TEXT NOT NULL,
  source_sha256 CHAR(64) NOT NULL,
  status TEXT NOT NULL DEFAULT 'received',
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE(work_id, version_number),
  UNIQUE(work_id, source_sha256)
);
CREATE TABLE source_files (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  source_version_id UUID NOT NULL REFERENCES work_source_versions(id) ON DELETE RESTRICT,
  path TEXT NOT NULL,
  media_type TEXT NOT NULL,
  byte_size BIGINT NOT NULL CHECK (byte_size >= 0),
  sha256 CHAR(64) NOT NULL,
  storage_key TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE(source_version_id, path)
);
CREATE INDEX source_files_sha256_idx ON source_files(sha256);

CREATE TABLE chapter_segments (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  chapter_version_id UUID NOT NULL REFERENCES chapter_versions(id) ON DELETE RESTRICT,
  ordinal INTEGER NOT NULL CHECK (ordinal >= 0),
  start_offset INTEGER NOT NULL CHECK (start_offset >= 0),
  end_offset INTEGER NOT NULL CHECK (end_offset >= start_offset),
  content TEXT NOT NULL,
  content_sha256 CHAR(64) NOT NULL,
  UNIQUE(chapter_version_id, ordinal)
);
CREATE INDEX chapter_segments_offsets_idx ON chapter_segments(chapter_version_id, start_offset, end_offset);

CREATE TABLE entity_aliases (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  entity_id UUID NOT NULL REFERENCES entities(id) ON DELETE RESTRICT,
  alias TEXT NOT NULL,
  normalized TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE(entity_id, normalized)
);
CREATE INDEX entity_aliases_normalized_idx ON entity_aliases(normalized);

CREATE TABLE evidence_spans (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  chapter_version_id UUID NOT NULL REFERENCES chapter_versions(id) ON DELETE RESTRICT,
  entity_id UUID REFERENCES entities(id) ON DELETE RESTRICT,
  start_offset INTEGER NOT NULL CHECK (start_offset >= 0),
  end_offset INTEGER NOT NULL CHECK (end_offset > start_offset),
  quote_text TEXT NOT NULL,
  quote_sha256 CHAR(64) NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX evidence_spans_locator_idx ON evidence_spans(chapter_version_id, start_offset, end_offset);
CREATE INDEX evidence_spans_entity_idx ON evidence_spans(entity_id);

CREATE TABLE entity_facts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  subject_entity_id UUID NOT NULL REFERENCES entities(id) ON DELETE RESTRICT,
  evidence_span_id UUID NOT NULL REFERENCES evidence_spans(id) ON DELETE RESTRICT,
  fact_type TEXT NOT NULL,
  value JSONB NOT NULL,
  valid_from INTEGER,
  valid_to INTEGER,
  confidence DECIMAL(5,4) NOT NULL DEFAULT 1.0 CHECK (confidence >= 0 AND confidence <= 1),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  CHECK (valid_to IS NULL OR valid_from IS NULL OR valid_to >= valid_from)
);
CREATE INDEX entity_facts_subject_type_idx ON entity_facts(subject_entity_id, fact_type);
CREATE INDEX entity_facts_evidence_idx ON entity_facts(evidence_span_id);

CREATE TABLE entity_relationships (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  from_entity_id UUID NOT NULL REFERENCES entities(id) ON DELETE RESTRICT,
  to_entity_id UUID NOT NULL REFERENCES entities(id) ON DELETE RESTRICT,
  evidence_span_id UUID NOT NULL REFERENCES evidence_spans(id) ON DELETE RESTRICT,
  relation_type TEXT NOT NULL,
  properties JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE(from_entity_id, to_entity_id, relation_type, evidence_span_id),
  CHECK (from_entity_id <> to_entity_id OR relation_type = 'self_reference')
);
CREATE INDEX entity_relationships_from_idx ON entity_relationships(from_entity_id, relation_type);
CREATE INDEX entity_relationships_to_idx ON entity_relationships(to_entity_id, relation_type);

CREATE TABLE analysis_artifacts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  analysis_run_id UUID NOT NULL REFERENCES analysis_runs(id) ON DELETE RESTRICT,
  artifact_type TEXT NOT NULL,
  schema_version TEXT NOT NULL,
  storage_key TEXT NOT NULL,
  sha256 CHAR(64) NOT NULL,
  record_count INTEGER NOT NULL DEFAULT 0 CHECK (record_count >= 0),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX analysis_artifacts_run_type_idx ON analysis_artifacts(analysis_run_id, artifact_type);

CREATE TABLE skill_bundles (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  work_id UUID NOT NULL REFERENCES works(id) ON DELETE RESTRICT,
  skill_id TEXT NOT NULL,
  skill_version TEXT NOT NULL,
  schema_version TEXT NOT NULL,
  manifest_sha256 CHAR(64) NOT NULL,
  status TEXT NOT NULL DEFAULT 'validated',
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE(work_id, skill_id, skill_version, manifest_sha256)
);

CREATE TABLE import_jobs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  work_id UUID NOT NULL REFERENCES works(id) ON DELETE RESTRICT,
  source_version_id UUID REFERENCES work_source_versions(id) ON DELETE RESTRICT,
  idempotency_key TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'queued',
  stage TEXT NOT NULL DEFAULT 'received',
  error_code TEXT,
  error_message TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE(work_id, idempotency_key)
);
CREATE INDEX import_jobs_status_created_idx ON import_jobs(status, created_at);

ALTER TABLE analysis_runs
  ADD CONSTRAINT analysis_runs_source_version_fk
  FOREIGN KEY (source_version_id) REFERENCES work_source_versions(id) ON DELETE RESTRICT;
CREATE INDEX analysis_runs_source_status_idx ON analysis_runs(source_version_id, status);

-- Keep updated_at correct for ImportJob writes performed outside Prisma.
CREATE FUNCTION gnlep_set_updated_at() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  NEW.updated_at = now();
  RETURN NEW;
END;
$$;
CREATE TRIGGER import_jobs_set_updated_at BEFORE UPDATE ON import_jobs
FOR EACH ROW EXECUTE FUNCTION gnlep_set_updated_at();
