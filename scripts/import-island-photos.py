from pathlib import Path
from PIL import Image, ImageOps
from io import BytesIO
from html import unescape
from urllib.parse import urlencode, quote
from urllib.request import Request, urlopen
from concurrent.futures import ThreadPoolExecutor
import json,re,subprocess
ROOT=Path('assets/img')
OUT=ROOT/'island-hd'
OUT.mkdir(exist_ok=True)
CANDIDATES={"gran-canaria":[["Aerial view of the dunes and beach of Maspalomas, Canary Islands (52757630746).jpg","Dunas de Maspalomas"],["Las Canteras Beach in Las Palmas, Gran Canaria (52757129762).jpg","Las Canteras"]],"tenerife":[["Tenerife Teide.jpg","Parque Nacional del Teide"],["El Medano - Beach.jpg","El Médano"]],"lanzarote":[["Famara Playa.JPG","Playa de Famara"],["Parque Nacional de Timanfaya, Lanzarote (Islas Canarias).jpg","Parque Nacional de Timanfaya"]],"fuerteventura":[["Aerial view of the beach of Cofete on Fuerteventura, Canary Islands.jpg","Playa de Cofete"],["ES7010032 Fuerteventura, dunas de Corralejo.jpg","Dunas de Corralejo"]],"la-palma":[["Caldera de Taburiente (La Palma, Islas Canarias, España) - vistas desde el Pico Bejenado.JPG","Caldera de Taburiente"],["Panorámica de La Caldera Taburiente.JPG","Caldera de Taburiente"]],"la-gomera":[["Valle Gran Rey viewed from Mirador de la Curva del Queso.jpg","Valle Gran Rey"],["Valle Gran Rey, Gomera.jpg","Valle Gran Rey"]],"el-hierro":[["El Golfo, Frontera y el Campanario.jpg","Valle de El Golfo"]],"la-graciosa":[["La Graciosa Caleta del Sebo.jpg","Caleta de Sebo"],["LaGraciosa.jpg","La Graciosa desde Lanzarote"]]}
ARCHIVE={"gran-canaria":{"4":"gc10"},"tenerife":{},"lanzarote":{},"fuerteventura":{},"la-palma":{"4":"lp13"},"la-gomera":{"4":"lgo14","5":"lgo11","6":"lgo13"},"el-hierro":{"4":"eh2"},"la-graciosa":{"2":"lgr4","3":"lgr14","4":"lgr1","5":"lgr2","6":"lgr3"}}
def read(url):
    with urlopen(Request(url,headers={'User-Agent':'SurfIslasCanarias/1.0 (https://www.surfislascanarias.com/contact.html)'}),timeout=14) as res:
        return res.read(35_000_000)
def clean(s):return unescape(re.sub(r'<[^>]+>','',s)).strip()
def photo(raw,path):
    with Image.open(BytesIO(raw)) as src:
        im=ImageOps.exif_transpose(src).convert('RGB')
    w,h=im.size
    if w<1000 or h<450 or w/h<1.05:raise ValueError(f'not suitable for panoramic display: {w}x{h}')
    im.thumbnail((1920,1280),Image.Resampling.LANCZOS)
    im.save(OUT/path,'WEBP',quality=86,method=5)
    return dict(path='island-hd/'+path,width=im.width,height=im.height,originalWidth=w,originalHeight=h)
def commons(item):
    island,n,title,place=item
    try:
        params=dict(action='query',titles='File:'+title,prop='imageinfo',iiprop='url|size|extmetadata',iiurlwidth=1920,format='json')
        info=next(iter(json.loads(read('https://commons.wikimedia.org/w/api.php?'+urlencode(params)))['query']['pages'].values()))['imageinfo'][0]
        meta=info['extmetadata']
        license=clean(meta['LicenseShortName']['value'])
        license_url=meta.get('LicenseUrl',{}).get('value','')
        author=clean(meta.get('Artist',{}).get('value',''))
        if not (re.fullmatch(r'CC BY(?:-SA)? [1-4]\.0',license) or license in ('CC0','CC0 1.0','Public domain')):raise ValueError('license '+license)
        if not author or not license_url.startswith(('https://creativecommons.org/','http://creativecommons.org/')):raise ValueError('missing attribution')
        try:raw=read(info['thumburl'])
        except Exception:raw=read(info['url'])
        p=photo(raw,f'{island}-commons-{n}.webp')
        p.update(place=place,author=author,license=license,licenseUrl=license_url,source=info['descriptionurl'],changes='Redimensionada y convertida a WebP; recorte visual adaptable.')
        return island,p
    except Exception as e:
        print('Commons omitida:',island,title,str(e));return island,None
jobs=[(island,n,title,place) for island,items in CANDIDATES.items() for n,(title,place) in enumerate(items,1)]
new={i:[] for i in CANDIDATES}
with ThreadPoolExecutor(max_workers=4) as ex:
    for island,p in ex.map(commons,jobs):
        if p:new[island].append(p)
data=json.loads(Path('data/content.json').read_text())
result={}
for i in data['islands']:
    island=i['id'];existing=[]
    for n in range(1,7):
        path=i['image'] if n==1 else f'slides/{island}-{n}.jpg'
        with Image.open(ROOT/path) as im:w,h=im.size
        p=dict(path=path,width=w,height=h,place='',source='',author='',license='',licenseUrl='',changes='')
        original=ARCHIVE[island].get(str(n))
        if original:
            try:
                raw=subprocess.check_output(['git','show','FETCH_HEAD:assets/img/'+original+'.jfif'])
                replacement=photo(raw,f'{island}-archivo-{n}.webp')
                p.update(replacement)
            except Exception as e:print('Archivo conservado:',island,n,str(e))
        existing.append(p)
    allphotos=new[island]+sorted(existing,key=lambda p:(p['width']>=1000 and p['height']>=450,p['width']*p['height']),reverse=True)
    selected=allphotos[:6]
    result[island]=selected
    print(island,[(p['path'],p['width'],p['height']) for p in selected])
Path('data/island-photos.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('Commons incorporadas:',sum(len(v) for v in new.values()))
