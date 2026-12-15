# GNLEP Platform

Dynamic application isolated under this directory; the repository-root GitHub Pages site and its deployment workflow remain preserved.

## Requirements
- Node.js 20.11+
- pnpm 9.15.5
- Docker Engine + Docker Compose

## Local startup
```bash
cd platform
cp .env.example .env
docker compose up -d postgres redis
pnpm install
pnpm db:validate
pnpm db:generate
pnpm db:deploy
pnpm dev
```
Web: http://localhost:3000  
API health: http://localhost:4000/api/v1/health  
OpenAPI: http://localhost:4000/api/docs

The example database password is local-development-only. API health actively probes PostgreSQL and Redis. Imported UTF-8 TXT files are persisted in the `gnlep_source_files` Docker volume (or `STORAGE_ROOT` for local development).

## Workspace
- apps/web: Next.js public site shell
- apps/api: NestJS REST API and OpenAPI
- apps/worker: BullMQ worker process
- packages/contracts: shared Zod contracts
- packages/validators: shared validation exports
- packages/database: Prisma schema and PostgreSQL migration

This is the executable foundation, not the completed novel platform. The first TXT import endpoint is available at `POST /api/v1/imports/txt` with required `x-gnlep-admin-token` and `Idempotency-Key` headers and JSON fields `slug`, `title`, `sourceName`, and `text`. Set `GNLEP_ADMIN_TOKEN` in `.env` before running; the Compose fallback is only for local development. It creates a draft work, source-version hash, stored source file, chapter records and immutable chapter versions. Full Skill-bundle validation/commit, auth/RBAC, cloud object storage, search, graph APIs and AI processing remain later implementation work.

## Run the complete container stack
```bash
cd platform
docker compose --profile app up --build
```
This starts PostgreSQL, Redis, the API (which applies committed migrations before listening), the Next.js web app, and the BullMQ worker. The application profile is optional; plain `docker compose up -d postgres redis` starts only local dependencies.
