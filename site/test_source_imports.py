import base64
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from validate_source_imports import validate, ValidationError


def make_package(raw: bytes):
    text = raw.decode("utf-8")
    matches = list(__import__("re").finditer(r"^(第[ \t]*[0-9０-９零〇一二三四五六七八九十百千萬万两兩]+章(?:[ \t]*[:：、.．\-—][ \t]*|[ \t]+|$)[^\r\n]*|Chapter[ \t]+\d+(?:[ \t]*[:：.．\-—][ \t]*|[ \t]+|$)[^\r\n]*)[ \t]*\r?$", text, __import__("re").I | __import__("re").M))
    encoder = lambda s: len(s.encode("utf-8"))
    chapters = []
    if not matches:
        chapters.append({"ordinal": 1, "kind": "fulltext", "chapterKey": "1", "title": "sample", "body": text, "source_start_byte": 0, "source_end_byte": len(raw)})
    else:
        if matches[0].start():
            body = text[:matches[0].start()]
            chapters.append({"ordinal": 0, "kind": "preface", "chapterKey": "preface", "title": "前言／序文", "body": body, "source_start_byte": 0, "source_end_byte": encoder(body)})
        for i, match in enumerate(matches):
            end = matches[i+1].start() if i+1 < len(matches) else len(text)
            start_body = match.end()
            body = text[start_body:end]
            if body.startswith("\r\n"):
                body = body[2:]
            elif body.startswith("\n"):
                body = body[1:]
            title = match.group(0).strip()
            key_match = __import__("re").search(r"第\s*([0-9０-９零〇一二三四五六七八九十百千萬万两兩]+)章|Chapter\s+(\d+)", title, __import__("re").I)
            key = next((x for x in key_match.groups() if x), str(i+1))
            chapters.append({"ordinal": len(chapters)+1, "kind": "chapter", "chapterKey": key, "title": title, "body": body, "source_start_byte": encoder(text[:match.start()]), "source_end_byte": encoder(text[:end])})
    for c in chapters:
        body = c.pop("body")
        c["charCount"] = len(body)
        c["sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return {
        "schema_version": "gnlep-source-import/v1",
        "source": {"file_name": "sample.txt", "media_type": "text/plain", "encoding": "base64", "byte_size": len(raw), "unicode_char_count": len(text), "sha256": hashlib.sha256(raw).hexdigest(), "raw_base64": base64.b64encode(raw).decode()},
        "created_at": "2026-12-15T00:00:00Z",
        "chapter_count": len(chapters),
        "chapters": chapters,
    }


class SourceImportTests(unittest.TestCase):
    def write(self, pkg):
        tmp = tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".json", delete=False)
        json.dump(pkg, tmp, ensure_ascii=False)
        tmp.close()
        self.addCleanup(lambda: Path(tmp.name).unlink(missing_ok=True))
        return Path(tmp.name)

    def test_valid_utf8_crlf_preface_and_chapters(self):
        raw = "序文🌙\r\n第1章 初始\r\n正文一。\r\n第2章 啟程\r\n正文二。".encode()
        pkg = make_package(raw)
        result = validate(self.write(pkg))
        self.assertEqual(result["status"], "valid")
        self.assertEqual(result["chapters"], 3)

    def test_valid_bom_preserved(self):
        raw = b"\xef\xbb\xbf" + "第1章 起點\n正文".encode()
        pkg = make_package(raw)
        self.assertEqual(validate(self.write(pkg))["status"], "valid")

    def test_source_hash_tampering_rejected(self):
        pkg = make_package("第1章 起點\n正文".encode())
        pkg["source"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValidationError, "SHA-256 mismatch"):
            validate(self.write(pkg))

    def test_source_body_tampering_rejected_even_when_source_hash_is_recomputed(self):
        original = "第1章 起點\n正文".encode()
        pkg = make_package(original)
        tampered = original.replace("正文".encode(), "錯字".encode())
        pkg["source"]["raw_base64"] = base64.b64encode(tampered).decode()
        pkg["source"]["byte_size"] = len(tampered)
        pkg["source"]["sha256"] = hashlib.sha256(tampered).hexdigest()
        with self.assertRaisesRegex(ValidationError, "body SHA-256 mismatch"):
            validate(self.write(pkg))

    def test_offset_gap_rejected(self):
        pkg = make_package("第1章 起點\n正文一\n第2章 後續\n正文二".encode())
        pkg["chapters"][1]["source_start_byte"] += 1
        with self.assertRaisesRegex(ValidationError, "gap or overlap"):
            validate(self.write(pkg))

    def test_byte_offsets_cannot_split_utf8_codepoints(self):
        pkg = make_package("前言🌙\n第1章 起點\n正文".encode())
        split_at = pkg["chapters"][0]["source_end_byte"] - 2
        pkg["chapters"][0]["source_end_byte"] = split_at
        pkg["chapters"][1]["source_start_byte"] = split_at
        with self.assertRaisesRegex(ValidationError, "split a UTF-8 sequence"):
            validate(self.write(pkg))

    def test_chapter_count_mismatch_rejected(self):
        pkg = make_package("第1章 起點\n正文".encode())
        pkg["chapter_count"] = 99
        with self.assertRaisesRegex(ValidationError, "chapter_count mismatch"):
            validate(self.write(pkg))

    def test_invalid_utf8_rejected(self):
        pkg = make_package("第1章 起點\n正文".encode())
        pkg["source"]["raw_base64"] = base64.b64encode(b"\xff").decode()
        pkg["source"]["byte_size"] = 1
        pkg["source"]["sha256"] = hashlib.sha256(b"\xff").hexdigest()
        with self.assertRaisesRegex(ValidationError, "not valid UTF-8"):
            validate(self.write(pkg))


if __name__ == "__main__":
    unittest.main()
