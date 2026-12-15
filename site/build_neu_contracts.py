#!/usr/bin/env python3
"""Enrich NEU registry with explicit contracts while separating spec from runtime execution."""
from pathlib import Path
import json,sys
root=Path(sys.argv[1]).resolve()
novel_id=sys.argv[2] if len(sys.argv)>2 else "tianwu"
path=root/"novels"/novel_id/"data"/"neu-modules.json"
d=json.loads(path.read_text(encoding="utf-8"))
domain_inputs={
"D01":["作品專案設定","來源檔案與版本資料","章節索引及原始正文","既有專案 checkpoint"],
"D02":["指定章節完整正文","章節索引與行級定位","前後章節上下文","既有解析紀錄與 checkpoint"],
"D03":["逐章正文證據","人物候選與別名索引","人物狀態與關係紀錄","既有身份衝突"],
"D04":["逐章正文證據","地點、歷史及世界規則候選","事件時間及地理資料","既有世界觀條目"],
"D05":["逐章正文證據","能力、境界、技能及戰鬥候選","使用條件、消耗、限制與反例","既有力量體系條目"],
"D06":["逐章正文證據","物品、裝備及資源候選","持有人與流轉事件","既有物品條目"],
"D07":["逐章正文證據","家族、組織、國家及軍事候選","人物、事件與制度證據","既有勢力關係"],
"D08":["已驗收章節分析","事件候選及其原文證據","世界內時間與敘事章節位置","人物狀態及地點資料"],
"D09":["早期線索與伏筆候選","後續章節呼應證據","替代解釋、反證與設定衝突","既有未解問題"],
"D10":["穩定實體 ID 與候選條目","已覆核主張與 evidence ID","時間有效的關係資料","跨類別反向引用"],
"D11":["來源、章節及版本帳本","主張、證據與關係資料","既有 QA 報告及未解問題","專案驗收政策"],
"D12":["通過驗收的結構化資料","網站路由、模板與資產","分類、索引及搜尋資料","部署設定與版本紀錄"]
}
common_steps=[
"確認 project_id、source_id、作品版本及輸入範圍；拒絕跨作品資料混用。",
"保留原始值與來源定位；正規化只建立衍生欄位，不覆寫原文。",
"依本模組目標抽取資料，未知欄位明確標記 unknown，不猜測。",
"為每項重要主張附 evidence_id、chapter_id、行號／段落定位及原文片段。",
"與既有 registry 比對，記錄新增、更新、衝突、別名候選及待確認項。",
"執行本模組驗證與錯誤分級；驗證失敗不得升級為 canon 或 completed。",
"保存輸出、change log、依賴索引及 checkpoint，保留可回滾版本。"
]
common_validation=[
"資料必須屬於正確作品、來源及版本。",
"正典主張必須有可回查的原文證據；推論、假說與未知必須分欄。",
"不得將同章共現、字詞命中或單次傳聞直接視為人物關係或客觀設定。",
"身份不明、來源衝突或時間不明時保留候選，不強制合併。",
"不得靜默覆寫原始正文、歷史版本或已撤銷紀錄。",
"輸出必須符合 JSON schema，引用目標與章節定位必須存在。"
]
common_errors=[
"輸入缺失：列出缺失欄位，允許的部分繼續處理並標記 partial。",
"來源不可讀：標記 unavailable，不以外部常識補寫原作事實。",
"身份或關係不確定：保留多個候選及支持／反證。",
"schema 不符：隔離錯誤紀錄，保留原始輸入及錯誤位置。",
"驗證失敗：狀態設為 review 或 failed，不得標記 completed。",
"發現 P0/P1：阻止相關資料升級及專案最終驗收。"
]
runtime_actions={
"M06":"chapter-index","M07":"chapter-audit","M08":"source-body","M09":"body-quality","M10":"reader-progress",
"M12":"chapter-segmentation","M14":"line-index","M21":"entity-registry","M98":"chapter-evidence",
"M99":"fulltext-search","M111":"site-home","M113":"category-index","M114":"search-engine",
"M115":"chapter-navigation","M118":"json-export","M119":"pwa-site","M120":"ci-deploy"
}
runtime={
"M06":("verified","章節目錄與 1,811 筆來源索引已生成並供網站目錄使用。"),
"M07":("verified","缺章、重章、結構錯誤及正文差異已由逐章稽核程式實際檢查。"),
"M08":("verified","1,811 筆原始正文已擷取並與來源紀錄比對。"),
"M09":("partial","已檢查 HTML 結構、正文雜訊及雙重編碼；OCR 語義校正仍未完成。"),
"M10":("verified","閱讀器已保存逐章位置、書籤、最近閱讀及偏好，並通過瀏覽器測試。"),
"M12":("verified","1,811 章已建立 115,386 行級切分及雜湊定位。"),
"M14":("partial","已完成行級定位；語義段落與場景區塊仍待解析。"),
"M21":("partial","已有 64 個人物／組織／地點／力量候選，尚未完成身份覆核。"),
"M98":("partial","候選實體與章節引用已建立；正典主張的完整證據鏈仍待覆核。"),
"M99":("verified","已建立二元索引並對候選章節正文做精確子字串驗證。"),
"M111":("verified","作品首頁、導覽、統計與搜尋入口已實際部署。"),
"M113":("partial","四類候選索引頁可操作；完整正典分類樹尚未建立。"),
"M114":("verified","全文子字串搜尋與章節結果已通過瀏覽器測試；非語義搜尋。"),
"M115":("verified","章節前後頁、目錄、麵包屑及解析入口已實際測試。"),
"M118":("partial","稽核及資料帳本可輸出 JSON；CSV/YAML 全域匯出尚未完成。"),
"M119":("verified","靜態網站已由 CI 建置、部署並通過線上 smoke test。"),
"M120":("partial","每次 push 可重建部署；增量章節更新、回滾 UI 尚未完成。")
}
for m in d.get("modules",[]):
    mid=m["id"]; domain=m.get("domain_id","D01")
    prior=[f"M{i:02d}" for i in range(1,int(mid[1:])) if any(x["id"]==f"M{i:02d}" and x.get("domain_id")==domain for x in d["modules"])]
    status,proof=runtime.get(mid,("not_implemented","尚無此模組獨立的實際執行驗收；目前僅有規格及依賴資料。"))
    m.update({
      "goal":m.get("description",""),
      "inputs":domain_inputs.get(domain,["所屬作品來源資料","既有模組輸出","章節證據及 checkpoint"]),
      "subprocess":common_steps,
      "outputs":[m.get("name","")+"結構化紀錄","原文證據引用與定位","待確認項目／衝突紀錄","checkpoint 與 change log 更新"],
      "dependencies":(["project-manifest","source-inventory","chapter-ledger"] if domain!="D01" else ["project-manifest","source-inventory"])+prior[-3:],
      "validation":common_validation,
      "error_handling":common_errors,
      "completion_criteria":["本模組輸出已保存且可重現","所有重要主張均可追溯至來源證據，或明確標示推論／未知","模組專屬驗證通過且無未處理 P0/P1","checkpoint、依賴索引及變更紀錄已更新"],
      "contract_status":"specification_complete",
      "runtime_status":status,
      "runtime_action":runtime_actions.get(mid),
      "runtime_evidence":proof,
      "execution_note":"規格契約完整不代表已執行；只有 runtime_status=verified 才表示已有對應實際驗收證據。"
    })
engine_rows=[]
for e in d.get("engines",[]):
    if isinstance(e,list): eid,name,description=e
    else: eid,name,description=e.get("id"),e.get("name"),e.get("description")
    engine_rows.append({
      "id":eid,"name":name,"description":description,"goal":description,
      "inputs":["相關主模組輸出","原文 evidence 與版本資訊","project state、checkpoint 及未解問題"],
      "outputs":["分析結果及信心標記","支持證據、反證與替代解釋","待確認事項與更新建議","checkpoint／change log 更新"],
      "subprocess":["載入專案狀態及相依資料","驗證來源、版本與 evidence 引用","執行引擎專屬分析","產生可追溯結果及不確定性標記","執行 QA 並更新 checkpoint"],
      "safety":["不得虛構來源或原文內容","推論不得冒充正典","有歧義時保留多解及反證","不得靜默覆寫歷史紀錄"],
      "acceptance_criteria":["輸出可追溯至來源證據","可由相同輸入重現","不確定性與未解問題完整揭露","checkpoint 與變更紀錄已更新"],
      "contract_status":"specification_complete",
      "runtime_status":"specification_only",
      "execution_note":"此為跨系統設計契約；目前未聲稱引擎已在本作品全書實際執行。"
    })
d["engines"]=engine_rows
d["contract_version"]="NEU-v2.0-contract-1.0"
d["module_contract_count"]=sum(1 for m in d["modules"] if all(k in m for k in ("goal","inputs","subprocess","outputs","dependencies","validation","error_handling","completion_criteria")))
d["runtime_verified_module_count"]=sum(1 for m in d["modules"] if m["runtime_status"]=="verified")
d["runtime_partial_module_count"]=sum(1 for m in d["modules"] if m["runtime_status"]=="partial")
d["runtime_pending_module_count"]=sum(1 for m in d["modules"] if m["runtime_status"]=="not_implemented")
d["engine_contract_count"]=len(engine_rows)
d["policy"]="Complete contracts describe required behavior. They do not imply execution; runtime_status is separately evidence-backed."
path.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"modules":len(d["modules"]),"complete_contracts":d["module_contract_count"],"runtime_verified":d["runtime_verified_module_count"],"runtime_partial":d["runtime_partial_module_count"],"runtime_pending":d["runtime_pending_module_count"],"engine_contracts":d["engine_contract_count"]},ensure_ascii=False))
