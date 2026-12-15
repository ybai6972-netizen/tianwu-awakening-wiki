import json
from pathlib import Path
import subprocess
import sys
import shutil
import tempfile
import unittest


SITE = Path(__file__).resolve().parent


def write_json(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


class MultiNovelPipelineTests(unittest.TestCase):
    def test_second_novel_runs_full_static_build_without_first_novel_data_leak(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            work_id = "second-work"
            work = root / "novels" / work_id
            chapters_dir = work / "chapters"
            data = work / "data"
            chapters_dir.mkdir(parents=True)
            data.mkdir(parents=True)

            body = "第二部作品的原文內容，這段文字只屬於第二部作品。"*18
            (work / "index.html").write_text("<!doctype html><html><head><title>第二部作品</title></head><body><main><h1>第二部作品百科</h1></main></body></html>", encoding="utf-8")
            (chapters_dir / "1.html").write_text(
                "<!doctype html><html><head><title>第1章：第二部序章</title></head><body><main><h1>第1章：第二部序章</h1><p>"+body+"</p></main></body></html>",
                encoding="utf-8",
            )
            write_json(data / "meta.json", {
                "title": "第二部作品", "author": "測試作者", "min_chapter": 1,
                "max_chapter": 1, "chapter_units": 1, "source_file": "second-work.txt",
                "source_status": "test-fixture", "duplicate_chapter_numbers": {},
            })
            chapters = [{"n": 1, "slug": "1", "title": "第二部序章", "body": body, "length": len(body)}]
            write_json(data / "chapters.json", chapters)
            write_json(data / "chapter-index.json", [{"n": 1, "slug": "1", "title": "第二部序章", "length": len(body)}])
            write_json(data / "entities.json", {"characters": [], "organizations": [], "places": [], "powers": [], "items": []})
            write_json(data / "neu-modules.json", {"modules": [], "engines": []})
            write_json(root / "novels.json", [{
                "id": work_id, "title": "第二部作品",
                "href": f"/tianwu-awakening-wiki/novels/{work_id}/",
            }])
            assets = root / "assets"
            assets.mkdir(parents=True, exist_ok=True)
            shutil.copy2(SITE / "immersive-reader.js", assets / "immersive-reader.js")

            def run(script, *args):
                result = subprocess.run([sys.executable, str(SITE / script), str(root), *args], capture_output=True, text=True)
                if result.returncode:
                    self.fail(f"{script} failed with exit {result.returncode}:\\nSTDOUT:\\n{result.stdout}\\nSTDERR:\\n{result.stderr}")

            run("enhance_site.py", work_id)
            reader_tag = '<script defer src="/tianwu-awakening-wiki/assets/immersive-reader.js"></script>'
            for page in root.rglob("*.html"):
                page_text = page.read_text(encoding="utf-8", errors="replace")
                if "immersive-reader.js" not in page_text:
                    pos = page_text.lower().rfind("</body>")
                    page_text = page_text[:pos] + reader_tag + page_text[pos:] if pos >= 0 else page_text + reader_tag
                    page.write_text(page_text, encoding="utf-8")
            run("repair_chapter_entities.py", work_id)
            run("audit_chapters.py", work_id)
            run("build_novel_ledgers.py", work_id)
            run("build_chapter_analysis.py", work_id)
            run("build_search_index.py", work_id)
            run("build_neu_contracts.py", work_id)

            from build_accepted_canon import build as build_canon
            build_canon(root, root / "review-packages")
            from validate_novel_catalog import validate
            result = validate(root)

            self.assertEqual(result["status"], "passed")
            self.assertEqual(result["works"], 1)
            self.assertEqual(result["catalog"][0]["work_id"], work_id)
            chapter_html = (chapters_dir / "1.html").read_text(encoding="utf-8")
            self.assertIn("第二部作品 · 正文", chapter_html)
            self.assertNotIn("天物覺醒：我能刻印一切 · 正文", chapter_html)
            self.assertEqual((data / "chapter-analysis-reviewed" / "index.json").exists(), True)
            self.assertFalse((data / "chapter-analysis-reviewed" / "1.json").exists(),
                             "first novel's reviewed chapter must not leak into second novel")
            search_index = json.loads((data / "fulltext-index.json").read_text(encoding="utf-8"))
            self.assertEqual(search_index["chapter_count"], 1)
            self.assertEqual((data / "chapter-text" / "1.txt").read_text(encoding="utf-8"), body)
            canon = json.loads((data / "accepted-canon.json").read_text(encoding="utf-8"))
            self.assertEqual(canon["work_id"], work_id)
            self.assertEqual(canon["counts"]["accepted_packages"], 0)


if __name__ == "__main__":
    unittest.main()
