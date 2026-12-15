#!/usr/bin/env python3
"""Build an exact substring-search index and verified full-book TXT from source chapter records."""
from pathlib import Path
import hashlib,json,re,sys,unicodedata
root=Path(sys.argv[1]).resolve()
novel_id=sys.argv[2] if len(sys.argv)>2 else "tianwu"
data=root/"novels"/novel_id/"data"
rows=json.loads((data/"chapters.json").read_text(encoding="utf-8"))
text_dir=data/"chapter-text";text_dir.mkdir(parents=True,exist_ok=True)
postings={}
manifest=[]
book=[]
for order,ch in enumerate(rows):
 slug=str(ch.get("slug",ch.get("n",order)))
 title=str(ch.get("title",""))
 body=str(ch.get("body",""))
 normalized=re.sub(r"\s+","",unicodedata.normalize("NFKC",title+"\n"+body))
 grams=set(normalized[i:i+2] for i in range(max(0,len(normalized)-1)))
 for gram in grams: postings.setdefault(gram,[]).append(order)
 path=text_dir/(slug+".txt")
 path.write_text(body,encoding="utf-8")
 manifest.append({"slug":slug,"n":ch.get("n"),"title":title,"publication_order":order+1,"characters":len(body),"sha256":hashlib.sha256(body.encode("utf-8")).hexdigest()})
 book.append(f"第{ch.get('n','?')}章：{title}\n\n{body.strip()}")
(data/"fulltext-index.json").write_text(json.dumps({"version":"1.0","algorithm":"NFKC whitespace-insensitive exact character-bigram candidate index","normalization":"Unicode NFKC; all whitespace removed; final results verified by exact substring match","chapter_count":len(manifest),"postings":postings,"chapters":manifest},ensure_ascii=False,separators=(",",":")),encoding="utf-8")
full_book="\n\n"+"\n\n".join(book)+"\n"
(data/"full-book.txt").write_text(full_book,encoding="utf-8")
print(json.dumps({"chapters":len(manifest),"bigram_keys":len(postings),"chapter_text_files":len(manifest),"full_book_characters":len(full_book),"full_book_sha256":hashlib.sha256(full_book.encode("utf-8")).hexdigest()},ensure_ascii=False))
