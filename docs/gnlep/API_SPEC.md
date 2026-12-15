# GNLEP API 契約 v1

Base path：/api/v1。JSON UTF-8。錯誤格式：{ "error": { "code": "...", "message": "...", "requestId": "..." } }。

## 公開讀取
- GET /health/live：程序存活。
- GET /health/ready：資料庫、Redis 等必要依賴就緒。
- GET /works：作品列表，游標分頁。
- GET /works/:workId：作品資訊。
- GET /works/:workId/chapters：章節清單，支援來源順序與章號排序。
- GET /works/:workId/chapters/:chapterId：章節 metadata。
- GET /works/:workId/chapters/:chapterId/content：完整正文；回傳 ETag、版本與 SHA-256。
- GET /works/:workId/entities：百科實體列表，支援 type/query/cursor。
- GET /entities/:entityId：百科條目。
- GET /entities/:entityId/evidence：證據列表。
- GET /search：全文搜尋；回傳匹配片段及定位。
- GET /timeline：依作品、人物及時間類型查詢事件。
- GET /graph/neighbors/:entityId：分頁讀取相鄰關係。

## 認證寫入（需 RBAC）
- POST /auth/session、DELETE /auth/session
- POST /works、POST /works/:workId/imports
- POST /analysis/packages/validate、POST /analysis/packages/import
- POST /analysis/runs、GET /analysis/runs/:runId、POST /analysis/runs/:runId/retry
- POST /entities/:entityId/review、POST /publishing/:releaseId/rollback
- PUT /me/reading-progress/:chapterId、POST /me/bookmarks、DELETE /me/bookmarks/:bookmarkId
- GET /admin/jobs、GET /admin/audit-logs

## 契約要求
- 寫入 API 使用 request id、輸入 schema、權限檢查、rate limit、冪等鍵（匯入/任務）。
- 章節正文預設不可被一般百科編輯 API 修改。
- 所有列表需分頁；不可默默截斷。
- 公開回應不得洩漏內部物件儲存位置、秘密或私有來源資訊。
- API 實作與 OpenAPI 契約必須由 contract tests 驗證；本文件本身不是已上線 API。