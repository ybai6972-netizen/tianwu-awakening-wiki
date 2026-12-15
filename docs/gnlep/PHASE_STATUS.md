# GNLEP 3.0 開發階段狀態

更新基準：2026-12-15。所有狀態以實際程式、CI 執行與正式站檢查為準。

## 已交付並驗證

### P0 — 規格與工程基線
- [x] MASTER_SPEC、ARCHITECTURE、DATABASE_ERD、API_SPEC。
- [x] DATA_DICTIONARY、SKILL_SCHEMA、FEATURE_REGISTRY、ACCEPTANCE_TESTS。
- [x] SECURITY、PERFORMANCE、DEPLOYMENT。
- [x] PostgreSQL 核心 migration 與 Skill manifest JSON Schema。
- [x] Docker Compose 開發基礎服務定義（PostgreSQL、Redis、Meilisearch、API、Web）。
- [x] CI 可在乾淨 PostgreSQL 16 實際套用 migration，驗證 17 張核心表及插入測試資料。
- [x] Node 22 下 NestJS API 與 Next.js Web 均成功 build。
- [x] CI 實際啟動 API，測試 health/live、health/ready，確認 PostgreSQL 與 Redis 連線，並查詢測試作品。
- [x] CI 實際啟動 Next.js，確認 Web 頁面可呼叫 API 並顯示連線狀態。
- [x] Docker Compose 設定驗證通過，API 與 Web 兩個正式建置容器映像均成功 build。
- [x] 現有 GitHub Pages 靜態網站重新通過手機/桌面 E2E、建置、部署與上線 smoke test。

## CI 證據
- GNLEP DB migration / contract validation：成功  
  https://github.com/ybai6972-netizen/tianwu-awakening-wiki/actions/runs/49481603183
- NestJS + Next.js build、PostgreSQL + Redis + Web/API 整合 smoke test：成功  
  https://github.com/ybai6972-netizen/tianwu-awakening-wiki/actions/runs/49483762385
- 現有小說網站 E2E、Pages 部署及 live smoke test：成功  
  https://github.com/ybai6972-netizen/tianwu-awakening-wiki/actions/runs/49482429412

## 尚未完成（不可標示為已上線）
- NestJS 其餘 API、會員登入、Session、RBAC、管理後台。
- 真正的小說檔案上傳、格式解析、正文物件儲存與章節版本匯入。
- Skill ZIP 安全接收、Schema 驗證、staging、證據驗證、發布與回滾 API。
- Redis/BullMQ Worker 與可續跑的逐章/跨章解析任務。
- Meilisearch 實際索引、pgvector embeddings、語意搜尋及 RAG 問答。
- 人物/能力/世界觀/事件/伏筆等完整正典百科與人工覆核工作台。
- 知識圖譜、世界時間/敘事時間、跨章因果與伏筆回收資料。
- 雲端閱讀進度、書籤、設定同步及多裝置衝突處理。
- 正式環境 PostgreSQL、Redis、物件儲存、網域、監控、備份與還原。
- 第二部小說完整匯入及多作品資料隔離 E2E。
- 第一部作品來源範圍與缺章/重複章號問題的來源確認。

## 重要邊界
目前公開網站仍是 GitHub Pages；新增的 Next.js/NestJS 是已通過 CI build 與臨時服務整合測試的開發骨架，沒有部署到正式環境。CI 的臨時 PostgreSQL/Redis 在工作結束後即銷毀，不是使用者可持續存取的正式資料庫。

## 下一個工程目標：P2
先完成作品/章節匯入閉環：檔案上傳 → 原始檔案保存 → 章節解析 → SHA-256 比對 → 章節版本寫入 → 匯入報告 → 前台讀取完整正文。未通過逐章比對前，不開始大量 AI 正典解析。