# 小說解析百科 GNLEP

GNLEP 已採用 **GitHub-only** 方式發布公開靜態平台：GitHub Repository 保存程式與資料，GitHub Actions 建置、驗收及部署，GitHub Pages 對外提供網站。不使用 Render 或其他雲端主機帳戶。

## 正式公開網站

**GNLEP 小說解析百科：** https://ybai6972-netizen.github.io/tianwu-awakening-wiki/

- 首頁：作品書庫、全文搜尋、百科分類與系統功能導覽。
- 第一部作品：天物覺醒：我能刻印一切。
- 作品百科：人物/組織/地點/力量候選索引、世界觀/物品/事件/時間線/伏筆/謎團/圖譜、逐章解析、完整度稽核、NEU 模組註冊表。
- 章節閱讀：目前保留 1,811 個章節頁、原文、閱讀器、字體、書籤、閱讀歷史、閱讀進度與 TXT 匯出。
- 搜尋：NFKC 正規化 + 字元二元索引定位候選，再延遲載入單章純文字做精確子字串驗證；入口不會一次下載整本 chapters.json。
- 逐章考據工作台：https://ybai6972-netizen.github.io/tianwu-awakening-wiki/curator.html；一次載入一章、選取原文證據、建立實體/事實/關係候選，匯出帶有 SHA-256 與字元 offset 的審核 JSON；不會直接寫入 GitHub 或自動發布正典。
- TXT 匯入工作台：https://ybai6972-netizen.github.io/tianwu-awakening-wiki/import.html；在瀏覽器本機解析 UTF-8 TXT、切分章節、計算原檔與逐章 SHA-256，匯出版本化 JSON；檔案不會自動上傳，必須經 GitHub PR 驗證與審核後才可納入正式資料。
- 原始 TXT 匯入包驗證：匯出包包含原始位元組 Base64、來源 SHA-256、逐章 SHA-256 與來源 byte offsets；GitHub Actions 使用 `site/validate_source_imports.py` 驗證來源完整性及章節正文對應，不會因為雜湊通過就自動公開。 章節正文不在 JSON 內重複保存，而由驗證器根據來源 byte offsets 還原核對；單檔上限 60 MiB，避免匯出超過 GitHub 單檔限制。公開 Repository 僅能提交已取得公開授權的全文。

## 最新部署驗收

- GitHub Actions Pages 部署與公開 URL smoke test：成功 run 49507674830。
- Playwright Chromium：桌面 1440px、手機 390px；作品目錄、17 個百科/解析路由、全文搜尋、閱讀器及逐章考據工作台 E2E 均通過；瀏覽器匯出的審核包再由 Python 驗證器核對來源 hash、字數及原文 offset。
- 1,811 個章節頁與 1,811 筆來源正文比較：0 筆正文差異、0 項結構錯誤。
- 內部連結：27,247 個引用檢查、0 個損壞連結。
- 功能矩陣最新結果：11 項通過、9 項部分通過、3 項未實作、0 項失敗。
- NEU 註冊表：120 個主模組、20 個跨系統引擎；契約完整不代表每個模組都已在小說全文實際執行。

**部署與測試紀錄：** https://github.com/ybai6972-netizen/tianwu-awakening-wiki/actions/runs/49507674830

- 正典資料庫：https://ybai6972-netizen.github.io/tianwu-awakening-wiki/canon.html；只顯示經來源證據驗證、人工接受並通過獨立 GitHub PR APPROVED review 的資料。

## 來源完整度限制

目前來源包有 1,811 個章節單位，但仍有缺章、重複章號與非正常章序：
- 缺失章號：667、1565、1675、1753。
- 重複章號：232、283、332、1573、1655。
- 使用者指定的第 1811–1824 章不在目前來源包。
- 原檔另有第 1875 章的非正常章序標題，需回到來源確認。

目前 1,811 筆來源正文比較全部通過，不代表來源包以外的章節已取得。網站會保留異常紀錄，不擅自補寫或合併正文。

## 最新正典發布流程 CI（2026-12-15）

- Draft PR #2： https://github.com/ybai6972-netizen/tianwu-awakening-wiki/pull/2
- Pages PR build：成功 run 49522216455。
- GNLEP contracts/database validation：成功 run 49522216424。
- Review package validator：9 tests passed；accepted canon builder：4 tests passed；PR approval logic：4 tests passed，且審核必須針對目前 PR head SHA。
- 正典頁 Playwright：320 / 360 / 375 / 390 / 414 / 768 / 1024 / 1280 / 1440px 全部通過；同時使用合成測試資料驗證實體/事實/關係渲染、搜尋、類型篩選與證據章節連結。
- 目前 accepted packages / entities / facts / relations 均為 0；空狀態正確，不代表全書正典解析已完成。
- PR 仍為 Draft，未合併；新正典瀏覽器與發布流程尚未部署到正式 Pages 網址。

## 正典資料發布流程\n\nReview package 經 PR 提交；CI 重新驗證來源 hash、Unicode 字元 offset 與引文，並要求 package reviewer 對應一筆目前有效、非 PR 作者的 APPROVED review。只有 accepted package 會被建置為公開 `accepted-canon.json`；其餘狀態不會成為正典。正典瀏覽器提供搜尋、類型篩選與原文章節證據跳轉。\n\n## 逐章語義解析真實進度

- 章節來源單位：1,811；機器候選草案：1,810；人工覆核章節：1；已接受正典章節：0。
- 目前沒有任何章節可宣稱已完成全書語義解析；64 個實體詞彙仍是候選索引，不是完整正典百科。
- 120 個 NEU 主模組與 20 個跨系統引擎的契約已登錄，但只有 10 個 runtime 模組通過實測、7 個部分實作、103 個待實作。
- 最新自動功能矩陣：11 pass、9 partial、3 not_implemented、0 fail。這代表已實作項目通過檢查，不代表全套小說解析功能完成。

## GNLEP 3.0 工程文件

- [總規格 MASTER_SPEC](docs/gnlep/MASTER_SPEC.md)
- [系統架構 ARCHITECTURE](docs/gnlep/ARCHITECTURE.md)
- [資料庫 ERD](docs/gnlep/DATABASE_ERD.md)
- [API 契約](docs/gnlep/API_SPEC.md)
- [功能驗收登錄表](docs/gnlep/FEATURE_REGISTRY.md)
- [驗收測試計畫](docs/gnlep/ACCEPTANCE_TESTS.md)
- [Skill 資料包 Schema](docs/gnlep/SKILL_SCHEMA.md)
- [開發階段狀態與 CI 證據](docs/gnlep/PHASE_STATUS.md)
- [GitHub-only 部署策略](docs/gnlep/DEPLOYMENT.md)
- [貢獻與資料發布流程](docs/gnlep/CONTRIBUTING.md)
- [逐章考據與正典審核流程](docs/gnlep/REVIEW_WORKFLOW.md)

## 本機動態 API/Web 開發環境（不是 Pages 生產環境）

Next.js/NestJS、PostgreSQL、Redis 與 Docker Compose 仍保留作為本機開發及 CI 整合測試骨架。已驗證的開發路由包括：
- `/`：API 狀態與平台首頁。
- `/works`：公開作品書庫、基本搜尋與游標分頁。
- `/works/:slug`：作品資訊及章節目錄。
- `/works/:slug/read/:sourceOrder`：正文、SHA-256、前後章導覽。
- `/works/:slug/encyclopedia`、`/works/:slug/encyclopedia/:entitySlug`：已接受正典資料與原文證據。
- `/works/:slug/timeline`：已接受事件的章節錨點時間線。

TXT 匯入 API 預設建立 draft，需授權與發布流程才會公開。以上動態 API/Web 尚未部署到 GitHub Pages；Pages 不會執行伺服器、資料庫、會員登入、RBAC、使用者上傳或常駐 Worker。

## GitHub-only 部署流程

1. 維護者提交經授權的來源/資料與程式碼。
2. GitHub Actions 執行章節完整度、SHA-256、Schema、連結及瀏覽器驗收。
3. 建置靜態作品頁、章節頁、搜尋索引、百科/證據資料與離線資產。
4. Pull Request 會先跑完整建置與桌面/手機 E2E，不會直接部署；合併 main 後才部署 GitHub Pages，並對正式 URL 執行 smoke test。
5. 透過 Git commit/revert 保留版本與回退能力。

## 尚未完成的能力

完整全書語義解析、全量人工覆核正典百科、完整因果/伏筆/謎團資料集、語義知識圖譜、Skill ZIP 匯入與版本回滾、EPUB/HTML/DOCX 匯入、正式管理工作台、會員/RBAC、跨裝置同步、第二部作品端到端驗收仍未完成。狀態以 FEATURE_REGISTRY 為準，不會把介面入口或模組規格標成已完成。

## 單一網站整合決策（2026-12-15）

本專案只保留一個正式網站及一個公開入口：GitHub Pages。早期 Next.js/NestJS/PostgreSQL/Redis 原型不再獨立部署；其已實作的匯入、版本、查詢與健康檢查能力，逐項轉換為同站、符合 GitHub Pages 限制的免費實作。原型不代表其所有 API/資料庫功能已經移植完成。

- [單一網站整合規格](docs/gnlep/SINGLE_SITE_INTEGRATION.md)
- 多作品建置：GitHub Actions 會逐一建置作品目錄中的章節閱讀器、來源稽核、資料帳本、全文索引及正典索引，並驗證作品間資料隔離；合成第二部作品的完整建置 pipeline 已通過 CI；目前實際登錄作品仍只有《天物覺醒》，第二部真實作品尚待匯入。
- 公開閱讀、百科、考據工作台與正典瀏覽器全部使用同一個網域。
- 保留原有 1,811 個章節頁面及來源，不建立第二個公開網站。
- GitHub Repository、Actions、Pages 為正式免費技術基線；不新增付費服務或付費外掛。
- Pages 不支援常駐 API、PostgreSQL、Redis、伺服器端登入/RBAC。無法原生提供的功能會標示限制，並以 Git 版本、PR 審核及靜態資料建置替代，不使用假登入或假同步。
- TXT 匯入/章節切分/來源 hash/版本快照等動態原型能力仍列為移植待驗收項目；完成前不得宣稱已在正式網站可用。
