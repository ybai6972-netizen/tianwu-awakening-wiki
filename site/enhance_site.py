#!/usr/bin/env python3
from pathlib import Path
from html.parser import HTMLParser
import re, json, sys, html

ROOT = Path(sys.argv[1]).resolve()
NOVEL_ID = sys.argv[2] if len(sys.argv) > 2 else "tianwu"
NOVEL = ROOT / "novels" / NOVEL_ID
CHAPTERS = NOVEL / "chapters"
DATA = NOVEL / "data"
META = json.loads((DATA/"meta.json").read_text(encoding="utf-8")) if (DATA/"meta.json").exists() else {}
WORK_TITLE = str(META.get("title") or NOVEL_ID)
FONT_DIR = ROOT / "assets" / "fonts"
FONT_DIR.mkdir(parents=True, exist_ok=True)

class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(); self.depth=0; self.parts=[]; self.done=False
    def handle_starttag(self, tag, attrs):
        if self.done: return
        if tag=="h1" and self.depth==0: self.depth=1
        elif self.depth: self.depth+=1
    def handle_endtag(self, tag):
        if not self.depth: return
        self.depth-=1
        if self.depth==0: self.done=True
    def handle_data(self, data):
        if self.depth: self.parts.append(data)

def extract_heading(doc):
    parser=TextExtractor()
    try: parser.feed(doc)
    except Exception: pass
    text=re.sub(r"\s+"," ", " ".join(parser.parts)).strip()
    if text: return text
    m=re.search(r"<title[^>]*>(.*?)</title>",doc,re.I|re.S)
    return re.sub(r"<[^>]+>","",m.group(1)).strip() if m else ""

def chapter_info(path, doc):
    heading=extract_heading(doc)
    m=re.search(r"第\s*(\d+)\s*章\s*[：:：、.．-]?\s*(.*)", heading)
    num=int(m.group(1)) if m else None
    title=m.group(2).strip(" ：:、.．-") if m else heading
    if num is None:
        fm=re.search(r"(?:chapter[-_ ]?)?(\d+)", path.stem, re.I)
        if fm: num=int(fm.group(1))
    if not title or title==heading:
        title=re.sub(r"^第\s*\d+\s*章\s*[：:：、.．-]?\s*","",heading).strip()
    return num, title or path.stem

def inject_once(doc, marker, content, before):
    if marker in doc: return doc
    pos=doc.lower().rfind(before)
    return doc[:pos]+content+doc[pos:] if pos>=0 else doc+content

COMMON_CSS = r"""
<style id="nxb-global-style">
/* NXB_FONT_FACES */
:root{--nxb-paper:#f4eee1;--nxb-ink:#30251d;--nxb-line:#d9cbb5;--nxb-red:#9d382e;--nxb-gold:#ad8951;--nxb-font:serif;--nxb-size:18px;--nxb-leading:1.95}
body{background-color:var(--nxb-paper);color:var(--nxb-ink)}
.nxb-globalbar{position:relative;z-index:50;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:9px max(16px,calc((100% - 1180px)/2));background:#2e261f;color:#f8f0df;font:14px/1.4 system-ui,sans-serif}
.nxb-globalbar a{color:#f4dfb7;text-decoration:none}.nxb-brand{font-family:NXB-Bakudai,serif;font-size:21px;letter-spacing:.12em}.nxb-global-actions{display:flex;gap:8px;align-items:center}.nxb-globalbar button{border:1px solid #9d8767;background:transparent;color:#f8f0df;border-radius:20px;padding:6px 12px}
.nxb-settings{position:fixed;z-index:1002;right:16px;top:58px;width:min(330px,calc(100vw - 28px));padding:17px;background:#fbf7ed;color:#30251d;border:1px solid #cbb998;box-shadow:0 15px 45px #21170f35;border-radius:12px;display:none;font:14px/1.5 system-ui,sans-serif}
.nxb-settings.open{display:block}.nxb-settings h3{font:22px NXB-Bakudai,serif;margin:0 0 12px}.nxb-setting{margin:12px 0}.nxb-setting label{display:flex;justify-content:space-between;margin-bottom:5px}.nxb-settings select,.nxb-settings input[type=range]{width:100%}.nxb-settings select{padding:8px;border:1px solid #d6c7ae;background:#fff}
.nxb-toc-button{position:fixed;z-index:1001;right:20px;bottom:22px;width:54px;height:54px;border-radius:50%;border:1px solid #cbb58f;background:#4a3b2eD9;color:#fff4dc;box-shadow:0 5px 18px #1d140d40;backdrop-filter:blur(5px);font:24px NXB-Bakudai,serif;cursor:pointer;opacity:.82}
.nxb-toc-panel{position:fixed;z-index:1000;right:20px;bottom:88px;width:min(320px,calc(100vw - 40px));max-height:min(65vh,560px);overflow:auto;background:#fbf7edF2;border:1px solid #cbb998;border-radius:12px;box-shadow:0 12px 40px #21170f35;padding:14px;display:none;font:14px/1.65 system-ui,sans-serif;backdrop-filter:blur(12px)}
.nxb-toc-panel.open{display:block}.nxb-toc-panel h3{font:21px NXB-Bakudai,serif;margin:0 0 8px}.nxb-toc-panel a{display:block;padding:5px 3px;color:#5b3a2b;border-bottom:1px dashed #e0d4c1;text-decoration:none}.nxb-toc-panel a.nested{padding-left:17px;font-size:13px}
.nxb-progress{position:fixed;z-index:1003;left:0;top:0;height:3px;width:0;background:#ad8951;pointer-events:none}
.nxb-chapter-heading{max-width:1000px;margin:26px auto 18px;padding:20px 24px 17px;border-bottom:1px solid #c8b58f;text-align:center;color:#33271e}
.nxb-chapter-heading .kicker{font:12px system-ui,sans-serif;letter-spacing:.25em;color:#94744a}.nxb-chapter-heading h1{font:clamp(25px,4vw,36px)/1.45 NXB-Bakudai,"Noto Serif TC",serif;font-weight:400;letter-spacing:.08em;margin:8px 0}
.nxb-chapter-nav{max-width:1000px;margin:28px auto;padding:18px 20px;border-top:1px solid #d9cbb5;display:flex;justify-content:space-between;gap:14px;font:14px system-ui,sans-serif}.nxb-chapter-nav a{color:#8e382d}
.nxb-reader-content{font-family:var(--nxb-font);font-size:var(--nxb-size);line-height:var(--nxb-leading);letter-spacing:.025em}
.nxb-reader-content p{margin:0 0 .75em}.nxb-reader-content img{max-width:100%;height:auto}
@media(max-width:640px){.nxb-globalbar{padding:9px 12px}.nxb-brand{font-size:18px}.nxb-globalbar .nxb-home-label{display:none}.nxb-chapter-heading{margin:18px 12px 12px;padding:15px 8px}.nxb-chapter-nav{margin:20px 12px;padding:14px 4px}.nxb-toc-button{right:14px;bottom:16px;width:50px;height:50px}.nxb-toc-panel{right:12px;bottom:76px}}
</style>
"""
FONT_CONFIG = json.loads((ROOT/"fonts.json").read_text(encoding="utf-8")) if (ROOT/"fonts.json").exists() else [
    {"id":"system","label":"系統預設字體","family":"serif"}
]
FONT_MAP = {f["id"]: f["family"] for f in FONT_CONFIG}
FONT_OPTIONS = "".join(
    f'<option value="{html.escape(f["id"], quote=True)}">{html.escape(f["label"])}</option>'
    for f in FONT_CONFIG
)
FONT_FACES = "".join(
    f"@font-face{{font-family:{f['family'].split(',')[0]};src:url('/tianwu-awakening-wiki/{f['file']}') format('{f.get('format','woff2')}');font-display:swap}}"
    for f in FONT_CONFIG if f.get("file")
)
COMMON_CSS = COMMON_CSS.replace("/* NXB_FONT_FACES */", FONT_FACES)
COMMON_SCRIPT = r"""
<script id="nxb-global-script">
(function(){
const $=(s,r=document)=>r.querySelector(s);
const safeGet=(k,d)=>{try{return localStorage.getItem(k)||d}catch(e){return d}};
const safeSet=(k,v)=>{try{localStorage.setItem(k,v)}catch(e){}};
const root=document.documentElement;
const fonts=__NXB_FONT_MAP__;
function apply(){let f=safeGet('nxb-font','system'),size=safeGet('nxb-size','18'),line=safeGet('nxb-line','1.95');root.style.setProperty('--nxb-font',fonts[f]||fonts.system);root.style.setProperty('--nxb-size',size+'px');root.style.setProperty('--nxb-leading',line)}
apply();
const bar=document.createElement('div');bar.className='nxb-globalbar';bar.innerHTML='<a class="nxb-brand" href="/tianwu-awakening-wiki/">小說解析百科</a><div class="nxb-global-actions"><a class="nxb-home-label" href="/tianwu-awakening-wiki/">作品總覽</a><a id="nxb-resume" href="#" style="display:none;color:#f4dfb7">續讀</a><button type="button" id="nxb-bookmark-toggle">書籤</button><button type="button" id="nxb-setting-toggle">閱讀設定</button></div>';
document.body.insertBefore(bar,document.body.firstChild);
const progress=document.createElement('div');progress.className='nxb-progress';document.body.appendChild(progress);
const settings=document.createElement('aside');settings.className='nxb-settings';settings.innerHTML='<h3>閱讀排版設定</h3><div class="nxb-setting"><label for="nxb-font">字體</label><select id="nxb-font">__NXB_FONT_OPTIONS__</select></div><div class="nxb-setting"><label for="nxb-size">正文字級 <output id="nxb-size-out"></output></label><input id="nxb-size" type="range" min="14" max="30" step="1"></div><div class="nxb-setting"><label for="nxb-line">行距 <output id="nxb-line-out"></output></label><input id="nxb-line" type="range" min="1.4" max="2.6" step=".05"></div><button type="button" id="nxb-reset">恢復預設</button><p style="font-size:12px;color:#786b5b;margin:10px 0 0">設定會保存在目前瀏覽器，下次閱讀仍會沿用。</p>';
document.body.appendChild(settings);
const shelf=document.createElement('aside');shelf.className='nxb-settings';shelf.style.top='58px';shelf.innerHTML='<h3>我的書籤與最近閱讀</h3><div id="nxb-shelf-items"></div>';document.body.appendChild(shelf);
const parseList=(key)=>{try{return JSON.parse(safeGet(key,'[]'))||[]}catch(e){return []}};
const chapterHeading=$('.nxb-chapter-heading h1');
const currentPath=location.pathname+location.hash;
const currentTitle=chapterHeading?chapterHeading.textContent.trim():document.title;
let history=parseList('nxb-history'),bookmarks=parseList('nxb-bookmarks');
if(location.pathname.includes('/chapters/')){history=history.filter(x=>x.url!==currentPath);history.unshift({url:currentPath,title:currentTitle});history=history.slice(0,12);safeSet('nxb-history',JSON.stringify(history));safeSet('nxb-last-read',JSON.stringify({url:currentPath,title:currentTitle}))}
const resume=$('#nxb-resume');let last=null;try{last=JSON.parse(safeGet('nxb-last-read','null'))}catch(e){}if(last&&last.url){resume.href=last.url;resume.style.display='inline'}
function refreshShelf(){bookmarks=parseList('nxb-bookmarks');history=parseList('nxb-history');let el=$('#nxb-shelf-items',shelf);el.innerHTML='<b>已收藏</b>'+ (bookmarks.length?bookmarks.map(x=>'<div style="padding:6px 0;border-bottom:1px dashed #e0d4c1"><a href="'+x.url+'">'+x.title+'</a> <button data-remove="'+encodeURIComponent(x.url)+'" style="float:right">移除</button></div>').join(''):'<p style="color:#776b5b">尚無收藏章節</p>')+'<b style="display:block;margin-top:14px">最近閱讀</b>'+(history.length?history.slice(0,8).map(x=>'<a style="display:block;padding:5px 0;border-bottom:1px dashed #e0d4c1" href="'+x.url+'">'+x.title+'</a>').join(''):'<p style="color:#776b5b">尚無閱讀紀錄</p>');el.querySelectorAll('[data-remove]').forEach(b=>b.addEventListener('click',()=>{let u=decodeURIComponent(b.dataset.remove);bookmarks=bookmarks.filter(x=>x.url!==u);safeSet('nxb-bookmarks',JSON.stringify(bookmarks));refreshShelf();updateBookmarkButton()}))}
function updateBookmarkButton(){let b=$('#nxb-bookmark-current');if(b)b.textContent=bookmarks.some(x=>x.url===currentPath)?'★ 已收藏本章':'☆ 收藏本章'}
function toggleCurrentBookmark(){bookmarks=parseList('nxb-bookmarks');if(bookmarks.some(x=>x.url===currentPath))bookmarks=bookmarks.filter(x=>x.url!==currentPath);else bookmarks.unshift({url:currentPath,title:currentTitle});safeSet('nxb-bookmarks',JSON.stringify(bookmarks));refreshShelf();updateBookmarkButton()}
$('#nxb-bookmark-toggle').addEventListener('click',()=>{refreshShelf();shelf.classList.toggle('open')});
if(chapterHeading){let b=document.createElement('button');b.id='nxb-bookmark-current';b.type='button';b.style.cssText='border:1px solid #b79a70;background:transparent;color:#765338;padding:6px 13px;border-radius:20px;font:13px system-ui;cursor:pointer';b.addEventListener('click',toggleCurrentBookmark);$('.nxb-chapter-heading').appendChild(b);updateBookmarkButton()}
refreshShelf();
$('#nxb-font',settings).value=safeGet('nxb-font','system');$('#nxb-size',settings).value=safeGet('nxb-size','18');$('#nxb-line',settings).value=safeGet('nxb-line','1.95');
function outputs(){$('#nxb-size-out',settings).textContent=$('#nxb-size',settings).value+' px';$('#nxb-line-out',settings).textContent=$('#nxb-line',settings).value}
outputs();
$('#nxb-setting-toggle').addEventListener('click',()=>settings.classList.toggle('open'));
$('#nxb-font',settings).addEventListener('change',e=>{safeSet('nxb-font',e.target.value);apply()});
$('#nxb-size',settings).addEventListener('input',e=>{safeSet('nxb-size',e.target.value);apply();outputs()});
$('#nxb-line',settings).addEventListener('input',e=>{safeSet('nxb-line',e.target.value);apply();outputs()});
$('#nxb-reset',settings).addEventListener('click',()=>{safeSet('nxb-font','system');safeSet('nxb-size','18');safeSet('nxb-line','1.95');$('#nxb-font',settings).value='system';$('#nxb-size',settings).value=18;$('#nxb-line',settings).value=1.95;apply();outputs()});
let content=$('article')||$('main')||$('.chapter-content')||$('.content')||document.body;
if(content!==document.body)content.classList.add('nxb-reader-content');else document.body.classList.add('nxb-reader-content');
const toc=document.createElement('aside');toc.className='nxb-toc-panel';toc.innerHTML='<h3>本頁目錄</h3><div class="nxb-toc-items"></div>';document.body.appendChild(toc);
const tocItems=$('.nxb-toc-items',toc),heads=[...document.querySelectorAll('main h2,main h3,article h2,article h3,.nxb-reader-content h2,.nxb-reader-content h3')].filter(h=>!h.closest('.nxb-settings,.nxb-toc-panel'));
if(heads.length){heads.forEach((h,i)=>{if(!h.id)h.id='nxb-section-'+i;let a=document.createElement('a');a.href='#'+h.id;a.textContent=h.textContent.trim()||'未命名段落';if(h.tagName==='H3')a.className='nested';tocItems.appendChild(a)})}else tocItems.innerHTML='<span style="color:#776b5b">本頁尚無小節標題，可使用章節上下頁導覽。</span>';
const btn=document.createElement('button');btn.type='button';btn.className='nxb-toc-button';btn.setAttribute('aria-label','開啟本頁目錄');btn.textContent='目';document.body.appendChild(btn);
btn.addEventListener('click',()=>toc.classList.toggle('open'));
document.addEventListener('click',e=>{if(toc.classList.contains('open')&&!toc.contains(e.target)&&e.target!==btn)toc.classList.remove('open')});
function update(){let max=document.documentElement.scrollHeight-innerHeight;progress.style.width=(max>0?Math.min(100,scrollY/max*100):0)+'%'}addEventListener('scroll',update,{passive:true});addEventListener('resize',update);update();
})();
</script>
"""
COMMON_SCRIPT = COMMON_SCRIPT.replace("__NXB_FONT_MAP__", json.dumps(FONT_MAP, ensure_ascii=False))
COMMON_SCRIPT = COMMON_SCRIPT.replace("__NXB_FONT_OPTIONS__", FONT_OPTIONS)

# Build a chapter manifest before modifying pages.
items=[]
if CHAPTERS.exists():
    for p in sorted(CHAPTERS.glob("*.html")):
        doc=p.read_text(encoding="utf-8",errors="replace")
        n,t=chapter_info(p,doc)
        items.append({"n":n if n is not None else 999999,"slug":p.stem,"title":t,"href":"chapters/"+p.name})
items.sort(key=lambda x:(x["n"],x["slug"]))
DATA.mkdir(parents=True,exist_ok=True)
(DATA/"chapter-manifest.json").write_text(json.dumps(items,ensure_ascii=False,indent=2),encoding="utf-8")

for i,item in enumerate(items):
    p=CHAPTERS/(item["slug"]+".html")
    doc=p.read_text(encoding="utf-8",errors="replace")
    # Chapter source pages link to the novel index; from /chapters/ this path must go up one directory.
    doc=doc.replace('href="index.html#chapters"', 'href="../index.html#/chapters"')
    doc=doc.replace('href="../index.html#chapters"', 'href="../index.html#/chapters"')
    doc=doc.replace("href='index.html#chapters'", "href='../index.html#/chapters'")
    doc=doc.replace("href='../index.html#chapters'", "href='../index.html#/chapters'")
    num=item["n"] if item["n"]!=999999 else "?"
    title=html.escape(item["title"])
    heading=f'<header class="nxb-chapter-heading"><div class="kicker">{html.escape(WORK_TITLE)} · 正文</div><h1>第{num}章：{title}</h1></header>'
    if 'class="nxb-chapter-heading"' not in doc:
        body_match=re.search(r"<body[^>]*>",doc,re.I)
        if body_match:
            doc=doc[:body_match.end()]+heading+doc[body_match.end():]
        else:
            doc+=heading
    h1_matches=list(re.finditer(r"<h1\b[^>]*>.*?</h1>",doc,re.I|re.S))
    if len(h1_matches)>1:
        duplicate=h1_matches[1]
        doc=doc[:duplicate.start()]+doc[duplicate.end():]
    prev=items[i-1] if i>0 else None
    nxt=items[i+1] if i+1<len(items) else None
    nav='<nav class="nxb-chapter-nav">'
    nav+=f'<a href="{html.escape(prev["slug"]+".html")}">← 上一章：第{prev["n"]}章</a>' if prev else '<span>已是第一個章節</span>'
    nav+=f'<a href="{html.escape(nxt["slug"]+".html")}">下一章：第{nxt["n"]}章 →</a>' if nxt else '<span>已是最後一個章節</span>'
    nav+='</nav>'
    doc=inject_once(doc,'class="nxb-chapter-nav"',nav,'</body>')
    doc=inject_once(doc,'id="nxb-global-style"',COMMON_CSS,'</head>')
    doc=inject_once(doc,'id="nxb-global-script"',COMMON_SCRIPT,'</body>')
    p.write_text(doc,encoding="utf-8")

# Add the common controls to every HTML page, including auxiliary wiki pages.
for p in NOVEL.rglob("*.html"):
    doc=p.read_text(encoding="utf-8",errors="replace")
    if p.parent != CHAPTERS:
        doc=doc.replace('href="index.html#chapters"', 'href="../index.html#/chapters"')
        doc=doc.replace('href="../index.html#chapters"', 'href="../index.html#/chapters"')
        doc=doc.replace("href='index.html#chapters'", "href='../index.html#/chapters'")
    doc=inject_once(doc,'id="nxb-global-style"',COMMON_CSS,'</head>')
    doc=inject_once(doc,'id="nxb-global-script"',COMMON_SCRIPT,'</body>')
    p.write_text(doc,encoding="utf-8")
# Also enhance the platform landing page.
p=ROOT/"index.html"
if p.exists():
    doc=p.read_text(encoding="utf-8",errors="replace")
    doc=inject_once(doc,'id="nxb-global-style"',COMMON_CSS,'</head>')
    doc=inject_once(doc,'id="nxb-global-script"',COMMON_SCRIPT,'</body>')
    p.write_text(doc,encoding="utf-8")

print("Enhanced chapter pages:",len(items))
print("Chapter manifest:",DATA/"chapter-manifest.json")
