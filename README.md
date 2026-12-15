# 小說解析百科 GNLEP

此 Repository 同時保留目前正式公開的小說百科閱讀站，以及正在逐階段建置的 GNLEP 完整平台。

## 目前正式公開閱讀站
https://ybai6972-netizen.github.io/tianwu-awakening-wiki/

## GNLEP 3.0 工程文件
- [總規格 MASTER_SPEC](docs/gnlep/MASTER_SPEC.md)
- [系統架構 ARCHITECTURE](docs/gnlep/ARCHITECTURE.md)
- [資料庫 ERD](docs/gnlep/DATABASE_ERD.md)
- [API 契約](docs/gnlep/API_SPEC.md)
- [功能驗收登錄表](docs/gnlep/FEATURE_REGISTRY.md)
- [驗收測試計畫](docs/gnlep/ACCEPTANCE_TESTS.md)
- [Skill 資料包 Schema](docs/gnlep/SKILL_SCHEMA.md)
- [開發階段狀態與 CI 證據](docs/gnlep/PHASE_STATUS.md)

## 本機開發
1. 安裝 Node.js 22+ 與 Docker Compose。
2. 複製 .env.example 為 .env，僅使用本機測試密碼。
3. 啟動依賴：docker compose up -d postgres redis meilisearch。
4. 套用資料庫 migration：`npm run migrate`（先設定 `DATABASE_URL`，並確保 PostgreSQL 已啟動）。
5. 安裝工作區依賴：npm install。
6. 啟動 API：npm run start:dev --workspace @gnlep/api。
7. 啟動 Web：npm run dev --workspace @gnlep/web。

## 新版動態平台目前可用路由（開發環境）

- `/`：平台首頁與即時 API 狀態。
- `/works`：公開作品書庫，支援名稱/作者/簡介搜尋與游標分頁。
- `/works/:slug`：作品資訊與章節目錄。
- `/works/:slug/read/:sourceOrder`：正文閱讀、雜湊顯示與前後章導覽。
- `/works/:slug/encyclopedia`：已審核正典實體列表，支援類型/關鍵字篩選。
- `/works/:slug/encyclopedia/:entitySlug`：人物/能力等條目、已接受事實、原文證據及關聯實體。
- `/works/:slug/timeline`：依正文首次可追溯章節排序的正典事件時間線。

公開百科只顯示 `canon_status=accepted` 的實體與 `review=accepted` 的事實/關係；公開作品與章節仍須同時符合 `status=published`、`license_status=authorized`。TXT 匯入預設為 draft，不會自動公開。

### 目前動態 API

- `GET /api/v1/works?q=&limit=&cursor=`：公開作品書目及基本搜尋。
- `GET /api/v1/works/:slug/chapters`、`GET /api/v1/works/:slug/chapters/:sourceOrder/content`：章節目錄及 SHA-256 驗證正文。
- `GET /api/v1/works/:slug/entities`、`GET /api/v1/works/:slug/entities/:entitySlug`：正典百科。
- `GET /api/v1/entities/:entityId/evidence`、`GET /api/v1/graph/neighbors/:entityId`：原文證據與關係鄰接資料。
- `GET /api/v1/works/:slug/timeline`：帶章節錨點、證據 quote/hash/offset 的事件時間線。
- `POST /api/v1/admin/imports`：UTF-8 TXT multipart 匯入，需 `x-gnlep-admin-token` 與 `Idempotency-Key`。

## 雲端部署準備（Render）\n\nRepository 根目錄已加入 `render.yaml`，定義 API、Web、PostgreSQL、Redis 相容 Key Value、API 持久化磁碟、部署前 migration 與健康檢查。要建立雲端服務，需在 Render 帳戶連接此 GitHub Repository，從 Blueprint 建立服務並確認資源方案。這些資源可能產生持續費用；目前尚未 provision，不能把 Blueprint 當作已上線。\n\n## 重要狀態說明
GitHub Pages 是目前仍在使用的正式公開閱讀站。Next.js/NestJS、PostgreSQL migration 與 Docker images 已通過 CI 建置及暫存服務整合測試，但尚未部署為正式雲端服務。尚未完成的功能請以 FEATURE_REGISTRY 和 PHASE_STATUS 為準；不會把設計文件或靜態展示當成正式運作功能。

## 舊站部署
現有公開閱讀站仍由 .github/workflows/pages.yml 發布到 GitHub Pages。此流程獨立於 GNLEP 新平台的開發/測試流程。
