#!/usr/bin/env python3
"""Audit every chapter page in a built novel site.

Checks structural completeness, normalized chapter headings, reader runtime injection,
navigation targets, duplicate/missing chapter numbers, text lengths, and (when the
source JSON shape permits) whether the source body text is present in the HTML page.
"""
from __future__ import annotations
import difflib, hashlib, html, json, re, sys, unicodedata
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

BLOCK = {"address","article","blockquote","br","dd","div","dl","dt","h1","h2","h3","h4","hr","li","main","ol","p","section","table","tr","ul"}
class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.parts=[]; self.skip=0
    def handle_starttag(self, tag, attrs):
        if tag in ("script","style","noscript"): self.skip += 1
        if not self.skip and tag in BLOCK: self.parts.append(" ")
    def handle_endtag(self, tag):
        if tag in ("script","style","noscript") and self.skip: self.skip -= 1
        if not self.skip and tag in BLOCK: self.parts.append(" ")
    def handle_data(self, data):
        if not self.skip: self.parts.append(data)
    def text(self): return " ".join(" ".join(self.parts).split())

def plain(value):
    p=TextExtractor(); p.feed(str(value or "")); return p.text()

def compact(value): return re.sub(r"[\s\u200b\u200c\u200d\ufeff]+","",unicodedata.normalize("NFKC",value))

def main():
    root=Path(sys.argv[1]); novel_id=sys.argv[2]
    novel=root/"novels"/novel_id; chapters_dir=novel/"chapters"; data=novel/"data"
    pages=sorted(chapters_dir.glob("*.html"))
    manifest=json.loads((data/"chapter-manifest.json").read_text(encoding="utf-8"))
    source_path=data/"chapters.json"
    source=json.loads(source_path.read_text(encoding="utf-8")) if source_path.exists() else []
    errors=[]; warnings=[]; details=[]; numbers=[]; hashes=Counter(); source_checks=0; source_mismatches=[]
    slugs={p.stem:p for p in pages}
    for page in pages:
        raw=page.read_text(encoding="utf-8",errors="replace")
        visible=plain(raw)
        size=len(visible)
        m=re.search(r"<h1\b[^>]*>\s*第\s*(\d+)\s*章\s*[:：]\s*(.*?)\s*</h1>",raw,re.I|re.S)
        number=int(m.group(1)) if m else None
        chapter_title=plain(m.group(2)) if m else ""
        if number is None: errors.append(f"{page.name}: normalized chapter heading missing")
        else: numbers.append(number)
        if size<120: warnings.append(f"{page.name}: suspiciously short visible text ({size} chars)")
        if "</body>" not in raw.lower() or "</html>" not in raw.lower(): errors.append(f"{page.name}: incomplete HTML closing structure")
        if raw.count('src="/tianwu-awakening-wiki/assets/immersive-reader.js"')!=1:
            errors.append(f"{page.name}: immersive reader runtime script tag missing or duplicated")
        if 'class="nxb-chapter-nav"' not in raw: errors.append(f"{page.name}: chapter navigation missing")
        nav=re.search(r'<nav class="nxb-chapter-nav">(.*?)</nav>',raw,re.I|re.S)
        if nav:
            for target in re.findall(r'href="([^"]+)"',nav.group(1)):
                if not (chapters_dir/target).exists(): errors.append(f"{page.name}: broken chapter navigation target {target}")
        digest=hashlib.sha256(compact(visible).encode("utf-8")).hexdigest()
        hashes[digest]+=1
        details.append({"file":page.name,"number":number,"title":chapter_title,"visible_characters":size,"sha256_visible_text":digest})
    counts=Counter(numbers)
    duplicates=sorted(n for n,count in counts.items() if count>1)
    max_number=max(numbers,default=0)
    missing=sorted(set(range(1,max_number+1))-set(numbers))
    duplicate_texts=sum(1 for n in hashes.values() if n>1)
    if len(pages)!=len(manifest): errors.append(f"manifest count {len(manifest)} != chapter page count {len(pages)}")
    for rec in source if isinstance(source,list) else []:
        slug=rec.get("slug") if isinstance(rec,dict) else None
        body=rec.get("body") if isinstance(rec,dict) else None
        if not slug or body is None or slug not in slugs: continue
        source_checks+=1
        source_text=plain(body); page_text=plain(slugs[slug].read_text(encoding="utf-8",errors="replace"))
        source_compact=compact(source_text); page_compact=compact(page_text)
        prefix=source_compact[:min(80,len(source_compact))]
        body_start=page_compact.find(prefix) if prefix else -1
        aligned_page=page_compact[body_start:body_start+len(source_compact)] if body_start>=0 else page_compact
        if source_text and aligned_page!=source_compact:
            matcher=difflib.SequenceMatcher(None,source_compact,aligned_page,autojunk=False)
            first=next((op for op in matcher.get_opcodes() if op[0]!="equal"),None)
            if first:
                _,i1,i2,j1,j2=first
                source_fragment=source_compact[max(0,i1-50):min(len(source_compact),i2+80)]
                page_fragment=aligned_page[max(0,j1-50):min(len(aligned_page),j2+80)]
            else:
                source_fragment=source_compact[:160]; page_fragment=aligned_page[:160]
            source_mismatches.append({"slug":slug,"source_characters":len(source_text),"page_characters":len(page_text),"aligned_page_characters":len(aligned_page),"body_start_offset":body_start,"similarity":round(matcher.ratio(),4),"source_difference":source_fragment,"page_difference":page_fragment})
    if duplicates: warnings.append("duplicate chapter numbers: "+", ".join(map(str,duplicates)))
    if missing: warnings.append("missing chapter numbers: "+", ".join(map(str,missing)))
    if duplicate_texts: warnings.append(f"duplicate visible chapter text hashes: {duplicate_texts}")
    if source_mismatches: warnings.append(f"source JSON body not found verbatim after whitespace normalization for {len(source_mismatches)} matched records")
    report={
      "novel_id":novel_id,"chapter_pages":len(pages),"manifest_entries":len(manifest),
      "source_records":len(source) if isinstance(source,list) else None,
      "source_body_comparisons":source_checks,"source_body_mismatches":source_mismatches,
      "chapter_number_duplicates":duplicates,"chapter_number_gaps":missing,
      "duplicate_visible_text_hash_groups":duplicate_texts,
      "structural_errors":errors,"warnings":warnings,"chapters":details
    }
    (data/"chapter-audit.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k not in ("chapters",)},ensure_ascii=False,indent=2))
    if errors: raise SystemExit("Chapter audit failed: "+str(len(errors))+" structural errors")
if __name__=="__main__": main()
