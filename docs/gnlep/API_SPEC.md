# GNLEP API Contract Baseline
Version: v1 | Base path: /api/v1 | Status: draft contract

## General rules
- JSON UTF-8; timestamps ISO-8601 UTC; IDs UUID.
- Errors use a stable envelope: { "error": { "code": "VALIDATION_ERROR", "message": "...", "request_id": "...", "details": [] } }.
- Paginated reads return { "data": [], "page": { "cursor": null, "has_more": false } }.
- Mutating requests require authentication, permission checks, validation and audit context.
- Long-running operations return 202 + job ID; clients poll status or consume authenticated event stream.
- Use Idempotency-Key on import/commit/publish operations.
- OpenAPI is generated from DTOs and checked in CI; breaking changes require /v2 or a documented migration.

## Public read endpoints
- GET /works ; GET /works/{workId}
- GET /works/{workId}/chapters?cursor=&limit=
- GET /works/{workId}/chapters/{chapterId}
- GET /works/{workId}/chapters/{chapterId}/versions/{versionId}
- GET /works/{workId}/entities?type=&q=&cursor=
- GET /works/{workId}/entities/{entityId}
- GET /works/{workId}/entities/{entityId}/facts
- GET /works/{workId}/entities/{entityId}/relationships?depth=
- GET /works/{workId}/timeline?entityId=&from=&to=
- GET /works/{workId}/foreshadowing?status=
- GET /works/{workId}/search?q=&scope=&type=&chapter=
- GET /works/{workId}/graph?entityId=&depth=&types=
- POST /works/{workId}/qa (grounded Q&A; rate limited; citations required)

## Admin/source endpoints
- POST /imports/txt — current Phase 1 ingestion slice; accepts JSON `{ slug, title, sourceName, text }` and requires `Idempotency-Key` plus `x-gnlep-admin-token` (constant-time comparison against `GNLEP_ADMIN_TOKEN`). Persists a draft work, immutable source version, source-file hash/storage key, chapter records and immutable chapter versions. Returns import job/source/work IDs and chapter/character counts. This endpoint is not yet the full staged Skill-bundle validate/commit workflow.
- POST /admin/works
- POST /admin/works/{workId}/sources (multipart or pre-signed upload session)
- POST /admin/works/{workId}/sources/{sourceVersionId}/inspect
- POST /admin/works/{workId}/imports
- GET /admin/imports/{jobId}
- POST /admin/imports/{jobId}/validate
- POST /admin/imports/{jobId}/commit
- POST /admin/imports/{jobId}/cancel
- POST /admin/works/{workId}/analysis-runs
- GET /admin/analysis-runs/{runId}
- GET /admin/analysis-runs/{runId}/report
- POST /admin/works/{workId}/publish
- POST /admin/works/{workId}/rollback (select prior publication snapshot)
- GET /admin/works/{workId}/audit

## Skill import protocol
1. Skill creates a manifest and content-addressed artifact bundle.
2. Client requests import session; API returns upload destinations and session ID.
3. Client uploads artifacts to private object storage.
4. Client submits manifest checksum and artifact checksums for validation.
5. API validates schema/version, work/source binding, evidence references, size limits and idempotency.
6. Validation returns blocking errors and non-blocking warnings; no canonical data is changed.
7. Explicit commit runs in a transaction and emits outbox events.
8. Worker updates derived indexes; publish is a separate operation.

## Import manifest required fields
protocol_version, bundle_id, work_id, source_version_id, skill_id, skill_version, schema_version, model_provider, model_id, prompt_version, created_at, chapter_coverage, artifacts[{path, media_type, bytes, sha256, record_count}].

## Security
No API key or storage secret is returned to browser code. Upload URLs are short-lived and scoped. Every endpoint has a role/permission matrix, per-user/IP rate limits and audit coverage.
