#!/usr/bin/env python3
"""Convert source-reviewed chapter notes into draft review packages with exact offsets.

Draft packages are never published to accepted canon. Every quote is resolved against
its numbered source line and verified again by validate_review_packages.py.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path


def convert(site_root: Path, work_id: str, analysis_dir: Path, output_dir: Path) -> list[dict]:
    data_dir = site_root / "novels" / work_id / "data"
    output_dir.mkdir(parents=True, exist_ok=True)
    results = []

    def load(path: Path):
        return json.loads(path.read_text(encoding="utf-8"))

    for analysis_path in sorted(analysis_dir.glob("*.json")):
        if not re.fullmatch(r"[0-9]+\\.json", analysis_path.name):
            continue
        analysis = load(analysis_path)
        slug = str(analysis.get("chapter_number") or analysis_path.stem)
        source_path = data_dir / "chapter-text" / f"{slug}.txt"
        if not source_path.is_file():
            raise FileNotFoundError(source_path)
        raw = source_path.read_bytes()
        source_text = raw.decode("utf-8", errors="strict")
        source_lines = source_text.splitlines(keepends=True)
        line_starts = []
        cursor = 0
        for line in source_lines:
            line_starts.append(cursor)
            cursor += len(line)

        def evidence(records):
            output = []
            for record in records or []:
                line_no = record.get("line")
                quote = record.get("quote")
                if (not isinstance(line_no, int) or isinstance(line_no, bool)
                        or line_no < 1 or line_no > len(source_lines)
                        or not isinstance(quote, str) or not quote):
                    raise ValueError(f"{analysis_path}: invalid evidence line/quote: {record!r}")
                line = source_lines[line_no - 1].rstrip("\r\n")
                pos = line.find(quote)
                if pos < 0:
                    raise ValueError(f"{analysis_path}: quote not found on source line {line_no}: {quote!r}")
                start = line_starts[line_no - 1] + pos
                end = start + len(quote)
                if source_text[start:end] != quote:
                    raise ValueError(f"{analysis_path}: quote offset mismatch on source line {line_no}")
                item = {"quote": quote, "start": start, "end": end}
                if item not in output:
                    output.append(item)
            if not output:
                raise ValueError(f"{analysis_path}: every record needs exact source evidence")
            return output

        def line_evidence(numbers):
            records = []
            for number in numbers:
                if number < 1 or number > len(source_lines):
                    raise ValueError(f"{analysis_path}: evidence line {number} out of range")
                quote = source_lines[number - 1].rstrip("\r\n").strip()
                if quote:
                    records.append({"line": number, "quote": quote})
            return evidence(records)

        entities, facts, relations = [], [], []
        entity_ids = {}

        def add_entity(name, kind, description, evidence_records):
            key = (kind, name)
            if key in entity_ids:
                return entity_ids[key]
            prefix = kind
            entity_id = f"{prefix}-{len(entities) + 1:03d}"
            entities.append({
                "id": entity_id,
                "name": name,
                "type": kind,
                "description": description,
                "evidence": evidence(evidence_records),
            })
            entity_ids[key] = entity_id
            return entity_id

        def add_fact(subject_id, predicate, obj, certainty, evidence_records):
            facts.append({
                "id": f"fact-{len(facts) + 1:03d}",
                "subject_id": subject_id,
                "predicate": predicate,
                "object": obj,
                "certainty": certainty,
                "evidence": evidence(evidence_records),
            })

        def add_relation(source_id, predicate, target_id, certainty, evidence_records):
            relations.append({
                "id": f"relation-{len(relations) + 1:03d}",
                "source_id": source_id,
                "predicate": predicate,
                "target_id": target_id,
                "certainty": certainty,
                "evidence": evidence(evidence_records),
            })

        characters = {}
        for row in analysis.get("characters", []):
            entity_id = add_entity(row["name"], "character", row.get("role", "未明角色"), row.get("evidence", []))
            characters[row["name"]] = entity_id
            confirmed = row.get("confirmed_information", [])
            if confirmed:
                add_fact(entity_id, "本章明確資訊", "；".join(confirmed), "explicit", row.get("evidence", []))
            for inference in row.get("inference", []):
                line_numbers = []
                for basis in inference.get("basis", []):
                    match = re.search(r"第\s*(\d+)\s*行", basis)
                    if match:
                        line_numbers.append(int(match.group(1)))
                if line_numbers:
                    add_fact(entity_id, "本章強推論", inference["claim"], "strongly_implied", line_evidence(line_numbers))

        # The family affiliation is explicit in the chapter's "趙家公子／少爺" wording.
        zhao_family = add_entity(
            "趙家", "organization", "趙明所屬家族；本章僅以趙家公子／少爺稱之。",
            [{"line": 10, "quote": "趙家少爺…就這麼死了"}, {"line": 23, "quote": "「趙家公子，趙明。」"}],
        )

        locations = {}
        for row in analysis.get("locations", []):
            entity_id = add_entity(row["name"], "place", row.get("type", "地點"), row.get("evidence", []))
            locations[row["name"]] = entity_id
            add_fact(entity_id, "地點類型", row.get("type", "未明"), "explicit", row.get("evidence", []))

        items = {}
        for row in analysis.get("items", []):
            entity_id = add_entity(row["name"], "item", row.get("description", ""), row.get("evidence", []))
            items[row["name"]] = entity_id
            add_fact(entity_id, "物品資訊", row.get("description", ""), "explicit", row.get("evidence", []))

        for row in analysis.get("worldbuilding", []):
            entity_id = add_entity(row["topic"], "concept", "；".join(row.get("facts", [])), row.get("evidence", []))
            add_fact(entity_id, "世界觀設定", "；".join(row.get("facts", [])), "explicit", row.get("evidence", []))

        for row in analysis.get("events", []):
            entity_id = add_entity(row["name"], "concept", row.get("outcome", ""), row.get("evidence", []))
            add_fact(entity_id, "事件結果", row.get("outcome", ""), "explicit", row.get("evidence", []))

        for row in analysis.get("foreshadowing_candidates", []):
            name = "伏筆候選：" + row["id"]
            entity_id = add_entity(name, "concept", row.get("clue", ""), row.get("evidence", []))
            add_fact(entity_id, "待追蹤問題", row.get("possible_question", ""), "uncertain", row.get("evidence", []))

        world_evidence = {
            "人類": [{"line": 78, "quote": "人類與異族，詭獸抗衡了千年之久"}],
            "異族": [{"line": 73, "quote": "千年前，次元裂縫開啟，異族進軍，詭獸肆虐。"}],
            "詭獸": [{"line": 73, "quote": "千年前，次元裂縫開啟，異族進軍，詭獸肆虐。"}],
        }
        for name, ev in world_evidence.items():
            add_entity(name, "concept", "本章世界背景中提及的群體。", ev)

        if "盡飛塵" in characters and "趙明" in characters:
            add_relation(
                characters["盡飛塵"], "可能是趙明死亡事件的行兇者", characters["趙明"], "strongly_implied",
                [
                    {"line": 22, "quote": "「小子，你可知道你殺的是誰？！」"},
                    {"line": 23, "quote": "「趙家公子，趙明。」"},
                    {"line": 57, "quote": "如果我今天把趙明殺了，明天是不是就沒有這些麻煩事了。"},
                ],
            )
            add_relation(
                characters["趙明"], "隸屬於", zhao_family, "explicit",
                [{"line": 10, "quote": "趙家少爺…就這麼死了"}, {"line": 23, "quote": "「趙家公子，趙明。」"}],
            )
            add_relation(
                characters["趙明"], "曾放話與盡飛塵約戰死池", characters["盡飛塵"], "explicit",
                [{"line": 51, "quote": "趙明已經放話了，說明天覺醒之後要跟你上死池啊。"}],
            )

        if "盡飛塵" in characters and items:
            card_id = next(iter(items.values()))
            add_relation(
                characters["盡飛塵"], "持有或把玩", card_id, "explicit",
                [{"line": 19, "quote": "一張銀白色的特殊卡牌"}, {"line": 50, "quote": "一張銀色的空白卡牌"}],
            )

        if all(name in locations for name in ("金陵市", "第二天物高中", "死池")):
            add_relation(locations["金陵市"], "設有", locations["第二天物高中"], "explicit",
                         [{"line": 6, "quote": "大夏，金陵市第二天物高中，死池。"}])
            add_relation(locations["第二天物高中"], "設有", locations["死池"], "explicit",
                         [{"line": 6, "quote": "大夏，金陵市第二天物高中，死池。"}])
        if all(name in locations for name in ("十江省", "金陵市")):
            add_relation(locations["金陵市"], "位於", locations["十江省"], "explicit",
                         [{"line": 33, "quote": "大夏，十江省，金陵市。"}])
        if all(name in locations for name in ("大夏", "十江省")):
            add_relation(locations["十江省"], "隸屬於", locations["大夏"], "explicit",
                         [{"line": 33, "quote": "大夏，十江省，金陵市。"}])

        known = {row["id"] for row in entities}
        for row in facts:
            if row["subject_id"] not in known:
                raise ValueError(f"{analysis_path}: fact subject does not exist: {row['subject_id']}")
        for row in relations:
            if row["source_id"] not in known or row["target_id"] not in known:
                raise ValueError(f"{analysis_path}: relation endpoint does not exist")

        package = {
            "schema_version": "1.0.0",
            "work_id": work_id,
            "chapter": {
                "slug": slug,
                "number": analysis.get("chapter_number"),
                "title": analysis.get("title", ""),
                "source_sha256": hashlib.sha256(raw).hexdigest(),
                "source_characters": len(source_text),
            },
            "review": {
                "status": "draft",
                "reviewer": "",
                "reviewed_at": None,
                "notes": (
                    "由既有 chapter-analysis-reviewed 草案轉換；原分析雖標示 source_reviewed_draft，"
                    "但未提供獨立覆核者身分與時間，因此本資料仍保持 draft，不視為已接受正典。"
                    "跨章一致性與來源授權仍待人工覆核。"
                ),
            },
            "entities": entities,
            "facts": facts,
            "relations": relations,
        }
        target = output_dir / f"chapter-{int(slug):04d}.json"
        target.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        results.append({
            "path": str(target), "entities": len(entities), "facts": len(facts),
            "relations": len(relations), "status": "draft",
        })
    print(json.dumps({"status": "passed", "packages": results}, ensure_ascii=False, indent=2))
    return results


def main():
    if len(sys.argv) != 5:
        raise SystemExit("Usage: build_review_package_drafts.py SITE_ROOT WORK_ID ANALYSIS_DIR OUTPUT_DIR")
    convert(Path(sys.argv[1]).resolve(), sys.argv[2], Path(sys.argv[3]).resolve(), Path(sys.argv[4]).resolve())


if __name__ == "__main__":
    main()
