#!/usr/bin/env python3
"""Generate a transparent feature acceptance matrix from the built site and real test reports."""
from pathlib import Path
import json, sys

root=Path(sys.argv[1]).resolve()
novel=root/"novels"/"tianwu"
data=novel/"data"
meta=json.loads((data/"meta.json").read_text(encoding="utf-8"))
chapters=json.loads((data/"chapter-audit.json").read_text(encoding="utf-8"))
links=json.loads((root/"link-audit.json").read_text(encoding="utf-8"))
entities=json.loads((data/"entities.json").read_text(encoding="utf-8"))
modules=json.loads((data/"neu-modules.json").read_text(encoding="utf-8"))
portal_e2e_path=root/"portal-e2e-report.json"
portal_e2e=json.loads(portal_e2e_path.read_text(encoding="utf-8")) if portal_e2e_path.exists() else {"status":"missing"}
curator_e2e_path=root/"curator-e2e-report.json"
curator_e2e=json.loads(curator_e2e_path.read_text(encoding="utf-8")) if curator_e2e_path.exists() else {"status":"missing"}
e2e_path=root/"reader-e2e-report.json"
e2e=json.loads(e2e_path.read_text(encoding="utf-8")) if e2e_path.exists() else {"status":"missing","notes":["Browser acceptance report was not generated."]}
fonts=root/"assets"/"fonts"
font_ok=(fonts/"Bakudai-Regular.woff2").is_file() and (fonts/"ChenYuluoyan-Thin-Monospaced.ttf").is_file()
sw=(root/"reader-sw.js").is_file() and (root/"reader.webmanifest").is_file()
entity_total=sum(len(v) for v in entities.values() if isinstance(v,list))
module_required={"goal","inputs","subprocess","outputs","dependencies","validation","error_handling","completion_criteria"}
module_contracts=sum(1 for m in modules.get("modules",[]) if module_required.issubset(set(m)))
runtime_verified=sum(1 for m in modules.get("modules",[]) if m.get("runtime_status")=="verified")
runtime_partial=sum(1 for m in modules.get("modules",[]) if m.get("runtime_status")=="partial")
runtime_pending=sum(1 for m in modules.get("modules",[]) if m.get("runtime_status")=="not_implemented")
engine_contracts=sum(1 for e in modules.get("engines",[]) if isinstance(e,dict) and all(k in e for k in ("goal","inputs","outputs","subprocess","safety","acceptance_criteria")))
engine_rows=modules.get("engines",[])
ledger_path=data/"chapter-ledger.json"
registry_path=data/"entity-registry.json"
checkpoint_path=data/"processing-checkpoint.json"
ledger=json.loads(ledger_path.read_text(encoding="utf-8")) if ledger_path.exists() else {}
registry=json.loads(registry_path.read_text(encoding="utf-8")) if registry_path.exists() else {}
checkpoint=json.loads(checkpoint_path.read_text(encoding="utf-8")) if checkpoint_path.exists() else {}
cooccur_path=data/"entity-cooccurrence.json"
cooccur=json.loads(cooccur_path.read_text(encoding="utf-8")) if cooccur_path.exists() else {}
segment_path=data/"chapter-segment-index.json"
segments=json.loads(segment_path.read_text(encoding="utf-8")) if segment_path.exists() else {}
analysis_queue_path=data/"chapter-analysis-queue.json"
analysis_queue=json.loads(analysis_queue_path.read_text(encoding="utf-8")) if analysis_queue_path.exists() else {}
analysis_drafts_path=data/"chapter-analysis-drafts.json"
analysis_drafts=json.loads(analysis_drafts_path.read_text(encoding="utf-8")) if analysis_drafts_path.exists() else {}
reviewed_dir=data/"chapter-analysis-reviewed"
reviewed_files=[p for p in reviewed_dir.glob("*.json") if p.name!="index.json"] if reviewed_dir.exists() else []
fulltext_path=data/"fulltext-index.json"
fulltext=json.loads(fulltext_path.read_text(encoding="utf-8")) if fulltext_path.exists() else {}
chapter_text_dir=data/"chapter-text"
chapter_text_count=len(list(chapter_text_dir.glob("*.txt"))) if chapter_text_dir.exists() else 0
full_book_path=data/"full-book.txt"
full_book_chars=full_book_path.stat().st_size if full_book_path.exists() else 0
source_max=meta.get("max_chapter",0)
expected_end=1824
missing=list(chapters.get("chapter_number_gaps",[]))
duplicates=list(chapters.get("chapter_number_duplicates",[]))
body_ok=not chapters.get("source_body_mismatches") and not chapters.get("structural_errors") and chapters.get("source_body_comparisons")==chapters.get("source_records")
links_ok=not links.get("errors")
browser_ok=e2e.get("status")=="passed"
features=[
 {"id":"source-body","name":"章節正文與來源比對","status":"pass" if body_ok else "fail","evidence":{"pages":chapters.get("chapter_pages"),"source_records":chapters.get("source_records"),"comparisons":chapters.get("source_body_comparisons"),"mismatches":len(chapters.get("source_body_mismatches",[])),"structural_errors":len(chapters.get("structural_errors",[]))},"detail":"已收錄來源紀錄逐筆與章節頁正文比對；只對現有來源包負責，不代表來源包外章節已取得。"},
 {"id":"chapter-range","name":"使用者指定第1至1824章範圍","status":"partial" if source_max<expected_end or missing or duplicates else "pass","evidence":{"requested_end":expected_end,"source_max":source_max,"missing_numbers":missing,"duplicate_numbers":duplicates,"out_of_sequence_source_heading":meta.get("out_of_sequence_source_heading")},"detail":"目前來源包標示更新至第1810章；第1811至1824章未出現在目前來源包。原檔另有非正常章序的第1875章標題。"},
 {"id":"internal-links","name":"全站內部連結與錨點","status":"pass" if links_ok else "fail","evidence":{"html_pages":links.get("html_pages"),"references_checked":links.get("internal_references_checked"),"broken":len(links.get("errors",[]))},"detail":"建置時逐一檢查 HTML href/src、檔案目標與 HTML 錨點。"},
 {"id":"browser-e2e","name":"手機／桌面瀏覽器實際互動測試","status":"pass" if browser_ok else "fail","evidence":{"status":e2e.get("status"),"viewports":e2e.get("viewports",[]),"suites":e2e.get("suites",[])},"detail":"Playwright Chromium 真實操作網站；TTS 語音 API 為 mock，並非實體裝置聲音測試。"},
 {"id":"reader-controls","name":"沉浸式閱讀器操作","status":"pass" if browser_ok else "fail","evidence":{"browser_test":e2e.get("status")},"detail":"九宮格觸控、選單互斥、字體主題、翻頁、目錄、書籤、閱讀紀錄及設定持久化已納入 E2E。"},
 {"id":"reader-import-export","name":"閱讀設定／書籤／進度匯出與匯入","status":"pass" if browser_ok else "fail","evidence":{"browser_test":e2e.get("status")},"detail":"匯出 JSON 與匯入 JSON 會驗證作品路徑並恢復書籤、閱讀紀錄與逐章位置；資料仍保存在本機瀏覽器。"},
 {"id":"reader-tts","name":"聽書與段落同步標示","status":"partial","evidence":{"browser_test":e2e.get("status")},"detail":"逐段朗讀、暫停、繼續、停止及段落標示已做互動測試；語音輸出受裝置瀏覽器支援影響，E2E 使用模擬語音 API。"},
 {"id":"pwa-offline","name":"PWA 安裝資訊與已讀章節離線快取","status":"partial" if sw and browser_ok else "fail","evidence":{"manifest":(root/"reader.webmanifest").exists(),"service_worker":(root/"reader-sw.js").exists(),"offline_e2e":browser_ok,"chapter_cache_limit":80},"detail":"已測試已讀章節離線重載；最多保留80個章節快取。安裝提示與系統狀態列行為仍依平台支援。"},
 {"id":"fonts","name":"自架中文字體","status":"pass" if font_ok else "fail","evidence":{"bakudai":(fonts/"Bakudai-Regular.woff2").exists(),"chenyuluoyan":(fonts/"ChenYuluoyan-Thin-Monospaced.ttf").exists()},"detail":"建置時檢查兩個字體檔存在，並由頁面自架載入。"},
 {"id":"entity-index","name":"人物／組織／地點／力量候選索引","status":"partial","evidence":{"candidate_total":entity_total,"by_category":{k:len(v) for k,v in entities.items() if isinstance(v,list)}},"detail":"目前是原文命中候選詞，不等於完整百科條目；人物身份、關係及設定仍待逐章考據。"},
 {"id":"chapter-segmentation","name":"全書逐章文字切分與行級證據定位","status":"pass" if segment_path.exists() and segments.get("chapter_count")==chapters.get("chapter_pages") and segments.get("segment_count",0)>0 else "not_implemented","evidence":{"segmented_chapters":segments.get("chapter_count",0),"line_segments":segments.get("segment_count",0),"queue_chapters":analysis_queue.get("chapter_count",0),"semantic_parsed_chapters":checkpoint.get("parsed_chapters",0)},"detail":"已對每章建立逐行字元偏移、行長、雜湊及對話候選標記，可用作證據定位；這不是語義理解、摘要或百科抽取。"},
 {"id":"chapter-analysis","name":"逐章內容解析草案與原文證據頁","status":"partial" if analysis_drafts_path.exists() and len(reviewed_files)>0 else "not_implemented","evidence":{"source_chapters":analysis_drafts.get("chapter_count",0),"machine_extraction_drafts":analysis_drafts.get("draft_count",0),"source_reviewed_chapters":len(reviewed_files),"canon_accepted_chapters":sum(1 for p in reviewed_files if json.loads(p.read_text(encoding="utf-8")).get("acceptance",{}).get("canon_accepted")),"reviewed_chapter_files":[p.name for p in reviewed_files]},"detail":"全書已建立自動候選抽取與證據定位草案；只有列入chapter-analysis-reviewed且通過來源引用檢查的章節才顯示已閱讀整理。自動抽取不等於語義摘要，跨章校對與正典驗收另行計算。"},
 {"id":"neu-ledgers","name":"NEU 專案／來源／章節／實體／問題／checkpoint 資料帳本","status":"partial" if ledger_path.exists() and registry_path.exists() and checkpoint_path.exists() else "not_implemented","evidence":{"chapter_ledger_entries":ledger.get("chapter_count",0),"entity_registry_candidates":registry.get("candidate_count",0),"canon_entities":registry.get("canon_count",0),"parsed_chapters":checkpoint.get("parsed_chapters",0),"accepted_chapters":checkpoint.get("accepted_chapters",0),"segmented_chapters":checkpoint.get("segmented_chapters",0),"segmented_text_lines":checkpoint.get("segmented_text_lines",0),"unresolved_issues":len(json.loads((data/"unresolved-issues.json").read_text(encoding="utf-8")).get("issues",[])) if (data/"unresolved-issues.json").exists() else 0},"detail":"已建立可追溯的來源、章節、候選實體、未解問題及checkpoint JSON帳本；這是資料管理底座，不代表逐章內容解析已完成。"},
 {"id":"wiki-canon-pages","name":"有證據的完整百科正文與關聯條目","status":"not_implemented","evidence":{"candidate_entities":entity_total},"detail":"目前條目頁主要是候選索引與待考據模板，尚未完成逐章抽取、正典正文、唯一ID及證據關聯。"},
 {"id":"timeline-events-foreshadowing","name":"事件因果／三重時間線／伏筆／謎團","status":"not_implemented","evidence":{},"detail":"目前多數頁面只有欄位規格及待處理說明；尚無經證據覆核的全書事件、世界時間與敘事時間、伏筆回收及謎團資料。"},
 {"id":"entity-cooccurrence","name":"候選實體同章共現索引","status":"partial" if cooccur_path.exists() else "not_implemented","evidence":{"nodes":cooccur.get("node_count",0),"cooccurrence_edges":cooccur.get("edge_count",0)},"detail":"只記錄候選詞在同一章共同出現的客觀事實；不將共現誤判為人物關係、隸屬或因果。這不是完整語義知識圖譜。"},
 {"id":"neu-registry","name":"NEU 120主模組與20引擎規格契約","status":"partial" if module_contracts==120 and engine_contracts==20 else "not_implemented","evidence":{"modules":len(modules.get("modules",[])),"engines":len(engine_rows),"modules_with_full_contract":module_contracts,"engine_contracts":engine_contracts,"runtime_verified_modules":runtime_verified,"runtime_partial_modules":runtime_partial,"runtime_pending_modules":runtime_pending,"required_contract_fields":sorted(module_required)},"detail":"120個模組均已具備目標、輸入、子流程、輸出、依賴、驗證、錯誤處理及完成條件；20個引擎亦有獨立契約。契約完整不等於已執行，實際執行狀態另列：已驗證、部分實作及待實作。"},
 {"id":"multi-novel","name":"多小說資料隔離與擴充","status":"partial","evidence":{"registered_novels":len(json.loads((root/"novels.json").read_text(encoding="utf-8"))),"additional_novel_packages_supported":True},"detail":"部署流程支援增加作品資料夾，但目前只登錄第一部作品，尚未用第二部作品做端到端驗收。"},
 {"id":"cross-device-sync","name":"跨裝置雲端同步","status":"not_implemented","evidence":{"storage":"localStorage"},"detail":"目前閱讀設定、書籤與進度存在本機瀏覽器；沒有帳號、後端資料庫或跨裝置同步服務。"},
 {"id":"fulltext-search","name":"全文搜尋與章節檢索","status":"pass" if fulltext_path.exists() and fulltext.get("chapter_count")==chapters.get("source_records") and chapter_text_count==chapters.get("source_records") and browser_ok else "partial","evidence":{"source_records":chapters.get("source_records"),"indexed_chapters":fulltext.get("chapter_count",0),"bigram_keys":len(fulltext.get("postings",{})),"chapter_text_files":chapter_text_count,"browser_test":e2e.get("status"),"algorithm":fulltext.get("algorithm")},"detail":"使用Unicode NFKC正規化及字元二元索引縮小候選章節，再載入章節純文字做精確子字串確認；不是語義搜尋或中文分詞搜尋。"},
 {"id":"full-book-export","name":"全書 TXT 匯出","status":"pass" if full_book_path.exists() and full_book_chars>10000 and browser_ok else "partial","evidence":{"browser_test":e2e.get("status"),"source_records":chapters.get("source_records"),"full_book_file_bytes":full_book_chars,"verified_chapter_units":fulltext.get("chapter_count",0)},"detail":"建置時從完整來源紀錄產生全書TXT，瀏覽器實際下載後驗證首章、末章及1811個章節標題標記；匯出順序保留來源包順序。"},
 {"id":"portal-e2e","name":"GNLEP 首頁、導覽與延遲全文搜尋","status":"pass" if portal_e2e.get("status")=="passed" else "fail","evidence":portal_e2e,"detail":"Playwright Chromium 在桌面與手機視窗實測作品目錄、百科路由、響應式版面、全文搜尋精確命中與不下載整本 chapters.json。"},
 {"id":"chapter-curator","name":"逐章考據工作台與原文證據審核包","status":"pass" if curator_e2e.get("status")=="passed" else ("not_implemented" if curator_e2e.get("status")=="missing" else "fail"),"evidence":curator_e2e,"detail":"瀏覽器實測單章載入、精確選取原文、建立附 quote/offset 的候選紀錄、accepted 欄位防呆及 JSON 匯出；不直接寫入 GitHub、不自動發布正典。"}
]
report={
 "generated_from":"built_site_and_automated_reports",
 "project_status":"in_progress",
 "source":{"title":meta.get("title"),"source_file":meta.get("source_file"),"source_status":meta.get("source_status"),"chapter_units":meta.get("chapter_units"),"max_chapter":source_max,"user_requested_range":"1-1824"},
 "summary":{"pass":sum(x["status"]=="pass" for x in features),"partial":sum(x["status"]=="partial" for x in features),"not_implemented":sum(x["status"]=="not_implemented" for x in features),"fail":sum(x["status"]=="fail" for x in features)},
 "features":features,
 "acceptance_rule":"只有所有必要功能實際通過、來源範圍已交代且無未解P0/P1時才可改為accepted。"
}
out=data/"feature-audit.json"
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"output":str(out.relative_to(root)),"summary":report["summary"],"module_contracts":module_contracts,"entity_candidates":entity_total},ensure_ascii=False))
