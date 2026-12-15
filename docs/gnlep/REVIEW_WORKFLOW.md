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


## 正典資料發布（新增）

1. 工作台匯出的 review package 先進入 `review-packages/<work-id>/<chapter-slug>.json`，預設為 `draft`。
2. 經人工逐項檢查後，覆核者才可將 package 狀態設為 `accepted`，並填寫自己的 GitHub login 與 ISO 8601 時間。
3. 含 accepted package 的 PR，CI 會透過 GitHub API 讀取該 PR 的最新 review 狀態；每份 accepted package 的 reviewer 必須有一筆目前有效的 APPROVED review，且不得是 PR 作者。最新 review 若改為 CHANGES_REQUESTED 或 DISMISSED，不算通過。
4. CI 再次核對原文 SHA-256、Unicode 字元數、quote/offset，並以 `build_accepted_canon.py` 產生靜態 `accepted-canon.json`。
5. 只有 accepted package 會進入正典索引；draft/reviewed/rejected 不會公開成正典。重複 ID、衝突實體定義、未接受端點的關係及無效來源證據會使建置失敗。
6. 合併至 main 並通過 Pages 部署後，`/canon.html` 提供正典瀏覽、搜尋與類型篩選；每筆資料保留覆核者、時間、章節、引文及字元位置。

此流程仍需 Repository 維護者在 GitHub PR 中執行獨立人工審核。CI 的 review API gate 是資料發布檢查，不等於已啟用 GitHub branch protection。

## 本輪自動驗收紀錄（2026-12-15）

- Pages PR CI run 49520499840：成功。
- 原 review package validator：9/9 tests passed（包含額外欄位、錯誤 enum 型別及 boolean offset 防呆）。
- Accepted canon builder：4/4 tests passed（draft 不發布、accepted 發布與保留 provenance、stale source 阻擋、關係端點必須是同作品已接受實體）。
- PR approval state logic：2/2 tests passed。
- 正典瀏覽器 Playwright：320、360、375、390、414、768、1024、1280、1440px 全通過；使用空資料與合成接受資料驗證空狀態、實體/事實/關係渲染、搜尋、類型篩選、章節證據跳轉、無水平溢位及無 browser errors。
- GNLEP contracts/database validation run 49519594314：成功。
- 本次 CI 看到 accepted package 數量為 0，因此獨立 GitHub APPROVED review API 的正向情境尚未被真實資料觸發；不能把這項整合標成 fully verified。


### Approval freshness rule

GitHub review API 驗證不只檢查 reviewer 的最新狀態為 APPROVED，也要求該 review 的 `commit_id` 等於目前 PR head SHA。若 PR 在核准後又有新 commit，舊核准不會被視為對新內容的核准；必須重新審核目前 head。