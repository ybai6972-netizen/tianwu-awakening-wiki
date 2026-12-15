#!/usr/bin/env python3
"""Convert source-reviewed chapter notes into evidence-offset draft packages.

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
        if not re.fullmatch(r"[0-9]+\.json", analysis_path.name):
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
            entity_id = f"{kind}-{len(entities) + 1:03d}"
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
            if not isinstance(obj, str) or not obj.strip():
                return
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

        def find_entity(name):
            return next((row["id"] for row in entities if row["name"] == name), None)

        characters, character_rows = {}, {}
        for row in analysis.get("characters", []):
            entity_id = add_entity(row["name"], "character", row.get("role", "未明角色"), row.get("evidence", []))
            characters[row["name"]] = entity_id
            character_rows[row["name"]] = row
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

        # Infer named organizations from a character's explicit role wording (e.g. "趙家公子").
        family_relations = []
        for name, row in character_rows.items():
            role = row.get("role", "")
            organization_names = re.findall(r"[\u4e00-\u9fff]{1,8}(?:家|宗|門|會|盟|院|局|軍|府)", role)
            for organization in dict.fromkeys(organization_names):
                matching_evidence = [ev for ev in row.get("evidence", []) if organization in ev.get("quote", "")]
                if matching_evidence:
                    org_id = add_entity(organization, "organization", f"本章角色身分描述中提及的組織／家族：{organization}。", matching_evidence)
                    family_relations.append((characters[name], org_id, matching_evidence))

        locations = {}
        for row in analysis.get("locations", []):
            entity_id = add_entity(row["name"], "place", row.get("type", "地點"), row.get("evidence", []))
            locations[row["name"]] = entity_id
            add_fact(entity_id, "地點類型", row.get("type", "未明"), "explicit", row.get("evidence", []))

        items, item_rows = {}, {}
        for row in analysis.get("items", []):
            entity_id = add_entity(row["name"], "item", row.get("description", ""), row.get("evidence", []))
            items[row["name"]] = entity_id
            item_rows[row["name"]] = row
            add_fact(entity_id, "物品資訊", row.get("description", ""), "explicit", row.get("evidence", []))

        for row in analysis.get("worldbuilding", []):
            entity_id = add_entity(row["topic"], "concept", "；".join(row.get("facts", [])), row.get("evidence", []))
            add_fact(entity_id, "世界觀設定", "；".join(row.get("facts", [])), "explicit", row.get("evidence", []))

        events = {}
        for row in analysis.get("events", []):
            entity_id = add_entity(row["name"], "concept", row.get("outcome", ""), row.get("evidence", []))
            events[row["name"]] = (entity_id, row)
            add_fact(entity_id, "事件結果", row.get("outcome", ""), "explicit", row.get("evidence", []))

        for row in analysis.get("foreshadowing_candidates", []):
            name = "伏筆候選：" + row["id"]
            entity_id = add_entity(name, "concept", row.get("clue", ""), row.get("evidence", []))
            add_fact(entity_id, "待追蹤問題", row.get("possible_question", ""), "uncertain", row.get("evidence", []))

        # Convert chapter-local inferences into relations only when another named entity is explicit in the claim.
        for name, row in character_rows.items():
            for inference in row.get("inference", []):
                target_name = next((candidate for candidate in characters if candidate != name and candidate in inference.get("claim", "")), None)
                line_numbers = []
                for basis in inference.get("basis", []):
                    match = re.search(r"第\s*(\d+)\s*行", basis)
                    if match:
                        line_numbers.append(int(match.group(1)))
                if target_name and line_numbers:
                    add_relation(characters[name], inference["claim"], characters[target_name], "strongly_implied", line_evidence(line_numbers))

        for source_id, organization_id, ev in family_relations:
            add_relation(source_id, "角色身分顯示其隸屬於", organization_id, "explicit", ev)

        # If a character and an item share the same source line, retain that as an uncertain association.
        for character_name, character_row in character_rows.items():
            character_lines = {ev.get("line") for ev in character_row.get("evidence", [])}
            for item_name, item_row in item_rows.items():
                common = character_lines & {ev.get("line") for ev in item_row.get("evidence", [])}
                if common:
                    records = [ev for ev in character_row.get("evidence", []) if ev.get("line") in common]
                    add_relation(characters[character_name], "同句提及（持有或接觸關係待確認）", items[item_name], "uncertain", records)

        # Events provide generic participant and location edges without assuming a causal relationship.
        for event_name, (event_id, row) in events.items():
            for participant in row.get("participants", []):
                target_id = find_entity(participant)
                if not target_id:
                    target_id = add_entity(participant, "other", "本章事件中提及的參與者，具體身分未明。", row.get("evidence", []))
                add_relation(event_id, "事件參與者", target_id, "explicit", row.get("evidence", []))
            location_text = row.get("location", "")
            for location_name, location_id in locations.items():
                if location_name in location_text:
                    add_relation(event_id, "事件發生地點", location_id, "explicit", row.get("evidence", []))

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
                    "由來源核驗章節分析草案轉換；本工具只轉換有明確原文證據的資料，"
                    "不代表獨立人工覆核或已接受正典。推論保留 certainty 標記；"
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
