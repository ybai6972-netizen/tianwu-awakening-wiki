# GNLEP Feature Registry
Status values: planned | in_progress | implemented | tested | accepted | deployed | operational | blocked.
No feature is marked operational without live evidence. All user-facing features require desktop/mobile capability parity.

| ID | Module | Feature | Phase | Initial status | Acceptance evidence |
|---|---|---|---:|---|---|
| CORE-001 | Core | Monorepo and workspace tooling | 1 | tested | Actions run 49483268729: install, typecheck, lint, tests and build passed (commit 499ee3d) |
| CORE-002 | Core | Environment/config validation | 1 | planned | missing/invalid env fails safely |
| DATA-001 | Data | PostgreSQL schema and migrations | 1 | tested | Actions run 49511547816: Prisma validation and PostgreSQL migration deploy passed |
| DATA-002 | Data | Immutable source-version registry and file hash metadata | 1 | tested | Actions run 49511547816: schema validation, migrations and authenticated import smoke test passed |
| DATA-003 | Data | Chapter segmentation with stable offsets and content hashes | 1 | tested | Actions run 49511547816: authenticated import smoke test and persisted chapter/version SQL assertions passed |
| DATA-004 | Data | Evidence spans with chapter-version offsets and quote hashes | 1 | implemented | Prisma models and migration exist; dedicated integrity tests pending |
| DATA-005 | Data | Immutable chapter snapshots bound to source versions | 1 | tested | Actions run 49511547816: changed-source import retained chapter history and verified persisted version counts |
| WIKI-004 | Wiki | Entity aliases, temporal facts and evidence-backed relationships | 1 | implemented | Prisma models + migration; domain validation and API tests pending |
| SKILL-004 | Skill | Persisted skill bundles and analysis artifacts | 1 | implemented | Prisma models + migration; validate/commit workflow pending |
| ING-003 | Ingestion | Idempotent import-job persistence and retry state | 1 | tested | Actions run 49511547816: authenticated first import and idempotent replay passed |
| API-001 | API | OpenAPI v1 baseline | 1 | implemented | Swagger endpoint exists; generated contract snapshot test pending |
| API-002 | API | Auth and RBAC | 1 | in_progress | TXT import has constant-time admin-token guard; full user auth/RBAC pending |
| API-003 | API | Published catalogue and chapter read endpoints | 2 | implemented | `GET /api/v1/works`, work overview, chapter index and current immutable chapter body; CI smoke test pending |
| ING-001 | Ingestion | UTF-8 TXT intake, chapter split and immutable version persistence | 2 | tested | Actions run 49511547816: unauthorized rejection, first import, idempotent replay, changed source and SQL history assertions passed |
| ING-002 | Ingestion | Chapter completeness/hash audit | 2 | planned | missing/duplicate/truncated/heading-loss fixtures and import completeness report |
| READ-001 | Reader | Multi-work catalogue and reader | 3 | in_progress | Public catalogue, chapter index and current-version body APIs implemented; complete responsive reader UI and device E2E pending |
| READ-002 | Reader | Reading preferences/progress/bookmarks | 3 | planned | persistence and cross-session tests |
| WIKI-001 | Wiki | Typed entity pages | 4 | planned | entity/fact/evidence navigation |
| WIKI-002 | Wiki | Character temporal profiles | 4 | planned | historical state query |
| WIKI-003 | Wiki | Timeline and foreshadowing | 4 | planned | chronology and resolution tests |
| SKILL-001 | Skill | Versioned bundle protocol | 5 | tested | Actions run 49483268729: Zod manifest contract tests passed |
| SKILL-002 | Skill | Import validate/commit workflow | 5 | planned | end-to-end bundle ingestion |
| SKILL-003 | Skill | Idempotent retry and rollback | 5 | planned | replay/failure/rollback tests |
| GRAPH-001 | Graph | Evidence-backed typed relationships | 6 | planned | graph edges cite evidence |
| SEARCH-001 | Search | Full-text/faceted search | 7 | planned | relevance and exact chapter locator |
| SEARCH-002 | Search | Semantic retrieval and grounded Q&A | 7 | planned | answer citation coverage |
| ADMIN-001 | Admin | Review and publish console | 8 | planned | reviewer workflow E2E |
| UX-001 | UX | Desktop/mobile capability parity standard | 1 | implemented | `docs/gnlep/DEVICE_PARITY.md`; responsive CSS baseline passed CI run 49511547816; full device E2E pending |
| UX-002 | UX | Responsive live service-health and capability dashboard | 1 | implemented | Shared responsive page and real `GET /api/v1/health` client panel committed; CI for latest dashboard commit pending |
| OPS-001 | Ops | Metrics/logs/traces and alerting | 9 | planned | synthetic alert and trace |
| OPS-002 | Ops | Backup/restore and disaster recovery | 10 | planned | restore drill and checksum verification |

## Registry rules
- Every user-facing feature has `device_parity: required`.
- Every feature links desktop and mobile E2E test IDs before acceptance.
- A desktop-only pass is insufficient for tested/accepted status.
- Update status only with implementation links, test run IDs, deployment IDs and dated evidence.
- Do not change status based on code presence alone.
