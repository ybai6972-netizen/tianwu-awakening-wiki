# GNLEP PostgreSQL ERD（核心版）

    WORKS 1---N CHAPTERS 1---N CHAPTER_VERSIONS 1---N CHAPTER_SEGMENTS
    WORKS 1---N ENTITIES 1---N ENTITY_ALIASES
    ENTITIES 1---N ENTITY_FACTS 1---N EVIDENCE_SPANS
    ENTITIES 1---N ENTITY_RELATIONS (source and target)
    WORKS 1---N ANALYSIS_RUNS 1---N ANALYSIS_ARTIFACTS
    USERS 1---N READING_PROGRESS N---1 CHAPTERS
    USERS 1---N BOOKMARKS N---1 CHAPTERS

## 核心識別與時間
- works.id、chapters.id、entities.id 一律 UUID。
- chapters.source_order 保留來源檔順序；chapter_number_label 是顯示值，不作唯一鍵。
- story_time、narrative_time、publication_order 不可混用。
- 所有時間性狀態使用 valid_from_chapter_id / valid_to_chapter_id，並保留建立時間。

## Migration
核心 SQL 位於 backend/db/migrations/0001_core.sql。此 migration 是第一階段 schema 起點，不代表資料庫已部署；需由 migration runner 實際執行並通過整合測試。