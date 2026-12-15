import json
from pathlib import Path
import tempfile
import unittest

from validate_novel_catalog import validate, CatalogError


REQUIRED = [
    "meta.json", "chapters.json", "chapter-manifest.json", "chapter-audit.json",
    "chapter-ledger.json", "chapter-analysis-queue.json", "chapter-analysis-drafts.json",
    "chapter-segment-index.json", "entity-registry.json", "entity-cooccurrence.json",
    "processing-checkpoint.json", "fulltext-index.json", "full-book.txt",
    "neu-modules.json", "accepted-canon.json",
]


class NovelCatalogTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def add_work(self, work_id, title):
        base = self.root / "novels" / work_id
        (base / "chapters").mkdir(parents=True)
        data = base / "data"
        (data / "chapter-text").mkdir(parents=True)
        (base / "index.html").write_text("<html></html>", encoding="utf-8")
        (base / "chapters" / "1.html").write_text("<html>chapter</html>", encoding="utf-8")
        (data / "chapter-text" / "1.txt").write_text("正文", encoding="utf-8")
        payloads = {
            "meta.json": {"title": title},
            "chapters.json": [{"n": 1, "slug": "1", "title": "第一章", "body": "正文"}],
            "chapter-manifest.json": [{"n": 1, "slug": "1", "title": "第一章", "href": "chapters/1.html"}],
            "chapter-audit.json": {"chapter_pages": 1},
            "chapter-ledger.json": {"chapter_count": 1},
            "chapter-analysis-queue.json": {"chapter_count": 1},
            "chapter-analysis-drafts.json": {"chapter_count": 1},
            "chapter-segment-index.json": {"chapter_count": 1},
            "entity-registry.json": {"candidate_count": 0},
            "entity-cooccurrence.json": {"node_count": 0},
            "processing-checkpoint.json": {"parsed_chapters": 0},
            "fulltext-index.json": {"chapter_count": 1},
            "accepted-canon.json": {"work_id": work_id, "counts": {"accepted_packages": 0}},
            "neu-modules.json": {"modules": []},
        }
        for name, value in payloads.items():
            (data / name).write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
        (data / "full-book.txt").write_text("第一章：正文", encoding="utf-8")
        return {"id": work_id, "title": title, "href": f"/tianwu-awakening-wiki/novels/{work_id}/"}

    def save_catalog(self, entries):
        (self.root / "novels.json").write_text(json.dumps(entries, ensure_ascii=False), encoding="utf-8")

    def test_two_novels_are_isolated_and_validated(self):
        self.save_catalog([self.add_work("tianwu", "天物覺醒"), self.add_work("second-work", "第二部作品")])
        result = validate(self.root)
        self.assertEqual(result["status"], "passed")
        self.assertEqual(result["works"], 2)
        self.assertEqual({x["work_id"] for x in result["catalog"]}, {"tianwu", "second-work"})

    def test_duplicate_work_id_rejected(self):
        first = self.add_work("tianwu", "天物覺醒")
        self.save_catalog([first, first])
        with self.assertRaisesRegex(CatalogError, "duplicate work id"):
            validate(self.root)

    def test_missing_work_directory_rejected(self):
        self.save_catalog([{"id": "missing", "title": "不存在", "href": "/tianwu-awakening-wiki/novels/missing/"}])
        with self.assertRaisesRegex(CatalogError, "directory is missing"):
            validate(self.root)

    def test_manifest_mismatch_rejected(self):
        item = self.add_work("tianwu", "天物覺醒")
        (self.root / "novels/tianwu/data/chapter-manifest.json").write_text("[]", encoding="utf-8")
        self.save_catalog([item])
        with self.assertRaisesRegex(CatalogError, "manifest count"):
            validate(self.root)

    def test_invalid_work_slug_rejected(self):
        self.save_catalog([{"id": "../escape", "title": "錯誤", "href": "/novels/../escape/"}])
        with self.assertRaisesRegex(CatalogError, "invalid work id"):
            validate(self.root)


if __name__ == "__main__":
    unittest.main()
