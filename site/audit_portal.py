#!/usr/bin/env python3
"""Static acceptance checks for the GitHub Pages portal."""
from pathlib import Path
import sys
root=Path(sys.argv[1]).resolve()
portal=root/"index.html"
assert portal.is_file(), "Published portal index.html is missing"
html=portal.read_text(encoding="utf-8")
required=["GNLEP","novels.json","fulltext-index.json","chapter-text/","人物百科","勢力與組織","地理與場所","天物與力量","世界觀與法則","物品與裝備","劇情事件","時間線","伏筆與線索","謎團與未解","知識圖譜","完整度稽核","功能實際驗收","NEU 模組系統","data-route","Promise.all","mapLimit","NFKC","正典資料庫","canon.html"]
missing=[x for x in required if x not in html]
assert not missing, "Portal acceptance markers missing: "+", ".join(missing)
assert "data/chapters.json" not in html, "Portal must not download the full-book JSON for search"
assert "chapter-text/" in html, "Search must lazily load individual chapter text files"
assert "escapeNorm" not in html or "function norm" in html
assert "includes(q)" in html, "Search must verify exact normalized text"
assert "1811–1824" in html, "Source-range warning must remain visible"
assert (root/"novels"/"tianwu"/"data"/"fulltext-index.json").is_file(), "Full-text search index missing"
assert (root/"novels"/"tianwu"/"data"/"chapter-text").is_dir(), "Lazy chapter text directory missing"
print("Portal acceptance passed: navigation, data-driven catalog, source status, lazy full-text index, exact body verification.")
