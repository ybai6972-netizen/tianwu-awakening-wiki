#!/usr/bin/env python3
"""Build a deterministic public canon index from accepted, source-verified review packages.

Draft/reviewed/rejected packages remain review artifacts and are never published as canon.
"""
from __future__ import annotations
import json, sys
from pathlib import Path
from validate_review_packages import validate_package

def stable_write(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    encoded=json.dumps(value,ensure_ascii=False,indent=2,sort_keys=True)+"\n"
    tmp=path.with_suffix(path.suffix+".tmp")
    tmp.write_text(encoded,encoding="utf-8")
    tmp.replace(path)

def build(site_root: Path, package_dir: Path) -> dict:
    errors=[]
    packages=[]
    entities: dict[str,dict]={}
    facts: dict[str,dict]={}
    relations: dict[str,dict]={}
    for path in sorted(package_dir.rglob("*.json")) if package_dir.exists() else []:
        errors.extend(validate_package(path,site_root))
        try: pkg=json.loads(path.read_text(encoding="utf-8"))
        except Exception: continue
        if (pkg.get("review") or {}).get("status")!="accepted":
            continue
        work_id=pkg["work_id"]
        chapter=pkg["chapter"]
        package_id=f"{work_id}:{chapter['slug']}"
        packages.append({"package_id":package_id,"work_id":work_id,"chapter":chapter,
                         "review":pkg["review"],"source_package":path.relative_to(package_dir).as_posix()})
        for group,target in (("entities",entities),("facts",facts),("relations",relations)):
            for row in pkg.get(group,[]):
                record_id=row["id"]
                enriched={**row,"work_id":work_id,"provenance":{
                    "package_id":package_id,"chapter_slug":chapter["slug"],
                    "chapter_number":chapter.get("number"),"source_sha256":chapter["source_sha256"],
                    "reviewer":pkg["review"]["reviewer"],"reviewed_at":pkg["review"]["reviewed_at"]}}
                if group=="entities" and record_id in target:
                    prior=target[record_id]
                    if any(prior.get(k)!=enriched.get(k) for k in ("work_id","name","type","description")):
                        errors.append(f"{path}: conflicting canonical entity definition for {record_id}")
                    else:
                        known={(e["chapter_slug"],e["quote"],e["start"],e["end"]) for e in prior["evidence"]}
                        for ev in enriched["evidence"]:
                            key=(chapter["slug"],ev["quote"],ev["start"],ev["end"])
                            if key not in known:
                                prior["evidence"].append({**ev,"chapter_slug":chapter["slug"]})
                                known.add(key)
                    continue
                if record_id in target:
                    errors.append(f"{path}: duplicate accepted {group} id {record_id}")
                    continue
                enriched["evidence"]=[{**ev,"chapter_slug":chapter["slug"]} for ev in enriched.get("evidence",[])]
                target[record_id]=enriched
    if errors:
        raise ValueError("\n".join(errors))
    entity_ids=set(entities)
    for rid,row in facts.items():
        if row["subject_id"] not in entity_ids:
            errors.append(f"fact {rid}: subject entity {row['subject_id']} is not accepted in this work")
    for rid,row in relations.items():
        if row["source_id"] not in entity_ids or row["target_id"] not in entity_ids:
            errors.append(f"relation {rid}: both endpoints must be accepted entities in this work")
    if errors: raise ValueError("\n".join(errors))
    work_ids={p.name for p in (site_root/"novels").iterdir() if p.is_dir()} if (site_root/"novels").exists() else set()
    work_ids.update(p["work_id"] for p in packages)
    outputs={}
    for work_id in sorted(work_ids):
        work_packages=[p for p in packages if p["work_id"]==work_id]
        work_entities={k:v for k,v in entities.items() if v["work_id"]==work_id}
        work_facts={k:v for k,v in facts.items() if v["work_id"]==work_id}
        work_relations={k:v for k,v in relations.items() if v["work_id"]==work_id}
        output={"schema_version":"1.0.0","work_id":work_id,
          "policy":"Only accepted packages with verified source hashes, exact quote offsets and a matching GitHub PR approval are included. This file is generated; edit source review packages instead.",
          "counts":{"accepted_packages":len(work_packages),"entities":len(work_entities),"facts":len(work_facts),"relations":len(work_relations)},
          "packages":work_packages,"entities":sorted(work_entities.values(),key=lambda x:x["id"]),
          "facts":sorted(work_facts.values(),key=lambda x:x["id"]),
          "relations":sorted(work_relations.values(),key=lambda x:x["id"])}
        path=site_root/"novels"/work_id/"data"/"accepted-canon.json"
        stable_write(path,output)
        outputs[work_id]=output["counts"]
    return {"status":"passed","accepted_packages":len(packages),"works":outputs}
if __name__=="__main__":
    if len(sys.argv)!=3: raise SystemExit("Usage: build_accepted_canon.py SITE_ROOT PACKAGE_DIR")
    try: result=build(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
    except Exception as exc: print(str(exc),file=sys.stderr); raise SystemExit(1)
    print(json.dumps(result,ensure_ascii=False,sort_keys=True))
