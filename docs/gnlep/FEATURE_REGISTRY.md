# GNLEP Feature Registry

此表依目前 GitHub Pages 專案實況登錄，不把靜態頁面或文件當作後端功能已完成。

| ID | 功能 | 目前狀態 | 證據/限制 |
|---|---|---|---|
| F-001 | 公開入口、作品索引 | verified | GitHub Pages；僅一部作品正式登錄 |
| F-002 | 1,811章正文頁 | verified | 來源包逐筆正文比對通過；章號異常另列 |
| F-003 | 沉浸式閱讀器 | verified | Playwright Chromium 手機/桌面互動測試 |
| F-004 | 目錄、書籤、閱讀歷史、進度 | verified | 本機瀏覽器儲存；非雲端同步 |
| F-005 | 閱讀字體/主題/排版 | verified | 現有閱讀器控制及 E2E |
| F-006 | TTS | partial | 瀏覽器 speechSynthesis；裝置語音差異，E2E 模擬 API |
| F-007 | PWA/已讀章節離線 | partial | Service Worker；平台安裝與狀態列行為不保證 |
| F-008 | 全書 TXT 匯出 | verified | 來源包順序匯出並由 E2E 驗證 |
| F-009 | 全文檢索 | partial | 靜態索引精確子字串檢索；非語意搜尋 |
| F-010 | 候選實體索引 | partial | 詞彙候選，不等於經覆核百科 |
| F-011 | 章節片段/證據定位 | partial | 字元偏移索引存在；尚非完整人工覆核證據庫 |
| F-012 | 逐章語義解析 | partial | 自動抽取草案存在；僅已審核章節可列已讀整理 |
| F-013 | 完整正典百科 | not_implemented | 尚無全書完整覆核條目 |
| F-014 | 事件/因果/伏筆/謎團 | not_implemented | 尚無全書驗證資料集 |
| F-015 | 完整知識圖譜 | not_implemented | 同章共現不等於語義關係 |
| F-016 | 第二部作品 E2E | not_implemented | 尚未用第二部作品端到端驗收 |
| F-017 | 會員/登入/RBAC | not_implemented | 靜態站無安全寫入後端 |
| F-018 | PostgreSQL 核心 schema 與連線 | verified | 17 張核心表 migration 在 CI PostgreSQL 16/服務整合環境實際執行；尚無正式持久化環境/正式資料遷移 |
| F-019 | NestJS API 基礎服務 | partial | CI 實際啟動 health/live、health/ready、GET /works、章節清單/正文讀取及管理 TXT 匯入；尚無正式登入/RBAC與完整 API |
| F-020 | Next.js Web 應用骨架 | partial | build 通過；CI 實際啟動頁面並驗證 Web→API 連線；現有公開站仍是 GitHub Pages，尚未切換 |
| F-021 | Skill package Import API | not_implemented | 現有是 TXT 原文匯入端點，不是 Skill 解析包接收/驗證/審核發布 API |
| F-022 | BullMQ 背景任務 | not_implemented | 尚無 Worker/Redis |
| F-023 | Meilisearch 全文搜尋 | not_implemented | 現有為靜態 JSON 索引 |
| F-024 | pgvector 語意搜尋/RAG | not_implemented | 尚無 embedding pipeline |
| F-025 | 雲端閱讀同步 | not_implemented | 目前 localStorage |
| F-026 | 正式管理後台 | not_implemented | 尚無認證管理 API |
| F-027 | 備份還原/災難復原 | not_implemented | 尚無正式 DB 備份驗證 |
| F-028 | 監控/告警 | not_implemented | CI 測試不等於正式服務監控 |
| F-029 | 全站功能驗收矩陣 | partial | 靜態站矩陣 + GNLEP DB/API/Web CI；完整規格仍有多項 not_implemented |
| F-030 | 著作權/授權控制 | partial | API 公開作品/章節讀取要求 status=published 且 license_status=authorized；尚無完整授權審核後台 |

狀態定義：not_implemented、partial、implemented、verified、deployed、blocked。提升狀態需附測試報告及正式環境證據。
| F-031 | UTF-8 TXT 原始檔匯入 v1 | partial | CI 實際 multipart 上傳、SHA-256、來源檔登錄、章節切分/寫入、冪等重播與不同檔衝突；只支援 TXT 且匯入後預設 draft |
| F-032 | 章節清單與正文讀取 API | partial | CI 先匯入、測試發布後讀取章節清單及正文，並在 API 讀取時重新核對 SHA-256；目前本機檔案儲存，不是正式物件儲存 |
| F-033 | Next.js 書庫、作品頁、章節閱讀器 | partial | /works、/works/:slug、/works/:slug/read/:sourceOrder；CI 49489261221 通過 SSR 書庫、作品、正文路由；含游標分頁；尚未正式部署 |
| F-034 | 公開作品基本搜尋 | partial | GET /works?q 使用參數化 PostgreSQL ILIKE 搜尋標題、作者、簡介、slug；前端書庫提供搜尋表單及游標分頁；CI 49489261221 通過 API 與 SSR 搜尋；尚非 Meilisearch/語意搜尋 |
| F-035 | 正典實體百科 API | partial | GET /works/:slug/entities 與 entity detail；僅公開 canon_status=accepted 的實體，facts 只取 review=accepted；CI 49489261221 通過列表、別名、事實、關係 API |
| F-036 | 原文證據與關係圖 API | partial | entity detail 回傳證據章節/版本/offset/quote/hash；另有 evidence 與 graph neighbors 端點；CI 49489261221 通過 evidence/graph API；CI 49489550202 通過關係起訖章節定位 |
| F-037 | 正典百科前端 | partial | 作品百科索引、類型/關鍵字篩選、實體條目、事實信心值、證據 offset/hash、原文章節跳轉及關係章節連結；CI 49489261221 通過 SSR 百科頁，CI 49489550202 通過證據 offset/hash 與關係章節定位顯示；尚未正式部署 |
| F-038 | 正典事件時間線 API/前端 | verified | GET /works/:slug/timeline 以 accepted event entities/facts、valid_from_chapter_id 或 evidence chapter 排序，附 quote/hash/offset 並支援 keyset cursor；Next.js 時間線頁含百科/原文跳轉；CI 49493201914 通過 API 資料、章節順序、原文 quote 及 SSR 頁面驗證；動態 API 尚未部署為 Pages 後端 |
| F-039 | Render Blueprint | superseded | 使用者決定只使用 GitHub；`render.yaml` 已刪除，不建立 Render 資源。 |
| F-040 | PostgreSQL migration runner | verified | `apps/api/scripts/migrate.cjs` 具 advisory lock、SHA-256 checksum、版本登錄及重複執行保護；CI 49495942482 連續執行兩次、確認兩筆 migration 版本且通過 API/Web 整合測試與 Docker image build |
| F-041 | GitHub-only 靜態部署轉型 | deployed | Repository + Actions + Pages 已正式發布；Pages 部署及公開 URL smoke test 成功 run 49502496255。僅靜態前台部署，動態 API/DB 不在 Pages 執行。 |

| F-042 | GNLEP 靜態入口與功能導覽 | deployed | `site/portal.html` 已正式部署；作品目錄、17 個百科/解析/稽核路由及桌面/手機導覽通過 Playwright；live smoke test run 49502496255。部分路由是待資料解析的工作台/規格頁，不代表全書內容已完成。 |
| F-043 | 入口全文搜尋效能 | deployed | `fulltext-index.json` 二元索引定位候選章節，最多掃描每部作品 250 章，最多 8 個併發延遲讀取 `chapter-text/<slug>.txt` 並做 NFKC 精確比對；不下載整本 `chapters.json`。桌面/手機搜尋 E2E 及 live Pages smoke test 通過 run 49502496255；250 候選上限代表極高頻詞需縮小關鍵字。 |


| F-044 | Pull Request 預發布驗收 | implemented | .github/workflows/pages.yml 已加入 pull_request 觸發；build、章節稽核、連結檢查與 Playwright E2E 執行於 PR，deploy job 限制 main push/手動主分支；尚未建立實際測試 PR，也未設定 branch protection 強制審核 |

| F-045 | 逐章考據工作台與證據審核包 | deployed | `/curator.html` 已發布；單章載入、證據選取、候選建立、accepted 欄位防呆及 JSON 匯出通過 Playwright；9 個 Python 單元測試通過（最新 run 49520499840）；正式站 curator HTML/schema/curator-E2E-report 與 feature-audit smoke test 通過 run 49507674830。瀏覽器實際匯出的 1 份審核包另由 Python 驗證器完成來源 SHA-256、字元數及 quote/offset 交叉驗證；6 個 Python 單元測試通過。匯出仍需 PR 提交，不會自動發布正典。 |


| F-046 | Accepted canon 靜態索引建置 | tested | `site/build_accepted_canon.py` 僅將通過原文雜湊/引文驗證的 accepted review packages 彙整成逐作品 `accepted-canon.json`；draft/reviewed/rejected 不發布；重複 ID、實體定義衝突、無效關係端點會阻止建置。4 個單元測試通過，Pages PR CI run 49522216455 建置成功；目前來源中 accepted packages=0，真實資料發布仍待人工審核資料。 |
| F-047 | Accepted package 獨立 PR 審核閘門 | implemented | `site/check_accepted_package_approval.py` 讀取 GitHub PR 最新 review，要求 package reviewer 有非 PR 作者的有效 APPROVED review；latest review wins。4 個邏輯單元測試通過，包含 latest-review-wins 與只接受目前 PR head SHA 的 approval；Actions 的 no-accepted-package 分支通過 run 49522216455。尚未以真實 accepted package + APPROVED review 做端到端驗收。 |
| F-048 | 正典資料庫瀏覽介面 | tested | `site/canon.html` 支援作品選擇、全文字串篩選、實體/事實/關係分類、來源證據與章節跳轉；320/360/375/390/414/768/1024/1280/1440px Playwright E2E（空狀態、正典資料渲染、類型/文字篩選、證據跳轉及無水平溢位）通過最新 PR CI run 49522216455。當前資料為 0 accepted，空狀態已驗證；含真實條目的頁面仍待資料提交。 |


| F-049 | 原始 TXT 匯入包完整性驗證 | implemented | `site/import.html` 匯出包含原始位元組 Base64、原始 SHA-256、章節 SHA-256、UTF-8 字元數及來源 byte offsets；`site/validate_source_imports.py` 驗證原始位元組雜湊、章節正文/標題與來源區段完整覆蓋。8 個單元測試涵蓋 CRLF、BOM、雜湊竄改、正文竄改、offset 缺口、UTF-8 字元邊界、章節數錯誤及非法 UTF-8；CI 同時驗證瀏覽器實際匯出的 E2E fixture。資料仍需人工審核及授權確認，不自動公開。 |


| F-050 | 單一網站多作品建置與資料隔離 | partial | GitHub Actions 已對所有額外作品目錄執行閱讀器增強、章節稽核、來源帳本、章節候選、全文搜尋及 NEU 契約建置；閱讀器標題讀取各作品 meta，人工覆核章節資料依 work_id 分隔；`validate_novel_catalog.py` 驗證目錄中每部作品的 HTML、章節文字、全文索引、分析帳本及正典索引。5 個測試包含雙作品隔離。當前正式目錄仍只有《天物覺醒》一部作品，第二部真實作品尚未完成整體 E2E。 |
