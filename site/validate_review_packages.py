#!/usr/bin/env python3
"""Validate curator packages against the exact generated chapter source."""
import hashlib, json, re, sys
from pathlib import Path

def validate_package(package_path: Path, site_root: Path) -> list[str]:
    errors=[]
    try: package=json.loads(package_path.read_text(encoding="utf-8"))
    except Exception as exc: return [f"{package_path}: invalid JSON: {exc}"]
    if package.get("schema_version")!="1.0.0": errors.append(f"{package_path}: unsupported schema_version")
    work_id=package.get("work_id"); chapter=package.get("chapter") or {}; slug=chapter.get("slug")
    if not isinstance(work_id,str) or not re.fullmatch(r"[A-Za-z0-9_-]+",work_id): return errors+[f"{package_path}: invalid work_id"]
    if not isinstance(slug,str) or not re.fullmatch(r"[A-Za-z0-9._-]+",slug): return errors+[f"{package_path}: invalid chapter.slug"]
    source=site_root/"novels"/work_id/"data"/"chapter-text"/f"{slug}.txt"
    if not source.is_file(): return errors+[f"{package_path}: source chapter not found: {source}"]
    raw=source.read_bytes()
    try: text=raw.decode("utf-8")
    except UnicodeDecodeError as exc: return errors+[f"{package_path}: source chapter is not valid UTF-8: {exc}"]
    digest=hashlib.sha256(raw).hexdigest()
    if chapter.get("source_sha256")!=digest: errors.append(f"{package_path}: source_sha256 mismatch; package is stale or points to altered text")
    if chapter.get("source_characters")!=len(text): errors.append(f"{package_path}: source_characters mismatch")
    ids=set()
    for group in ("entities","facts","relations"):
        rows=package.get(group,[])
        if not isinstance(rows,list): errors.append(f"{package_path}: {group} must be an array"); continue
        for row in rows:
            rid=row.get("id") if isinstance(row,dict) else None
            if not isinstance(rid,str) or not rid: errors.append(f"{package_path}: {group} row has missing id")
            elif rid in ids: errors.append(f"{package_path}: duplicate record id {rid}")
            else: ids.add(rid)
            evidence=row.get("evidence",[]) if isinstance(row,dict) else []
            if not evidence: errors.append(f"{package_path}: {group}/{rid} has no evidence")
            for i,ev in enumerate(evidence):
                if not isinstance(ev,dict): errors.append(f"{package_path}: {group}/{rid} evidence[{i}] is invalid"); continue
                quote=ev.get("quote"); start,end=ev.get("start"),ev.get("end")
                if not isinstance(quote,str) or not quote: errors.append(f"{package_path}: {group}/{rid} evidence[{i}] quote is empty"); continue
                if not isinstance(start,int) or not isinstance(end,int) or start<0 or end<=start or end>len(text):
                    errors.append(f"{package_path}: {group}/{rid} evidence[{i}] offsets are out of range"); continue
                if text[start:end]!=quote: errors.append(f"{package_path}: {group}/{rid} evidence[{i}] quote does not match exact source offsets")
    review=package.get("review") or {}
    if review.get("status")=="accepted":
        if not str(review.get("reviewer","")).strip(): errors.append(f"{package_path}: accepted package requires reviewer")
        if not review.get("reviewed_at"): errors.append(f"{package_path}: accepted package requires reviewed_at")
        if not any((package.get(k) or []) for k in ("entities","facts","relations")): errors.append(f"{package_path}: accepted package contains no reviewed records")
    return errors

def main():
    if len(sys.argv) not in (2,3): raise SystemExit("Usage: validate_review_packages.py SITE_ROOT [PACKAGE_DIR]")
    site_root=Path(sys.argv[1]).resolve(); package_dir=Path(sys.argv[2]).resolve() if len(sys.argv)==3 else Path("review-packages").resolve()
    packages=sorted(package_dir.rglob("*.json")) if package_dir.exists() else []; errors=[]
    for path in packages: errors.extend(validate_package(path,site_root))
    if errors: print("\n".join(errors)); raise SystemExit(1)
    print(json.dumps({"status":"passed","packages_checked":len(packages),"evidence_policy":"exact quote and character offsets verified against source text","canon_policy":"review packages are not auto-published as canon"},ensure_ascii=False))
if __name__=="__main__": main()
