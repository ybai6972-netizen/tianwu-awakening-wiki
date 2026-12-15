# GNLEP Phase 1 Architecture Pack

This folder is the approved baseline for the next implementation stages of **小說解析百科**.

| Document | Purpose |
|---|---|
| [MASTER_SPEC.md](MASTER_SPEC.md) | Product scope, invariants and release gates |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Runtime boundaries, monorepo and data flow |
| [DATABASE_ERD.md](DATABASE_ERD.md) | Logical entities, relations and integrity constraints |
| [API_SPEC.md](API_SPEC.md) | REST v1 and Skill import contract |
| [SKILL_SCHEMA.md](SKILL_SCHEMA.md) | Versioned analysis bundle and evidence protocol |
| [FEATURE_REGISTRY.md](FEATURE_REGISTRY.md) | Feature status and evidence tracking |
| [ACCEPTANCE_TESTS.md](ACCEPTANCE_TESTS.md) | Phase gates and release acceptance |
| [DATA_DICTIONARY.md](DATA_DICTIONARY.md) | Canonical field semantics |
| [DEPLOYMENT.md](DEPLOYMENT.md) | Environments, CI/CD and recovery |
| [SECURITY.md](SECURITY.md) | Security, privacy and copyright controls |
| [PERFORMANCE.md](PERFORMANCE.md) | Performance objectives and measurement |

## Repository safety decision
The current root-level GitHub Pages site, `site/` tooling, `天物覺醒百科_GitHubPages_v2.zip` source archive and `.github/workflows/pages.yml` are preserved. New dynamic platform implementation belongs under `platform/` and will be deployed independently; GitHub Pages is not a substitute for PostgreSQL, Redis, object storage or a server API.

## Implementation status
These documents are committed on the isolated branch `gnlep/phase-1-architecture`. They are an implementation baseline, not evidence that the application runtime has been built or deployed. Phase 1 code scaffolding, migrations, OpenAPI generation and CI checks remain to be implemented and tested.
