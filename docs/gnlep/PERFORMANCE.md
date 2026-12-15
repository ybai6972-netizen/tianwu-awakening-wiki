# GNLEP Performance and Capacity Baseline
Targets are engineering objectives, not claimed measurements. Establish baseline with representative corpus and load profile before tuning.

## User-facing objectives
- Public read API p95 < 200 ms under agreed baseline load.
- Cache-hit read API p95 < 100 ms.
- Search p95 < 500 ms.
- LCP p75 < 2.5 s on agreed mobile profile; target may be tightened after measurement.
- Reader must render complete chapter text; no truncation or omission for performance.
- AI analysis duration/cost/quality measured separately from interactive API latency.

## Techniques
- Next.js server rendering for indexable pages; hydrate only interactive components.
- Route-level code splitting and lazy-load graph visualization.
- CDN immutable static assets; versioned cache keys for mutable work data.
- Redis cache for hot metadata/query results with explicit invalidation via outbox.
- PostgreSQL indexes based on query plans and measured workload; avoid speculative indexes.
- Cursor pagination for large lists; complete content is fetched as complete chapter payload or explicit lossless segments.
- Adjacent-chapter prefetch only when network/bandwidth policy allows.
- BullMQ concurrency and per-provider rate limits; checkpoint expensive AI work.
- Search and graph indexes are rebuildable projections and updated asynchronously with observable lag.

## Measurement
Track p50/p95/p99, throughput, error rate, CPU/memory, DB pool wait, slow queries, cache hit ratio, queue depth/age, indexing lag, analysis cost and source-integrity parity. Store benchmark scripts and dated results with the release.
