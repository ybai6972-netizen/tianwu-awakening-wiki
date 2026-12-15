# GNLEP API 契約 v1

Base path：/api/v1。JSON UTF-8。錯誤格式：{ "error": { "code": "...", "message": "...", "requestId": "..." } }。

## 公開讀取
- GET /health/live：程序存活。
- GET /health/ready：資料庫、Redis 等必要依賴就緒。
- GET /works：作品列表，游標分頁；支援 q 對已發布且授權作品的標題、作者、簡介及 slug 做參數化 ILIKE 搜尋。
- GET /works/:workId：作品資訊。
- GET /works/:slug/chapters：已授權公開作品的章節清單，依來源順序排序。
- GET /works/:slug/chapters/:sourceOrder/content：完整正文 JSON；伺服器讀取後重新計算 SHA-256，雜湊不符則拒絕回傳。前端提供書庫、作品章節目錄及逐章閱讀路由。
- GET /works/:workId/entities：百科實體列表，支援 type/query/cursor。實作路徑 GET /works/:slug/entities 僅回傳 canon_status=accepted 的公開實體。
- GET /works/:slug/entities/:entitySlug：正典實體條目、已接受事實、別名、原文證據及已接受關係。
- GET /entities/:entityId/evidence：該實體已接受事實所連結的證據區段。
- GET /graph/neighbors/:entityId：已接受且屬於公開授權作品的相鄰關係，最多 200 筆。
- GET /entities/:entityId：百科條目。
- GET /entities/:entityId/evidence：證據列表。
- GET /search：全文搜尋；回傳匹配片段及定位。
- GET /works/:slug/timeline：依正文首次可追溯章節排序讀取已接受事件事實，附章節與原文證據錨點，支援游標分頁；目前僅使用章節出現順序，不推斷世界內時間。
- GET /graph/neighbors/:entityId：分頁讀取相鄰關係。

## 認證寫入（需 RBAC）
- POST /auth/session、DELETE /auth/session
- POST /admin/imports：第一版僅接受 UTF-8 TXT multipart（file、slug、title），需 x-gnlep-admin-token 與 Idempotency-Key；匯入作品預設 draft。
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
## 已實作 API 範圍（CI 已實際啟動驗證）
- GET /health/live、GET /health/ready
- GET /works、GET /works/:slug
- GET /works/:slug/chapters、GET /works/:slug/chapters/:sourceOrder/content
- POST /admin/imports（UTF-8 TXT v1；單一管理 token 暫時保護，不是正式會員/RBAC）

公開作品與章節查詢同時要求 status=published 及 license_status=authorized。其他規格中的寫入、Skill 匯入、搜尋、審核、圖譜、使用者等端點尚未實作。