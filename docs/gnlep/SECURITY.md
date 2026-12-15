# GNLEP 安全規範

- 所有秘密只存在部署 Secret Manager/環境變數，不提交 Git。
- 密碼使用 Argon2id；Cookie 設 HttpOnly、Secure、SameSite；CSRF token 用於 cookie-based 寫入。
- RBAC 預設拒絕；管理、審核、發布、回滾分權。
- API rate limit、request size limit、schema validation、輸出編碼。
- SQL 使用參數化查詢；防止 XSS、CSRF、SSRF、路徑穿越、ZIP bomb。
- 匯入檔案先隔離、掃描、限制大小及數量；禁止執行上傳內容。
- 物件儲存 private by default；短效 signed URL；公開內容需經授權狀態閘門。
- 原始正文與解析資料分權；審核者不能改原始正文。
- 稽核記錄包含 actor、action、target、request id、時間；不得記錄密碼/token。
- 備份加密、最小權限、定期還原演練。
- 依賴套件掃描、容器掃描、secret scanning、SAST/DAST。
- 任何公開小說正文須確認合法授權；未授權內容不得發布。