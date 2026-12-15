# GNLEP 部署與環境策略

## 環境
- local：Docker Compose；開發資料與秘密使用 .env.local（不提交）。
- staging：獨立 DB、Redis、物件儲存 bucket、搜尋索引。
- production：獨立秘密、加密備份、監控、告警及回滾程序。

## 目前狀態
現有公開站仍由 GitHub Actions 部署 GitHub Pages。這個流程繼續作為 legacy/static frontend 發布，不代表 GNLEP API/DB/Worker 已部署。

## 上線門檻
1. migrations 可在空 DB 正常執行。
2. API readiness 連接 DB/Redis 成功。
3. Worker 可消費測試任務。
4. 上傳、匯入、讀取、回滾整合測試通過。
5. staging 完成資料匯入及正文 hash 比對。
6. 備份還原成功。
7. HTTPS、CORS、cookie、rate limit、RBAC 設定完成。
8. smoke tests、監控及告警有效。
9. 有回滾版本與資料遷移方案。
10. 作品授權狀態符合公開要求。