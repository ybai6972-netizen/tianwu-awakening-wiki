#!/usr/bin/env python3
"""Build durable, source-grounded NEU project ledgers from verified imported data."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, re, sys, unicodedata

root=Path(sys.argv[1]).resolve()
novel_id=sys.argv[2] if len(sys.argv)>2 else "tianwu"
novel=root/"novels"/novel_id
data=novel/"data"
meta=json.loads((data/"meta.json").read_text(encoding="utf-8"))
index=json.loads((data/"chapter-index.json").read_text(encoding="utf-8"))
audit=json.loads((data/"chapter-audit.json").read_text(encoding="utf-8"))
entities=json.loads((data/"entities.json").read_text(encoding="utf-8"))
now=datetime.now(timezone.utc).isoformat()
project_id="project-"+novel_id
source_id="source-"+novel_id+"-primary-001"
duplicates=set(audit.get("chapter_number_duplicates",[]))
gaps=set(audit.get("chapter_number_gaps",[]))
audit_by_slug={Path(x["file"]).stem:x for x in audit.get("chapters",[])}
chapter_rows=[]
for order,item in enumerate(index,1):
    slug=str(item.get("slug",item.get("n",order)))
    number=int(item.get("n") or 0)
    verified=slug in audit_by_slug and audit_by_slug[slug].get("sha256_visible_text")
    chapter_rows.append({
      "chapter_id":f"{project_id}:chapter:{slug}",
      "project_id":project_id,
      "source_id":source_id,
      "chapter_number":number,
      "raw_title":item.get("title",""),
      "normalized_title":item.get("title",""),
      "publication_order":order,
      "narrative_order":None,
      "world_time_range":None,
      "source_locator":f"chapters/{slug}.html",
      "body_status":"verified_complete" if verified else "uncertain",
      "parse_status":"pending",
      "completeness_status":"duplicate" if number in duplicates else ("verified_complete" if verified else "uncertain"),
      "word_count":item.get("length"),
      "checksum":audit_by_slug.get(slug,{}).get("sha256_visible_text"),
      "last_verified_at":now if verified else None,
      "notes":["正文已與目前匯入來源紀錄比對。","逐章內容解析及百科抽取尚未執行。"] if verified else ["未能從自動稽核取得可靠正文校驗。"]
    })
source_chapters=json.loads((data/"chapters.json").read_text(encoding="utf-8"))
segment_rows=[]
segment_meta={}
scene_break_re=re.compile(r"^\\s*(?:[-—–＿_＊*…⋯·。]{3,}|(?:第.{1,12}[幕場節])|(?:場景轉換))\\s*$")
for source_chapter in source_chapters:
    slug=str(source_chapter.get("slug",source_chapter.get("n","")))
    body=source_chapter.get("body","")
    offset=0
    line_count=dialogue_count=scene_count=0
    for line in body.splitlines(keepends=True):
        visible=line.rstrip("\\r\\n")
        start=offset
        end=start+len(visible)
        offset+=len(line)
        if not visible.strip():
            continue
        line_count+=1
        is_scene=bool(scene_break_re.match(visible))
        has_dialogue=("「" in visible or "」" in visible or "『" in visible or "』" in visible)
        kind="scene_break_candidate" if is_scene else ("dialogue_candidate" if has_dialogue else "narration_candidate")
        if is_scene: scene_count+=1
        if has_dialogue: dialogue_count+=1
        segment_rows.append({
          "segment_id":f"{project_id}:chapter:{slug}:line:{line_count}",
          "chapter_id":f"{project_id}:chapter:{slug}",
          "chapter_number":source_chapter.get("n"),
          "line_index":line_count,
          "start_char":start,
          "end_char":end,
          "char_count":len(visible),
          "segment_type":kind,
          "text_sha256":hashlib.sha256(visible.encode("utf-8")).hexdigest()
        })
    segment_meta[slug]={"line_count":line_count,"segment_count":line_count,"dialogue_candidate_lines":dialogue_count,"scene_break_candidates":scene_count,"body_characters":len(body),"body_sha256":hashlib.sha256(body.encode("utf-8")).hexdigest(),"segmentation_status":"segmented"}
for chapter in chapter_rows:
    slug=Path(chapter["source_locator"]).stem
    chapter.update(segment_meta.get(slug,{"line_count":0,"segment_count":0,"dialogue_candidate_lines":0,"scene_break_candidates":0,"body_characters":0,"body_sha256":None,"segmentation_status":"uncertain"}))
analysis_queue=[{"chapter_id":c["chapter_id"],"chapter_number":c["chapter_number"],"title":c["raw_title"],"body_status":c["body_status"],"segmentation_status":c["segmentation_status"],"parse_status":"pending","evidence_extraction_status":"pending","acceptance_status":"pending","next_action":"逐章閱讀全文，抽取場景、人物、設定、事件、能力、物品、勢力、因果及伏筆。"} for c in chapter_rows]
registry=[]
for category,rows in entities.items():
    if not isinstance(rows,list): continue
    for i,row in enumerate(rows,1):
        entity_id=f"{novel_id}-{category}-{i:04d}"
        registry.append({
          "entity_id":entity_id,
          "project_id":project_id,
          "record_type":category.rstrip("s") if category.endswith("s") else category,
          "canonical_name":row.get("term",""),
          "aliases":[],
          "status":"draft",
          "candidate_status":"keyword_occurrence_only",
          "description":None,
          "first_seen_chapter":min((r.get("n",0) for r in row.get("refs",[])),default=None),
          "last_seen_chapter":max((r.get("n",0) for r in row.get("refs",[])),default=None),
          "occurrence_count":row.get("count",0),
          "chapter_count":row.get("chapter_count",0),
          "chapter_refs":[{"chapter_id":f"{project_id}:chapter:{r.get('slug')}","chapter_number":r.get("n"),"title":r.get("title")} for r in row.get("refs",[])],
          "evidence_ids":[],
          "claim_ids":[],
          "warning":"原文命中候選；尚未完成身份判定、上下文閱讀或正典覆核。"
        })
missing_requested=list(range(int(meta.get("max_chapter",0))+1,1825)) if int(meta.get("max_chapter",0))<1824 else []
issues=[]
for n in sorted(gaps):
    issues.append({"issue_id":f"issue-missing-chapter-{n}","issue_type":"missing_chapter","question":f"目前來源包中是否存在第{n}章正文？","status":"open","priority":"P1","next_check":"核對原始TXT或其他合法完整來源；不得自動補寫。"})
for n in sorted(duplicates):
    titles=meta.get("duplicate_chapter_numbers",{}).get(str(n),[])
    issues.append({"issue_id":f"issue-duplicate-chapter-{n}","issue_type":"duplicate_chapter_number","question":f"第{n}章有多個不同標題，是否為原作重號或版本差異？","status":"open","priority":"P1","evidence_titles":titles,"next_check":"保留所有來源單位，逐一比對原文上下文。"})
if missing_requested:
    issues.append({"issue_id":"issue-source-range-1811-1824","issue_type":"source_scope_gap","question":"使用者指定第1至1824章，但目前來源包只標示更新至第1810章；第1811至1824章尚未取得。","status":"blocked_by_source","priority":"P1","missing_range":[1811,1824],"next_check":"取得包含該範圍的原始TXT或合法來源後再匯入。"})
if meta.get("out_of_sequence_source_heading"):
    issues.append({"issue_id":"issue-out-of-sequence-1875","issue_type":"out_of_sequence_source_heading","question":"原檔出現非正常章序的第1875章標題，是否為附加內容、錯置或版本混入？","status":"open","priority":"P2","source_text":meta["out_of_sequence_source_heading"],"next_check":"回到原始檔定位該標題及其正文，不直接併入正式章序。"})
issues.append({"issue_id":"issue-candidate-entities-unreviewed","issue_type":"entity_review_backlog","question":"現有候選實體尚未逐章完成上下文、身份及正典覆核。","status":"open","priority":"P1","candidate_count":len(registry),"next_check":"依人物、組織、地點、力量類別分批完成證據審查。"})
issues.append({"issue_id":"issue-neu-module-execution","issue_type":"module_execution_backlog","question":"NEU 120主模組及20引擎尚未完成逐模組執行契約與可執行驗收。","status":"open","priority":"P1","module_count":len(json.loads((data/'neu-modules.json').read_text(encoding='utf-8')).get('modules',[])),"next_check":"逐一實作輸入、流程、輸出、依賴、驗證、錯誤處理及完成條件。"})
project={
 "project_id":project_id,"title":meta.get("title"),"author":meta.get("author"),"language":"zh-Hant",
 "source_policy":"user-provided-primary-text-only","output_level":"L5",
 "requested_chapter_range":{"start":1,"end":1824},
 "available_source_range":{"min":meta.get("min_chapter"),"max":meta.get("max_chapter"),"chapter_units":meta.get("chapter_units")},
 "project_status":"in_progress","created_at":now,"updated_at":now,
 "acceptance_note":"只有逐章解析、證據覆核、條目與關係檢查及全站驗收通過後才可標記 accepted。"
}
sources={"project_id":project_id,"sources":[{"source_id":source_id,"project_id":project_id,"source_type":"user_supplied_text_archive","title":meta.get("title"),"locator":meta.get("source_file"),"provider":"user-provided","version_label":meta.get("source_status"),"access_status":"captured_and_imported","trust_level":"primary_source_pending_external_version_comparison","captured_at":now,"notes":["本次僅以已匯入來源包作為正文比對基準。","使用者指定的第1811至1824章未出現在目前來源包。"]}]}
checkpoint={"project_id":project_id,"checkpoint_id":f"{project_id}-checkpoint-001","updated_at":now,"stage":"source_verification_complete_chapter_analysis_pending","source_verified_chapters":audit.get("source_body_comparisons",0),"segmented_chapters":sum(1 for c in chapter_rows if c.get("segmentation_status")=="segmented"),"segmented_text_lines":len(segment_rows),"parsed_chapters":0,"accepted_chapters":0,"next_action":"逐章解析第1章，完成章節摘要、場景、人物、設定、事件、力量、物品、勢力、伏筆、證據與QA。","next_chapter_id":chapter_rows[0]["chapter_id"] if chapter_rows else None,"blocked_issues":[x["issue_id"] for x in issues if x["priority"]=="P1"]}
change_log={"project_id":project_id,"entries":[{"change_id":f"{project_id}-change-001","changed_at":now,"change_type":"initial_source_ledger_generation","summary":"由目前匯入的來源索引、正文比對及候選詞資料建立專案、來源、章節、實體候選、未解問題與checkpoint ledger。","evidence":["chapter-audit.json","meta.json","chapter-index.json","entities.json"],"status":"generated"}]}
# Co-occurrence is a factual index of shared chapter appearances, not a claim that two entities have a personal or causal relationship.
node_rows=[]
for entity in registry:
    chapters_seen=sorted({str(x.get("chapter_id","")).rsplit(":",1)[-1] for x in entity.get("chapter_refs",[]) if x.get("chapter_id")})
    node_rows.append({"entity_id":entity["entity_id"],"record_type":entity["record_type"],"canonical_name":entity["canonical_name"],"chapter_slugs":chapters_seen})
edges=[]
for i,a in enumerate(node_rows):
    aset=set(a["chapter_slugs"])
    for b in node_rows[i+1:]:
        shared=sorted(aset.intersection(b["chapter_slugs"]))
        if shared:
            edges.append({"edge_id":f"cooccur-{a['entity_id']}-{b['entity_id']}","source_entity_id":a["entity_id"],"target_entity_id":b["entity_id"],"relation_type":"CO_OCCURS_IN_CHAPTER","shared_chapter_count":len(shared),"evidence_chapter_slugs":shared[:100],"status":"candidate_only","epistemic_status":"EXPLICIT_OCCURRENCE_ONLY","warning":"共同出現在同一章不代表人物關係、組織隸屬、因果或其他語義關係。"})
cooccurrence={"project_id":project_id,"node_count":len(node_rows),"edge_count":len(edges),"nodes":node_rows,"edges":edges,"interpretation_policy":"Edges mean only that two indexed terms occur in at least one shared chapter. They are not canon relationship claims."}
outputs={
 "project-manifest.json":project,
 "source-inventory.json":sources,
 "chapter-ledger.json":{"project_id":project_id,"chapter_count":len(chapter_rows),"missing_chapter_numbers":sorted(gaps),"duplicate_chapter_numbers":sorted(duplicates),"chapters":chapter_rows},
 "chapter-analysis-queue.json":{"project_id":project_id,"chapter_count":len(analysis_queue),"completed":0,"pending":len(analysis_queue),"queue":analysis_queue},
 "chapter-segment-index.json":{"project_id":project_id,"chapter_count":len(chapter_rows),"segment_count":len(segment_rows),"locator_unit":"Unicode code-point offsets within the imported chapter body; line segments are structural locators, not semantic paragraph analysis.","chapters":segment_meta,"segments":segment_rows},
 "entity-registry.json":{"project_id":project_id,"candidate_count":len(registry),"canon_count":0,"entities":registry},
 "entity-cooccurrence.json":cooccurrence,
 "unresolved-issues.json":{"project_id":project_id,"issue_count":len(issues),"issues":issues},
 "processing-checkpoint.json":checkpoint,
 "change-log.json":change_log
}
for name,obj in outputs.items():
    (data/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"project_id":project_id,"chapter_ledger":len(chapter_rows),"entity_candidates":len(registry),"unresolved_issues":len(issues),"parsed_chapters":0,"status":"in_progress"},ensure_ascii=False))
