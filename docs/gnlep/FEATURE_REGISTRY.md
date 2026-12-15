# GNLEP Feature Registry

此表依目前 GitHub Pages 專案實況登錄，不把靜態頁面或文件當作後端功能已完成。

| ID | 功能 | 目前狀態 | 證據/限制 |
|---|---|---|---|
| F-001 | 公開入口、作品索引 | verified | GitHub Pages；僅一部作品正式登錄 |
| F-002 | 1,811章正文頁 | verified | 來源包逐筆正文比對通過；章號異常另列 |
| F-003 | 沉浸式閱讀器 | verified | Playwright Chromium 手機/桌面互動測試 |
| F-004 | 目錄、書籤、閱讀歷史、進度 | verified | 本機瀏覽器儲存；非雲端同步 |
| F-005 | 閱讀字體/主題/排版 | verified | 現有閱讀器控制及 E2E |
| F-006 | TTS | partial | 瀏覽器 speechSynthesis；裝置語音差異，E2E 模擬 API |
| F-007 | PWA/已讀章節離線 | partial | Service Worker；平台安裝與狀態列行為不保證 |
| F-008 | 全書 TXT 匯出 | verified | 來源包順序匯出並由 E2E 驗證 |
| F-009 | 全文檢索 | partial | 靜態索引精確子字串檢索；非語意搜尋 |
| F-010 | 候選實體索引 | partial | 詞彙候選，不等於經覆核百科 |
| F-011 | 章節片段/證據定位 | partial | 字元偏移索引存在；尚非完整人工覆核證據庫 |
| F-012 | 逐章語義解析 | partial | 自動抽取草案存在；僅已審核章節可列已讀整理 |
| F-013 | 完整正典百科 | not_implemented | 尚無全書完整覆核條目 |
| F-014 | 事件/因果/伏筆/謎團 | not_implemented | 尚無全書驗證資料集 |
| F-015 | 完整知識圖譜 | not_implemented | 同章共現不等於語義關係 |
| F-016 | 第二部作品 E2E | not_implemented | 尚未用第二部作品端到端驗收 |
| F-017 | 會員/登入/RBAC | not_implemented | 靜態站無安全寫入後端 |
| F-018 | PostgreSQL 核心 schema 與連線 | verified | 17 張核心表 migration 在 CI PostgreSQL 16/服務整合環境實際執行；尚無正式持久化環境/正式資料遷移 |
| F-019 | NestJS API 基礎服務 | partial | build 通過；CI 實際啟動 health/live、health/ready、GET /works，驗證 PostgreSQL/Redis；尚無完整 API、認證與正式部署 |
| F-020 | Next.js Web 應用骨架 | partial | build 通過；CI 實際啟動頁面並驗證 Web→API 連線；現有公開站仍是 GitHub Pages，尚未切換 |
| F-021 | Skill package Import API | not_implemented | 有解析產物與規格，無安全接收 API |
| F-022 | BullMQ 背景任務 | not_implemented | 尚無 Worker/Redis |
| F-023 | Meilisearch 全文搜尋 | not_implemented | 現有為靜態 JSON 索引 |
| F-024 | pgvector 語意搜尋/RAG | not_implemented | 尚無 embedding pipeline |
| F-025 | 雲端閱讀同步 | not_implemented | 目前 localStorage |
| F-026 | 正式管理後台 | not_implemented | 尚無認證管理 API |
| F-027 | 備份還原/災難復原 | not_implemented | 尚無正式 DB 備份驗證 |
| F-028 | 監控/告警 | not_implemented | CI 測試不等於正式服務監控 |
| F-029 | 全站功能驗收矩陣 | partial | 靜態站矩陣 + GNLEP DB/API/Web CI；完整規格仍有多項 not_implemented |
| F-030 | 著作權/授權控制 | partial | 有維護規範；尚無授權狀態閘門/後台流程 |

狀態定義：not_implemented、partial、implemented、verified、deployed、blocked。提升狀態需附測試報告及正式環境證據。