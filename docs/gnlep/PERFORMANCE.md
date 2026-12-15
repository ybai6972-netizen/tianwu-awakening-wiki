# GNLEP 效能工程基準

初始目標（需以正式壓測確認，不是目前實測值）：
- 一般 API P95 < 200ms；快取命中 P95 < 100ms。
- 搜尋 P95 < 500ms。
- 一般 DB 查詢 P95 < 100ms。
- 首屏 LCP P75 < 2.5s；INP P75 < 200ms；CLS P75 < 0.1。
- Worker queue lag < 30s（依任務類型另訂）。
- 原文完整性與證據可追溯性 100%。

手段：量測先行、索引依查詢計畫建立、連線池、批次查詢、避免 N+1、CDN、HTTP compression、圖片格式/尺寸最佳化、字體子集、讀取快取、版本化快取鍵、TTL jitter、single-flight、stale-while-revalidate、outbox 驅動索引更新、增量 embedding。

限制：不得截斷正文、刪除百科關係、降低解析深度或丟棄歷史版本以換速度。全文長章節可採分段傳輸/漸進渲染，但必須保持完整內容與正確定位。