# GNLEP Skill 解析資料包契約

## 封裝
ZIP 檔包含 manifest.json、chapters/、facts/、evidence/、quality_report.json。檔案需列出 byte size、SHA-256、schema version、Skill id/version、prompt version、model id（若可揭露）及來源作品版本。

## Manifest 必填
- package_id、work_id 或 work_slug
- schema_version、skill_id、skill_version
- source_snapshot_sha256
- created_at、chapter_scope
- files[]：path、media_type、size_bytes、sha256
- counts：chapters、facts、relations、evidence_spans

## Fact 必填
- fact_id、entity_ref、predicate、value
- epistemic_status：explicit / inference / hypothesis / unknown / contradiction
- source_spans[]：chapter_ref、chapter_version_sha256、start_offset、end_offset、quote、quote_sha256
- confidence（0..1，僅輔助排序，不可取代證據）
- first_seen_chapter_ref、last_confirmed_chapter_ref
- review_status：candidate / accepted / rejected / needs_review

## 安全與驗證
- ZIP 防路徑穿越、解壓大小上限、檔案數上限、MIME/副檔名檢查。
- 只允許白名單路徑；不執行包內程式碼。
- 所有 JSON 依 JSON Schema 驗證。
- 證據 offset 以指定 chapter version 的 Unicode code point 定義，且 quote/hash 必須重新比對。
- 無法對應原文版本的證據不得匯入正典。
- 匯入先 staging；不可直接覆蓋已發布百科。
- 相同 idempotency key + 相同 hash 回傳既有結果；相同 key 不同 hash 拒絕。

## 產物類型
chapter_summaries、entity_candidates、entity_facts、entity_relations、events、timeline_events、foreshadowing、world_rules、ability_facts、item_facts、quality_report。所有產物必須可追溯到來源版本。