#!/usr/bin/env python3
"""Purge only changed public HTML URLs, using GitHub Actions secrets."""
import json,os,sys,re
from urllib.request import Request,urlopen
from pathlib import Path
token=os.getenv('CLOUDFLARE_API_TOKEN','')
zone=os.getenv('CLOUDFLARE_ZONE_ID','')
if not token or not zone:
    print('::warning::Cloudflare API not connected: add CLOUDFLARE_API_TOKEN and CLOUDFLARE_ZONE_ID.')
    sys.exit(0)
if not re.fullmatch(r'[a-fA-F0-9]{32}',zone):raise SystemExit('Invalid Cloudflare zone ID')
root=Path(__file__).resolve().parents[1]
paths=['','index.html','sitemap.xml','robots.txt']+[p.relative_to(root).as_posix() for p in root.rglob('*.html') if p.stat().st_size>1 and not set(p.relative_to(root).parts).intersection({'legacy','assets','scripts'})]
paths += [p.removesuffix('.html') for p in paths if p.endswith('.html')]
urls=list(dict.fromkeys('https://www.surfislascanarias.com/'+p for p in paths))
endpoint='https://api.cloudflare.com/client/v4/zones/'+zone+'/purge_cache'
for i in range(0,len(urls),25):
    req=Request(endpoint,data=json.dumps({'files':urls[i:i+25]}).encode(),
        headers={'Authorization':'Bearer '+token,'Content-Type':'application/json'},method='POST')
    with urlopen(req,timeout=20) as res:
        if not json.load(res).get('success'):raise SystemExit('Cloudflare rejected cache purge')
print(f'Cloudflare cache purged for {len(urls)} URLs.')
