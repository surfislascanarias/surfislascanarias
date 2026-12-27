#!/usr/bin/env python3
"""Cache only the source photographs explicitly documented in the coastal catalogue."""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlsplit, urlencode
from io import BytesIO
from PIL import Image, ImageOps
from concurrent.futures import ThreadPoolExecutor
import json
ROOT=Path(__file__).resolve().parents[1]
entries=json.loads((ROOT/'data/coastal-directory.json').read_text(encoding='utf-8'))['entries']
nature=json.loads((ROOT/'data/nature-photos.json').read_text(encoding='utf-8'))
entries += [{'id':p['id'],'photo':p} for p in nature.values()]
HOSTS={'upload.wikimedia.org','thumb.wikimedia.org','commons.wikimedia.org'}
UA='SurfIslasCanarias/1.0 (https://www.surfislascanarias.com/; licensed coastal photo catalogue)'
def fetch(url,limit):
    if urlsplit(url).scheme!='https' or urlsplit(url).hostname not in HOSTS:raise ValueError('unexpected image host')
    with urlopen(Request(url,headers={'User-Agent':UA}),timeout=12) as res:
        if urlsplit(res.geturl()).hostname not in HOSTS:raise ValueError('unexpected redirect')
        raw=res.read(limit+1)
        if len(raw)>limit:raise ValueError('response too large')
        return raw
def process(c):
    p=c.get('photo')
    if not p:return None
    target=ROOT/'assets/img/places'/('coast-'+c['id']+'.webp')
    if target.is_file():return c['id']+': already cached'
    urls=[p['remote']]
    for attempt in range(2):
        try:
            if attempt:
                q=urlencode({'action':'query','format':'json','titles':'File:'+p['file'],'prop':'imageinfo','iiprop':'url','iiurlwidth':960})
                result=json.loads(fetch('https://commons.wikimedia.org/w/api.php?'+q,2_000_000))
                info=next(iter(result['query']['pages'].values()))['imageinfo'][0]
                url=info.get('thumburl',info['url'])
            else:url=urls[0]
            raw=fetch(url,12_000_000)
            with Image.open(BytesIO(raw)) as im:
                im=ImageOps.exif_transpose(im).convert('RGB')
                if im.width<250 or im.height<150:raise ValueError('image too small')
                im.thumbnail((960,1200),Image.Resampling.LANCZOS)
                target.parent.mkdir(parents=True,exist_ok=True)
                im.save(target,'WEBP',quality=82,method=5)
            return c['id']+': cached licensed WebP'
        except Exception as exc:
            last=str(exc)
    return c['id']+': cache unavailable; original link retained ('+last+')'
with ThreadPoolExecutor(max_workers=3) as pool:
    for msg in pool.map(process,[c for c in entries if c.get('photo')]):
        print(msg,flush=True)
