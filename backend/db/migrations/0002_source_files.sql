-- GNLEP source file registry for immutable original imports.
BEGIN;
CREATE TABLE source_files (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 work_id uuid NOT NULL REFERENCES works(id) ON DELETE RESTRICT,
 original_filename text NOT NULL,
 media_type text NOT NULL,
 file_size_bytes bigint NOT NULL CHECK(file_size_bytes > 0),
 sha256 char(64) NOT NULL,
 storage_key text NOT NULL,
 imported_at timestamptz NOT NULL DEFAULT now(),
 UNIQUE(work_id,sha256)
);
CREATE INDEX source_files_work_idx ON source_files(work_id,imported_at DESC);
COMMIT;
