# GNLEP Deployment Standard
Status: design baseline; cloud provider selection is not yet a live deployment

## Environments
- local: Docker Compose, disposable database and local object-store emulator where practical.
- preview: isolated environment per integration branch/PR, synthetic data only.
- production: managed PostgreSQL, private Redis, private object storage, TLS, CDN/WAF and separate worker runtime.

## Existing GitHub Pages
Do not remove or repurpose the existing Pages workflow during Phase 1. The current static publication is preserved as a separate deliverable. Dynamic API/database functionality requires a server-capable host and cannot be implemented by GitHub Pages alone.

## CI/CD
Pull request: format/lint -> typecheck -> unit tests -> schema validation -> migration checks -> build -> dependency/security scan.
Main/release: immutable build artifact -> deploy preview/staging -> smoke/integration tests -> approval gate -> production deploy -> post-deploy smoke test.
Database migrations use expand/contract strategy; deploy backward-compatible code before destructive schema changes.

## Secrets
Use repository/environment secrets or a managed secret store. Never commit .env files, credentials, database URLs or AI provider keys. Provide .env.example with placeholders only.

## Recovery
Document database point-in-time recovery, object-store versioning/retention, search index rebuild, Redis queue recovery and publication snapshot rollback. Run periodic restore drills.


## Dynamic application service topology
Deploy the dynamic product as separate services; do not try to host the API, PostgreSQL or Redis on GitHub Pages.

| Service | Exposure | Required configuration | Health / persistence |
|---|---|---|---|
| Web (Next.js) | Public HTTPS | `GNLEP_API_URL` for private server-to-server calls; build-time `NEXT_PUBLIC_GNLEP_API_URL` for browser calls | `/ `; no user data stored in the container |
| API (NestJS) | Private service; expose only if required by browser access | `DATABASE_URL`, `REDIS_URL`, `GNLEP_ADMIN_TOKEN`, `CORS_ORIGIN`, `STORAGE_ROOT` | `/api/v1/health`; stateless runtime |
| Worker (BullMQ) | Private service | `REDIS_URL`, `WORKER_CONCURRENCY` | Queue health and worker heartbeat must be added before production acceptance |
| PostgreSQL | Private network only | Managed database URL and TLS settings | Automated backups, PITR and tested restore |
| Redis | Private network only | Private connection URL and authentication | Persistence/queue recovery policy; do not treat Redis as the source of truth |
| Object storage | Private credentials; no public bucket writes | S3-compatible endpoint, bucket, region, access key and secret | Versioning, lifecycle retention and checksum verification |

### Environment variable contract
- `GNLEP_API_URL`: API origin used by Next.js server components. In Compose this is the internal service address, e.g. `http://api:4000`.
- `NEXT_PUBLIC_GNLEP_API_URL`: browser-reachable API origin. This is inlined during Next.js image build and must be the final public HTTPS API origin in production.
- `DATABASE_URL`, `REDIS_URL`, `GNLEP_ADMIN_TOKEN`, `CORS_ORIGIN`: server-only secrets/configuration. Never expose them as `NEXT_PUBLIC_*`.
- `STORAGE_ROOT`: current local/durable-volume import storage path. Production must migrate source-file persistence to managed object storage before claiming disaster recovery or multi-instance safety.
- `JWT_ACCESS_SECRET`: reserved for the future member authentication implementation; it does not mean login/RBAC is currently enabled.

### Release gates
1. Provision isolated preview resources and synthetic test data.
2. Apply additive migrations and run import/catalogue/reader/encyclopedia smoke tests.
3. Verify Web can reach API over the private service network and browsers can reach the public API over HTTPS.
4. Verify database backups, object versioning and a full restore into a clean environment.
5. Run desktop/tablet/mobile end-to-end parity tests at the widths in `DEVICE_PARITY.md`.
6. Only then approve production deployment and mark features as deployed/operational.

### Current deployment blockers
- No production hosting connection or production service resources are provisioned from this repository yet.
- TXT imports currently persist to a Docker named volume; managed object-storage adapter and restore drill are not implemented.
- Member login/RBAC, production secrets, domain/TLS, monitoring/alerting and full device E2E remain incomplete.
- The existing GitHub Pages site is a separate static deployment and is not the dynamic GNLEP production URL.
