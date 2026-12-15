# GNLEP 系統架構（GitHub-only）

## 1. 正式部署拓撲

- Source of truth：Git Repository 中經授權、版本化的小說原文、章節 manifest、百科 JSON、證據索引及關係資料。
- Build/validation：GitHub Actions；負責 schema 驗證、章節切分/索引生成、雜湊核對、靜態頁面產生、連結稽核及 E2E。
- Public frontend：GitHub Pages；只發布 HTML/CSS/JavaScript/JSON/字體/圖片等靜態資產。
- Browser runtime：在讀者瀏覽器執行搜尋、篩選、分頁、閱讀設定、書籤及閱讀進度本機保存。
- Version/rollback：Git commit、Pull Request、review、merge、revert。

## 2. 資料流程

授權來源檔 → Git PR → Actions 檔案與 Schema 驗證 → 章節正規化 → SHA-256/完整性報告 → 靜態 JSON/HTML/搜尋索引生成 → E2E → merge/deploy → Pages smoke test。

AI 解析可在維護者受信任環境離線執行，輸出候選資料包；候選資料須經 schema、證據 quote/offset/hash 驗證與人工審核後，才可合併進公開資料。不得將私密 API Key 或 GitHub PAT 放入 Pages 前端。

## 3. 靜態資料模組

Works、Chapters、Reader、Encyclopedia、Evidence、Relations、Timeline、Search、Import Validation、Skill Package Validation。公開端以版本化 JSON 作為資料接口，建置時可預先生成作品頁、章節頁及百科頁。

## 4. GitHub Pages 的能力邊界

GitHub Pages 不執行伺服器程式或資料庫，故不提供 NestJS API、Next.js SSR、PostgreSQL、Redis/BullMQ、伺服器端會員登入/RBAC、使用者上傳或跨裝置同步。既有 API/DB 程式保留為本機開發與 CI 整合測試用途，不得宣稱已在 Pages 運行。

## 5. 靜態管理與發布治理

1. 維護者透過 PR 提交資料與 Skill 輸出包。
2. Actions 驗證 schema、作品/章節版本、證據偏移、quote、hash、關係端點與授權欄位。
3. 未通過驗證或未經人工審核的候選資料不得進入公開索引。
4. 合併後自動建置部署；Pages 公開 smoke test 通過才標記 deployed。
5. 透過 revert 回退網站/資料版本；保留原文與審核歷史。

## 6. 效能原則

- 章節正文按章分檔，避免首頁載入整本小說。
- 書庫、人物、能力、事件與關係索引按作品/類型分片。
- 搜尋索引採倒排/詞元化靜態 JSON；瀏覽器端分頁與延遲載入。
- 大型資料採版本化 manifest、內容 hash 與增量快取。
- 避免每次互動下載全書全文；只載入當前章節與必要索引。
