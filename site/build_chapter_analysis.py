#!/usr/bin/env python3
"""Create source-grounded chapter analysis drafts; never label keyword extraction as canon."""
from pathlib import Path
import hashlib, json, re, sys

root=Path(sys.argv[1]).resolve()
novel_id=sys.argv[2] if len(sys.argv)>2 else "tianwu"
data=root/"novels"/novel_id/"data"
chapters=json.loads((data/"chapters.json").read_text(encoding="utf-8"))
entities=json.loads((data/"entities.json").read_text(encoding="utf-8"))
category_labels={"characters":"人物候選","organizations":"組織候選","places":"地點候選","powers":"力量／術語候選"}
time_re=re.compile(r"(?:千年前|萬年前|\d{1,4}年|第.{1,6}年|六月.{0,6}|\d{1,2}月\d{1,2}日|一天前|前一天|翌日|次日|當晚|當日|午後|晌午|清晨|黎明|深夜|片刻後|數日後|數年後|同時|此時|不久後)")
transition_re=re.compile(r"(?:^\s*[。…⋯.＿_＊*—–-]{3,}\s*$|一天前|一日之前|回到.{0,8}前|時間回到|鏡頭轉向|與此同時|另一邊)")
def ev(line_no,line):
    return {"line":line_no,"text":line,"sha256":hashlib.sha256(line.encode("utf-8")).hexdigest()}
drafts=[]
for ch in chapters:
    body=ch.get("body","")
    lines=body.splitlines()
    nonempty=[(i+1,x) for i,x in enumerate(lines) if x.strip()]
    mentions={}
    for cat,rows in entities.items():
        found=[]
        for row in rows if isinstance(rows,list) else []:
            term=row.get("term","")
            if not term: continue
            hits=[(i+1,line) for i,line in enumerate(lines) if term in line]
            if hits:
                found.append({"term":term,"occurrence_count":sum(line.count(term) for _,line in hits),"line_count":len(hits),"first_line":hits[0][0],"last_line":hits[-1][0],"evidence":[ev(i,line) for i,line in hits[:3]],"candidate_only":True})
        if found:
            mentions[cat]=sorted(found,key=lambda x:(-x["occurrence_count"],x["term"]))[:20]
    dialogue=[ev(i,line) for i,line in nonempty if any(q in line for q in ("「","」","『","』"))][:12]
    time_evidence=[ev(i,line) for i,line in nonempty if time_re.search(line)][:12]
    transition=[ev(i,line) for i,line in nonempty if transition_re.search(line)][:12]
    location_names=[x.get("term","") for x in entities.get("places",[]) if x.get("term")]
    location_evidence=[]
    for i,line in nonempty:
        names=[n for n in location_names if n in line]
        if names:
            location_evidence.append({"line":i,"names":names,"text":line})
        if len(location_evidence)>=12: break
    opening=[ev(i,line) for i,line in nonempty[:4]]
    closing=[ev(i,line) for i,line in nonempty[-4:]]
    drafts.append({
      "chapter_id":f"project-{novel_id}:chapter:{ch.get('slug',ch.get('n'))}",
      "slug":str(ch.get("slug",ch.get("n"))),
      "chapter_number":ch.get("n"),
      "title":ch.get("title",""),
      "source_status":"verified_against_imported_body",
      "analysis_status":"machine_extracted_draft",
      "canon_status":"not_reviewed",
      "semantic_summary_status":"not_generated",
      "source_body_characters":len(body),
      "source_body_sha256":hashlib.sha256(body.encode("utf-8")).hexdigest(),
      "line_count":len(lines),
      "opening_excerpt":opening,
      "closing_excerpt":closing,
      "candidate_mentions":mentions,
      "dialogue_evidence":dialogue,
      "time_expression_candidates":time_evidence,
      "scene_transition_candidates":transition,
      "location_expression_candidates":location_evidence,
      "review_requirements":["逐段閱讀全文後撰寫語義摘要","核實人物身份及同名異人","核實事件的因果與時間順序","將每項正典主張連結至原文行級證據","記錄矛盾、反證及未解問題"]
    })
out=data/"chapter-analysis-drafts.json"
out.write_text(json.dumps({"project_id":f"project-{novel_id}","chapter_count":len(drafts),"draft_count":len(drafts),"accepted_count":0,"policy":"Automated candidate extraction only. It is not a semantic summary, canon claim, or human-reviewed chapter analysis.","chapters":drafts},ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"chapter_count":len(drafts),"draft_count":len(drafts),"accepted_count":0,"output":str(out.relative_to(root))},ensure_ascii=False))
