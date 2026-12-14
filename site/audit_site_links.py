#!/usr/bin/env python3
"""Validate local HTML href/src targets and fragment IDs in the generated site."""
from __future__ import annotations
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json, sys

BASE = "/tianwu-awakening-wiki/"

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids=set()
        self.refs=[]
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if a.get("id"): self.ids.add(a["id"])
        if a.get("name") and tag=="a": self.ids.add(a["name"])
        for attr in ("href","src"):
            value=a.get(attr)
            if value: self.refs.append((tag,attr,value))

def local_target(root: Path, page: Path, raw: str):
    u=urlsplit(raw)
    if u.scheme or u.netloc or raw.startswith(("mailto:","tel:","javascript:","data:")):
        return None, u.fragment
    path=unquote(u.path)
    if path.startswith(BASE): path=path[len(BASE):]
    elif path.startswith("/"): path=path.lstrip("/")
    else: path=str((page.parent.relative_to(root)/path).as_posix())
    target=(root/path).resolve() if path else page.resolve()
    try: target.relative_to(root.resolve())
    except ValueError: return "__OUTSIDE_ROOT__", u.fragment
    if target.is_dir(): target=target/"index.html"
    return target, u.fragment

def main():
    root=Path(sys.argv[1]).resolve()
    pages=sorted(root.rglob("*.html"))
    parsed={}
    for p in pages:
        obj=Page()
        try: obj.feed(p.read_text(encoding="utf-8",errors="replace"))
        except Exception as e: raise SystemExit(f"HTML parse failed: {p}: {e}")
        parsed[p.resolve()]=obj
    errors=[]
    checked=0
    for page,obj in parsed.items():
        for tag,attr,raw in obj.refs:
            target,fragment=local_target(root,page,raw)
            if target is None: continue
            checked+=1
            if target=="__OUTSIDE_ROOT__":
                errors.append({"page":str(page.relative_to(root)),"reference":raw,"error":"path escapes site root"})
                continue
            if not target.exists():
                errors.append({"page":str(page.relative_to(root)),"reference":raw,"error":"target file missing"})
                continue
            if fragment and not fragment.startswith("/") and target.suffix.lower()==".html":
                target_page=parsed.get(target.resolve())
                if target_page and fragment not in target_page.ids:
                    errors.append({"page":str(page.relative_to(root)),"reference":raw,"error":"fragment id missing"})
    report={"html_pages":len(pages),"internal_references_checked":checked,"errors":errors}
    out=root/"link-audit.json"
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"html_pages":len(pages),"internal_references_checked":checked,"broken_references":len(errors)},ensure_ascii=False))
    if errors:
        for e in errors[:100]: print(json.dumps(e,ensure_ascii=False))
        raise SystemExit(f"Internal link audit failed: {len(errors)} broken references")
if __name__=="__main__": main()
