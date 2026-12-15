# GNLEP Feature Registry
Status values: planned | in_progress | implemented | tested | accepted | deployed | operational | blocked.
This initial registry records requirements only; no feature is marked operational without live evidence.

| ID | Module | Feature | Phase | Initial status | Acceptance evidence |
|---|---|---|---:|---|---|
| CORE-001 | Core | Monorepo and workspace tooling | 1 | tested | Actions run 49483268729: install, typecheck, lint, tests and build passed (commit 499ee3d) |
| CORE-002 | Core | Environment/config validation | 1 | planned | missing/invalid env fails safely |
| DATA-001 | Data | PostgreSQL schema and migrations | 1 | tested | Actions run 49483268729: Prisma validate and PostgreSQL migrate deploy passed (commit 499ee3d) |
| DATA-002 | Data | Immutable source version records | 1 | planned | source hash and version tests |
| DATA-003 | Data | Temporal facts and evidence spans | 1 | planned | constraints and evidence tests |
| API-001 | API | OpenAPI v1 baseline | 1 | planned | generated spec diff check |
| API-002 | API | Auth and RBAC | 1 | planned | role/permission integration tests |
| ING-001 | Ingestion | TXT/EPUB/HTML/DOCX intake | 2 | planned | fixture corpus import |
| ING-002 | Ingestion | Chapter completeness/hash audit | 2 | planned | missing/duplicate/truncated fixtures |
| READ-001 | Reader | Multi-work catalogue and reader | 3 | planned | E2E navigation and full-text parity |
| READ-002 | Reader | Reading preferences/progress/bookmarks | 3 | planned | persistence and cross-session tests |
| WIKI-001 | Wiki | Typed entity pages | 4 | planned | entity/fact/evidence navigation |
| WIKI-002 | Wiki | Character temporal profiles | 4 | planned | historical state query |
| WIKI-003 | Wiki | Timeline and foreshadowing | 4 | planned | chronology and resolution tests |
| SKILL-001 | Skill | Versioned bundle protocol | 5 | tested | Actions run 49483268729: Zod manifest contract tests passed (commit 499ee3d) |
| SKILL-002 | Skill | Import validate/commit workflow | 5 | planned | end-to-end bundle ingestion |
| SKILL-003 | Skill | Idempotent retry and rollback | 5 | planned | replay/failure/rollback tests |
| GRAPH-001 | Graph | Evidence-backed typed relationships | 6 | planned | graph edges cite evidence |
| SEARCH-001 | Search | Full-text/faceted search | 7 | planned | relevance and exact chapter locator |
| SEARCH-002 | Search | Semantic retrieval and grounded Q&A | 7 | planned | answer citation coverage |
| ADMIN-001 | Admin | Review and publish console | 8 | planned | reviewer workflow E2E |
| OPS-001 | Ops | Metrics/logs/traces and alerting | 9 | planned | synthetic alert and trace |
| OPS-002 | Ops | Backup/restore and disaster recovery | 10 | planned | restore drill and checksum verification |

Update this table only with implementation links, test run IDs, deployment IDs and dated evidence. Do not change status based on code presence alone.
