# GNLEP Acceptance Test Plan
Version: 1.0.0 | Status: test design; execution pending

## Phase 1 gates
- [ ] Repository safety: current static site, source archive and Pages workflow remain unchanged.
- [ ] Architecture docs and decision log reviewed.
- [ ] Monorepo workspace installs from a clean checkout.
- [ ] Lint, typecheck, unit test and production build pass in CI.
- [ ] Environment schema rejects missing secrets and unsafe production defaults.
- [ ] PostgreSQL migrations apply to an empty database and are reproducible.
- [ ] Migration rollback/restore strategy is tested on disposable data.
- [ ] OpenAPI contract is generated and validated.
- [ ] Import JSON Schema accepts valid fixtures and rejects invalid fixtures.
- [ ] Feature registry IDs are unique and every accepted/deployed item links evidence.

## Source integrity tests
- [ ] Compare source file SHA-256 before and after processing.
- [ ] Detect missing, duplicate, empty, out-of-order and truncated chapters.
- [ ] Compare exact normalized body text and character/byte counts.
- [ ] Evidence spans reject out-of-range offsets.
- [ ] Evidence quote and checksum match the exact source version.
- [ ] Re-importing the same bundle with the same idempotency key causes no duplicate canonical records.
- [ ] Re-importing changed source creates a new source version; old evidence remains attached to old version.

## Temporal/knowledge tests
- [ ] Chapter ordinal is not assumed to equal in-world chronology.
- [ ] A character's historical state can be queried as-of a selected story-time/knowledge version.
- [ ] Entity alias collision does not auto-merge entities.
- [ ] Every accepted factual claim has valid evidence or a reviewed exception.
- [ ] Hypotheses and unknowns are visually and semantically distinct from confirmed facts.
- [ ] Relationship endpoints belong to the same work unless an explicit cross-work relation is supported.

## API/security tests
- [ ] Unauthorized requests return 401; insufficient role returns 403.
- [ ] Request validation rejects malformed IDs, oversized payloads and invalid enum values.
- [ ] Rate limits apply to search and AI Q&A.
- [ ] No secrets appear in frontend bundles, logs or error responses.
- [ ] Upload URLs are scoped and expire.
- [ ] Audit logs record privileged writes.
- [ ] Import validate has no canonical side effects; commit is transactional.

## Operational tests
- [ ] Worker retry is idempotent; exhausted jobs enter dead-letter state.
- [ ] Outbox replay safely rebuilds search/graph/cache projections.
- [ ] Backup restore passes checksum and application smoke tests.
- [ ] Load test reports p50/p95/p99, error rate and resource use.
- [ ] Production smoke tests validate public routes, API health and a known chapter.

## Release rule
No production launch until all critical tests pass, known blockers are documented, backups are restorable and a rollback procedure has been exercised.
