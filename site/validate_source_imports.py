#!/usr/bin/env python3
"""Validate GNLEP browser-exported source import packages without modifying them."""
from __future__ import annotations
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import sys

SCHEMA = "gnlep-source-import/v1"
HEX64 = re.compile(r"^[a-f0-9]{64}$")
TOP_KEYS = {"schema_version", "source", "created_at", "chapter_count", "chapters"}
SOURCE_KEYS = {"file_name", "media_type", "encoding", "byte_size", "unicode_char_count", "sha256", "raw_base64"}
CHAPTER_KEYS = {"ordinal", "kind", "chapterKey", "title", "body", "charCount", "sha256", "source_start_byte", "source_end_byte"}


class ValidationError(Exception):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValidationError(message)


def validate(path: Path) -> dict:
    try:
        pkg = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise ValidationError(f"invalid UTF-8 JSON: {exc}") from exc
    require(type(pkg) is dict and set(pkg) == TOP_KEYS, "top-level keys do not match schema")
    require(pkg["schema_version"] == SCHEMA, "unsupported schema_version")
    require(isinstance(pkg["created_at"], str) and bool(pkg["created_at"]), "created_at must be a non-empty string")
    source = pkg["source"]
    require(type(source) is dict and set(source) == SOURCE_KEYS, "source keys do not match schema")
    require(isinstance(source["file_name"], str) and source["file_name"].lower().endswith(".txt"), "source file_name must end in .txt")
    require(isinstance(source["media_type"], str), "source media_type must be a string")
    require(source["encoding"] == "base64", "source encoding must be base64")
    require(isinstance(source["raw_base64"], str), "raw_base64 must be a string")
    require(type(source["byte_size"]) is int and source["byte_size"] >= 0, "byte_size must be a non-negative integer")
    require(type(source["unicode_char_count"]) is int and source["unicode_char_count"] >= 0, "unicode_char_count must be a non-negative integer")
    require(isinstance(source["sha256"], str) and HEX64.fullmatch(source["sha256"]), "invalid source SHA-256")
    try:
        raw = base64.b64decode(source["raw_base64"], validate=True)
    except Exception as exc:
        raise ValidationError(f"invalid raw_base64: {exc}") from exc
    require(len(raw) == source["byte_size"], "source byte_size does not match raw bytes")
    require(hashlib.sha256(raw).hexdigest() == source["sha256"], "source SHA-256 mismatch")
    try:
        text = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise ValidationError(f"source bytes are not valid UTF-8: {exc}") from exc
    require(len(text) == source["unicode_char_count"], "source Unicode character count mismatch")

    chapters = pkg["chapters"]
    require(type(chapters) is list and len(chapters) > 0, "chapters must be a non-empty array")
    require(type(pkg["chapter_count"]) is int and pkg["chapter_count"] == len(chapters), "chapter_count mismatch")
    cursor = 0
    previous_ordinal = -1
    for index, chapter in enumerate(chapters):
        require(type(chapter) is dict and set(chapter) == CHAPTER_KEYS, f"chapter[{index}] keys do not match schema")
        require(type(chapter["ordinal"]) is int and chapter["ordinal"] > previous_ordinal, f"chapter[{index}] ordinal is not strictly increasing")
        previous_ordinal = chapter["ordinal"]
        require(isinstance(chapter["kind"], str) and chapter["kind"] in {"preface", "chapter", "fulltext"}, f"chapter[{index}] has invalid kind")
        require(isinstance(chapter["chapterKey"], str) and chapter["chapterKey"], f"chapter[{index}] chapterKey is empty")
        require(isinstance(chapter["title"], str) and chapter["title"], f"chapter[{index}] title is empty")
        require(isinstance(chapter["body"], str), f"chapter[{index}] body must be a string")
        require(type(chapter["charCount"]) is int and chapter["charCount"] == len(chapter["body"]), f"chapter[{index}] charCount mismatch")
        require(isinstance(chapter["sha256"], str) and HEX64.fullmatch(chapter["sha256"]), f"chapter[{index}] invalid SHA-256")
        body_bytes = chapter["body"].encode("utf-8")
        require(hashlib.sha256(body_bytes).hexdigest() == chapter["sha256"], f"chapter[{index}] body SHA-256 mismatch")
        start, end = chapter["source_start_byte"], chapter["source_end_byte"]
        require(type(start) is int and type(end) is int and 0 <= start <= end <= len(raw), f"chapter[{index}] invalid source byte offsets")
        require(start == cursor, f"chapter[{index}] source byte range has a gap or overlap at {cursor}")
        section = raw[start:end].decode("utf-8", errors="strict")
        if chapter["kind"] == "preface":
            require(index == 0 and start == 0, "preface must be the first source segment")
            require(section == chapter["body"], f"chapter[{index}] preface body differs from source")
        elif chapter["kind"] == "fulltext":
            require(len(chapters) == 1 and start == 0 and end == len(raw), "fulltext must be the only segment and cover the source")
            require(section == chapter["body"], f"chapter[{index}] fulltext body differs from source")
        else:
            heading, sep, tail = section.partition("\n")
            heading = heading.rstrip("\r")
            require(bool(sep), f"chapter[{index}] source segment has no heading line break")
            require(heading == chapter["title"], f"chapter[{index}] title differs from source heading")
            if tail.startswith("\r\n"):
                tail = tail[2:]
            elif tail.startswith("\n"):
                tail = tail[1:]
            require(tail == chapter["body"], f"chapter[{index}] body differs from source bytes")
        cursor = end
    require(cursor == len(raw), f"chapter segments cover {cursor} of {len(raw)} source bytes")
    return {"file": path.name, "chapters": len(chapters), "bytes": len(raw), "sha256": source["sha256"], "status": "valid"}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path, help="JSON file or directory containing source import JSON files")
    args = parser.parse_args()
    files = [args.path] if args.path.is_file() else sorted(args.path.rglob("*.json")) if args.path.is_dir() else []
    if not args.path.exists():
        print(json.dumps({"status": "valid", "packages": 0, "note": "source import directory does not exist yet"}))
        return 0
    results, errors = [], []
    for path in files:
        try:
            results.append(validate(path))
        except ValidationError as exc:
            errors.append({"file": path.name, "error": str(exc)})
    report = {"status": "failed" if errors else "valid", "packages": len(files), "validated": results, "errors": errors}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
