# GNLEP 貢獻與資料發布流程

## 平台限制

正式網站只使用 GitHub Repository、GitHub Actions 與 GitHub Pages。Pages 是靜態託管，不提供伺服器端上傳、會員登入、RBAC 或資料庫寫入。所有公開變更均透過 Git commit / Pull Request 管理。

## 程式碼與資料變更

1. 從 main 建立獨立分支。
2. 修改網站程式、已授權的作品包或經覆核的解析資料。
3. 建立 Pull Request，填寫 .github/PULL_REQUEST_TEMPLATE.md。
4. Pull Request 會觸發 Pages build、資料/章節稽核、連結檢查及 Playwright 桌面/手機 E2E；PR 不會部署正式網站。
5. 檢查通過並完成人工審核後，才合併 main。
6. main 更新會重新建置、部署 GitHub Pages，並對正式 URL 執行 smoke test。
7. 發布異常時，以 Git revert 回退到上一個已知良好 commit。

## 小說原文與授權

- Repository 可能是公開的；只有在擁有明確公開散布權時，才可提交完整小說正文、封面、圖片、字體或其他素材。
- 不得將私人來源、未授權全文或存取憑證提交到公開分支。
- 來源包需保留原始檔與 SHA-256，並明確記錄來源版本、章節單位、標題、缺章、重章及章序異常。
- 不可為了讓章號連續而自行補寫、重排或合併正文。

## 正典資料與證據

- 原文命中、模型抽取草案、人工推論、假說、未知及已接受正典必須分開保存。
- 每項正典主張必須能回到作品、章節版本、正文 quote、offset 及 hash。
- 同章共現不能自動升格為人物關係、勢力隸屬或因果關係。
- 伏筆回收、世界內時間與敘事揭露時間需分開記錄。
- 無法驗證的資料標記為待確認，不得偽裝成已完成。

## 逐章考據資料提交

- 使用正式站的 /curator.html 工作台載入單章原文並建立證據紀錄。
- 將匯出的 JSON 放入 review-packages/<work-id>/，不可直接把 draft 當作正典。
- CI 會以目前來源章節重新計算 SHA-256、字數及 quote/offset；來源變動後必須重新考據。
- 詳細操作、欄位與審核狀態請見 REVIEW_WORKFLOW.md。

## 目前尚未提供的能力

目前尚無安全的網站端使用者上傳/登入/RBAC、Skill ZIP 自助匯入與回滾、完整人工審核後台及跨裝置同步。請勿在前端放置 GitHub PAT 或任何管理 Token；資料更新請走受信任維護者的 PR 流程。
