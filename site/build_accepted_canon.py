#!/usr/bin/env python3
"""Build deterministic public canon indexes from accepted, source-verified review packages.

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
    package_ids=set()
    entities: dict[tuple[str,str],dict]={}
    facts: dict[tuple[str,str],dict]={}
    relations: dict[tuple[str,str],dict]={}
    for path in sorted(package_dir.rglob("*.json")) if package_dir.exists() else []:
        package_errors=validate_package(path,site_root)
        if package_errors:
            errors.extend(package_errors)
            continue
        try: pkg=json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"{path}: unable to read validated package: {exc}")
            continue
        if (pkg.get("review") or {}).get("status")!="accepted":
            continue
        work_id=pkg["work_id"]
        chapter=pkg["chapter"]
        package_id=f"{work_id}:{chapter['slug']}"
        if package_id in package_ids:
            errors.append(f"{path}: duplicate accepted review package {package_id}")
            continue
        package_ids.add(package_id)
        packages.append({"package_id":package_id,"work_id":work_id,"chapter":chapter,
                         "review":pkg["review"],"source_package":path.relative_to(package_dir).as_posix()})
        for group,target in (("entities",entities),("facts",facts),("relations",relations)):
            for row in pkg.get(group,[]):
                record_id=row["id"]
                key=(work_id,record_id)
                evidence_provenance={"package_id":package_id,"reviewer":pkg["review"]["reviewer"],
                    "reviewed_at":pkg["review"]["reviewed_at"],"source_sha256":chapter["source_sha256"]}
                enriched={**row,"work_id":work_id,"provenance":{
                    "package_id":package_id,"chapter_slug":chapter["slug"],
                    "chapter_number":chapter.get("number"),"source_sha256":chapter["source_sha256"],
                    "reviewer":pkg["review"]["reviewer"],"reviewed_at":pkg["review"]["reviewed_at"]}}
                if group=="entities" and key in target:
                    prior=target[key]
                    if any(prior.get(k)!=enriched.get(k) for k in ("work_id","name","type","description")):
                        errors.append(f"{path}: conflicting canonical entity definition for {record_id} in {work_id}")
                    else:
                        known={(e["chapter_slug"],e["quote"],e["start"],e["end"]) for e in prior["evidence"]}
                        for ev in enriched["evidence"]:
                            evidence_key=(chapter["slug"],ev["quote"],ev["start"],ev["end"])
                            if evidence_key not in known:
                                prior["evidence"].append({**ev,"chapter_slug":chapter["slug"],"provenance":evidence_provenance})
                                known.add(evidence_key)
                    continue
                if key in target:
                    errors.append(f"{path}: duplicate accepted {group} id {record_id} in {work_id}")
                    continue
                enriched["evidence"]=[{**ev,"chapter_slug":chapter["slug"],"provenance":evidence_provenance} for ev in enriched.get("evidence",[])]
                target[key]=enriched
    if errors:
        raise ValueError("\n".join(errors))
    for (work_id,rid),row in facts.items():
        if (work_id,row["subject_id"]) not in entities:
            errors.append(f"fact {rid} in {work_id}: subject entity {row['subject_id']} is not accepted in this work")
    for (work_id,rid),row in relations.items():
        if (work_id,row["source_id"]) not in entities or (work_id,row["target_id"]) not in entities:
            errors.append(f"relation {rid} in {work_id}: both endpoints must be accepted entities in this work")
    if errors: raise ValueError("\n".join(errors))
    work_ids={p.name for p in (site_root/"novels").iterdir() if p.is_dir()} if (site_root/"novels").exists() else set()
    work_ids.update(p["work_id"] for p in packages)
    outputs={}
    for work_id in sorted(work_ids):
        work_packages=[p for p in packages if p["work_id"]==work_id]
        work_entities=sorted((v for (wid,_),v in entities.items() if wid==work_id),key=lambda x:x["id"])
        work_facts=sorted((v for (wid,_),v in facts.items() if wid==work_id),key=lambda x:x["id"])
        work_relations=sorted((v for (wid,_),v in relations.items() if wid==work_id),key=lambda x:x["id"])
        output={"schema_version":"1.0.0","work_id":work_id,
          "policy":"Only accepted packages with verified source hashes, exact quote offsets and a matching GitHub PR approval are included. This file is generated; edit source review packages instead.",
          "counts":{"accepted_packages":len(work_packages),"entities":len(work_entities),"facts":len(work_facts),"relations":len(work_relations)},
          "packages":work_packages,"entities":work_entities,"facts":work_facts,"relations":work_relations}
        stable_write(site_root/"novels"/work_id/"data"/"accepted-canon.json",output)
        outputs[work_id]=output["counts"]
    return {"status":"passed","accepted_packages":len(packages),"works":outputs}
if __name__=="__main__":
    if len(sys.argv)!=3: raise SystemExit("Usage: build_accepted_canon.py SITE_ROOT PACKAGE_DIR")
    try: result=build(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
    except Exception as exc: print(str(exc),file=sys.stderr); raise SystemExit(1)
    print(json.dumps(result,ensure_ascii=False,sort_keys=True))
