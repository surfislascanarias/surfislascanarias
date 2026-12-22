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
class Page(HTMLParser):
    def __init__(self):
        super().__init__();self.release=None;self.canonical=None;self.links=set()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='meta' and a.get('name')=='sic-release':self.release=a.get('content')
        if tag=='link' and a.get('rel')=='canonical':self.canonical=a.get('href')
        if tag=='a' and a.get('href'):self.links.add(a['href'])
def get(path):
    req=Request(BASE+path,headers={'User-Agent':'Mozilla/5.0 (compatible; SurfIslasCanarias publication validation)'})
    with urlopen(req,timeout=25) as response:
        return response.read().decode('utf-8'),response.geturl()
def page(path):
    html,url=get(path+'?sic-check='+release)
    parser=Page();parser.feed(html)
    if parser.release not in acceptable:raise ValueError('release not yet published: '+path)
    if parser.canonical!=BASE+path:raise ValueError('canonical mismatch: '+path)
    return parser
def verify():
    page('/')
    news=page('/blog')
    missing=[n['title'] for n in expected_news if n['url'] not in news.links]
    if missing:raise ValueError('missing official news links: '+str(len(missing)))
    page('/spots');page('/prevision')
    robots,_=get('/robots.txt')
    if BASE+'/sitemap.xml' not in robots:raise ValueError('sitemap missing in robots')
    sitemap,_=get('/sitemap.xml?sic-check='+release)
    urls=[e.text for e in ET.fromstring(sitemap).findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
    if not urls or any(u.endswith('.html') for u in urls):raise ValueError('old or invalid sitemap')
    summary=f'Cloudflare production verified: {len(urls)} canonical URLs; {len(expected_news)} official automatic news links. Release: {release}'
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
