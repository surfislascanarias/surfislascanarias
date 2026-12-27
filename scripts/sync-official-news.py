#!/usr/bin/env python3
"""Import only dated, geographically unambiguous headlines from official publishers.
No generated factual claims, full articles, third-party pictures or guessed dates."""
import json,re,unicodedata,sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from email.utils import parsedate_to_datetime
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, parse_qsl, urlencode, urlunsplit
from urllib.request import Request, urlopen, HTTPRedirectHandler, build_opener
from xml.etree import ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'data/official-news-auto.json'
SOURCES={
    'fcsurf.es':'Federación Canaria de Surfing',
    'www.fesurf.es':'Federación Española de Surfing',
    'surfing.es':'Federación Española de Surfing',
    'ibcworldtour.com':'IBC World Tour',
    'www.wingfoilworldtour.com':'GWA Wingfoil World Tour',
    'www.gkakiteworldtour.com':'GKA Kite World Tour',
    'quemaoclass.com':'Lanzarote Quemao Class',
    'corporativa.turismolanzarote.com':'Turismo Lanzarote',
    'lanzarotedeportes.com':'Deportes Lanzarote',
}
ISLANDS={'gran-canaria':r'gran canaria|las palmas|las canteras|la cicer|el confital|galdar|fronton king|pozo izquierdo|lpa surf',
'tenerife':r'tenerife|el medano|las americas|spring surfest|las conchas|socorro classic',
'lanzarote':r'lanzarote|famara|quemao|la santa|playa blanca',
'fuerteventura':r'fuerteventura|corralejo|sotavento|el cotillo',
'la-palma':r'la palma|tazacorte','la-gomera':r'la gomera','el-hierro':r'el hierro','la-graciosa':r'la graciosa'}
SPORTS={'bodyboard':r'bodyboard|body board','longboard':r'longboard','windsurf':r'windsurf|iqfoil','kitesurf':r'kitesurf|kiteboard|kiteboarding','wingfoil':r'wingfoil|wing foil','foil':r'hydrofoil|iqfoil|foil','sup':r'sup|stand up paddle|paddle surf','skimboard':r'skimboard','parasurfing':r'parasurf|para surf|surf adaptado','surf':r'surf|surfing'}
def normalize(v):
    return ''.join(c for c in unicodedata.normalize('NFKD',v.lower()) if not unicodedata.combining(c))
def plain(v):
    return ' '.join(unescape(re.sub(r'<[^>]*>',' ',v or '')).split())
def matches(pattern,s):return re.search(r'\b(?:'+pattern+r')\b',s,re.I) is not None
def host(url):return (urlsplit(url).hostname or '').removeprefix('www.')
def clean_url(url):
    p=urlsplit(url)
    query=urlencode([(k,v) for k,v in parse_qsl(p.query,keep_blank_values=True)
                     if not k.lower().startswith('utm_') and k.lower() not in ('fbclid','gclid','mc_cid','mc_eid')])
    return urlunsplit((p.scheme,p.netloc,p.path,query,''))
def url_key(url):
    p=urlsplit(clean_url(url))
    return (host(url),p.path.rstrip('/'),tuple(sorted(parse_qsl(p.query,keep_blank_values=True))))
def title_key(title):
    return ' '.join(re.findall(r'\w+',normalize(plain(title))))
def allowed(url,domain):
    parsed=urlsplit(url)
    return parsed.scheme=='https' and parsed.username is None and parsed.password is None and parsed.port in (None,443) and host(url)==host('https://'+domain)
def fetch(url,domain,limit=2_000_000):
    class Redirect(HTTPRedirectHandler):
        def redirect_request(self,req,fp,code,msg,headers,newurl):
            if not allowed(newurl,domain):raise ValueError('redirect outside publisher')
            return super().redirect_request(req,fp,code,msg,headers,newurl)
    if not allowed(url,domain):raise ValueError('unapproved URL')
    req=Request(url,headers={'User-Agent':'SurfIslasCanarias/1.0 (official news links; https://www.surfislascanarias.com/)'})
    with build_opener(Redirect()).open(req,timeout=12) as res:
        if not allowed(res.geturl(),domain):raise ValueError('unapproved redirect')
        raw=res.read(limit+1)
        if len(raw)>limit:raise ValueError('response too large')
        return raw,res.geturl(),res.headers.get_content_type()
def parse_date(s):
    try:d=parsedate_to_datetime(s)
    except (ValueError,TypeError):
        d=datetime.fromisoformat(s.replace('Z','+00:00'))
    if d.tzinfo is None:d=d.replace(tzinfo=timezone.utc)
    return d.astimezone(timezone.utc)
def entries(domain):
    errors=[]
    for suffix in ('/feed/','/wp-json/wp/v2/posts?per_page=20&_fields=link,date_gmt,title'):
        try:
            raw,_,_=fetch('https://'+domain+suffix,domain)
            if 'wp-json' in suffix:
                items=[(p['title']['rendered'],p['link'],p['date_gmt']) for p in json.loads(raw)]
                if items:return items
                continue
            if b'<!DOCTYPE' in raw.upper() or b'<!ENTITY' in raw.upper():raise ValueError('unexpected XML declaration')
            tree=ET.fromstring(raw)
            if tree.tag!='rss':raise ValueError('not RSS')
            items=[(i.findtext('title',''),i.findtext('link',''),i.findtext('pubDate','')) for i in tree.findall('./channel/item')]
            if items:return items
            continue
        except Exception as e:errors.append(str(e))
    if not errors:return []
    raise RuntimeError('; '.join(errors))
def classify(title):
    t=normalize(title)
    islands=[k for k,p in ISLANDS.items() if matches(p,t)]
    sports=[k for k,p in SPORTS.items() if matches(p,t)]
    if len(islands)!=1 or not sports:return None
    return islands[0],sports
class ArticleMeta(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.meta={}
    def handle_starttag(self,tag,attrs):
        if tag=='meta':
            a=dict(attrs); key=a.get('property') or a.get('name')
            if key and a.get('content'):self.meta[key.lower()]=a['content']

def preview_photo(meta,url,domain):
    image=meta.get('og:image:secure_url') or meta.get('og:image','')
    if not image or not allowed(image,domain):return None
    if re.search(r'logo|placeholder|default|favicon|banner|no[-_]?image|site[-_]?icon',urlsplit(image).path,re.I):return None
    try:
        w=int(meta.get('og:image:width',0));h=int(meta.get('og:image:height',0))
    except ValueError:w=h=0
    if (w and w<400) or (h and h<240):return None
    # Link only to the publisher's article preview; never download or substitute.
    p={'image':image,'source':clean_url(url)}
    if w and h:p.update(width=w,height=h)
    return p

def refresh_preview(n):
    if n.get('photo'):return n
    domain=next((d for d in SOURCES if allowed(n['url'],d)),None)
    if not domain:return n
    try:
        raw,final,typ=fetch(n['url'],domain)
        if typ!='text/html':return n
        meta=ArticleMeta();meta.feed(raw.decode('utf-8','replace'))
        article_title=plain(meta.meta.get('og:title',''))
        words=[word for word in re.findall(r'\w+',normalize(n['title'])) if len(word)>3][:3]
        if not article_title or not words or not all(matches(re.escape(word),normalize(article_title)) for word in words):return n
        photo=preview_photo(meta,n['url'],domain)
        if photo:n=dict(n,photo=photo)
    except Exception:pass
    return n

def scan(domain,publisher,known,now):
    found=[]
    try:items=entries(domain)
    except Exception as e:
        print(f'::warning::{domain}: feed/API unavailable: {e}',flush=True)
        return False,found
    for raw_title,url,published in items[:50]:
        try:
            title=plain(raw_title)
            if not 8<=len(title)<=250 or not allowed(url,domain):continue
            if url_key(url) in known:continue
            d=parse_date(published)
            if d>now+timedelta(minutes=10) or d<now-timedelta(days=30):continue
            # Verify a real article response, not merely a homepage or a feed item.
            if urlsplit(url).path in ('','/','/feed/'):continue
            raw,final,typ=fetch(url,domain)
            if typ!='text/html' or urlsplit(final).path in ('','/'):continue
            html=raw.decode('utf-8','replace')
            meta=ArticleMeta();meta.feed(html)
            article_title=plain(meta.meta.get('og:title',''))
            words=[word for word in re.findall(r'\w+',normalize(title)) if len(word)>3][:3]
            if not words or not all(matches(re.escape(word),normalize(article_title or plain(html))) for word in words):continue
            # Only publisher-authored headline/description; never menus, tags or unrelated body text.
            description=plain(meta.meta.get('og:description') or meta.meta.get('description',''))
            classification=classify(title) or classify(title+' '+description)
            if not classification:continue
            island,sports=classification
            photo=preview_photo(meta,final,domain)
            item=dict(island=island,date=d.astimezone(ZoneInfo('Atlantic/Canary')).date().isoformat(),title=title,text='',
                url=clean_url(final),publisher=publisher,type='Titular oficial',sports=sports,
                eventDateLabel='Consultar la publicación original',reviewed=now.astimezone(ZoneInfo('Atlantic/Canary')).date().isoformat(),
                verification='official',automatic=True)
            if photo:item['photo']=photo
            found.append(item)
        except Exception as e:print(f'::warning::{domain}: skipped candidate: {e}',flush=True)
    return True,found
def main():
    current=json.loads(OUT.read_text()) if OUT.exists() else []
    manual=json.loads((ROOT/'data/island-news.json').read_text())
    known={url_key(n['url']) for n in manual}
    titles={title_key(n['title']) for n in manual}
    retained=[]
    # Prefer editorial entries and keep one link for identical automatic headlines.
    for n in current:
        key,title=url_key(n['url']),title_key(n['title'])
        if key in known or title in titles:continue
        n=dict(n,url=clean_url(n['url']))
        retained.append(n);known.add(key);titles.add(title)
    now=datetime.now(timezone.utc)
    with ThreadPoolExecutor(max_workers=5) as pool:
        results=list(pool.map(lambda p:scan(*p,known,now),SOURCES.items()))
    if not any(ok for ok,_ in results):
        print('::error::All official sources unavailable; existing news preserved.')
        return 1
    added=[]
    for _,items in results:
        for n in items:
            key,title=url_key(n['url']),title_key(n['title'])
            if key not in known and title not in titles:
                added.append(n);known.add(key);titles.add(title)
    with ThreadPoolExecutor(max_workers=5) as pool:
        retained=list(pool.map(refresh_preview,retained))
    combined=retained+added
    repeated={}
    for n in combined:
        if n.get('photo'):repeated[n['photo']['image']]=repeated.get(n['photo']['image'],0)+1
    for n in combined:
        if n.get('photo') and repeated[n['photo']['image']]>1:n.pop('photo')
    updated=sorted(combined,key=lambda n:(n['date'],n['url']),reverse=True)
    if updated!=current or not OUT.exists():
        OUT.write_text(json.dumps(updated,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'{sum(ok for ok,_ in results)}/{len(results)} official feeds available; {len(added)} new links.')
    return 0
if __name__=='__main__':sys.exit(main())
