"""Resolve linked public preview imagery for publisher articles, and build original SVG guides.
No third-party image is copied. Instagram exports can be added to data/own-event-guides.json after verification.
"""
from pathlib import Path
from html.parser import HTMLParser
from html import escape,unescape
from urllib.parse import urljoin,urlsplit
from urllib.request import Request,urlopen
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from PIL import Image
from io import BytesIO
import json,re,textwrap
ROOT=Path('.')
D=json.loads((ROOT/'data/content.json').read_text())
N=json.loads((ROOT/'data/island-news.json').read_text())
OWN_PATH=ROOT/'data/own-event-guides.json'
OWN=json.loads(OWN_PATH.read_text()) if OWN_PATH.exists() else {}
OUT=ROOT/'assets/img/editorial'
OUT.mkdir(parents=True,exist_ok=True)
class Meta(HTMLParser):
    def __init__(self):super().__init__();self.images=[];self.featured=[];self.title='';self.ogtitle='';self.in_title=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='title':self.in_title=True
        if tag=='img':
            c=a.get('class','').lower()
            if any(k in c for k in ('wp-post-image','featured-image','article-image','post-image','entry-image')):
                img=a.get('data-src') or a.get('src')
                if img:self.featured.append(img)
        if tag=='link' and a.get('rel','').lower()=='image_src' and a.get('href'):self.images.append(a['href'])
        if tag=='meta':
            key=a.get('property',a.get('name','')).lower()
            if key in ('og:image','og:image:secure_url','twitter:image','twitter:image:src') and a.get('content'):self.images.append(a['content'])
            if key=='og:title':self.ogtitle=a.get('content','')
    def handle_endtag(self,tag):
        if tag=='title':self.in_title=False
    def handle_data(self,data):
        if self.in_title:self.title+=data
def read(url,limit,ref=''):
    req=Request(url,headers={'User-Agent':'SurfIslasCanarias/1.0 (public link preview; https://www.surfislascanarias.com/)',**({'Referer':ref} if ref else {})})
    with urlopen(req,timeout=12) as res:return res.read(limit),res.geturl(),res.headers.get_content_type()
def allowed(url):
    host=urlsplit(url).hostname or ''
    return url.startswith('https://') and any(host==d or host.endswith('.'+d) for d in ['fcsurf.es','fesurf.es','surfing.es','frontonking.com','quemaoclass.com','turismolanzarote.com','lanzarotedeportes.com','wingfoilworldtour.com','webtenerife.com','holaislascanarias.com','socorroclassic.com','lagomera.es','aytoelpinar.org','cadenaser.com','eurosurfing.org','santiagodelteide.com'])
def article_url(url):
    path=urlsplit(url).path.lower()
    # Do not use sitewide cover on general calendars/categories/home pages.
    return allowed(url) and path not in ('','/','/events/','/competicion-2026/') and not re.search(r'/category/|/mec-category/|\.pdf$|/informacioncompetidores',path)
def lookup(url):
    if not article_url(url):return url,None
    try:
        raw,final,typ=read(url,1_600_000)
        if typ!='text/html' or not allowed(final):return url,None
        meta=Meta();meta.feed(raw.decode('utf-8','replace'))
        if not (meta.ogtitle or meta.title):return url,None
        for candidate in dict.fromkeys(meta.images+meta.featured):
            img=urljoin(final,unescape(candidate))
            if not img.startswith('https://') or re.search(r'logo|favicon|placeholder|default[-_]?image|icon|avatar|banner[-_]?web',img,re.I):continue
            try:
                raw,finalimg,typ=read(img,12_000_000,final)
                if not typ.startswith('image/') or not finalimg.startswith('https://'):continue
                with Image.open(BytesIO(raw)) as im:
                    w,h=im.size
                    if w<400 or h<250:continue
                    im.verify()
                return url,dict(image=finalimg,source=url,width=w,height=h,title=meta.ogtitle or meta.title)
            except Exception as e:print('IMG NO',url,str(e),flush=True)
    except Exception as e:print('FUENTE NO',url,str(e),flush=True)
    return url,None
urls=sorted({e['source'] for e in D['events'] if e['source'].startswith('https://')}|{n['url'] for n in N}|{u for e in D['events']+N for u in e.get('coverSources',[])})
previews={}
with ThreadPoolExecutor(max_workers=6) as pool:
    for url,p in pool.map(lookup,urls):
        if p:previews[url]=p;print('PORTADA',url,p['image'],p['width'],p['height'],flush=True)
# Local guides: original, readable images, no imitation of an official poster.
def svg_guide(key,title,island,subtitle,stamp,label):
    path='editorial/'+key+'.svg'
    lines=textwrap.wrap(title,28,break_long_words=False)[:5]
    fs=47 if len(lines)>3 else 56
    y=154
    ts=''.join(f'<text x="54" y="{y+i*(fs+10)}" font-family="Arial,sans-serif" font-size="{fs}" font-weight="700" fill="#ffffff">{escape(line)}</text>' for i,line in enumerate(lines))
    lower=496
    sublines=textwrap.wrap(subtitle,52,break_long_words=False)[:3]
    ss=''.join(f'<text x="54" y="{lower+i*34}" font-family="Arial,sans-serif" font-size="26" fill="#c6e8ed">{escape(line)}</text>' for i,line in enumerate(sublines))
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="720" viewBox="0 0 960 720" role="img"><rect width="960" height="720" fill="#082d43"/><path d="M600 0 Q790 190 960 100 L960 720 Q790 530 620 720Z" fill="#104b65"/><path d="M650 0 Q850 170 960 80" fill="none" stroke="#1b7189" stroke-width="16"/><rect x="54" y="52" width="54" height="6" rx="3" fill="#f97342"/><text x="54" y="94" font-family="Arial,sans-serif" font-size="26" font-weight="700" fill="#a4dce6">{escape(label.upper())} · {escape(island.upper())}</text>{ts}<path d="M54 450H906" stroke="#67bacd" stroke-width="2"/>{ss}<text x="54" y="628" font-family="Arial,sans-serif" font-size="28" font-weight="700" fill="#f9aa82">{escape(stamp[:63])}</text><text x="54" y="676" font-family="Arial,sans-serif" font-size="23" font-weight="700" fill="#ffffff">SURF ISLAS CANARIAS · GUÍA EDITORIAL WEB</text></svg>'
    (ROOT/'assets/img'/path).write_text(svg,encoding='utf-8')
    return path
islands={i['id']:i['name'] for i in D['islands']}
def select_preview(item,url):
    # Never use a picture of a different championship or location as its own cover.
    if item.get('id')=='socorro-open-canarias-2026':return None
    if item.get('title','').startswith(('Wingfoil 2027: Fuerteventura','Eurokids: más de 150 inscritos')):return None
    candidates=[url]+item.get('coverSources',[])
    event=item.get('eventId',item.get('id',''))
    if event=='esf-junior-cup-2026' or 'esf-junior-cup' in url:
        candidates=[u for u in candidates if u in previews and 'punta-blanca' not in previews[u]['image'].lower()]
    if event=='landmar-las-conchas-2026' or 'landmar-hotels-las-conchas' in url:
        candidates.sort(key=lambda u: not ('santiagodelteide.com/noticias/las-conchas' in u))
    return next((previews[u] for u in candidates if u in previews),None)
events={}
for e in D['events']:
    k=e['id'];p=svg_guide(k,e['name'],islands[e['island']],e['place'],e['dateLabel'],e['category'])
    events[k]={'fallback':p,'preview':select_preview(e,e['source']),'own':OWN.get(k)}
news={}
for n in N:
    key=sha256((n['url']+'\n'+n['title']).encode()).hexdigest()[:16]
    p=svg_guide('news-'+key,n['title'],islands[n['island']],n.get('publisher','FESURF'),n.get('date') or 'Consultar fuente original',n.get('type','Noticia'))
    news[key]={'fallback':p,'preview':select_preview(n,n['url']),'own':OWN.get(n.get('eventId',''))}
(ROOT/'data/editorial-covers.json').write_text(json.dumps({'events':events,'news':news},ensure_ascii=False,indent=2)+'\n')
print('PORTADAS FUENTE',len(previews),'FICHAS EVENTOS',len(events),'FICHAS NOTICIAS',len(news),flush=True)
