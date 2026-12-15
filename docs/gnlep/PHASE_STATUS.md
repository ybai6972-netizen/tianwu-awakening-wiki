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

- PostgreSQL migration runner、NestJS/Next.js build、Docker images、API/Web integration：成功 run 49495942482。

## CI 證據
- GNLEP DB migration / contract validation：成功  
  https://github.com/ybai6972-netizen/tianwu-awakening-wiki/actions/runs/49481603183
- NestJS + Next.js build、PostgreSQL + Redis + Web/API 整合 smoke test：成功  
  https://github.com/ybai6972-netizen/tianwu-awakening-wiki/actions/runs/49487330414
- 現有小說網站 E2E、Pages 部署及 live smoke test：成功  
  https://github.com/ybai6972-netizen/tianwu-awakening-wiki/actions/runs/49482429412

## P2 — 原文匯入與章節讀取（第一個 TXT 垂直切片已驗證）
- [x] UTF-8 TXT multipart 上傳端點，檔案大小上限 100 MB。
- [x] 原始檔 SHA-256、來源檔登錄與本機持久化目錄。
- [x] 章節標題辨識、來源順序保存、章前內容保留。
- [x] 建立作品、章節、不可變章節版本與正文雜湊。
- [x] 匯入預設 draft，不因匯入成功自動公開。
- [x] Idempotency-Key 相同檔案可重播；相同 key 不同檔案回傳衝突。
- [x] 公開章節清單/正文 API 只讀 published 且 authorized 作品，讀取時重新驗證正文 SHA-256。
- [x] CI 真實上傳兩章測試 TXT，驗證匯入報告、來源檔記錄、章節數、冪等重播、衝突、前言保留、草稿不公開、授權發布後章節讀取與 hash 驗證。

限制：目前僅 UTF-8 TXT；儲存使用本機檔案系統/Compose volume；尚未支援 EPUB/HTML/DOCX、R2/S3、已存在作品的版本更新匯入、正式審核發布 API、Skill package 匯入、完整會員/RBAC。這是可實測的第一條匯入閉環，不是完整匯入平台。

## P3 — 公開書庫與閱讀器（本輪實作，CI 驗收中）

- [x] Next.js 首頁連接公開作品 API，不使用假資料。
- [x] 書庫頁顯示已發布且授權確認的作品。
- [x] 作品詳細頁顯示作品資料及章節目錄。
- [x] 章節閱讀頁讀取完整正文，顯示正文 SHA-256、字數及前後章導覽。
- [x] 缺失作品/章節使用統一 404 頁。
- [x] GET /works?q 以參數化 SQL 搜尋標題、作者、簡介及 slug。
- [x] 書庫搜尋表單與 server-rendered 搜尋結果。
- [x] GitHub Actions 驗證書庫、搜尋、作品頁及閱讀頁完整 SSR 流程（成功 run 49489261221；之後的 UI 細節更新另有 build CI）。

限制：目前是公開讀取前台，沒有會員登入、閱讀進度同步、書籤、百科頁、AI 解析或管理後台；搜尋為 PostgreSQL ILIKE，不是 Meilisearch 或語意搜尋。

## P4 — 正典百科與證據圖譜（本輪實作，CI 驗收中）

- [x] 作品百科列表 API，只公開已發布、授權確認作品中的 accepted 實體。
- [x] 支援實體類型、關鍵字與游標查詢。
- [x] 實體詳細 API：別名、已接受事實、證據區段、章節版本、已接受關係。
- [x] 獨立證據 API 與圖譜鄰接 API。
- [x] Next.js 作品百科列表、類型/關鍵字篩選、實體詳細頁。
- [x] 實體證據可跳轉至原始章節閱讀頁。
- [x] CI 插入 accepted entities/facts/evidence/relations，驗證實體列表、條目、證據、關係圖 API 與 SSR 百科頁（成功 run 49489261221）。

限制：此垂直切片只顯示已人工/流程接受的資料；尚未實作 AI 自動抽取、人工審核工作台、完整知識圖譜視覺化、時間線、伏筆管理或跨作品關係。

## P3/P4 整合驗收證據

- Next.js 首頁、書庫、搜尋、作品詳情、章節閱讀器、百科列表及百科條目：由 CI 真正啟動 API/Web 後進行 HTTP SSR smoke test。
- PostgreSQL 測試資料包含兩個 accepted entities、alias、accepted fact、evidence span 及 accepted relationship；CI 驗證 API 回應與頁面渲染。
- API/Web Production Build、Docker Compose config、API/Web Docker image build 均通過。
- 完整整合 run：49489261221（成功）；後續百科證據 offset/hash、信心值、關係章節定位及 UI 更新：49489550202（成功）。  
  https://github.com/ybai6972-netizen/tianwu-awakening-wiki/actions/runs/49489261221
- 百科證據/關係章節錨點更新：
  https://github.com/ybai6972-netizen/tianwu-awakening-wiki/actions/runs/49489550202

## P5 — 正典事件時間線（已通過端到端 CI）

- [x] 事件來源限於 entity_type=event、canon_status=accepted 的正典事件。
- [x] 事實來源限於 review=accepted；時間順序以 valid_from_chapter_id 或首個證據章節為錨點。
- [x] API 附帶原文 quote、SHA-256、字元偏移及章節連結，採 keyset cursor 分頁。
- [x] Next.js 事件時間線頁，事件可跳轉至百科條目與原文章節。
- [x] CI 建立事件、已接受事實及證據，驗證時間線 API 的事件名稱、章節順序、原文引用，以及 Next.js SSR 頁面呈現（成功 run 49493201914）。

限制：目前顯示的是「正文首次出現/可定位章節順序」，不是故事世界內的絕對時間或角色主觀時間；未有原文證據的推測事件不會自動出現。

## P6 — GitHub-only 靜態平台正式部署（已上線）

- [x] 根目錄 GNLEP 入口頁：作品目錄、百科導覽、系統功能入口及來源完整度警示。
- [x] 全文搜尋使用 `fulltext-index.json` 二元索引，延遲載入候選章節純文字做精確比對；不載入全書 `chapters.json`。
- [x] 17 個百科/解析/稽核路由導覽完成。
- [x] 新增 `site/audit_portal.py` 靜態建置驗收。
- [x] 新增 `site/portal-e2e.cjs`，Playwright Chromium 驗證桌面 1440px、手機 390px、作品目錄、17 個路由與全文搜尋。
- [x] GitHub Pages Configure、artifact upload、deploy 全部成功。
- [x] 正式網址 smoke test：首頁、作品頁、第1章、閱讀器 runtime、PWA manifest/service worker/icon、NEU 120/20、字體及章節稽核全部通過。
- [x] 1,811 章正文來源比對 1,811/1,811，0 筆差異；27,247 個內部引用檢查，0 個損壞連結。
- [x] 全文索引生成：1,811 章節文字檔、322,293 個 bigram keys、全書 4,162,645 字元，SHA-256 = 41959fe5515702b3e798fb2379b47240cddf42275c828b6aaadeb24760e14445。
- [x] 解析進度如實登錄：1,810 個機器候選草案、1 個人工覆核章節、0 個 accepted 章節；ledger parsed_chapters=0，64 個實體候選，13 個待解問題。
- [x] 功能矩陣最終輸出：10 項 pass、9 項 partial、3 項 not_implemented、0 項 fail；未完成項目仍保留真實狀態。

**正式網址：** https://ybai6972-netizen.github.io/tianwu-awakening-wiki/  
**部署及 live smoke test：** https://github.com/ybai6972-netizen/tianwu-awakening-wiki/actions/runs/49502496255

GitHub Pages 只提供靜態網站。Next.js/NestJS/PostgreSQL/Redis 的動態版本仍為本機/CI 開發測試，不得宣稱已在 Pages 執行。

## GitHub-only 部署決策

- [x] 只使用 GitHub Repository、Actions、Pages；不使用 Render。
- [x] Render Blueprint 已移除。
- [x] 靜態入口已部署，原有 1,811 章內容、閱讀器、字體與作品頁保留。
- [x] Actions 每次變更可重新建置、驗收、部署並做公開 URL smoke test。
- [x] Pull Request 事件已納入 Pages build、完整度稽核及 Playwright E2E；PR 不執行正式部署。
- [ ] Branch protection 的強制審核人數/規則與正式回退演練尚未由本次工具操作設定或驗證。

## 尚未完成（不可標示為已上線）
- NestJS 其餘 API、會員登入、Session、RBAC、管理後台。
- EPUB/HTML/DOCX 等其他格式解析、S3/R2 正式物件儲存、既有作品更新版本匯入及正式審核發布流程。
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
目前正式公開的是 GitHub Pages 靜態 GNLEP 入口與第一部作品百科/閱讀器。Next.js/NestJS + PostgreSQL/Redis 是已通過 CI build 與臨時服務整合測試的動態開發骨架，尚未部署為常駐後端。CI 的臨時 PostgreSQL/Redis 在工作結束後即銷毀，不是使用者可持續存取的正式資料庫。

## 下一個工程目標：P7
先處理來源範圍與資料治理，再擴充逐章語義解析：確認第1811–1824章來源、逐項核實缺章/重章與第1875章異常；建立可重複執行的章節解析批次、證據覆核工作流與 Skill 資料包版本管理。未有原文證據的資料不得升級為正典。

## P7 — 逐章考據與人工覆核工作台（已部署並通過 CI）

- [x] 新增靜態逐章考據工作台；每次只載入一章原文，不載入整本正文 JSON。
- [x] 以使用者反白選取原文建立 entity/fact/relation 候選，保存 quote、零起算 Unicode 字元 offset 與來源 SHA-256。
- [x] 匯出 draft/reviewed/accepted/rejected JSON package；accepted 必須填覆核者與時間戳。
- [x] 新增 review package JSON Schema、Python 原文 hash/字數/quote-offset/重複 ID 驗證器與單元測試。
- [x] GitHub Actions 將 review-packages 納入 PR 觸發，執行單元測試、來源驗證及 Playwright 工作台 E2E；PR 不部署。
- [x] 明確禁止瀏覽器保存 GitHub Token、直接寫入 main 或自動把候選轉為正典。

限制：本工作台是維護者考據工具，不是完整會員/RBAC 管理後台；匯出後仍需由維護者透過 PR 提交，人工審查後另行轉入正典資料集。JSON Schema 檔供工具參照，當前 Python 驗證器執行來源與證據規則，尚未導入通用 JSON Schema runtime。

**操作說明：** docs/gnlep/REVIEW_WORKFLOW.md。CI build、6 個 Python 單元測試、Playwright curator E2E、瀏覽器匯出審核包 1 份通過 Python 原文交叉驗證、Pages 部署與 live smoke test 全部成功：run 49507674830。
