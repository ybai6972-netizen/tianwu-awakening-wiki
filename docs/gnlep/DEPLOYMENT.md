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
