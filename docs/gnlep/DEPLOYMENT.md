# GNLEP 部署與環境策略

## 唯一正式託管平台：GitHub

使用 GitHub Repository、GitHub Actions 與 GitHub Pages，不使用 Render，也不要求連接其他雲端主機帳戶。

- Repository：保存網站原始碼、經授權的小說資料、版本化 JSON 索引與建置腳本。
- GitHub Actions：執行資料完整性檢查、靜態網站建置、連結/章節驗收及 Pages 部署。
- GitHub Pages：只發布靜態 HTML、CSS、JavaScript、JSON、字體與圖片。
- Git 歷史：保留資料與網站版本；透過 commit/revert 回復靜態內容版本。

## GitHub Pages 的硬性能力邊界

GitHub Pages 是靜態託管，不會執行 NestJS API、Next.js SSR server、PostgreSQL、Redis、BullMQ Worker，也不提供安全的伺服器端秘密、會員登入或持久化上傳 API。

因此：
1. 現有 Next.js/NestJS + PostgreSQL/Redis 是開發與 CI 整合測試骨架，不等於可直接部署到 Pages 的應用。
2. 要在 GitHub-only 條件下公開新版 GNLEP，必須把公開前台改成靜態輸出，並在 Actions 建置時產生 JSON/HTML 搜尋索引、作品頁、章節頁、百科條目、證據與時間線頁。
3. 寫入型管理流程改成「本機/受信任維護者提交資料檔或解析包 → Pull Request → Actions schema/引用/雜湊驗證 → 人工審核 → merge → Pages 發布」。
4. 不得把管理 token 放入前端，也不得在公開 JavaScript 中放置 GitHub PAT。
5. GitHub Pages 方案不支援真正會員帳密、私密資料、伺服器端 RBAC、使用者上傳、雲端閱讀進度同步、常駐背景任務及即時 DB 查詢。
6. 需要動態服務的能力維持 not_implemented/blocked，直到有符合「只用 GitHub」限制的安全可行實作；不可用靜態畫面冒充。

## 靜態平台發布流程

1. 維護者將已授權來源與資料包提交到指定資料目錄。
2. GitHub Actions 驗證檔案格式、章節數、章節順序、重複 ID、引用位置、SHA-256、內部連結與資料 Schema。
3. 建置腳本生成作品目錄、章節正文頁、百科頁、時間線、搜尋 JSON、關聯索引及離線資產。
4. 執行單元測試、完整性稽核與瀏覽器 E2E。
5. 所有檢查通過後才部署 GitHub Pages。
6. 發布後執行公開網址 smoke test；失敗時回退到上一個已知良好 commit。

## 上線驗收門檻

- [ ] 新版靜態 GNLEP 前台可由 Pages 正常載入。
- [ ] 原有公開站與 1,811 章內容、字體、閱讀器及網址不被破壞。
- [ ] 作品/章節/百科/證據/時間線靜態資料全部通過 Schema 與 hash 驗證。
- [ ] 搜尋、分頁、章節導覽、跨頁連結及手機/桌面互動 E2E 通過。
- [ ] Actions 部署後以實際公開 URL 驗收，而非只看 build 成功。
- [ ] PR 驗證、人工審核、發布與回退流程可重複執行。
- [ ] 任何需要伺服器的功能均明確標示限制，不得標示已完成。

## 當前狀態

現有 GitHub Pages 網站仍是正式公開閱讀站。GNLEP 動態 Next.js/NestJS/PostgreSQL/Redis 版本只完成部分 build 與 CI 暫存整合測試，尚未改造成 Pages 可部署的靜態輸出，也尚未部署成新版公開平台。GitHub Actions 的臨時服務在工作結束後即銷毀，不是正式資料庫。
