# GNLEP 逐章考據與正典審核流程

## 目的與安全邊界

本流程把原文證據、機器/人工候選與已接受正典分開。任何候選內容都不能因為匯出、提交或通過格式驗證而自動變成正典。靜態 GitHub Pages 不保存登入憑證，也不直接寫入 GitHub；瀏覽器工作台只在本機處理目前選取的單章，最後匯出 JSON，由維護者以 Pull Request 提交。

## 操作流程

1. 開啟正式站的逐章考據工作台，選擇作品與章節。工具每次只載入一章純文字，不抓取整本正文 JSON。
2. 選取原文中的精確片段，建立人物/組織/地點/力量/物品等實體候選，或為既有 ID 建立事實與關係。
3. 每筆紀錄必須帶有原文 quote 及字元 start/end。驗證器會再次以原始章節文字核對。
4. 匯出一個 chapter review package。預設狀態為 draft；只有人工覆核者可以在完成檢查後手動設為 reviewed/accepted，並填寫 reviewer 與 ISO 8601 reviewed_at。
5. 將 JSON 放入 review-packages/<work-id>/<chapter-slug>.json，提交 Pull Request。CI 會檢查來源 SHA-256、字數、每段 quote/offset、重複 ID 及 accepted 審核欄位。
6. PR review 完成後才可由維護者另行把接受資料轉入正式 canon 資料集。此驗證器不會把 review package 自動匯入百科或公開正典。

## 目前版本支援

- 單章載入、精確文字選取、證據片段、offset、來源 SHA-256。
- 建立 entity/fact/relation 三種紀錄，匯出 UTF-8 JSON。
- 來源章節 hash 變更會使舊 package 驗證失敗，避免沿用過期 offset；驗證器直接讀取來源 bytes，保留 CRLF/LF 差異並避免雜湊誤判。
- CI 的 Playwright E2E 會實際匯出一份 review package，再由 Python 驗證器對該份 package 重新核對 SHA-256、Unicode 字元數與 quote/offset。
- draft / reviewed / accepted / rejected 狀態；accepted 需要 reviewer 與時間戳。
- 驗證器使用零起算 Unicode 字元 offset（Python 字串索引），不使用 UTF-16 code unit offset。

## 明確不支援

- 不含 GitHub PAT、OAuth token 或其他秘密；不會從公開網站直接寫回 Repository。
- 不會自動接受 AI 猜測、推斷人物關係、時間線或因果。
- 不會自動合併跨章候選，不會直接改動現有百科正典。
- schema 檔供編輯器/外部工具參照；目前額外語義驗證由 Python 驗證器執行，並非完整 JSON Schema validator。

## 檔案

- site/curator.html：瀏覽器逐章考據工作台。
- site/review-package.schema.json：JSON Schema。
- site/validate_review_packages.py：來源/證據驗證器。
- site/test_review_packages.py：單元測試。
- review-packages/：經 PR 提交的審核資料夾。
