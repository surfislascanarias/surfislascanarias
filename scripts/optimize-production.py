#!/usr/bin/env python3
"""Optimize the deployed HTML and raster images without changing originals."""
from pathlib import Path
from PIL import Image, ImageOps
from html import escape, unescape
import re
from urllib.parse import urlsplit, unquote
from hashlib import sha256
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets/img/optimized'
OUT.mkdir(parents=True,exist_ok=True)
cache={}
def variant(p,width):
    key=(p,width)
    if key in cache:return cache[key]
    with Image.open(p) as raw:
        im=ImageOps.exif_transpose(raw)
        im.thumbnail((width,width*2),Image.Resampling.LANCZOS)
        if im.mode not in ('RGB','RGBA'):im=im.convert('RGBA' if 'transparency' in im.info else 'RGB')
        name=sha256(p.read_bytes()+str(width).encode()+b'webp-v1').hexdigest()[:20]+'.webp'
        dest=OUT/name
        if not dest.exists():im.save(dest,'WEBP',quality=78,method=5)
        cache[key]=(dest,im.width,im.height)
        return cache[key]
def attrs(tag):
    return dict(re.findall(r'([\w:-]+)="([^"]*)"',tag))
def set_attr(tag,key,value):
    part=f'{key}="{escape(str(value),quote=True)}"'
    if re.search(r'\s'+re.escape(key)+r'="[^"]*"',tag):
        return re.sub(r'\s'+re.escape(key)+r'="[^"]*"',lambda _: ' '+part,tag,count=1)
    return tag[:-1]+' '+part+'>'
def del_attr(tag,key):
    return re.sub(r'\s'+re.escape(key)+r'="[^"]*"', '',tag,count=1)
def optimize(tag,page):
    a=attrs(tag); src=unescape(a.get('data-src') or a.get('src',''))
    if '/optimized/' in src or '/performance/' in src:return tag
    if a.get('data-src'):
        tag=set_attr(del_attr(tag,'data-src'),'src',src)
        a=attrs(tag)
    if '/performance/' in src or '/optimized/' in src:return tag
    if not src or urlsplit(src).scheme or src.startswith('//'):return tag
    p=(page.parent/unquote(urlsplit(src).path)).resolve()
    if not p.is_file() or ROOT/'assets/img' not in p.parents or p.suffix.lower() not in ('.jpg','.jpeg','.png','.webp'):return tag
    classes=a.get('class','').split()
    if 'hero-photo' in classes or 'island-hero-slide' in classes: widths=(640,960,1440,1800);sizes='100vw'
    elif p.name=='logo.png':widths=(112,);sizes='56px'
    elif 'island-slide' in classes:widths=(320,480,640);sizes='(max-width: 400px) calc(100vw - 40px), (max-width: 1000px) 46vw, 25vw'
    elif 'brand-poster' in classes:widths=(320,480,720);sizes='(max-width: 600px) 280px, 360px'
    else:widths=(320,640,960);sizes='(max-width: 600px) 100vw, (max-width: 1000px) 50vw, 33vw'
    import os
    def rel(p):return Path(os.path.relpath(p,page.parent)).as_posix()
    variants={}
    for width in widths:
        dest,w,h=variant(p,width)
        variants[w]=(dest,h)
    w=max(variants);dest,h=variants[w]
    tag=set_attr(tag,'src',rel(dest))
    if not ('width' in a and 'height' in a):
        tag=set_attr(set_attr(tag,'width',w),'height',h)
    if len(variants)>1:
        tag=set_attr(tag,'srcset',', '.join(f'{rel(v[0])} {k}w' for k,v in sorted(variants.items())))
        tag=set_attr(tag,'sizes',sizes)
    hidden_slide=('island-slide' in classes or 'island-hero-slide' in classes) and 'is-active' not in classes
    if hidden_slide:
        for key in ('src','srcset','sizes'):
            val=attrs(tag).get(key)
            if val is not None:tag=set_attr(del_attr(tag,key),'data-'+key,unescape(val))
    elif a.get('fetchpriority')!='high' and 'loading' not in a:
        tag=set_attr(tag,'loading','lazy')
    return tag
for page in ROOT.rglob('*.html'):
    if set(page.relative_to(ROOT).parts).intersection({'legacy','assets','scripts'}):continue
    html=page.read_text(encoding='utf-8')
    html=re.sub(r'<img\b[^>]*>',lambda m:optimize(m[0],page),html)
    # Use the existing event-specific guide on phones, retain publisher previews on desktop.
    def mobile_guide(m):
        tag=m[0]; a=attrs(tag); fallback=a.get('data-cover-fallback')
        if not fallback:return tag
        return '<picture><source media="(max-width: 767px)" srcset="'+fallback+'">'+tag+'</picture>'
    html=re.sub(r'<picture\b[^>]*>.*?</picture>|<img\b[^>]*data-cover-fallback="[^"]+"[^>]*>',lambda m:m[0] if m[0].startswith('<picture') else mobile_guide(m),html,flags=re.S)
    page.write_text(html,encoding='utf-8')
print(f'Optimized {len(cache)} image variants; original assets preserved.')
