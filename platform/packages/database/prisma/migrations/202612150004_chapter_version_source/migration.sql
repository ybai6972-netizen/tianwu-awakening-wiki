ALTER TABLE chapter_versions
  ADD COLUMN source_version_id UUID;
ALTER TABLE chapter_versions
  ADD CONSTRAINT chapter_versions_source_version_fk
  FOREIGN KEY (source_version_id) REFERENCES work_source_versions(id) ON DELETE RESTRICT;
CREATE INDEX chapter_versions_source_version_idx ON chapter_versions(source_version_id);
