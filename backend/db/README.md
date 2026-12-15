# Database bootstrap

1. Copy .env.example to .env (never commit .env).
2. Start infrastructure with docker compose up -d postgres redis meilisearch.
3. Wait for postgres health: docker compose ps.
4. Apply migrations in order: docker compose exec -T postgres psql -U gnlep -d gnlep < backend/db/migrations/0001_core.sql, then repeat for backend/db/migrations/0002_source_files.sql.
5. Verify: docker compose exec postgres psql -U gnlep -d gnlep -c "\dt".
6. Stop with docker compose down; persistent local volumes remain unless explicitly removed.

The TXT importer writes original files and chapter bodies under STORAGE_ROOT; Compose mounts this to the gnlep_storage volume. This is local development storage, not an S3/R2 production adapter.\n\nThis is a local development bootstrap only. No production database is provisioned by this repository change. Do not use the default local password outside a disposable local environment.
