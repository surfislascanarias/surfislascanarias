"""Descarga fotografías específicas de lugares, comprueba licencia y genera recortes 4:3."""
from pathlib import Path
from PIL import Image, ImageOps
from io import BytesIO
from html import unescape
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from concurrent.futures import ThreadPoolExecutor
import json,re,time,unicodedata
ROOT=Path('assets/img')
OUT=ROOT/'places'
OUT.mkdir(exist_ok=True)
CANDIDATES={"gran-canaria":{"Puerto de Mogán":["Puerto de Mogán. Gran Canaria (54117).jpg","Puerto de Mogán, Mogán (Las Palmas de Gran Canaria).jpg"],"Roque Nublo":["Roque Nublo - Gran Canaria.JPG","Roque Nublo - Tejeda - Gran Canaria.jpg"],"Vegueta":["Desde lo alto de la catedral de Santa Ana, Las Palmas de Gran Canaria, España.jpg","Plaza de Santa Ana 5.jpg"],"Arucas":["Iglesia de Arucas 2024.jpg","Iglesia de San Juan Bautista, Arucas.jpg","Iglesia de Arucas.jpg"]},"tenerife":{"Parque Rural de Anaga":["San Cristóbal de La Laguna (Tenerife, Spain), Parque Rural de Anaga -- 2026 -- 5606.jpg","San Cristóbal de La Laguna (Tenerife, Spain), Parque Rural de Anaga -- 2026 -- 5561.jpg"],"San Cristóbal de La Laguna":["Street in San Cristobal de La Laguna.jpg","San Cristóbal de La Laguna 24.jpg"],"Garachico":["Garachico (Tenerife). Vista panorámica.jpg","Garachico Panorámica.JPG"],"Playa de Las Teresitas":["Las Teresitas, Tenerife 1.jpg"]},"lanzarote":{"La Geria":["La Geria, Lanzarote, Canary Islands.jpg"],"Jameos del Agua":["Jameos del Agua - Lanzarote.jpg","Jameos del Agua en Lanzarote.jpg"],"Cueva de los Verdes":["Cueva de los Verdes, Lanzarote.jpg","La Cueva de los Verdes.jpg","Cueva de los Verdes (9).jpg"],"Playas de Papagayo":["Playa de Papagayo Lanzarote.jpg","Papagayo Beach, Lanzarote.jpg"]},"fuerteventura":{"Islote de Lobos":["Islote de Lobos (Fuerteventura).jpg"],"Betancuria":["Betancuria ( Fuerteventura) España.jpg","Acceso a Betancuria.jpg"],"El Cotillo":["Fuerteventura - El Cotillo - Port 01.jpg","El Cotillo, Fuerteventura.jpg"],"Calderón Hondo":["Calderon Hondo.jpg","Hondo Fuerteventura.jpg"]},"la-palma":{"Roque de los Muchachos":["Roque de los Muchachos, La Palma.jpg","Roque de Los Muchachos - Garafía - La Palma.jpg"],"Santa Cruz de La Palma":["Santacruzbalconies.jpg","Santa Cruz de La Palma, houses on the ocean promenade, balconies.jpg"],"Salinas y Faro de Fuencaliente":["Faro y Salinas de Fuencaliente.jpg","Salinas, restaurante y faro de Punta de Fuencaliente.jpg"],"Puerto de Tazacorte":["Puerto de Tazacorte, La Palma.jpg","La Palma - Tazacorte.jpg"],"Bosque de Los Tilos":["Forest Los Tilos La Palma.jpg","Los Tilos, La Palma.jpg","Forest Los Tilos.jpg"]},"la-gomera":{"Parque Nacional de Garajonay":["Parque nacional de Garajonay - bosque de laurel.jpg","Bosque de Laurisilva, La Gomera.jpg"],"Bosque de El Cedro":["Bosque de El Cedro - panoramio.jpg"],"San Sebastián de La Gomera":["San Sebastián de La Gomera.jpg","San Sebastián de la Gomera, La Gomera, España, 2012-12-14, DD 03.jpg"],"Agulo":["Agulo, La Gomera.JPG","Agulo La Gomera.jpg"],"Playa Santiago":["Playa Santiago - La Gomera 01.jpg"]},"el-hierro":{"El Sabinar":["El Sabinar.JPG","El Hierro Sabinar.JPG"],"Faro de Orchilla":["Faro de Orchilla El Hierro.jpg","Faro de Orchilla visto desde el oeste al atardecer.jpg"],"Árbol Garoé":["El Garoe.jpg","Garoe03.jpg","Árbol Garoé desde el suelo.jpg"],"La Restinga":["La Restinga El Hierro.JPG","La Restinga Harbour-El Hierro.jpg"],"Charco Azul":["Charco Azul El Hierro Frontera.jpg","Charco Azul El Hierro.jpg","Charco Azul.JPG"],"Mirador de La Peña":["Mirador de la Peña, El Hierro, Islas Canarias.jpg","Mirador de la Peña.jpg"]},"la-graciosa":{"Playa de Las Conchas":["Playa de las Conchas y Montaña Blanca desde Montaña Bermeja.jpg","La Graciosa Playa de los Conchas from Montaña Bermeja1.jpg"],"Playa de La Francesa":["Montaña Amarilla as viewed from Baya Francesa, La Graciosa, Canary Islands.jpg"],"Montaña Amarilla y La Cocina":["Montaña Amarilla y Playa Cocina.jpg","Playa de la Montaña Amarilla.JPG"],"Pedro Barba":["Pedro Barba, Graciosa 1.jpg","Pedro Barba Totale.jpg","Pedro Barba (1).jpg"],"Montaña Bermeja":["Montaña Bermeja-La Graciosa 02.jpg"]}}
GUIDES=json.loads(Path('data/island-guides.json').read_text())
OLD=json.loads(Path('data/island-photos.json').read_text())
def read(url):
    for attempt in range(2):
        try:
            with urlopen(Request(url,headers={'User-Agent':'SurfIslasCanarias/1.0 (https://www.surfislascanarias.com/contact.html)'}),timeout=15) as res:
                return res.read(35_000_000)
        except Exception:
            if attempt: raise
            time.sleep(1)
def clean(s):return unescape(re.sub(r'<[^>]+>','',s)).strip()
def query(params):
    return json.loads(read('https://commons.wikimedia.org/w/api.php?'+urlencode(dict(params,format='json',formatversion=2))))['query']
def slug(s):return re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()).strip('-')
def crop(raw,out):
    with Image.open(BytesIO(raw)) as src:
        im=ImageOps.exif_transpose(src).convert('RGB')
    w,h=im.size
    width=min(960,w,h*4//3)
    width=width//4*4
    if width<640:raise ValueError(f'insufficient resolution {w}x{h}')
    im=ImageOps.fit(im,(width,width*3//4),method=Image.Resampling.LANCZOS)
    im.save(out,'WEBP',quality=84,method=4)
    return dict(path='places/'+out.name,width=im.width,height=im.height,originalWidth=w,originalHeight=h)
def from_commons(title,out):
    pages=query(dict(action='query',titles='File:'+title,redirects=1,prop='imageinfo',iiprop='url|size|extmetadata|mime',iiurlwidth=1280))['pages']
    info=pages[0]['imageinfo'][0]
    meta=info['extmetadata']
    lic=clean(meta['LicenseShortName']['value'])
    url=meta.get('LicenseUrl',{}).get('value','')
    author=clean(meta.get('Artist',{}).get('value',''))
    if not re.fullmatch(r'CC BY(?:-SA)? (?:1\.0|2\.0|2\.5|3\.0|4\.0)(?: [a-zA-Z-]+)?|CC0(?: 1\.0)?|Public domain',lic):raise ValueError('license '+lic)
    if not author or not url.startswith(('https://creativecommons.org/','http://creativecommons.org/')):raise ValueError('missing attribution')
    if info.get('mime') not in ('image/jpeg','image/png','image/webp'):raise ValueError('not photo format')
    if info['width']<640 or info['height']<480:raise ValueError('small source')
    try:raw=read(info['thumburl'])
    except Exception:raw=read(info['url'])
    try:p=crop(raw,out)
    except ValueError:p=crop(read(info['url']),out)
    p.update(author=author,license=lic,licenseUrl=url,source=info['descriptionurl'],changes='Recorte a 4:3, redimensionada y convertida a WebP.')
    return p

EXTRA=json.loads(Path('data/island-expansion-candidates.json').read_text())
manifest=Path('data/place-photos.json')
result=json.loads(manifest.read_text())
guides=GUIDES
def norm(s):return re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()).strip()
def titles_for(island,name,article):
    # An exact Spanish Wikipedia article's lead image is a direct association.
    params=dict(action='query',titles=article,redirects=1,prop='pageimages|pageterms',piprop='name',format='json',formatversion=2)
    try:
        p=json.loads(read('https://es.wikipedia.org/w/api.php?'+urlencode(params)))['query']['pages'][0]
        if p.get('pageimage') and not p.get('missing'):
            yield p['pageimage']
    except Exception as e: print('Wikipedia',name,str(e),flush=True)
    words=[w for w in norm(name).split() if w not in ('de','del','la','las','el','los','y','playa','parque','natural','rural','montana','volcan','barranco','pico','iglesia','nuestra','senora')]
    needle=' '.join(words)
    for term in (name+' '+island.replace('-',' '),name):
        try:
            pages=query(dict(action='query',list='search',srnamespace=6,srsearch=term,srlimit=12))['search']
            for row in pages:
                title=row['title'].removeprefix('File:')
                n=norm(title)
                if needle and all(w in n for w in words):yield title
        except Exception as e:print('Commons search',name,str(e),flush=True)
def candidate(job):
    island,name,kind,desc,article=job
    out=OUT/(island+'-'+slug(name)+'.webp')
    tried=set()
    for title in titles_for(island,name,article):
        if title in tried:continue
        tried.add(title)
        if re.search(r'(?i)\b(map|mapa|flag|bandera|escudo|coat of arms|logo|icon|locator|diagram|grafico)\b',title):continue
        if not title.lower().endswith(('.jpg','.jpeg','.png','.webp')):continue
        try:
            p=from_commons(title,out);p['place']=name;p['matchedArticle']=article;p['matchTitle']=title
            return island,name,kind,desc,p
        except Exception as e:print('Omitida',name,title,str(e),flush=True)
        if len(tried)>=5:break
    return island,name,kind,desc,None
jobs=[(i,*item) for i,items in EXTRA.items() for item in items if item[0] not in result[i]]
seen={p['source'] for v in result.values() for p in v.values() if p.get('source')}
added=0
with ThreadPoolExecutor(max_workers=5) as ex:
    for island,name,kind,desc,p in ex.map(candidate,jobs):
        if not p or p['source'] in seen:
            print('PENDIENTE O DUPLICADA',island,name,flush=True)
            if p:(ROOT/p['path']).unlink(missing_ok=True)
            continue
        seen.add(p['source'])
        result[island][name]=p
        guides[island]['places'].append([name,kind,desc])
        print('INCORPORADA',island,name,p['matchTitle'],p['license'],flush=True)
        added+=1
manifest.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
Path('data/island-guides.json').write_text(json.dumps(guides,ensure_ascii=False,indent=2)+'\n')
print('TOTAL NUEVAS',added,'TOTAL LUGARES',sum(len(g['places']) for g in guides.values()),flush=True)
