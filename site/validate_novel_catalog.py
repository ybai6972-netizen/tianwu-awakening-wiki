#!/usr/bin/env python3
"""Validate every work registered in the single GNLEP static site catalog."""
from __future__ import annotations
import json
import re
import sys
from pathlib import Path


class CatalogError(Exception):
    pass


def require(ok: bool, message: str) -> None:
    if not ok:
        raise CatalogError(message)


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise CatalogError(f"{path}: invalid or unreadable JSON: {exc}") from exc


def validate(root: Path) -> dict:
    catalog_path = root / "novels.json"
    catalog = load_json(catalog_path)
    require(type(catalog) is list and len(catalog) > 0, "novels.json must be a non-empty array")
    seen = set()
    results = []
    for index, item in enumerate(catalog):
        require(type(item) is dict, f"catalog item {index} must be an object")
        work_id = item.get("id")
        require(isinstance(work_id, str) and re.fullmatch(r"[a-z0-9][a-z0-9-]{0,62}", work_id), f"catalog item {index} has invalid work id")
        require(work_id not in seen, f"duplicate work id: {work_id}")
        seen.add(work_id)
        require(isinstance(item.get("title"), str) and item["title"].strip(), f"{work_id}: title is required")
        base = root / "novels" / work_id
        require(base.is_dir(), f"{work_id}: work directory is missing")
        require((base / "index.html").is_file(), f"{work_id}: work index.html is missing")
        pages = list((base / "chapters").glob("*.html")) if (base / "chapters").is_dir() else []
        require(pages, f"{work_id}: no chapter HTML pages")
        data = base / "data"
        required_files = [
            "meta.json", "chapters.json", "chapter-manifest.json", "chapter-audit.json",
            "chapter-ledger.json", "chapter-analysis-queue.json", "chapter-analysis-drafts.json",
            "chapter-segment-index.json", "entity-registry.json", "entity-cooccurrence.json",
            "processing-checkpoint.json", "fulltext-index.json", "full-book.txt",
            "neu-modules.json", "accepted-canon.json",
        ]
        for name in required_files:
            require((data / name).is_file(), f"{work_id}: missing data/{name}")
        chapters = load_json(data / "chapters.json")
        manifest = load_json(data / "chapter-manifest.json")
        audit = load_json(data / "chapter-audit.json")
        fulltext = load_json(data / "fulltext-index.json")
        drafts = load_json(data / "chapter-analysis-drafts.json")
        ledger = load_json(data / "chapter-ledger.json")
        queue = load_json(data / "chapter-analysis-queue.json")
        segments = load_json(data / "chapter-segment-index.json")
        canon = load_json(data / "accepted-canon.json")
        require(type(chapters) is list, f"{work_id}: chapters.json must be an array")
        count = len(chapters)
        require(len(manifest) == count, f"{work_id}: chapter manifest count {len(manifest)} != source chapter count {count}")
        require(len(pages) == count, f"{work_id}: chapter HTML count {len(pages)} != source chapter count {count}")
        text_dir = data / "chapter-text"
        text_files = list(text_dir.glob("*.txt")) if text_dir.is_dir() else []
        require(len(text_files) == count, f"{work_id}: chapter text file count {len(text_files)} != source chapter count {count}")
        require(fulltext.get("chapter_count") == count, f"{work_id}: fulltext index chapter count mismatch")
        require(drafts.get("chapter_count") == count, f"{work_id}: chapter analysis draft count mismatch")
        require(ledger.get("chapter_count") == count, f"{work_id}: chapter ledger count mismatch")
        require(queue.get("chapter_count") == count, f"{work_id}: analysis queue chapter count mismatch")
        require(segments.get("chapter_count") == count, f"{work_id}: segmentation chapter count mismatch")
        require(audit.get("chapter_pages") == count, f"{work_id}: chapter audit page count mismatch")
        require(canon.get("work_id") == work_id, f"{work_id}: accepted canon index work_id mismatch")
        require(isinstance(item.get("href"), str) and item["href"].rstrip("/").endswith(f"/novels/{work_id}"), f"{work_id}: catalog href must point to this work directory")
        results.append({"work_id": work_id, "title": item["title"], "chapters": count, "html_pages": len(pages), "text_files": len(text_files), "status": "valid"})
    return {"status": "passed", "works": len(results), "catalog": results}


if __name__ == "__main__":
    try:
        print(json.dumps(validate(Path(sys.argv[1]).resolve()), ensure_ascii=False, indent=2))
    except Exception as exc:
        print(json.dumps({"status": "failed", "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        raise SystemExit(1)
