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

## Render Blueprint（已提交，尚未建立雲端資源）

Repository 根目錄的 `render.yaml` 是目前正式部署候選設定：
- `gnlep-api`：Docker Web Service，部署前執行 checksum-verified SQL migrations，readiness path 為 `/api/v1/health/ready`。
- `gnlep-web`：Docker Web Service，Next.js standalone runtime，透過 Render 私有網路呼叫 API。
- `gnlep-postgres`：PostgreSQL 16，私有連線 allowlist。
- `gnlep-redis`：Render Key Value（Redis 相容服務）。
- API 掛載持久化磁碟至 `/var/lib/gnlep/storage`，保存匯入的原始檔及章節正文。

### 部署前必要條件
1. 使用者需先連接 Render 帳戶並授權存取此 GitHub Repository。
2. Blueprint 會建立付費運算、資料庫、Key Value 與持久化儲存資源；建立前必須在 Render 預覽並確認當前價格及預算。
3. 初次部署後，必須確認 API/Web URL、TLS、資料庫 migration、Redis readiness、持久化磁碟寫入/重啟保留、TXT 匯入及正文 hash 讀取。
4. 完成備份與還原演練前，不得將資料視為已具備災難復原保護。

### 正式上線判定
只有在 Render Blueprint 成功 provision、API/Web 有穩定公開 HTTPS URL、PostgreSQL/Redis readiness 通過、正式匯入/讀取 smoke test 通過、持久化及備份還原測試通過後，才可把動態平台標記為 deployed。GitHub Actions 的 ephemeral integration CI 不等同正式部署。
