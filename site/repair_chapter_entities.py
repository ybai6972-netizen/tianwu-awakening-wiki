#!/usr/bin/env python3
"""Repair double-escaped numeric and quote entities in chapter HTML.

Only entity text is decoded one level. Tags such as &amp;lt; and &amp;gt; are
left untouched so novel text cannot accidentally become markup.
"""
from pathlib import Path
import re, sys
root=Path(sys.argv[1])/"novels"/sys.argv[2]/"chapters"
pattern=re.compile(r"&amp;(#(?:\d+|[xX][0-9a-fA-F]+)|amp|quot|apos);")
changed_files=0
repaired_entities=0
for page in root.glob("*.html"):
    raw=page.read_text(encoding="utf-8",errors="replace")
    fixed,count=pattern.subn(lambda m:"&"+m.group(1)+";",raw)
    if count:
        page.write_text(fixed,encoding="utf-8")
        changed_files+=1
        repaired_entities+=count
print(f"Repaired double-escaped quote/numeric entities: {repaired_entities} in {changed_files} chapter pages")
