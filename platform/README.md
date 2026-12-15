# GNLEP Platform

The dynamic application is intentionally isolated under this directory. The repository-root GitHub Pages site and its deployment workflow remain unchanged.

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

The example database password is for local development only. Never use it in a public or production deployment. API health currently reports dependency checks as `unconfigured`; it does not claim database or Redis connectivity until adapters are implemented.

## Workspace
- apps/web: Next.js public application shell
- apps/api: NestJS REST API and OpenAPI
- packages/contracts: shared Zod contracts
- packages/validators: shared validation exports
- packages/database: Prisma schema and PostgreSQL migrations

## Current boundary
This is the executable foundation, not the completed novel platform. Authentication/RBAC, object storage, real health probes, chapter ingestion, complete ERD migration coverage, workers, search and AI processing remain subsequent implementation work.
