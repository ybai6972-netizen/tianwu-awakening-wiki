# GNLEP 部署與環境策略

## 正式公開環境：GitHub Pages（已部署）

**網站網址：** https://ybai6972-netizen.github.io/tianwu-awakening-wiki/  
**Repository：** https://github.com/ybai6972-netizen/tianwu-awakening-wiki  
**成功部署與公開 smoke test：** https://github.com/ybai6972-netizen/tianwu-awakening-wiki/actions/runs/49502496255

只使用 GitHub Repository、GitHub Actions 與 GitHub Pages；不使用 Render，也不需要連接其他雲端託管帳戶。

- Repository：保存網站原始碼、經授權的小說來源、JSON 索引、資料與建置腳本。
- GitHub Actions：執行來源/章節完整度、SHA-256、Schema、連結、靜態頁面及瀏覽器 E2E 驗收。
- GitHub Pages：發布靜態 HTML、CSS、JavaScript、JSON、字體及圖片。
- Git 歷史：保存網站與資料版本，可透過 revert 回復上一個已知良好版本。

## 已上線內容與驗收

- GNLEP 入口頁：作品目錄、全文搜尋、百科分類、解析/稽核導覽及來源狀態說明。
- 第一部作品「天物覺醒：我能刻印一切」及 1,811 個章節頁。
- 閱讀器、字體、目錄、書籤、閱讀歷史、閱讀進度、PWA 資產與 TXT 匯出。
- 百科候選索引、章節分析草案、來源/章節/實體/checkpoint 帳本、NEU 模組契約、完整度稽核及功能矩陣。
- 全文搜尋採 NFKC + 字元二元索引，最多檢查每部作品 250 個候選章節，並以最多 8 個併發請求延遲載入章節純文字做精確比對。
- Playwright Chromium 桌面 1440px、手機 390px E2E 通過；首頁、作品頁、第1章、閱讀器、PWA、字體、模組清單及章節稽核 live smoke test 通過。
- 1,811 筆來源正文逐筆比對 1,811/1,811，0 筆差異；27,247 個內部引用檢查，0 個損壞連結。
- 全文索引：1,811 個章節純文字檔、322,293 個 bigram keys、全書 4,162,645 字元。
- 語義解析狀態：1,810 個機器候選草案、1 個人工覆核章節、0 個 accepted 章節；尚未完成全書語義解析。

## GitHub Pages 的硬性能力邊界

GitHub Pages 是靜態託管，不會執行 NestJS API、Next.js SSR server、PostgreSQL、Redis、BullMQ Worker，也不提供安全的伺服器端秘密、會員登入或持久化上傳 API。

因此：
1. 公開前台以靜態 HTML/JavaScript/JSON 運作；Actions 在部署前產生作品/章節/搜尋/百科資料。
2. 寫入型資料流程採「維護者提交資料包 → Pull Request → Actions schema/引用/雜湊驗證 → 人工審核 → merge → Pages 發布」。
3. 不得把管理 token 或 GitHub PAT 放入前端。
4. Pages 不支援真正會員帳密、私密資料、伺服器端 RBAC、使用者上傳、跨裝置閱讀同步、常駐背景任務及即時 DB 查詢。
5. Next.js/NestJS + PostgreSQL/Redis 動態版本目前僅在本機/CI 整合測試，不得標示為 Pages 生產後端。

## Pull Request 預發布驗收

- pull_request 會觸發同一套靜態建置、章節/正文比對、Schema/連結稽核與桌面/手機 Playwright E2E。
- PR workflow 只執行 build/test，不執行 GitHub Pages deploy。
- 只有 main 分支更新才執行正式部署與 live URL smoke test。
- Branch protection 與強制人工審核規則仍需在 Repository Settings 另行設定；目前不能把 CI 通過視為已完成人工審核。

## 靜態平台發布流程

1. 維護者將已授權來源與資料包提交至 Repository。
2. GitHub Actions 驗證檔案格式、章節數/順序、重複 ID、證據引用、SHA-256、內部連結及資料 Schema。
3. 建置腳本生成作品目錄、章節正文頁、百科/證據/時間線索引、全文搜尋索引及離線資產。
4. 執行單元測試、完整性稽核與桌面/手機 Playwright E2E。
5. 全部檢查通過後部署 GitHub Pages。
6. 部署後對正式 URL 執行 smoke test；失敗時保留前一版本並透過 Git revert 回退。

## 尚未完成的部署與產品能力

- PR 強制審核規則、資料包 Schema 閘門及正式回退演練。
- 全書語義解析、人工覆核正典百科、完整事件因果/伏筆/謎團資料集與語義知識圖譜。
- Skill ZIP 安全匯入、版本管理、staging、發布與回滾。
- EPUB/HTML/DOCX 匯入、正式管理工作台、會員/RBAC、跨裝置同步。
- 第二部小說資料隔離與端到端驗收。
- 第1811–1824章來源確認、缺章/重章/第1875章章序異常處理。
