# Database bootstrap

1. Copy .env.example to .env (never commit .env).
2. Start infrastructure with docker compose up -d postgres redis meilisearch.
3. Wait for postgres health: docker compose ps.
4. Apply the initial migration: docker compose exec -T postgres psql -U gnlep -d gnlep < backend/db/migrations/0001_core.sql.
5. Verify: docker compose exec postgres psql -U gnlep -d gnlep -c "\dt".
6. Stop with docker compose down; persistent local volumes remain unless explicitly removed.

This is a local development bootstrap only. No production database is provisioned by this repository change. Do not use the default local password outside a disposable local environment.
