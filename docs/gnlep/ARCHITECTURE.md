# GNLEP 系統架構

## 1. 部署拓撲
- Web：Next.js / React / TypeScript；公開閱讀頁可 ISR/SSR，互動元件局部 client-side。
- API：NestJS 模組化單體；REST + OpenAPI，所有寫入需認證與 RBAC。
- DB：PostgreSQL；JSONB 僅用於可演進的解析 payload，不取代關鍵關聯欄位。
- Queue：Redis + BullMQ；解析與索引工作由獨立 Worker 執行。
- Object Storage：S3 相容儲存（正式可用 Cloudflare R2）；保存原始檔、匯出、封面及解析封存。
- Search：PostgreSQL FTS 作為基線；Meilisearch 做全文搜尋；pgvector 做語意檢索。
- Edge：CDN/WAF；公開靜態資產與可快取 GET。
- Observability：OpenTelemetry、Sentry、Prometheus/Grafana 或等效服務。

## 2. 資料流
來源檔案 → 暫存區 → 格式解析 → 章節正規化 → 雜湊/完整性報告 → 原文版本保存 → 解析工作佇列 → Skill 輸出驗證 → 候選事實/證據 → 人工覆核 → 正典發布 → outbox 事件 → 搜尋/圖譜投影 → 前台查詢。

## 3. 服務模組
Auth、Works、Chapters、Reader、Encyclopedia、Evidence、Relations、Analysis、Import、Search、Timeline、Admin、Jobs、Health。

## 4. 關鍵交易邊界
1. 匯入原文：先保存檔案與 manifest，再以資料庫交易建立作品/章節版本；失敗不得留下半套「已完成」狀態。
2. 匯入解析包：先驗證 schema、作品、章節版本、證據偏移與雜湊；候選資料寫入 staging，審核通過才發布。
3. 發布：資料更新與 outbox event 同一交易；Worker 冪等更新搜尋/圖譜投影。
4. 增量解析：以 source hash + Skill version + schema version + prompt version 作為工作指紋。
5. 回滾：回滾發布版本，不刪除原始正文及歷史解析紀錄。

## 5. 擴展原則
先採模組化單體；只有在量測顯示瓶頸或隔離需求時，才把 Worker、搜尋或檔案處理拆成獨立服務。圖譜前端採查詢分頁/鄰接節點展開，不能以畫面節點上限刪除資料庫關係。