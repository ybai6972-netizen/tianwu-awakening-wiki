# GNLEP Master Specification
Version: 1.0.0-draft | Status: Phase 1 baseline | Platform: 小說解析百科

## Product definition
GNLEP (Grand Novel Library & Encyclopedia Platform) is a multi-work novel reading, source-grounded encyclopedia, AI analysis, search and knowledge-graph platform. First work: 《天物覺醒：我能刻印一切》.

## Non-negotiable invariants
1. Original imported files and chapter bodies are immutable source records; analysis never overwrites them.
2. Every factual encyclopedia assertion must carry one or more source evidence spans, or be explicitly classified as inference, hypothesis, unknown or pending review.
3. Chapter ordering, publication order and in-world chronology are separate concepts.
4. Character/entity identity resolution is explicit and auditable; same-name entities are not auto-merged without evidence.
5. Temporal facts are append-only/versioned. A current profile is a projection, not the only stored truth.
6. Full-text completeness is validated against source hashes and chapter manifests; performance work may not truncate or omit body content.
7. Analysis jobs are resumable, idempotent, versioned and retryable.
8. No feature is complete merely because it appears in a specification or UI; it requires tests and deployment evidence.
9. Publication of copyrighted source text requires documented authorization. Technical import capability does not grant redistribution rights.
10. Existing GitHub Pages novel site and source archive must remain intact during platform development.

## Product modules
- Public web: home, multi-work library, work detail, complete reader, chapter navigation, preferences, bookmarks, reading progress.
- Encyclopedia: people, species/races, professions, abilities, skills, techniques, items/equipment, factions, locations, events, world rules, timelines, plot threads and foreshadowing.
- Evidence: source file, source version, chapter, segment, character/offset range, quote excerpt and integrity hash.
- Intelligence: import, parsing, entity resolution, temporal reconciliation, cross-chapter analysis, quality checks and publishing.
- Discovery: full-text search, faceted search, aliases, semantic retrieval and grounded Q&A.
- Graph: typed entities and temporal/evidence-backed directed relationships.
- Admin: work/source/chapter management, import jobs, skill/schema versions, review queue, publishing, audit, monitoring and backup.
- User: authentication, roles, preferences, reading progress, history, bookmarks and favorites.

## Release gates
A module moves through planned -> in_progress -> implemented -> tested -> accepted -> deployed -> operational. The feature registry records evidence for every transition. "Operational" requires production health checks.

## Phase 1 scope
Architecture decisions, repository-safe directory plan, data model/ERD, API contract baseline, Skill package schema, feature registry, acceptance matrix, deployment/security/performance standards. Runtime application implementation follows after review of these contracts.
