#!/usr/bin/env python3
"""Verify the actual Cloudflare Pages custom domain, not the GitHub artifact."""
import json,os,time
from pathlib import Path
from html.parser import HTMLParser
from urllib.request import Request,urlopen
from xml.etree import ElementTree as ET
BASE='https://www.surfislascanarias.com'
release=os.environ['SIC_RELEASE']
acceptable={release,os.getenv('PUBLISHED_SHA',release)}
expected_news=json.loads(Path('data/official-news-auto.json').read_text())
expected_spots=json.loads(Path('data/content.json').read_text())['spots']
expected_coast=json.loads(Path('data/coastal-directory.json').read_text())['entries']
class Page(HTMLParser):
    def __init__(self):
        super().__init__();self.release=None;self.canonical=None;self.links=set();self.coast=set();self.images=set()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='meta' and a.get('name')=='sic-release':self.release=a.get('content')
        if tag=='link' and a.get('rel')=='canonical':self.canonical=a.get('href')
        if tag=='a' and a.get('href'):self.links.add(a['href'])
        if tag=='article' and a.get('data-coast-island'):self.coast.add(a.get('id'))
        if tag=='img' and a.get('src'):self.images.add(a['src'])
def get(path):
    req=Request(BASE+path,headers={'User-Agent':'Mozilla/5.0 (compatible; SurfIslasCanarias publication validation)'})
    with urlopen(req,timeout=25) as response:
        return response.read().decode('utf-8'),response.geturl()
def page(path,canonical=None):
    html,url=get(path+'?sic-check='+release)
    parser=Page();parser.feed(html)
    if parser.release not in acceptable:raise ValueError('release not yet published: '+path)
    if parser.canonical!=BASE+(canonical or path):raise ValueError('canonical mismatch: '+path)
    return parser
def verify():
    page('/')
    news=page('/blog')
    missing=[n['title'] for n in expected_news if n['url'] not in news.links]
    if missing:raise ValueError('missing official news links: '+str(len(missing)))
    spots=page('/spots');page('/prevision')
    coast=page('/litoral','/spots')
    if coast.coast!={c['id'] for c in expected_coast}:raise ValueError('incomplete coastal directory')
    for i in {c['island'] for c in expected_coast}:page('/islas/'+i+'/spots-y-playas')
    if json.loads(Path('data/news-photographs.json').read_text())['fronton']['image'] not in news.images:raise ValueError('missing Fronton article photograph')
    listed={href.split('?')[0].removesuffix('.html').lstrip('./') for href in spots.links}
    missing_spots=[s['id'] for s in expected_spots if 'spots/'+s['id'] not in listed]
    if missing_spots:raise ValueError('missing directory links: '+', '.join(missing_spots))
    robots,_=get('/robots.txt')
    if BASE+'/sitemap.xml' not in robots:raise ValueError('sitemap missing in robots')
    sitemap,_=get('/sitemap.xml?sic-check='+release)
    urls=[e.text for e in ET.fromstring(sitemap).findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
    if BASE+'/spots' not in urls or BASE+'/litoral' in urls:raise ValueError('unified coastal directory canonical sitemap mismatch')
    if not urls or any(u.endswith('.html') for u in urls):raise ValueError('old or invalid sitemap')
    missing_spot_urls=[s['id'] for s in expected_spots if BASE+'/spots/'+s['id'] not in urls]
    if missing_spot_urls:raise ValueError('missing canonical spot URLs: '+', '.join(missing_spot_urls))
    # Sample the most recent ficha from every island and confirm both sources.
    recent_by_island={s['island']:s for s in expected_spots}
    for spot in recent_by_island.values():
        detail=page('/spots/'+spot['id'])
        for field in ('source','coordinateSource'):
            if spot.get(field) and spot[field] not in detail.links:
                raise ValueError('missing '+field+' on '+spot['id'])
    summary=f'Cloudflare production verified: {len(urls)} canonical URLs; {len(expected_spots)} spot links in the directory and sitemap; {len(expected_coast)} classified coastal entries across 8 islands; {len(recent_by_island)} spot details sampled; {len(expected_news)} official automatic news links. Release: {release}'
    print(summary)
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as f:f.write(summary+'\n')
for attempt in range(12):
    try:
        verify();break
    except Exception as exc:
        print(f'Attempt {attempt+1}/12: {exc}',flush=True)
        if attempt==11:raise
        time.sleep(20)
