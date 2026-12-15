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
4. 套用資料庫 migration：docker compose exec -T postgres psql -U gnlep -d gnlep < backend/db/migrations/0001_core.sql。
5. 安裝工作區依賴：npm install。
6. 啟動 API：npm run start:dev --workspace @gnlep/api。
7. 啟動 Web：npm run dev --workspace @gnlep/web。

## 重要狀態說明
GitHub Pages 是目前仍在使用的正式公開閱讀站。Next.js/NestJS、PostgreSQL migration 與 Docker images 已通過 CI 建置及暫存服務整合測試，但尚未部署為正式雲端服務。尚未完成的功能請以 FEATURE_REGISTRY 和 PHASE_STATUS 為準；不會把設計文件或靜態展示當成正式運作功能。

## 舊站部署
現有公開閱讀站仍由 .github/workflows/pages.yml 發布到 GitHub Pages。此流程獨立於 GNLEP 新平台的開發/測試流程。
