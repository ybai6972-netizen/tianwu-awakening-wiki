# 小說解析百科｜平台維護與擴充規格

## 平台結構
- 根目錄首頁：`index.html`（小說解析百科總覽）
- 作品登錄表：`novels.json`
- 字體登錄表：`fonts.json`
- 第一部作品：`novels/tianwu/`（由 `天物覺醒百科_GitHubPages_v2.zip` 建置）
- 共用閱讀介面：`site/enhance_site.py`
- 部署流程：`.github/workflows/pages.yml`

## 新增第二部及後續小說
1. 建立 `novels/<作品代號>/` 資料夾，代號使用英文小寫與連字號。
2. 放入該作品的百科首頁 `index.html`、章節頁 `chapters/*.html` 及資料檔 `data/entities.json`、`data/chapter-index.json`、`data/chapters.json`。
3. 在 `site/novels.json` 新增一筆作品資料，填寫 `id`、`title`、`label`、`description`、`author`、`genre`、`href`。網址格式為 `/tianwu-awakening-wiki/novels/<作品代號>/`。
4. 提交後，GitHub Actions 會自動複製作品資料、建立章節清單、加入共用閱讀設定、浮動目錄與章節上下頁導覽，再部署網站。

## 作品資料包必要結構
```
novels/<作品代號>/
  index.html
  chapters/
    <章節識別碼>.html
  data/
    entities.json
    chapter-index.json
    chapters.json
```

## 字體擴充
- 字體清單由 `site/fonts.json` 管理。
- 每個字體需要 `id`、`label`、`family`；網頁字體另需 `file` 與 `format`。
- 字體檔案部署至 `assets/fonts/`，並在 `pages.yml` 的字體安裝步驟加入下載或複製動作。
- 目前提供莫大毛筆字體（Regular）與辰宇落雁體（等寬）。

## 內容可信度
- 原文明示、合理推論、讀者假說、未知及待確認資料必須分開。
- 人物身份、關係、能力、物品效果與事件因果，必須保留章節證據。
- 重複章號、缺章、倒敘、回憶及不同版本不得擅自合併。
- 章節正文的公開與再散布，需先確認作品著作權及授權範圍。
