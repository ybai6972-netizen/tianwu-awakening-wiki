#!/usr/bin/env python3
"""Validate curator packages against the exact generated chapter source."""
from datetime import datetime
import hashlib,json,re,sys
from pathlib import Path

TOP={"schema_version","work_id","chapter","review","entities","facts","relations"}
CHAPTER={"slug","number","title","source_sha256","source_characters"}
REVIEW={"status","reviewer","reviewed_at","notes"}
ROW_FIELDS={
 "entities":{"id","name","type","description","evidence"},
 "facts":{"id","subject_id","predicate","object","certainty","evidence"},
 "relations":{"id","source_id","predicate","target_id","certainty","evidence"}}
ENTITY_TYPES={"character","organization","place","power","item","species","concept","other"}
CERTAINTIES={"explicit","strongly_implied","uncertain"}
STATUSES={"draft","reviewed","accepted","rejected"}

def validate_package(package_path: Path,site_root: Path)->list[str]:
 errors=[]
 try: package=json.loads(package_path.read_text(encoding="utf-8"))
 except Exception as exc:return [f"{package_path}: invalid JSON: {exc}"]
 if not isinstance(package,dict):return [f"{package_path}: package root must be an object"]
 missing=TOP-set(package);extra=set(package)-TOP
 if missing:errors.append(f"{package_path}: missing top-level fields: {', '.join(sorted(missing))}")
 if extra:errors.append(f"{package_path}: unknown top-level fields: {', '.join(sorted(extra))}")
 if package.get("schema_version")!="1.0.0":errors.append(f"{package_path}: unsupported schema_version")
 work_id=package.get("work_id")
 if not isinstance(work_id,str) or not re.fullmatch(r"[A-Za-z0-9_-]+",work_id):
  return errors+[f"{package_path}: invalid work_id"]
 chapter=package.get("chapter")
 if not isinstance(chapter,dict):return errors+[f"{package_path}: chapter must be an object"]
 if set(chapter)!=CHAPTER:errors.append(f"{package_path}: chapter fields must be exactly {', '.join(sorted(CHAPTER))}")
 slug=chapter.get("slug")
 if not isinstance(slug,str) or not re.fullmatch(r"[A-Za-z0-9._-]+",slug):return errors+[f"{package_path}: invalid chapter.slug"]
 number=chapter.get("number")
 if number is not None and (not isinstance(number,int) or isinstance(number,bool) or number<1):errors.append(f"{package_path}: chapter.number must be a positive integer or null")
 if not isinstance(chapter.get("title"),str):errors.append(f"{package_path}: chapter.title must be a string")
 if not isinstance(chapter.get("source_sha256"),str) or not re.fullmatch(r"[a-f0-9]{64}",chapter.get("source_sha256","")):errors.append(f"{package_path}: invalid chapter.source_sha256")
 char_count=chapter.get("source_characters")
 if not isinstance(char_count,int) or isinstance(char_count,bool) or char_count<0:errors.append(f"{package_path}: invalid chapter.source_characters")
 source=site_root/"novels"/work_id/"data"/"chapter-text"/f"{slug}.txt"
 if not source.is_file():return errors+[f"{package_path}: source chapter not found: {source}"]
 raw=source.read_bytes()
 try:text=raw.decode("utf-8")
 except UnicodeDecodeError as exc:return errors+[f"{package_path}: source chapter is not valid UTF-8: {exc}"]
 digest=hashlib.sha256(raw).hexdigest()
 if chapter.get("source_sha256")!=digest:errors.append(f"{package_path}: source_sha256 mismatch; package is stale or points to altered text")
 if char_count!=len(text):errors.append(f"{package_path}: source_characters mismatch")
 review=package.get("review")
 if not isinstance(review,dict):return errors+[f"{package_path}: review must be an object"]
 if set(review)!=REVIEW:errors.append(f"{package_path}: review fields must be exactly {', '.join(sorted(REVIEW))}")
 status=review.get("status")
 if not isinstance(status,str) or status not in STATUSES:errors.append(f"{package_path}: invalid review status")
 if not isinstance(review.get("reviewer"),str):errors.append(f"{package_path}: review.reviewer must be a string")
 if not isinstance(review.get("notes"),str):errors.append(f"{package_path}: review.notes must be a string")
 reviewed_at=review.get("reviewed_at")
 if reviewed_at is not None:
  if not isinstance(reviewed_at,str):errors.append(f"{package_path}: review.reviewed_at must be an ISO 8601 string or null")
  else:
   try:datetime.fromisoformat(reviewed_at.replace("Z","+00:00"))
   except ValueError:errors.append(f"{package_path}: review.reviewed_at is not valid ISO 8601")
 if status=="accepted":
  if not str(review.get("reviewer","")).strip():errors.append(f"{package_path}: accepted package requires reviewer")
  if not reviewed_at:errors.append(f"{package_path}: accepted package requires reviewed_at")
 ids=set();record_count=0
 for group,required in ROW_FIELDS.items():
  rows=package.get(group)
  if not isinstance(rows,list):errors.append(f"{package_path}: {group} must be an array");continue
  for index,row in enumerate(rows):
   label=f"{group}[{index}]"
   if not isinstance(row,dict):errors.append(f"{package_path}: {label} must be an object");continue
   record_count+=1
   if set(row)!=required:errors.append(f"{package_path}: {label} fields must be exactly {', '.join(sorted(required))}")
   rid=row.get("id")
   if not isinstance(rid,str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]*",rid):errors.append(f"{package_path}: {label} has invalid id")
   elif rid in ids:errors.append(f"{package_path}: duplicate record id {rid}")
   else:ids.add(rid)
   if group=="entities":
    if not isinstance(row.get("name"),str) or not row["name"].strip():errors.append(f"{package_path}: {label} name is required")
    if not isinstance(row.get("type"),str) or row.get("type") not in ENTITY_TYPES:errors.append(f"{package_path}: {label} has invalid entity type")
    if not isinstance(row.get("description"),str):errors.append(f"{package_path}: {label} description must be a string")
   else:
    fields=("subject_id","predicate","object") if group=="facts" else ("source_id","predicate","target_id")
    for field in fields:
     if not isinstance(row.get(field),str) or not row[field].strip():errors.append(f"{package_path}: {label} {field} is required")
    if not isinstance(row.get("certainty"),str) or row.get("certainty") not in CERTAINTIES:errors.append(f"{package_path}: {label} has invalid certainty")
   evidence=row.get("evidence")
   if not isinstance(evidence,list) or not evidence:errors.append(f"{package_path}: {label} must contain evidence");continue
   for i,ev in enumerate(evidence):
    if not isinstance(ev,dict) or set(ev)!={"quote","start","end"}:
     errors.append(f"{package_path}: {label} evidence[{i}] must contain quote/start/end only");continue
    quote,start,end=ev.get("quote"),ev.get("start"),ev.get("end")
    if not isinstance(quote,str) or not quote:errors.append(f"{package_path}: {label} evidence[{i}] quote is empty");continue
    if not isinstance(start,int) or isinstance(start,bool) or not isinstance(end,int) or isinstance(end,bool) or start<0 or end<=start or end>len(text):
     errors.append(f"{package_path}: {label} evidence[{i}] offsets are out of range");continue
    if text[start:end]!=quote:errors.append(f"{package_path}: {label} evidence[{i}] quote does not match exact source offsets")
 if status=="accepted" and record_count==0:errors.append(f"{package_path}: accepted package contains no reviewed records")
 return errors

def main():
 if len(sys.argv) not in (2,3):raise SystemExit("Usage: validate_review_packages.py SITE_ROOT [PACKAGE_DIR]")
 site_root=Path(sys.argv[1]).resolve();package_dir=Path(sys.argv[2]).resolve() if len(sys.argv)==3 else Path("review-packages").resolve()
 packages=sorted(package_dir.rglob("*.json")) if package_dir.exists() else [];errors=[]
 for path in packages:errors.extend(validate_package(path,site_root))
 if errors:print("\n".join(errors));raise SystemExit(1)
 print(json.dumps({"status":"passed","packages_checked":len(packages),"evidence_policy":"exact quote and character offsets verified against source text","canon_policy":"only accepted packages can be published after independent GitHub PR approval"},ensure_ascii=False))
if __name__=="__main__":main()
