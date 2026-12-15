#!/usr/bin/env python3
"""Generate conservative chapter extraction drafts and validate reviewed evidence."""
from pathlib import Path
import hashlib,json,sys
root=Path(sys.argv[1]).resolve()
novel_id=sys.argv[2] if len(sys.argv)>2 else "tianwu"
data=root/"novels"/novel_id/"data"
chapters=json.loads((data/"chapters.json").read_text(encoding="utf-8"))
entities=json.loads((data/"entities.json").read_text(encoding="utf-8"))
time_terms=("千年前","萬年前","一天前","前一天","翌日","次日","當晚","當日","午後","晌午","清晨","黎明","深夜","片刻後","數日後","數年後","同時","此時","不久後","六月","年")
def evidence(n,line):
 return {"line":n,"text":line,"sha256":hashlib.sha256(line.encode("utf-8")).hexdigest()}
drafts=[]
for ch in chapters:
 body=ch.get("body",""); lines=body.splitlines()
 nonempty=[(i+1,x) for i,x in enumerate(lines) if x.strip()]
 mentions={}
 for cat,rows in entities.items():
  found=[]
  for row in rows if isinstance(rows,list) else []:
   term=row.get("term","")
   if not term: continue
   hits=[(i+1,line) for i,line in enumerate(lines) if term in line]
   if hits:
    found.append({"term":term,"occurrence_count":sum(line.count(term) for _,line in hits),"line_count":len(hits),"first_line":hits[0][0],"last_line":hits[-1][0],"evidence":[evidence(i,line) for i,line in hits[:3]],"candidate_only":True})
  if found: mentions[cat]=sorted(found,key=lambda x:(-x["occurrence_count"],x["term"]))[:20]
 dialogue=[evidence(i,line) for i,line in nonempty if any(q in line for q in ("「","」","『","』"))][:12]
 time_evidence=[evidence(i,line) for i,line in nonempty if any(t in line for t in time_terms)][:12]
 transition=[evidence(i,line) for i,line in nonempty if ("一天前" in line or "前一天" in line or "時間回到" in line or "……" in line or "............" in line)][:12]
 place_names=[x.get("term","") for x in entities.get("places",[]) if x.get("term")]
 place_evidence=[]
 for i,line in nonempty:
  names=[n for n in place_names if n in line]
  if names: place_evidence.append({"line":i,"names":names,"text":line})
  if len(place_evidence)>=12: break
 drafts.append({
  "chapter_id":f"project-{novel_id}:chapter:{ch.get('slug',ch.get('n'))}",
  "slug":str(ch.get("slug",ch.get("n"))),"chapter_number":ch.get("n"),"title":ch.get("title",""),
  "source_status":"verified_against_imported_body","analysis_status":"machine_extracted_draft",
  "canon_status":"not_reviewed","semantic_summary_status":"not_generated",
  "source_body_characters":len(body),"source_body_sha256":hashlib.sha256(body.encode("utf-8")).hexdigest(),
  "line_count":len(lines),"opening_excerpt":[evidence(i,x) for i,x in nonempty[:4]],
  "closing_excerpt":[evidence(i,x) for i,x in nonempty[-4:]],
  "candidate_mentions":mentions,"dialogue_evidence":dialogue,"time_expression_candidates":time_evidence,
  "scene_transition_candidates":transition,"location_expression_candidates":place_evidence,
  "review_requirements":["逐段閱讀全文後撰寫語義摘要","核實人物身份及同名異人","核實事件的因果與時間順序","將每項正典主張連結至原文行級證據","記錄矛盾、反證及未解問題"]
 })
out=data/"chapter-analysis-drafts.json"
out.write_text(json.dumps({"project_id":f"project-{novel_id}","chapter_count":len(drafts),"draft_count":len(drafts),"accepted_count":0,"policy":"Automated candidate extraction only. It is not a semantic summary, canon claim, or human-reviewed chapter analysis.","chapters":drafts},ensure_ascii=False,indent=2),encoding="utf-8")
reviewed_root=Path(__file__).resolve().parent/"chapter-analysis-reviewed"
source_dir=reviewed_root/novel_id if (reviewed_root/novel_id).is_dir() else (reviewed_root if novel_id=="tianwu" else reviewed_root/"__no_global_reviews__")
target_dir=data/"chapter-analysis-reviewed"
target_dir.mkdir(parents=True,exist_ok=True)
reviewed_count=0
reviewed_numbers=[]
for file in sorted(source_dir.glob("*.json")) if source_dir.exists() else []:
 review=json.loads(file.read_text(encoding="utf-8"))
 number=int(review["chapter_number"])
 source=next((c for c in chapters if int(c.get("n",0))==number),None)
 if source is None: raise SystemExit(f"Reviewed analysis references missing chapter {number}")
 lines=source.get("body","").splitlines()
 for section in ("narrative_summary","characters","locations","worldbuilding","items","events","foreshadowing_candidates"):
  for record in review.get(section,[]):
   for item in record.get("evidence",[]):
    n=int(item["line"])
    if n<1 or n>len(lines) or item["quote"] not in lines[n-1]:
     raise SystemExit(f"Invalid evidence quote in {file.name}: line {n}: {item['quote']}")
 (target_dir/file.name).write_text(file.read_text(encoding="utf-8"),encoding="utf-8")
 reviewed_numbers.append(str(number))
 reviewed_count+=1
(target_dir/"index.json").write_text(json.dumps({"reviewed_chapter_numbers":reviewed_numbers,"reviewed_count":reviewed_count},ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"chapter_count":len(drafts),"machine_drafts":len(drafts)-reviewed_count,"reviewed_chapters":reviewed_count,"accepted_chapters":0,"output":str(out.relative_to(root))},ensure_ascii=False))
