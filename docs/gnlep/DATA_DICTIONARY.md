# GNLEP 資料字典（核心欄位）

| 實體 | 核心欄位 | 說明 |
|---|---|---|
| works | id, slug, title, author, status, license_status | 作品及公開權限 |
| chapters | id, work_id, source_order, chapter_number_label, title, current_version_id | 章節穩定識別；顯示章號可重複 |
| chapter_versions | id, chapter_id, version_no, body_sha256, body_storage_key, char_count | 不可變正文版本 |
| chapter_segments | id, chapter_version_id, ordinal, start_offset, end_offset, text_sha256 | 原文證據定位片段 |
| entities | id, work_id, entity_type, canonical_name, canon_status | 百科實體 |
| entity_aliases | id, entity_id, alias, first_seen_chapter_id | 別名及首次出現 |
| entity_facts | id, entity_id, predicate, value_json, epistemic_status, valid_from/to | 時間性事實及認知狀態 |
| evidence_spans | id, fact_id, chapter_version_id, start/end_offset, quote, quote_sha256 | 可驗證證據 |
| entity_relations | id, source_entity_id, target_entity_id, relation_type, valid_from/to | 有方向關係 |
| analysis_runs | id, work_id, skill_version, schema_version, status, input_fingerprint | 解析工作 |
| analysis_artifacts | id, run_id, artifact_type, storage_key, sha256 | 原始產物 |
| users | id, email_normalized, password_hash, status | 帳號 |
| reading_progress | user_id, chapter_id, position_json, updated_at | 雲端進度 |
| bookmarks | id, user_id, chapter_id, anchor_json, note | 書籤 |
| import_jobs | id, work_id, idempotency_key, status, report_json | 匯入任務 |
| outbox_events | id, event_type, aggregate_id, payload, published_at | 可靠事件傳遞 |
| audit_logs | id, actor_id, action, target, request_id, created_at | 管理操作紀錄 |

所有作品範圍資料須含 work_id 或可由外鍵明確推導。對外 API 不暴露 storage_key。