ALTER TABLE chapters
  ADD COLUMN source_version_id UUID;
ALTER TABLE chapters
  ADD CONSTRAINT chapters_source_version_fk
  FOREIGN KEY (source_version_id) REFERENCES work_source_versions(id) ON DELETE RESTRICT;
CREATE INDEX chapters_source_version_ordinal_idx ON chapters(source_version_id, ordinal);
