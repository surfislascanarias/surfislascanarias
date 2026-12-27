#!/usr/bin/env python3
"""Genera la web estática a partir de data/content.json. Solo requiere Python 3."""
from pathlib import Path
import os
from html import escape as esc
from datetime import date
import json
from hashlib import sha256
from urllib.parse import quote_plus
ROOT=Path(__file__).resolve().parents[1]
D=json.loads((ROOT/'data/content.json').read_text())
GUIDES=json.loads((ROOT/'data/island-guides.json').read_text(encoding='utf-8'))
EDITORIAL=json.loads((ROOT/'data/island-editorial.json').read_text(encoding='utf-8'))
PHOTOS=json.loads((ROOT/'data/island-photos.json').read_text(encoding='utf-8'))
PLACE_PHOTOS=json.loads((ROOT/'data/place-photos.json').read_text(encoding='utf-8'))
ISLAND_NEWS=json.loads((ROOT/'data/island-news.json').read_text(encoding='utf-8'))
AUTO_PATH=ROOT/'data/official-news-auto.json'
AUTO_NEWS=json.loads(AUTO_PATH.read_text(encoding='utf-8')) if AUTO_PATH.exists() else []
manual_urls={n['url'].rstrip('/') for n in ISLAND_NEWS}
ISLAND_NEWS += [n for n in AUTO_NEWS if n['url'].rstrip('/') not in manual_urls]
EDITORIAL_COVERS=json.loads((ROOT/'data/editorial-covers.json').read_text(encoding='utf-8'))
COASTAL=json.loads((ROOT/'data/coastal-directory.json').read_text(encoding='utf-8'))['entries']
NEWS_PHOTOS=json.loads((ROOT/'data/news-photographs.json').read_text(encoding='utf-8'))
B=D['brand']; ISLANDS={x['id']:x for x in D['islands']}; SPORTS={x['id']:x for x in D['sports']}
(ROOT/'assets/js/content.js').write_text('window.SIC_DATA='+json.dumps({k:D[k] for k in ('islands','spots','events','forecastLocations')},ensure_ascii=False,separators=(',',':'))+';\n')
NAV=[('index.html','Inicio'),('islas.html','Islas'),('spots.html','Playas y spots'),('modalidades.html','Modalidades'),('prevision.html','Previsión'),('eventos.html','Eventos'),('blog.html','Noticias'),('multimedia.html','Multimedia')]

def image(name,alt,cls='',lazy=True):
    return f'<img src="assets/img/{esc(name)}" alt="{esc(alt)}" class="{cls}" loading="{"lazy" if lazy else "eager"}" decoding="async">'
def button(url,label,cls='primary',external=False):
    return f'<a class="button {cls}" href="{esc(url)}"'+(' target="_blank" rel="noopener noreferrer"' if external else '')+f'>{esc(label)}</a>'
def intro(kicker,title,text='',dark=False):
    return f'<section class="page-intro {"intro-dark" if dark else ""}"><div class="container"><p class="eyebrow">{kicker}</p><h1>{title}</h1>'+ (f'<p class="intro-text">{text}</p>' if text else '')+'</div></section>'
def heading(label,title,link=None):
    return f'<div class="section-heading"><div><p class="eyebrow">{label}</p><h2>{title}</h2></div>'+ (f'<a class="underlink" href="{link[0]}">{link[1]}</a>' if link else '')+'</div>'
def island_card(i):
    count=sum(s['island']==i['id'] for s in D['spots'])
    slides=[p['path'] for p in PHOTOS[i['id']]]
    variants={"island-hd/gran-canaria-commons-1.webp":[["performance/gran-canaria-commons-1-420.webp",420,315],["performance/gran-canaria-commons-1-800.webp",800,600]],"island-hd/tenerife-commons-1.webp":[["performance/tenerife-commons-1-420.webp",420,146],["performance/tenerife-commons-1-800.webp",800,278]],"island-hd/lanzarote-commons-1.webp":[["performance/lanzarote-commons-1-420.webp",420,280],["performance/lanzarote-commons-1-800.webp",800,533]],"island-hd/fuerteventura-commons-1.webp":[["performance/fuerteventura-commons-1-420.webp",420,280],["performance/fuerteventura-commons-1-800.webp",800,533]],"island-hd/la-palma-commons-2.webp":[["performance/la-palma-commons-2-420.webp",420,315],["performance/la-palma-commons-2-800.webp",800,600]],"island-hd/la-gomera-commons-1.webp":[["performance/la-gomera-commons-1-420.webp",420,316],["performance/la-gomera-commons-1-800.webp",800,602]],"island-hd/el-hierro-commons-1.webp":[["performance/el-hierro-commons-1-420.webp",420,280],["performance/el-hierro-commons-1-800.webp",800,533]],"island-hd/la-graciosa-commons-1.webp":[["performance/la-graciosa-commons-1-420.webp",420,275],["performance/la-graciosa-commons-1-800.webp",800,524]]}
    frames=[]
    for n,name in enumerate(slides):
        cls='island-slide'+(' is-active' if n==0 else '')
        if n:
            source=f'data-src="assets/img/{esc(name)}" aria-hidden="true"'
        elif name in variants:
            small,large=variants[name]
            source=f'data-original-src="assets/img/{esc(name)}" src="assets/img/{large[0]}" srcset="assets/img/{small[0]} {small[1]}w, assets/img/{large[0]} {large[1]}w" sizes="(max-width: 400px) calc(100vw - 40px), (max-width: 700px) 46vw, (max-width: 1000px) 45vw, 25vw" width="{large[1]}" height="{large[2]}"'
        else:
            source=f'src="assets/img/{esc(name)}"'
        alt=esc("Paisaje de "+i["name"]) if n==0 else ""
        frames.append(f'<img {source} alt="{alt}" class="{cls}" loading="lazy" decoding="async">')
    frames=''.join(frames)
    return f'<a class="island-card" href="islas/{i["id"]}.html"><span class="island-photo" data-island-slideshow>{frames}</span><div><span class="card-caption">{str(count)+" spots en la guía" if count else "Explorar el territorio"}</span><h3>{i["name"]}</h3><p>{i["title"]}</p></div></a>'
def island_grid(islands=None):
    controls='<div class="island-slideshow-controls" hidden><button type="button" class="island-slideshow-toggle" aria-pressed="false">Pausar fotos</button></div>'
    return '<div class="island-slideshow-group" data-island-slideshow-group>'+controls+'<div class="island-grid all-islands">'+''.join(island_card(i) for i in (islands or D['islands']))+'</div></div>'
def island_hero_slideshow(i):
    allphotos=PHOTOS[i['id']]
    photos=[p for p in allphotos if p['width']>=1000 and p['height']>=450]
    if len(photos)<2: photos=allphotos[:2]
    frames=''.join(f'<img class="island-hero-slide{" is-active" if n==0 else ""}{" is-lowres" if p["width"]<1000 or p["height"]<450 else ""}" src="assets/img/{esc(p["path"])}" width="{p["width"]}" height="{p["height"]}" alt="" decoding="async"'+(' fetchpriority="high"' if n==0 else ' loading="lazy"')+'>' for n,p in enumerate(photos))
    return f'<div class="island-hero-photos" aria-hidden="true">{frames}</div><div class="island-hero-controls" hidden><button type="button" data-hero-prev aria-label="Fotografía anterior">‹</button><span class="island-hero-count" aria-hidden="true">1 / {len(photos)}</span><button type="button" data-hero-next aria-label="Fotografía siguiente">›</button><button type="button" data-hero-pause aria-label="Pausar fotografías">Pausar</button></div>'

def photo_credit(p):
    if not p.get('source'):return 'Archivo fotográfico insular · procedencia pendiente de revisión'
    return f'{esc(p["place"])} · {esc(p["author"])} · <a href="{esc(p["licenseUrl"])}" target="_blank" rel="noopener noreferrer">{esc(p["license"])}</a> · <a href="{esc(p["source"])}" target="_blank" rel="noopener noreferrer">Original</a> · Imagen adaptada para la web'

ISLAND_SECTIONS=[
    ('visitar-la-isla','Visitar la isla','Pueblos, lugares imprescindibles y gastronomía.'),
    ('spots-y-playas','Playas y spots','Playas, calas, piscinas naturales y spots deportivos.'),
    ('ultimas-noticias','Últimas noticias','Actualidad y publicaciones de la isla.'),
    ('proximos-eventos','Próximos eventos','Competiciones y calendario.'),
    ('naturaleza','Naturaleza','Paisajes y espacios protegidos.'),
]
def island_url(i,slug=''):
    return f'islas/{i["id"]}/{slug}.html' if slug else f'islas/{i["id"]}.html'

def island_nav(i,current=None):
    links=''.join(f'<a href="{island_url(i,slug)}"'+(' aria-current="page"' if slug==current else '')+f'>{label}</a>' for slug,label,_ in ISLAND_SECTIONS)
    return f'<div class="container island-sub-navigation"><a class="island-back" href="{island_url(i)}">← {esc(i["name"])}</a><nav aria-label="Explorar {esc(i["name"])}">{links}</nav></div>'

def footer_photo_credits(body,path,prefix):
    return f'<div class="container footer-credits"><a href="{prefix}creditos-fotograficos.html">Todos los créditos fotográficos</a></div>'


def island_cover(i,slug):
    places=GUIDES[i['id']]['places']
    kind={'visitar-la-isla':'Cultura','spots-y-playas':'Costa','ultimas-noticias':'Cultura','proximos-eventos':'Costa','naturaleza':'Naturaleza'}[slug]
    matches=[name for name,k,_ in places if k==kind]
    if slug in ('ultimas-noticias','proximos-eventos') and len(matches)>1: name=matches[1]
    elif slug=='ultimas-noticias' and len(matches)==1:
        name=next(name for name,k,_ in places if k=='Naturaleza')
    else:name=matches[0]
    return PLACE_PHOTOS[i['id']][name]

def island_portal(i):
    g=GUIDES[i['id']]
    tiles=[]
    iid=i['id']
    official=sum(r[3]==iid for r in OFFICIAL_ENTRIES)
    sport=sum(s['island']==iid for s in D['spots'])
    summary={'visitar-la-isla':f"{len(g['places'])} lugares para explorar, historia, municipios y gastronomía.",'spots-y-playas':f"{official} registros costeros oficiales · {sport} spots deportivos documentados.",'ultimas-noticias':f"{sum(n['island']==iid for n in ISLAND_NEWS)} noticias y publicaciones con fuente.",'proximos-eventos':'Calendario, archivo de eventos y resultados deportivos.','naturaleza':'Paisajes, espacios naturales y fichas de fauna y flora.'}
    for slug,label,desc in ISLAND_SECTIONS:
        desc=summary[slug]
        p=island_cover(i,slug)
        tiles.append(f'<a class="island-portal-tile" href="{island_url(i,slug)}"><img src="assets/img/{esc(p["path"])}" alt="" width="{p["width"]}" height="{p["height"]}" loading="lazy" decoding="async"><div class="island-portal-copy"><h2>{label}</h2><p>{desc}</p><span class="island-portal-arrow" aria-hidden="true">→</span></div></a>')
    return f'<section class="island-hero island-hero-editorial">{island_hero_slideshow(i)}<div class="container"><p class="eyebrow">ISLAS CANARIAS</p><h1>{esc(i["name"])}</h1><p>{esc(i["title"])}</p></div></section><section class="container island-portal"><p class="island-portal-intro">{esc(g["intro"])}</p><nav class="island-portal-grid" aria-label="Explorar {esc(i["name"])}">{"".join(tiles)}</nav><div class="actions"><a class="underlink" href="islas.html">← Todas las islas</a></div></section>'

PLACE_SPOTS={
  "gran-canaria": {
    "Las Canteras": "la-cicer",
    "El Confital": "el-confital",
    "El Frontón": "el-fronton",
    "Pozo Izquierdo": "pozo-izquierdo",
    "Playa de La Laja": "la-laja",
    "Playa de Vargas": "vargas",
    "Playa de Jinámar": "jinamar",
    "Playa del Hombre": "playa-del-hombre"
  },
  "tenerife": {
    "El Médano": "el-medano",
    "Playa del Socorro": "el-socorro",
    "Playa de las Américas": "las-palmeras",
    "Playa de Almáciga": "almaciga",
    "Playa de Martiánez": "martianez",
    "Punta Blanca": "punta-blanca",
    "Igueste de San Andrés": "igueste"
  },
  "lanzarote": {
    "Playa de Famara": "famara",
    "Playa de San Juan": "san-juan",
    "La Santa": "el-quemao",
    "Playa de Las Cucharas": "las-cucharas"
  },
  "fuerteventura": {
    "El Cotillo": "el-cotillo",
    "Playa de Sotavento": "sotavento",
    "Islote de Lobos": "lobos",
    "Flag Beach": "flag-beach"
  },
  "la-palma": {
    "Playa de Nogales": "nogales"
  }
}
def coast_photo(c):
    if c.get('photoKey'):
        return PLACE_PHOTOS[c['island']][c['photoKey']]
    p=dict(c['photo'])
    local='places/coast-'+c['id']+'.webp'
    if (ROOT/'assets/img'/local).is_file():
        p['path']=local
        if p['width']>960:
            p['height']=round(p['height']*960/p['width']);p['width']=960
        p['changes']='Redimensionada y convertida a WebP.'
    return p

def coast_image(c,cls='destination-place-photo'):
    p=coast_photo(c)
    src='assets/img/'+p['path'] if p.get('path') else p.get('remote') if p.get('remoteConfirmed') else None
    if not src:
        return '<p class="photo-unavailable micro">Fotografía original enlazada; pendiente de incorporar al archivo web.</p>'
    return f'<figure class="{cls} coast-photo"><img src="{esc(src)}" alt="{esc(p["place"])}" width="{p["width"]}" height="{p["height"]}" loading="lazy" decoding="async" data-exact-photo="true"></figure><p class="photo-unavailable micro" data-photo-error hidden>Fotografía no disponible; consulta el original.</p>'

def coast_credit(c):
    return ''


def coast_cards(island=None,extra_only=False):
    cards=[]
    for c in COASTAL:
        if island and c['island']!=island:continue
        if extra_only and c.get('photoKey') and any(p[0]==c['photoKey'] and p[1]=='Costa' for p in GUIDES[c['island']]['places']):continue
        name=c['name'];i=ISLANDS[c['island']]
        url='https://www.google.com/maps/search/?api=1&query='+quote_plus(name+', '+i['name']+', Canarias, España')
        related=''.join(f'<a class="underlink" href="spots/{sid}.html">Ficha deportiva: {esc(next(s["name"] for s in D["spots"] if s["id"]==sid))}</a>' for sid in c['spots'])
        status='Litoral · ficha deportiva relacionada' if c['spots'] else 'Lugar costero · no catalogado como spot'
        cards.append(f'<article class="destination-card destination-place coast-card" id="{c["id"]}" data-coast-island="{c["island"]}" data-coast-kind="{esc(c["kind"])}" data-coast-name="{esc(name)}"{coast_attrs(c)}>{coast_image(c)}<div class="destination-place-copy"><div class="card-meta"><span>{esc(i["name"])}</span><span class="tag">{esc(c["kind"])}</span></div><h3>{esc(name)}</h3><p class="micro">{status}</p><p class="micro">{esc(COAST_META.get(name,("Sin verificar","Sin verificar"))[0])} · {esc(COAST_META.get(name,("Sin verificar","Sin verificar"))[1])}</p><p>{esc(c["description"])}</p>{related}<a class="underlink" href="{esc(url)}" target="_blank" rel="noopener noreferrer">Localizar en el mapa ↗</a>{coast_credit(c)}</div></article>')
    return f'<div class="destination-grid coast-grid">{"".join(cards)}</div>'

def spot_photo(s):
    # A wider coastal photograph can illustrate the surroundings, not identify an exact wave.
    for c in COASTAL:
        if s['id'] in c['spots']:
            p=coast_photo(c)
            if p.get('path') or p.get('remoteConfirmed'):
                return c
    return None

def place_cards(i,kinds=None):
    cards=[]
    for name,kind,desc in GUIDES[i['id']]['places']:
        if kinds and kind not in kinds:continue
        p=PLACE_PHOTOS[i['id']][name]
        url='https://www.google.com/maps/search/?api=1&query='+quote_plus(name+', '+i['name']+', Canarias, España')
        spot=PLACE_SPOTS.get(i['id'],{}).get(name)
        spot_link=f'<a class="underlink" href="spots/{spot}.html">Ficha deportiva</a>' if spot else ''
        coastal=next((c for c in COASTAL if c['island']==i['id'] and c.get('photoKey')==name),None)
        if coastal:
            spot_link=''.join(f'<a class="underlink" href="spots/{sid}.html">Ficha deportiva: {esc(next(s["name"] for s in D["spots"] if s["id"]==sid))}</a>' for sid in coastal['spots'])
        kind_label=f'<div class="card-meta"><span class="tag">{esc(coastal["kind"])}</span></div><p class="micro">{"Litoral · ficha deportiva relacionada" if coastal["spots"] else "Lugar costero · no catalogado como spot"}</p>' if coastal and kind=='Costa' else ''
        cards.append(f'<article class="destination-card destination-place" data-place-key="{esc(name)}"{coast_attrs(coastal) if coastal and kind=="Costa" else ""}><figure class="destination-place-photo"><img src="assets/img/{esc(p["path"])}" alt="{esc(p.get("alt",name))}" width="{p["width"]}" height="{p["height"]}" loading="lazy" decoding="async"></figure><div class="destination-place-copy">{kind_label}<h3>{esc(name)}</h3>{coast_meta_line(coastal) if coastal and kind=="Costa" else ""}<p>{esc(desc)}</p><a class="underlink" href="{esc(url)}" target="_blank" rel="noopener noreferrer">Localizar en el mapa <span aria-hidden="true">↗</span></a>{spot_link}</div></article>')
    return f'<div class="destination-grid">{"".join(cards)}</div>'

def island_subpage(i,slug,label,desc,content):
    p=island_cover(i,slug)
    hero=f'<section class="island-sub-hero"><img src="assets/img/{esc(p["path"])}" alt="" width="{p["width"]}" height="{p["height"]}" fetchpriority="high" decoding="async"><div class="container"><p class="eyebrow">{esc(i["name"].upper())}</p><h1>{esc(label)}</h1><p>{esc(desc)}</p></div></section>'
    return hero+island_nav(i,slug)+f'<div class="container island-sub-content destination-organized">{content}<div class="actions island-sub-bottom">{button(island_url(i),"Volver a "+i["name"],"outline")}</div></div>'

def spot_card(s):
    coastal=spot_photo(s)
    media=coast_image(coastal,'spot-card-photo')+f'<p class="micro spot-photo-caption">Entorno fotografiado: {esc(coastal["name"])}</p>'+coast_credit(coastal) if coastal else '<p class="micro photo-unavailable">Sin fotografía exacta documentada.</p>'
    return f'<article class="spot-card" data-island="{s["island"]}" data-sports="{" ".join(s["sports"])}" data-level="{s["group"]}" data-name="{esc(s["name"].lower())}"{spot_portal_attrs(s)}>{media}<div class="card-meta"><span>{ISLANDS[s["island"]]["name"]} · Spot deportivo</span><span>{s["bottom"]}</span></div><h3><a href="spots/{s["id"]}.html">{s["name"]}</a></h3><p>{s["text"]}</p><div class="tag-row">'+''.join(f'<span class="tag">{SPORTS[x]["name"]}</span>' for x in s['sports'])+f'</div><p class="level">{s["level"]}</p><div class="card-actions"><a class="underlink" href="spots/{s["id"]}.html">Ver ficha</a><a class="map-link" href="https://www.google.com/maps/search/?api=1&amp;query={s["lat"]}%2C{s["lon"]}" target="_blank" rel="noopener noreferrer">Localizar spot ↗</a></div></article>'
def is_archive(e):
    return e.get('kind')=='archive' or bool(e['start'] and (e['end'] or e['start'])<D['updated'])

def editorial_events(island=None,archive=False):
    return sorted([e for e in D['events'] if e.get('editorialPriority') and (island is None or e['island']==island) and is_archive(e)==archive],key=lambda e:(-(int((e.get('end') or '0000-00-00').replace('-',''))) if archive else 0,e['editorialPriority']))

def editorial_news_order(n):
    return (-(int((n.get('date') or '0000-00-00').replace('-',''))), n['title'])

def editorial_panel(island=None,archive=False):
    selected=editorial_events(island,archive)
    if not selected:return ''
    title='Resultados de nuestros campeonatos de referencia' if archive else 'Campeonatos destacados de Surf Islas Canarias'
    lead='Últimas clasificaciones y resultados publicados en las fuentes oficiales.' if archive else 'Selección editorial de las competiciones que seguimos. Consulta las fechas actualizadas y los periodos de espera.'
    return f'<section class="editorial-priority" aria-label="{title}"><div class="section-heading"><div><p class="eyebrow">SEGUIMIENTO EDITORIAL · SURF ISLAS CANARIAS</p><h2>{title}</h2><p>{lead}</p></div><a class="underlink" href="{esc(B["instagram"])}" target="_blank" rel="noopener noreferrer">Ver nuestro Instagram ↗</a></div><div class="championship-grid">{"".join(event_card(e) for e in selected)}</div></section>'

def event_order(e):
    if is_archive(e):return (3,e.get('editorialPriority',999),e['start'] or '9999')
    if e.get('editorialPriority'):return (0,e['editorialPriority'],e['start'] or '9999')
    if e['start']:return (1,999,e['start'])
    return (2,999,e['id'])
def cover_markup(entry,title,source_url):
    fallback=entry['fallback']
    own=entry.get('own')
    preview=entry.get('preview')
    if own and (ROOT/'assets/img'/own['path']).is_file():
        return f'<figure class="editorial-cover editorial-own"><a href="assets/img/{esc(own["path"])}" target="_blank" rel="noopener"><img src="assets/img/{esc(own["path"])}" alt="{esc(title)} · guía rápida de Surf Islas Canarias" loading="lazy" decoding="async"></a></figure>'
    if preview:
        return f'<figure class="editorial-cover editorial-source" data-editorial-source="{esc(preview["source"])}"><a href="{esc(preview["source"])}" target="_blank" rel="noopener noreferrer"><img src="{esc(preview["image"])}" alt="{esc(title)} · portada de la publicación enlazada" width="{preview["width"]}" height="{preview["height"]}" data-cover-fallback="assets/img/{esc(fallback)}" referrerpolicy="no-referrer" loading="lazy" decoding="async"></a></figure>'
    return f'<figure class="editorial-cover editorial-guide"><img src="assets/img/{esc(fallback)}" alt="{esc(title)} · guía editorial de Surf Islas Canarias" width="960" height="720" loading="lazy" decoding="async"></figure>'

def linked_news_photo(p,title,publisher,show_credit=True):
    # The publisher supplies this article-specific preview; no third-party photo is copied or substituted.
    if not p:
        return '<p class="photo-unavailable micro" data-news-photo="unavailable">Imagen en la publicación original.</p>'
    dims=f' width="{p["width"]}" height="{p["height"]}"' if p.get("width") and p.get("height") else ''
    caption=f'<figcaption class="micro">Imagen de la publicación original · {esc(publisher)}. <a href="{esc(p["source"])}" target="_blank" rel="noopener noreferrer">Fuente y créditos</a></figcaption>' if show_credit else ''
    return f'<figure class="news-real-photo" data-news-photo="source" data-editorial-source="{esc(p["source"])}"><a href="{esc(p["source"])}" target="_blank" rel="noopener noreferrer"><img src="{esc(p["image"])}" alt="{esc(title)} · imagen de la publicación original"{dims} loading="lazy" decoding="async" referrerpolicy="no-referrer" data-exact-photo="true"></a>{caption}</figure><p class="photo-unavailable micro" data-photo-error hidden>Fotografía no disponible; consulta la fuente original.</p>'

def event_cover(e):
    if e['id']=='fronton-king-2026':
        return linked_news_photo(NEWS_PHOTOS['fronton'],e['name'],'IBC World Tour')
    return cover_markup(EDITORIAL_COVERS['events'][e['id']],e['name'],e['source'])

def editorial_mark(e):
    return '<p class="editorial-event-mark">Seguimiento editorial</p>' if e.get('editorialPriority') else ''

def event_result_links(e):
    return ''.join(source(url,'Resultado oficial complementario') for url in e.get('resultSources',[]))

def editorial_detail(e):
    if not e.get('editorialPriority'):return ''
    label='Consulta nuestras guías y publicaciones en Instagram'
    return f'<div class="info-panel editorial-event-detail"><h3>Seguimiento de Surf Islas Canarias</h3><p>{esc(e["editorialNote"])}</p>{event_result_links(e)}{source(B["instagram"],label)}</div>'

def event_card(e):
    start=date.fromisoformat(e['start']) if e['start'] else None
    day=str(start.day) if start else '2027' if e['id']=='lwf2027' else '—'
    month=['ENERO','FEBRERO','MARZO','ABRIL','MAYO','JUNIO','JULIO','AGOSTO','SEPTIEMBRE','OCTUBRE','NOVIEMBRE','DICIEMBRE'][start.month-1] if start else 'PROYECTO' if e['id']=='lwf2027' else 'CALENDARIO'
    return f'<article class="event-card" data-island="{e["island"]}" data-sport="{e["sport"]}" data-event-priority="{e.get("editorialPriority",0)}" data-event-kind="{esc(e.get("kind","dated"))}" data-event-end="{esc(e["end"] or "")}">{event_cover(e)}<div class="event-card-content">{editorial_mark(e)}<div class="card-meta"><span>{e["category"]}</span><span class="event-state" data-start="{e["start"] or ""}" data-end="{e["end"] or ""}" data-kind="{esc(e.get("kind","dated"))}">{e["status"]}</span></div><h3><a href="eventos/{e["id"]}.html">{e["name"]}</a></h3><p class="event-place">{e["place"]} · {e["dateLabel"]}</p><p>{e["text"]}</p><a class="underlink" href="eventos/{e["id"]}.html">Ver información</a></div></article>'
def source(url,label='Consultar fuente oficial'):
    return f'<a class="source-link" href="{esc(url)}" target="_blank" rel="noopener noreferrer">{label}</a>'
def verified_news_card(n):
    label=n.get('type','Noticia')
    publisher=n.get('publisher','FESURF')
    stamp=n.get('date') or 'Fecha de publicación no registrada'
    key=sha256((n['url']+'\n'+n['title']).encode()).hexdigest()[:16]
    photo=NEWS_PHOTOS['approved'].get(key) or (n.get('photo') if n.get('automatic') else None)
    if n['url'].rstrip('/')==NEWS_PHOTOS['fronton']['source'].rstrip('/'):
        photo=NEWS_PHOTOS['fronton']
    if photo and photo['source'].rstrip('/')!=n['url'].rstrip('/'):
        photo=None
    media=linked_news_photo(photo,n['title'],publisher,show_credit=False)
    credit=f'<p class="micro news-photo-credit">Fuente: {esc(publisher)} · <a href="{esc(n["url"])}" target="_blank" rel="noopener noreferrer">Publicación original y créditos</a></p>'
    related_label="Ficha de la actividad" if label.startswith(("Clínica", "Jornada")) else "Ficha del campeonato"
    related=f'<a class="underlink" href="eventos/{esc(n["eventId"])}.html">{related_label}</a>' if n.get('eventId') else ''
    event=next((e for e in D['events'] if e['id']==n.get('eventId')),None)
    sports=n.get('sports') or ([event['sport']] if event else [])
    details=f'<p class="micro news-dates">Fecha del evento: {esc(n["eventDateLabel"])}</p>' if n.get('eventDateLabel') else ''
    if n.get('automatic'):
        details+=f'<p class="micro news-verification">Enlace oficial comprobado automáticamente el <time datetime="{esc(n["reviewed"])}">{esc(n["reviewed"])}</time>. Titular de la fuente; consulta el anuncio original.</p>'
    elif n.get('reviewed'):
        details+=f'<p class="micro news-verification">Fuente oficial comprobada el <time datetime="{esc(n["reviewed"])}">{esc(n["reviewed"])}</time>.</p>'
    if n.get('superseded'):
        details+=f'<p class="micro">Archivo de la convocatoria. {source(n["superseded"],"Consultar la actualización oficial")}</p>'
    island=ISLANDS[n['island']]['name']
    status='archive' if n.get('superseded') or label.startswith('Archivo') else 'current'
    summary=f'<p>{esc(n["text"])}</p>' if n.get("text") else ""
    return f'<article class="news-card island-news-card" data-news-island="{esc(n["island"])}" data-news-sports="{esc(" ".join(sports))}" data-news-status="{status}">{media}<div><p class="eyebrow">{esc(island)} · {esc(label)}</p><p class="micro">Publicación: {esc(stamp)} · {esc(publisher)}</p><h2>{esc(n["title"])}</h2>{summary}{details}{source(n["url"],"Leer publicación original")}{related}{credit}</div></article>'

def select_options(items):
    return ''.join(f'<option value="{x["id"]}">{x["name"]}</option>' for x in items)
def beach_map_block():
    return "<section id=\"mapa-playas\" class=\"map-section beach-map-section\" aria-labelledby=\"beach-map-title\"><div class=\"map-heading beach-map-heading\"><div><p class=\"eyebrow\">EXPLORA EL LITORAL · OCHO ISLAS</p><h2 id=\"beach-map-title\">Mapa de playas de Canarias.</h2><p>Descubre las playas de las islas a través de este mapa interactivo. Desplázate, acerca el mapa y selecciona sus marcadores para consultar la información disponible.</p></div><a class=\"button outline\" href=\"https://www.google.com/maps/d/viewer?mid=1CzK9hGZ8UoMrjaT1syi_Wbpm0ESUG_A&amp;hl=es\" target=\"_blank\" rel=\"noopener noreferrer\">Abrir mapa completo ↗</a></div><div class=\"beach-map-frame\"><iframe src=\"https://www.google.com/maps/d/embed?mid=1CzK9hGZ8UoMrjaT1syi_Wbpm0ESUG_A&amp;hl=es&amp;ehbc=2E312F\" title=\"Mapa interactivo de playas de las Islas Canarias\" width=\"640\" height=\"480\" loading=\"lazy\" referrerpolicy=\"strict-origin-when-cross-origin\" allowfullscreen></iframe></div><div class=\"beach-map-caption\"><span>Cartografía: Google My Maps · Mapa facilitado a Surf Islas Canarias.</span><a class=\"underlink\" href=\"https://www.google.com/maps/d/viewer?mid=1CzK9hGZ8UoMrjaT1syi_Wbpm0ESUG_A&amp;hl=es\" target=\"_blank\" rel=\"noopener noreferrer\">Consultar en Google Maps</a></div><p class=\"micro beach-map-note\">La presencia de una playa en el mapa no implica que esté vigilada, sea accesible o resulte apta para practicar deportes acuáticos. Consulta las condiciones del mar, la señalización y las restricciones locales.</p></section>"

def public_path(path):
    # Cloudflare Pages redirects HTML routes to their extensionless form.
    if path == 'index.html':return ''
    if path.endswith('/index.html'):return path[:-len('index.html')]
    return path.removesuffix('.html')

def page(path,title,body,description,active=None,map_enabled=False):
    p=ROOT/path;p.parent.mkdir(parents=True,exist_ok=True)
    prefix='../'*len(Path(path).parts[:-1])
    section=active or (path.split('/')[0]+'.html' if '/' in path else path)
    if path.startswith('articulos/'):section='blog.html'
    def nav_link(f,label):
        current=' aria-current="page"' if path==f else ' aria-current="location"' if section==f else ''
        return f'<a href="{prefix}{f}"{current}>{label}</a>'
    nav=''.join(nav_link(f,label) for f,label in NAV)
    groups=[
        ('Explora Canarias',[('index.html','Inicio'),('islas.html','Las ocho islas'),('spots.html','Playas y spots')]),
        ('Deportes y condiciones',[('modalidades.html','Modalidades'),('prevision.html','Previsión de oleaje y viento')]),
        ('Actualidad',[('eventos.html','Agenda de eventos'),('campeonatos.html','Campeonatos'),('blog.html','Noticias'),('multimedia.html','Multimedia'),('buscar.html','Buscar')]),
        ('Comunidad',[('about.html','Sobre nosotros'),('proyectos.html','ANSA y LWF2027'),('contact.html','Contacto')])]
    menu=''.join(f'<div class="menu-group"><p class="menu-group-title">{label}</p>'+''.join(nav_link(f,l) for f,l in links)+'</div>' for label,links in groups)
    body=body.replace('href="assets/','href="'+prefix+'assets/').replace('src="assets/','src="'+prefix+'assets/').replace('data-cover-fallback="assets/','data-cover-fallback="'+prefix+'assets/')
    for folder in ['islas/','spots/','eventos/','articulos/']:
        body=body.replace('href="'+folder,'href="'+prefix+folder)
    for filename in ['creditos-fotograficos','index','islas','spots','litoral','modalidades','prevision','eventos','campeonatos','blog','multimedia','about','contact','proyectos','fuentes','privacidad']:
        body=body.replace(f'href="{filename}.html',f'href="{prefix}{filename}.html')
    canonical_path=next((f'islas/{i["id"]}.html' for i in D['islands'] if path==f'islas/{i["legacy"]}.html'),path)
    if path=='litoral.html':canonical_path='spots.html'
    absolute='https://'+B['domain']+'/'+public_path(canonical_path)
    structured={'@context':'https://schema.org','@type':'WebPage','name':title+' · Surf Islas Canarias','url':absolute,'description':description,'inLanguage':'es'}
    # SEO editorial: metadatos específicos y jerarquía de navegación.
    title_map={'index.html':'Surf, campeonatos, spots y previsión en Canarias','islas.html':'Surf en las ocho Islas Canarias','spots.html':'Playas, calas y spots deportivos de Canarias','eventos.html':'Calendario de surf y deportes de viento en Canarias','campeonatos.html':'Campeonatos de surf y bodyboard en Canarias','blog.html':'Noticias de surf y deportes de viento en Canarias'}
    title=title_map.get(path,title)
    parts=Path(path).parts
    folder=parts[0] if len(parts)>1 else ''
    slug=Path(path).stem
    base='https://'+B['domain']
    organization={'@type':'Organization','@id':base+'/#organization','name':B['name'],'url':base+'/','logo':base+'/assets/img/logo.png','sameAs':[B['instagram'],B['facebook'],B['tiktok']]}
    website={'@type':'WebSite','@id':base+'/#website','name':B['name'],'url':base+'/','publisher':{'@id':organization['@id']},'inLanguage':'es'}
    social_image=base+'/assets/img/logo.png'
    parents={'islas':('islas.html','Islas'),'spots':('spots.html','Playas y spots'),'eventos':('eventos.html','Eventos'),'articulos':('blog.html','Noticias y guías')}
    trail=[]
    if folder in parents: trail.append(parents[folder])
    if folder=='islas':
        island=next((x for x in D['islands'] if (parts[1] if len(parts)>2 else slug) in (x['id'],x['legacy'])),None)
        if island:
            social_image=base+'/assets/img/'+island['image']
            if len(parts)==2: title='Surf en '+island['name']+': spots y playas'
            else: trail.append((island_url(island),island['name']))
    if folder=='spots':
        spot=next((x for x in D['spots'] if x['id']==slug),None)
        if spot:
            island=ISLANDS[spot['island']]
            title=spot['name']+' · '+island['name']+' · Spots de Canarias'
            trail.append((island_url(island),island['name']))
    if path=='index.html': social_image=base+'/assets/img/hero.webp'
    if path=='sorteo-reyes-2027.html': social_image=base+'/assets/img/sorteo-reyes-2027/cartel-v2.webp'
    structured.pop('@context',None)
    structured['name']=title+' · Surf Islas Canarias'
    structured['isPartOf']={'@id':website['@id']}
    graph=[organization,website,structured]
    if folder=='spots' and spot:
        place_id=absolute+'#place'
        structured['mainEntity']={'@id':place_id}
        graph.append({'@type':'Place','@id':place_id,'name':spot['name'],
                      'description':spot['text'],'url':absolute,
                      'geo':{'@type':'GeoCoordinates','latitude':spot['lat'],'longitude':spot['lon']},
                      'address':{'@type':'PostalAddress','addressRegion':ISLANDS[spot['island']]['name'],'addressCountry':'ES'}})
    if trail:
        links=[('index.html','Inicio')]+trail
        crumbs=[{'@type':'ListItem','position':n+1,'name':label,'item':base+'/'+public_path(url)} for n,(url,label) in enumerate(links)]
        crumbs.append({'@type':'ListItem','position':len(crumbs)+1,'name':title,'item':absolute})
        graph.append({'@type':'BreadcrumbList','itemListElement':crumbs})
        body='<nav class="container" aria-label="Ruta de navegación"><p class="micro">'+' / '.join(f'<a href="{prefix}{esc(url)}">{esc(label)}</a>' for url,label in links)+' / '+esc(title)+'</p></nav>'+body
    event=next((e for e in D['events'] if e['id']==slug),None) if folder in ('eventos','articulos') else None
    if event:
        cover=EDITORIAL_COVERS['events'][event['id']]
        if cover.get('own'): social_image=base+'/assets/img/'+cover['own']['path']
        elif cover.get('preview'): social_image=cover['preview']['image']
        if event['id']=='fronton-king-2026': social_image=NEWS_PHOTOS['fronton']['image']
    if folder=='eventos' and event and event['start'] and event['end'] and event.get('kind') not in ('waiting','provisional','watch') and event['source'].startswith('https://'):
        graph.append({'@type':'SportsEvent','name':event['name'],'description':description,'url':absolute,'startDate':event['start'],'endDate':event['end'],'location':{'@type':'Place','name':event['place'],'address':{'@type':'PostalAddress','addressRegion':ISLANDS[event['island']]['name'],'addressCountry':'ES'}}})
    if folder=='articulos':
        graph.append({'@type':'Article','headline':title,'description':description,'mainEntityOfPage':absolute,'author':{'@id':organization['@id']},'publisher':{'@id':organization['@id']},'inLanguage':'es'})
    structured={'@context':'https://schema.org','@graph':graph}
    social_meta=f'<meta property="og:locale" content="es_ES"><meta property="og:site_name" content="Surf Islas Canarias"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(description)}"><meta name="twitter:image" content="{esc(social_image)}">'
    if canonical_path!=path or path in ('buscar.html','sorteo-reyes-2027.html'): social_meta+='<meta name="robots" content="noindex,follow">'
    def versioned(asset):
        return prefix+asset+'?v='+sha256((ROOT/asset).read_bytes()).hexdigest()[:12]
    content_assets=f'<script src="{versioned("assets/js/content.js")}" defer></script>' if any(marker in body for marker in ('id="spot-filters"','id="forecast-form"','id="calendar-days"','calendar-download')) else ''
    forecast_assets='<link rel="stylesheet" href="assets/css/forecast-notices-v2.css">' if path=='prevision.html' else ''
    island_hero_assets=f'<link rel="stylesheet" href="{prefix}assets/css/island-portal-v2.css"><script src="{prefix}assets/js/island-hero-slider-v1.js" defer></script><script src="{prefix}assets/js/island-portal-v1.js" defer></script>' if path.startswith('islas/') else ''
    directory_assets=f'<link rel="stylesheet" href="{versioned("assets/css/directory.css")}">' 
    if 'data-directory' in body: directory_assets+=f'<script src="{versioned("assets/js/directory.js")}" defer></script>'
    promo_assets=f'<link rel="stylesheet" href="{versioned("assets/css/sorteo-reyes-2027.css")}">' if path in ('index.html','sorteo-reyes-2027.html') else ''
    release=esc(os.getenv("SIC_RELEASE","local"))
    html=f'''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><script>document.documentElement.classList.add("sic-js");</script><style>html.sic-js .site-header:not(.is-menu-ready) .site-menu{{display:none}}html.sic-js .site-header:not(.is-menu-ready) .menu-button{{display:flex}}html.sic-js .site-header:not(.is-menu-ready){{position:sticky}}.island-slideshow-controls[hidden]{{display:flex!important;visibility:hidden}}</style><meta name="sic-release" content="{release}"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#082d43"><meta name="description" content="{esc(description)}"><title>{esc(title)} · Surf Islas Canarias</title><meta property="og:title" content="{esc(title)} · Surf Islas Canarias"><meta property="og:description" content="{esc(description)}"><meta property="og:type" content="{'article' if folder=='articulos' else 'website'}"><meta property="og:url" content="{absolute}"><meta property="og:image" content="{esc(social_image)}">{social_meta}<link rel="canonical" href="{absolute}"><link rel="icon" type="image/webp" href="{prefix}assets/img/performance/logo-160.webp"><link rel="stylesheet" href="{versioned("assets/css/style.css")}">{f'<link rel="stylesheet" href="{prefix}assets/vendor/leaflet/leaflet.css"><script src="{prefix}assets/vendor/leaflet/leaflet.js" defer></script>' if map_enabled else ''}<script type="application/ld+json">{json.dumps(structured,ensure_ascii=False)}</script>{content_assets}<script src="{versioned("assets/js/app.js")}" defer></script>{forecast_assets}{island_hero_assets}{directory_assets}{PORTAL_ASSETS if path.startswith('islas/') or path=='litoral.html' else ''}{promo_assets}{'<link rel="stylesheet" href="assets/css/beach-map-v1.css">' if path in ('spots.html','litoral.html') else ''}<link rel="stylesheet" href="{versioned("assets/css/footer-photo-credits.css")}"><link rel="stylesheet" href="{versioned("assets/css/sports-editorial.css")}"><noscript><style>#site-menu[hidden]{{display:grid!important}}.site-header .menu-button{{display:none!important}}</style></noscript></head>
<body data-root="{prefix or './'}"><a class="skip-link" href="#contenido">Saltar al contenido</a><div class="topbar"><div class="container"><span>CANARIAS · OLAS · VIENTO · COMUNIDAD</span><a href="{B['instagram']}" target="_blank" rel="noopener noreferrer">@surfislascanarias</a></div></div><header class="site-header"><div class="container header-inner"><a class="brand" href="{prefix}index.html"><img src="{prefix}assets/img/performance/logo-160.webp" width="58" height="58" alt=""><span>SURF ISLAS<small>CANARIAS</small></span></a><nav class="desktop-nav" aria-label="Navegación principal">{nav}</nav><button type="button" class="menu-button" aria-controls="site-menu" aria-expanded="false" aria-label="Abrir menú"><span class="menu-label">Menú</span><span class="menu-symbol" aria-hidden="true">☰</span></button></div><nav id="site-menu" class="site-menu container" aria-label="Todas las secciones" hidden>{menu}</nav></header><main id="contenido">{body}</main>
<section class="community-cta"><div class="container"><div><p class="eyebrow">LA COMUNIDAD SIGUE EN EL AGUA</p><h2>Lo nuestro es el mar.</h2><p>Reports, eventos y cultura de las islas. Nos vemos en Surf Islas Canarias.</p></div><a class="button white" href="{B['instagram']}" target="_blank" rel="noopener noreferrer">Seguir en Instagram</a></div></section><footer class="site-footer"><div class="container footer-grid"><div><a class="brand footer-brand" href="{prefix}index.html"><img src="{prefix}assets/img/performance/logo-160.webp" alt="" width="56" height="56"><span>SURF ISLAS<small>CANARIAS</small></span></a><p>La comunidad canaria de surf.<br>Olas, viento y respeto por el territorio.</p></div><div><h3>Explora</h3><a href="{prefix}islas.html">Las ocho islas</a><a href="{prefix}spots.html">Playas y spots</a><a href="{prefix}prevision.html">Previsión</a><a href="{prefix}modalidades.html">Modalidades</a><a href="{prefix}buscar.html">Buscar contenidos</a></div><div><h3>Comunidad</h3><a href="{prefix}about.html">Sobre nosotros</a><a href="{prefix}proyectos.html">ANSA y LWF2027</a><a href="{prefix}campeonatos.html">Campeonatos</a><a href="{prefix}contact.html">Contacto y colaboración</a></div><div><h3>Encuéntranos</h3><a href="{B['instagram']}" target="_blank" rel="noopener noreferrer">Instagram</a><a href="{B['facebook']}" target="_blank" rel="noopener noreferrer">Facebook</a><a href="{B['tiktok']}" target="_blank" rel="noopener noreferrer">TikTok</a></div></div>{footer_photo_credits(body,path,prefix)}<div class="container footer-bottom"><span>© <span class="year">2026</span> Surf Islas Canarias</span><div><a href="{prefix}fuentes.html">Fuentes y créditos</a><a href="{prefix}privacidad.html">Privacidad</a></div></div></footer></body></html>'''
    p.write_text(html,encoding='utf-8')


# Ampliación editorial de los portales insulares (datos contrastados).
TERRITORY_SOURCE='https://www.gobiernodecanarias.org/transparencia/temas/institucional-organizativa/instituciones/informacion-sobre-las-islas-canarias/geografia-canarias/index.html'
MUNICIPALITIES={
'gran-canaria':'Agaete|Agüimes|Artenara|Arucas|Firgas|Gáldar|Ingenio|La Aldea de San Nicolás|Las Palmas de Gran Canaria|Mogán|Moya|San Bartolomé de Tirajana|Santa Brígida|Santa Lucía de Tirajana|Santa María de Guía|Tejeda|Telde|Teror|Valleseco|Valsequillo|Vega de San Mateo',
'tenerife':'Adeje|Arafo|Arico|Arona|Buenavista del Norte|Candelaria|El Rosario|El Sauzal|El Tanque|Fasnia|Garachico|Granadilla de Abona|Guía de Isora|Güímar|Icod de los Vinos|La Guancha|La Matanza de Acentejo|La Orotava|La Victoria de Acentejo|Los Realejos|Los Silos|Puerto de la Cruz|San Cristóbal de La Laguna|San Juan de la Rambla|San Miguel de Abona|Santa Cruz de Tenerife|Santa Úrsula|Santiago del Teide|Tacoronte|Tegueste|Vilaflor de Chasna',
'lanzarote':'Arrecife|Haría|San Bartolomé|Teguise|Tías|Tinajo|Yaiza',
'fuerteventura':'Antigua|Betancuria|La Oliva|Pájara|Puerto del Rosario|Tuineje',
'la-palma':'Barlovento|Breña Alta|Breña Baja|El Paso|Fuencaliente de La Palma|Garafía|Los Llanos de Aridane|Puntagorda|Puntallana|San Andrés y Sauces|Santa Cruz de La Palma|Tazacorte|Tijarafe|Villa de Mazo',
'la-gomera':'Agulo|Alajeró|Hermigua|San Sebastián de La Gomera|Valle Gran Rey|Vallehermoso',
'el-hierro':'El Pinar de El Hierro|Frontera|Valverde',
'la-graciosa':'Teguise'}
HISTORY={
'gran-canaria':'La isla estuvo habitada por los antiguos canarios antes de la conquista castellana, concluida en 1483. Vegueta conserva parte de la historia del primer núcleo colonial de Las Palmas de Gran Canaria; el interior conserva paisajes agrícolas y arqueológicos de épocas anteriores.',
'tenerife':'Los guanches habitaban Tenerife antes de la conquista castellana, concluida en 1496. La Laguna, antigua capital, conserva un trazado histórico de gran valor patrimonial. El Teide y la actividad volcánica marcan la evolución del paisaje.',
'lanzarote':'La población aborigen de Lanzarote era conocida como majos. La conquista europea comenzó en el siglo XV; las erupciones de 1730–1736 remodelaron extensas áreas del suroeste. El cultivo en picón de La Geria muestra la adaptación de la población a ese territorio.',
'fuerteventura':'La cultura de los majos precede a la conquista europea del siglo XV. Betancuria fue uno de los primeros centros administrativos de las islas. La ganadería y los aprovechamientos de un territorio árido han marcado su identidad.',
'la-palma':'Benahoare fue la denominación de la isla en época aborigen. La conquista castellana terminó en 1493. La actividad volcánica histórica, incluido el Teneguía en 1971, ayuda a entender el litoral y la configuración actual del paisaje.',
'la-gomera':'La población aborigen gomera dejó un importante legado cultural. San Sebastián fue escala atlántica de la expedición de Colón de 1492. El silbo gomero conserva una forma de comunicación adaptada a los barrancos.',
'el-hierro':'Los bimbaches habitaban El Hierro antes de la conquista del siglo XV. El agua, el pastoreo y las rutas atlánticas han configurado su historia. La erupción submarina de 2011 al sur de La Restinga forma parte de su historia volcánica reciente.',
'la-graciosa':'La isla integra el archipiélago Chinijo. Caleta de Sebo y Pedro Barba reflejan su tradición marinera; administrativamente pertenece al municipio de Teguise, en Lanzarote.'}
WIKI='https://www3.gobiernodecanarias.org/medusa/wiki/index.php?title='
def province(i):
    return 'Las Palmas' if i in ('gran-canaria','lanzarote','fuerteventura','la-graciosa') else 'Santa Cruz de Tenerife'
def island_wiki(i):
    titles={'gran-canaria':'Isla_de_Gran_Canaria','tenerife':'Isla_de_Tenerife','lanzarote':'Isla_de_Lanzarote','fuerteventura':'Isla_de_Fuerteventura','la-palma':'Historia_volc%C3%A1nica_de_La_Palma','la-gomera':'Isla_de_La_Gomera','el-hierro':'Isla_de_El_Hierro','la-graciosa':'Isla_de_La_Graciosa'}
    return WIKI+titles[i]
def territory_section(i):
    k=i['id']; towns=MUNICIPALITIES[k].split('|')
    admin='La Graciosa pertenece al municipio de Teguise; no constituye un municipio independiente.' if k=='la-graciosa' else str(len(towns))+' municipios, ordenados alfabéticamente.'
    return f'<section class="portal-territory"><p class="eyebrow">Provincia de {province(k)}</p><h2>Un poco de historia</h2><p>{esc(HISTORY[k])}</p>{source(island_wiki(k),"CanariWiki · Gobierno de Canarias")}<h2>Municipios y localidades</h2><p>{admin}</p><ul class="portal-town-list">'+''.join(f'<li>{esc(m)}</li>' for m in towns)+('</ul><p>Localidades: Caleta de Sebo y Pedro Barba.</p>' if k=='la-graciosa' else '</ul>')+source(TERRITORY_SOURCE,'Organización territorial oficial de Canarias')+'</section>'
# Fichas nuevas: fuente individual, sin asignar deportes ni fotos no verificadas.
TOUR='https://www.holaislascanarias.com/'
EXTRA_COAST=[
('gran-canaria','Melenara','Telde','Playa','Arena',TOUR+'playas/gran-canaria/playa-de-melenara/'),
('gran-canaria','Montaña Arena','San Bartolomé de Tirajana','Playa','Arena',TOUR+'playas/gran-canaria/montana-arena/'),
('tenerife','Playa de la Arena · Mesa del Mar','Tacoronte','Playa','Arena negra',TOUR+'playas/tenerife/playa-de-la-arena/'),
('tenerife','Playa de Torviscas','Adeje','Playa','Arena',TOUR+'playas/tenerife/playa-de-torviscas/'),
('tenerife','Playa de Las Arenas','Candelaria','Playa','Arena y piedras',TOUR+'playas/tenerife/playa-de-las-arenas/'),
('tenerife','Playa Grande','Arico','Playa','Arena dorada',TOUR+'playas/tenerife/playa-grande/'),
('tenerife','Playa de Los Cristianos','Arona','Playa','Arena dorada',TOUR+'playas/tenerife/playa-de-los-cristianos/'),
('lanzarote','Playa Grande · Puerto del Carmen','Tías','Playa','Arena dorada',TOUR+'playas/lanzarote/playa-grande-puerto-del-carmen/'),
('lanzarote','Playa Blanca','Yaiza','Playa','Arena blanca',TOUR+'playas/lanzarote/playa-blanca/'),
('fuerteventura','Playa de La Concha · El Cotillo','La Oliva','Playa','Arena blanca',TOUR+'playas/fuerteventura/la-concha-el-cotillo/'),
('la-palma','Playa de Echentive','Fuencaliente de La Palma','Playa','Sin verificar','https://visitlapalma.es/playas/la-palma/echentive/'),
('la-gomera','Playa de La Calera','Valle Gran Rey','Playa','Arena negra',TOUR+'playas/la-gomera/la-calera/'),
('el-hierro','La Maceta','Frontera','Piscina natural','Roca','https://elhierro.travel/piscinas-naturales/el-hierro/la-maceta/'),
('la-graciosa','Playa del Salado','Teguise','Playa','Arena blanca',TOUR+'experiencias/lo-que-no-te-puedes-perder-de-la-graciosa/')]
# Existing catalog classifications; absence means not yet verified.
COAST_META={
'Las Canteras':('Las Palmas de Gran Canaria','Arena dorada'),'Playa del Inglés':('San Bartolomé de Tirajana','Arena dorada'),
'Puerto de Mogán':('Mogán','Sin verificar'),'Playa de Amadores':('Mogán','Sin verificar'),'El Confital':('Las Palmas de Gran Canaria','Roca'),'El Frontón':('Gáldar','Roca'),'Pozo Izquierdo':('Santa Lucía de Tirajana','Sin verificar'),'Playa de La Laja':('Las Palmas de Gran Canaria','Sin verificar'),'Playa del Hombre':('Telde','Sin verificar'),'Dunas de Maspalomas':('San Bartolomé de Tirajana','Arena'),'Playa de Sardina del Norte':('Gáldar','Sin verificar'),'Playa de Güigüi':('La Aldea de San Nicolás','Sin verificar'),'Playa de El Burrero':('Ingenio','Sin verificar'),'Playa de San Agustín · El Burrero':('Ingenio','Sin verificar'),
'El Médano':('Granadilla de Abona','Arena'),'Playa de Las Teresitas':('Santa Cruz de Tenerife','Arena dorada'),'Playa de Benijo':('Santa Cruz de Tenerife','Arena negra'),'Playa del Socorro':('Los Realejos','Arena negra'),'Playa de Almáciga':('Santa Cruz de Tenerife','Arena negra'),'Playa de La Tejita':('Granadilla de Abona','Arena'),'Playa de Martiánez':('Puerto de la Cruz','Sin verificar'),'Los Gigantes':('Santiago del Teide','Roca'),'Malpaís de Güímar':('Güímar','Roca'),'Rambla de Castro':('Los Realejos','Sin verificar'),'Playa de la Arena · Santiago del Teide':('Santiago del Teide','Arena negra'),'Playa Jardín':('Puerto de la Cruz','Arena negra'),'Playa del Porís de Abona · zona de baño':('Arico','Sin verificar'),
'Playa de Famara':('Teguise','Arena'),'Playas de Papagayo':('Yaiza','Arena'),'Caletón Blanco':('Haría','Arena blanca'),'Playa Quemada':('Yaiza','Sin verificar'),'La Santa':('Tinajo','Sin verificar'),'Playa de Las Cucharas':('Teguise','Sin verificar'),'Playa de El Jablillo':('Teguise','Sin verificar'),'Playa de La Garita':('Haría','Arena'),'Playa del Reducto':('Arrecife','Arena'),'Los Hervideros':('Yaiza','Roca'),'Charco de los Clicos':('Yaiza','Sin verificar'),'Risco de Famara':('Teguise','Roca'),'Playa de La Cantería':('Haría','Sin verificar'),'Playa de Los Pocillos':('Tías','Arena'),'Playa Honda':('San Bartolomé','Arena'),'Playa de Matagorda':('Tías','Arena'),'Playa de La Concha':('Arrecife','Sin verificar'),'Playa de Los Charcos':('Teguise','Sin verificar'),'Playa de San Juan y Caleta de Famara':('Teguise','Sin verificar'),'Lago de La Santa · El Río':('Tinajo','Sin verificar'),
'Playa de Cofete':('Pájara','Arena'),'El Cotillo':('La Oliva','Sin verificar'),'Playa de Sotavento':('Pájara','Arena'),'Playa de Ajuy':('Pájara','Arena negra'),'Morro Jable':('Pájara','Sin verificar'),'Flag Beach':('La Oliva','Arena'),'Playa de La Pared':('Pájara','Sin verificar'),'Playa de Esquinzo':('La Oliva','Sin verificar'),'Dunas de Corralejo':('La Oliva','Arena'),'Islote de Lobos':('La Oliva','Sin verificar'),'Gran Tarajal':('Tuineje','Sin verificar'),'Playa de Caleta de Fuste':('Antigua','Arena'),'Playa Blanca · Puerto del Rosario':('Puerto del Rosario','Arena'),
'Salinas y Faro de Fuencaliente':('Fuencaliente de La Palma','Sin verificar'),'Puerto de Tazacorte':('Tazacorte','Sin verificar'),'Playa de Nogales':('Puntallana','Arena negra'),'Puerto Naos':('Los Llanos de Aridane','Sin verificar'),'Los Cancajos':('Breña Baja','Sin verificar'),'Playa de Charco Verde':('Los Llanos de Aridane','Sin verificar'),'Puerto Espíndola':('San Andrés y Sauces','Sin verificar'),'Playa de Bajamar':('Breña Alta','Sin verificar'),'Playa de Santa Cruz de La Palma':('Santa Cruz de La Palma','Arena'),
'Valle Gran Rey':('Valle Gran Rey','Sin verificar'),'Playa Santiago':('Alajeró','Sin verificar'),'Playa de Alojera':('Vallehermoso','Sin verificar'),'Playa del Cabrito':('San Sebastián de La Gomera','Sin verificar'),'Reserva de Puntallana':('San Sebastián de La Gomera','Sin verificar'),'Los Órganos':('Vallehermoso','Roca'),'Charco del Conde':('Valle Gran Rey','Sin verificar'),'Playa de San Sebastián':('San Sebastián de La Gomera','Sin verificar'),
'Faro de Orchilla':('El Pinar de El Hierro','Sin verificar'),'La Restinga':('El Pinar de El Hierro','Sin verificar'),'Charco Azul':('Frontera','Roca'),'Tamaduste':('Valverde','Sin verificar'),'Tacorón':('El Pinar de El Hierro','Roca'),'Playa del Verodal':('Frontera','Sin verificar'),'Roques de Salmor':('Frontera','Roca'),'Charco Manso':('Valverde','Roca'),'Playa de Timijiraque':('Valverde','Sin verificar'),
'Caleta de Sebo':('Teguise','Sin verificar'),'Playa de Las Conchas':('Teguise','Arena blanca'),'Playa de La Francesa':('Teguise','Arena blanca'),'Playa del Ámbar':('Teguise','Sin verificar'),'Pedro Barba':('Teguise','Sin verificar'),'Los Caletones':('Teguise','Roca'),'Playa de La Cocina':('Teguise','Arena blanca')}
def portal_attrs(**fields):
    return ' data-portal-item '+''.join(f' data-portal-{k.replace("_","-")}="{esc(str(v),quote=True)}"' for k,v in fields.items())
def coast_attrs(c):
    m,s=COAST_META.get(c['name'],('Sin verificar','Sin verificar'))
    sports='|'.join(sorted({sp for x in D['spots'] if x['id'] in c['spots'] for sp in x['sports']}))
    return portal_attrs(kind=c['kind'],surface=s,town=m,sports=sports,island=c['island'])
def coast_meta_line(c):
    m,s=COAST_META.get(c['name'],('Sin verificar','Sin verificar'))
    return f'<p class="micro">{esc(m)} · {esc(s)}</p>'
def extra_coast_cards(i):
    cards=[]
    for k,n,m,t,s,u in EXTRA_COAST:
        if i and k!=i:continue
        attrs=portal_attrs(kind=t,surface=s,town=m,sports='',island=k)
        cards.append(f'<article class="destination-card destination-place coast-card"{attrs}><div class="destination-place-copy"><div class="card-meta"><span>{esc(ISLANDS[k]["name"])}</span><span class="tag">{esc(t)}</span></div><h3>{esc(n)}</h3><p>{esc(m)} · {esc(s)}</p><p class="micro">Lugar costero documentado; no catalogado como spot deportivo. Fotografía disponible en la ficha turística original cuando la fuente la ofrece.</p>{source(u,"Ficha oficial y fotografías")}{source("https://www.google.com/maps/search/?api=1&query="+quote_plus(n+", "+m+", Canarias"),"Localizar en el mapa")}</div></article>')
    return '<div class="destination-grid coast-grid">'+''.join(cards)+'</div>'
def spot_portal_attrs(s):
    c=next((x for x in COASTAL if s['id'] in x['spots']),None)
    m, surface=COAST_META.get(c['name'],('Sin verificar','Sin verificar')) if c else ('Sin verificar','Sin verificar')
    return portal_attrs(kind='Spot deportivo',surface=surface,town=m,sports='|'.join(s['sports']),island=s['island'])

OFFICIAL_CATALOG=json.loads((ROOT/'data/official-coastal-catalog.json').read_text(encoding='utf-8'))
OFFICIAL_ENTRIES=OFFICIAL_CATALOG['entries']
assert len(OFFICIAL_ENTRIES)==757 and len({r[0] for r in OFFICIAL_ENTRIES})==757
def registry_kind(name,kind):
    # The source distinguishes beaches and maritime bathing zones; do not infer a swimming pool.
    if 'piscina' in name.lower():return 'Piscina natural' if 'natural' in name.lower() else 'Piscina'
    if kind=='Playa':return 'Playa'
    if 'charco' in name.lower():return 'Charco'
    if 'caleta' in name.lower() or 'cala ' in name.lower():return 'Cala'
    return 'Zona de baño marítima'
def registry_surface(composition,colour):
    value=composition.lower()
    tags=[]
    if 'arena' in value:
        tags.append('Arena')
        colour=colour.lower()
        for c,label in [('blanca','Arena blanca'),('dorad','Arena dorada'),('oscura','Arena oscura'),('negra','Arena negra')]:
            if c in colour:tags.append(label)
    if any(v in value for v in ['callao','bolo','grava','roca']):
        tags.append('Piedras')
        if 'roca' in value:tags.append('Roca')
        if 'arena' in value:tags.append('Arena y piedras')
    if any(v in value for v in ['cemento','hormigón']):tags.append('Artificial')
    if not tags:tags.append('Sin verificar')
    return '|'.join(dict.fromkeys(tags))
def dms(value):
    import re
    match=re.fullmatch(r'(\d+)°(\d+)\'(\d+(?:\.\d+)?)"([NSEW])',value.strip())
    if not match:return None
    d,m,s,hem=match.groups()
    return round((float(d)+float(m)/60+float(s)/3600)*(-1 if hem in 'SW' else 1),6)
def registry_coastal_cards(i):
    rows=[]
    for id,n,m,k,kind,composition,colour,classification,lat,lon,updated in OFFICIAL_ENTRIES:
        if i and k!=i:continue
        m={'Fuencaliente de la Palma':'Fuencaliente de La Palma','Güimar':'Güímar','Santa María de Guía de Gran Canaria':'Santa María de Guía'}.get(m,m)
        real_kind=registry_kind(n,kind)
        surface=registry_surface(composition,colour)
        # Match only exact editorial names in this municipality/island, never infer sports.
        a,b=dms(lat),dms(lon)
        url='https://www.google.com/maps/search/?api=1&query='+quote_plus(str(a)+','+str(b) if a is not None and b is not None else n+', '+m+', Canarias')
        attrs=portal_attrs(kind=real_kind,surface=surface,town=m,sports='',island=k,registry='yes')
        safety=f'<p class="micro">Clasificación del catálogo: {esc(classification or "No indicada")} · actualización de origen {esc(updated or "sin fecha")}.</p>'
        rows.append(f'<article class="portal-registry-item"{attrs} id="dge-{esc(id)}"><div><h3>{esc(n)}</h3><p class="micro">{esc(ISLANDS[k]["name"])} · {esc(m)} · {esc(real_kind)}</p><p>{esc(composition or "Composición no registrada")}{(" · color "+esc(colour)) if colour else ""}</p>{safety}</div><div class="portal-registry-actions"><a class="underlink" href="{esc(url)}" target="_blank" rel="noopener noreferrer">Mapa ↗</a><a class="source-link" href="{esc(OFFICIAL_CATALOG["source"])}" target="_blank" rel="noopener noreferrer">Ficha oficial {esc(id)}</a></div></article>')
    return f'<h2>Catálogo oficial de playas y zonas de baño ({len(rows)})</h2><p class="micro">Inventario de la Dirección General de Emergencias, consultado el {OFFICIAL_CATALOG["retrieved"]}. La clasificación no refleja las condiciones actuales del mar. Respeta las prohibiciones, banderas y avisos locales. No se asignan modalidades deportivas ni fotografías sin comprobar.</p><div class="portal-registry">{"".join(rows)}</div><button type="button" class="button outline" data-portal-more hidden>Mostrar más registros</button>'

def portal_filter(name,fields,content):
    controls='<label>Buscar<input type="search" data-portal-query placeholder="Nombre, localidad, deportista…"></label>'
    for key,label,options in fields:
        controls+=f'<label>{esc(label)}<select data-portal-field="{key}"><option value="">Todos</option>'+''.join(f'<option value="{esc(v)}">{esc(t)}</option>' for v,t in options)+'</select></label>'
    return f'<section data-portal-panel="{name}"><form class="filter-bar portal-filter" data-portal-form role="search" aria-label="Filtrar resultados">{controls}<button class="button outline" type="reset">Limpiar</button></form><p class="result-count" data-portal-count aria-live="polite"></p>{content}<p class="info-panel" data-portal-empty hidden>No hay resultados para estos filtros.</p></section>'
def coast_portal(i,content):
    kinds=sorted({c['kind'] for c in COASTAL}|{'Playa','Piscina natural','Piscina','Spot deportivo','Charco','Cala','Zona de baño marítima'})
    surfaces=['Arena','Arena blanca','Arena dorada','Arena negra','Arena oscura','Arena y piedras','Piedras','Roca','Artificial','Sin verificar']
    towns=(MUNICIPALITIES[i['id']].split('|') if i else sorted(set(m for places in MUNICIPALITIES.values() for m in places.split('|'))))+['Sin verificar']
    islands=[] if i else [('island','Isla',[(x['id'],x['name']) for x in D['islands']])]
    return portal_filter('coast',islands+[('town','Municipio',[(v,v) for v in towns]),('kind','Tipo de lugar',[(v,v) for v in kinds]),('sports','Modalidad deportiva',[(v,SPORTS[v]['name']) for v in SPORTS]),('surface','Superficie de costa',[(v,v) for v in surfaces])],content+registry_coastal_cards(i['id'] if i else None))

# One coastal directory, two distinct views. Match official and editorial
# entries only when the name, island and municipality identify a unique record.
def directory_key(name):
    import re,unicodedata
    value=''.join(c for c in unicodedata.normalize('NFKD',name.casefold()) if not unicodedata.combining(c))
    return re.sub(r'^playa\s+(?:de\s+|del\s+)?','',re.sub(r'[^a-z0-9]+',' ',value).strip())
def directory_town(m):
    return {'Fuencaliente de la Palma':'Fuencaliente de La Palma','Güimar':'Güímar','Santa María de Guía de Gran Canaria':'Santa María de Guía'}.get(m,m)
def directory_index():
    index={}
    for row in OFFICIAL_ENTRIES:
        _,name,town,iid,*_=row
        key=(iid,directory_key(directory_town(town)),directory_key(name))
        index.setdefault(key,[]).append(row)
    return index
def directory_photo(p,alt,caption=''):
    if not p:return ''
    src='assets/img/'+p['path'] if p.get('path') else p.get('remote') if p.get('remoteConfirmed') else ''
    if not src:return ''
    w=p.get('width') or 960; h=p.get('height') or 640
    return f'<figure class="directory-media"><img src="{esc(src)}" alt="{esc(alt)}" width="{w}" height="{h}" loading="lazy" decoding="async" data-exact-photo="true">{f"<figcaption>{esc(caption)}</figcaption>" if caption else ""}</figure>'
def directory_url(name,town,island,lat=None,lon=None):
    query=f'{lat},{lon}' if lat is not None and lon is not None else f'{name}, {town}, {ISLANDS[island]["name"]}, Canarias'
    return 'https://www.google.com/maps/search/?api=1&query='+quote_plus(query)
def directory_registry_meta(row):
    _,_,_,_,_,composition,colour,classification,_,_,updated=row
    surface=(composition or 'Composición no registrada')+(' · '+colour.lower() if colour else '')
    return f'<p class="directory-fact"><strong>Superficie:</strong> {esc(surface)}</p><p class="directory-fact"><strong>Clasificación del registro:</strong> {esc(classification or "No indicada")} <span class="micro">(ficha de {esc(updated or "fecha no registrada")})</span></p>'
def directory_link(url,label):
    return f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(label)} ↗</a>'
def coastal_directory(island=None):
    iid=island['id'] if island else None
    all_idx=directory_index()
    used=set(); beaches=[]; sports=[]
    coast_entries=[c for c in COASTAL if not iid or c['island']==iid]
    for c in coast_entries:
        k=c['island']; n=c['name']; m,s=COAST_META.get(n,('Sin verificar','Sin verificar'))
        matches=all_idx.get((k,directory_key(m),directory_key(n)),[])
        row=matches[0] if len(matches)==1 and matches[0][0] not in used else None
        kind=c['kind']; surface=s; registry=''
        if row:
            rid,_,town,_,rkind,composition,colour,_,lat,lon,_=row
            used.add(rid);m=directory_town(town);surface=registry_surface(composition,colour)
            registry=f'<span id="dge-{esc(rid)}"></span>'+directory_registry_meta(row)
            url=directory_url(n,m,k,dms(lat),dms(lon))
            official=directory_link(OFFICIAL_CATALOG['source'],'Catálogo oficial')
        else:
            url=directory_url(n,m,k);official=''
        p=coast_photo(c); media=directory_photo(p,n)
        if not row and s!='Sin verificar':registry=f'<p class="directory-fact"><strong>Superficie:</strong> {esc(s)}</p>'
        related=''.join(f'<a href="spots/{esc(sid)}.html">Spot: {esc(next(x["name"] for x in D["spots"] if x["id"]==sid))}</a>' for sid in c['spots'])
        place_attr=f' data-place-key="{esc(c["photoKey"])}"' if c.get('photoKey') and any(v[0]==c['photoKey'] and v[1]=='Costa' for v in GUIDES[k]['places']) else ''
        attrs=portal_attrs(kind=kind,surface=surface,town=m,island=k,sports='',registry=bool(row))
        beaches.append(f'<article class="directory-card{" has-photo" if media else " compact"}" id="{c["id"]}" data-directory-item="coast" data-coast-island="{k}"{place_attr}{attrs}>{media}<div class="directory-card-copy"><div class="directory-meta"><span>{esc(ISLANDS[k]["name"])}{(" · "+esc(m)) if m!="Sin verificar" else ""}</span><span class="tag">{esc(kind)}</span></div><h3>{esc(n)}</h3><p>{esc(c["description"])}</p>{registry}<div class="directory-links">{directory_link(url,"Mapa")}{official}{related}</div></div></article>')
    # Preserve the complete official inventory, including old registry anchors.
    for row in sorted(OFFICIAL_ENTRIES,key=lambda r:(ISLANDS[r[3]]['name'],directory_town(r[2]),directory_key(r[1]))):
        rid,n,m,k,kind,composition,colour,classification,lat,lon,updated=row
        if rid in used or (iid and k!=iid):continue
        m=directory_town(m); kind=registry_kind(n,kind); surface=registry_surface(composition,colour)
        attrs=portal_attrs(kind=kind,surface=surface,town=m,island=k,sports='',registry='yes')
        url=directory_url(n,m,k,dms(lat),dms(lon))
        beaches.append(f'<article id="dge-{esc(rid)}" class="directory-card compact" data-directory-item="coast"{attrs}><div class="directory-card-copy"><div class="directory-meta"><span>{esc(ISLANDS[k]["name"])} · {esc(m)}</span><span class="tag">{esc(kind)}</span></div><h3>{esc(n)}</h3>{directory_registry_meta(row)}<div class="directory-links">{directory_link(url,"Mapa")}{directory_link(OFFICIAL_CATALOG["source"],"Catálogo oficial")}</div></div></article>')
    for k,n,m,kind,surface,u in EXTRA_COAST:
        if iid and iid!=k:continue
        key=(k,directory_key(m),directory_key(n))
        if key in all_idx or any(x['island']==k and directory_key(x['name'])==directory_key(n) for x in coast_entries):continue
        attrs=portal_attrs(kind=kind,surface=surface,town=m,island=k,sports='')
        beaches.append(f'<article class="directory-card compact" data-directory-item="coast"{attrs}><div class="directory-card-copy"><div class="directory-meta"><span>{esc(ISLANDS[k]["name"])} · {esc(m)}</span><span class="tag">{esc(kind)}</span></div><h3>{esc(n)}</h3><p>Superficie: {esc(surface)}</p><div class="directory-links">{directory_link(directory_url(n,m,k),"Mapa")}{directory_link(u,"Ficha turística oficial")}</div></div></article>')
    for s in D['spots']:
        k=s['island']
        if iid and iid!=k:continue
        c=spot_photo(s)
        p=coast_photo(c) if c else None
        media=directory_photo(p,c['name'],f'Entorno: {c["name"]}') if c else ''
        match=next((x for x in COASTAL if s['id'] in x['spots']),None)
        m,surface=COAST_META.get(match['name'],('Sin verificar','Sin verificar')) if match else ('Sin verificar','Sin verificar')
        if m=='Sin verificar':
            possible=[r for r in OFFICIAL_ENTRIES if r[3]==k and directory_key(r[1])==directory_key(s['name'])]
            if len(possible)==1:m=directory_town(possible[0][2])
        attrs=portal_attrs(kind='Spot deportivo',town=m,surface=surface,sports='|'.join(s['sports']),level=s['group'],island=k)
        tags=''.join(f'<span class="tag">{esc(SPORTS[x]["name"])}</span>' for x in s['sports'])
        sports.append(f'<article id="spot-{esc(s["id"])}" class="directory-card{" has-photo" if media else " compact"}" data-directory-item="sport" data-spot-id="{esc(s["id"])}"{attrs}>{media}<div class="directory-card-copy"><div class="directory-meta"><span>{esc(ISLANDS[k]["name"])}{(" · "+esc(m)) if m!="Sin verificar" else ""}</span><span class="tag">Spot deportivo</span></div><h3><a href="spots/{esc(s["id"])}.html">{esc(s["name"])}</a></h3><div class="tag-row">{tags}</div><p>{esc(s["text"])}</p><p class="directory-fact"><strong>Nivel:</strong> {esc(s["level"])} · <strong>Fondo:</strong> {esc(s["bottom"])}</p><div class="directory-links"><a href="spots/{esc(s["id"])}.html">Ver ficha</a><a href="prevision.html?spot={esc(s["id"])}">Previsión</a>{directory_link(directory_url(s["name"],m,k,s["lat"],s["lon"]),"Mapa")}</div></div></article>')
    towns=sorted({directory_town(r[2]) for r in OFFICIAL_ENTRIES if not iid or r[3]==iid}|{COAST_META.get(c['name'],('Sin verificar','Sin verificar'))[0] for c in coast_entries})
    kinds=sorted({c['kind'] for c in coast_entries}|{registry_kind(r[1],r[4]) for r in OFFICIAL_ENTRIES if not iid or r[3]==iid})
    surfaces=['Arena','Arena blanca','Arena dorada','Arena negra','Arena oscura','Arena y piedras','Piedras','Roca','Artificial','Sin verificar']
    def options(values,placeholder):
        return f'<option value="">{esc(placeholder)}</option>'+''.join(f'<option value="{esc(v)}">{esc(t)}</option>' for v,t in values)
    choose_island='' if iid else f'<label>Isla<select data-directory-field="island">{options([(x["id"],x["name"]) for x in D["islands"]],"Todas las islas")}</select></label>'
    return f'''<section class="coastal-directory" data-directory data-default-island="{esc(iid or "")}" aria-labelledby="directory-title">
      <div class="directory-intro"><h2 id="directory-title">{"Explora la costa de "+esc(island["name"]) if island else "Encuentra tu próxima playa o spot"}</h2><p>{len(beaches)} lugares costeros y {len(sports)} fichas deportivas documentadas{" en "+esc(island["name"]) if island else " en Canarias"}.</p></div>
      <div class="directory-mode" aria-label="Tipo de consulta">
        <button type="button" class="directory-mode-button" data-directory-mode="coast" aria-pressed="true"><strong>Playas, calas y piscinas</strong><span>Visitar la costa · {len(beaches)} lugares</span></button>
        <button type="button" class="directory-mode-button" data-directory-mode="sport" aria-pressed="false"><strong>Spots deportivos</strong><span>Surf, bodyboard, viento y más · {len(sports)} fichas</span></button>
      </div>
      <form class="directory-filter" data-directory-form role="search" aria-label="Buscar en el directorio">
      <label class="directory-query">Buscar lugar<input type="search" data-directory-query placeholder="Ej. Famara, Las Canteras…"></label>{choose_island}
      <label>Municipio<select data-directory-field="town">{options([(v,v) for v in towns],"Todos los municipios")}</select></label>
      <label data-directory-for="coast">Tipo<select data-directory-field="kind">{options([(v,v) for v in kinds],"Cualquier tipo")}</select></label>
      <label data-directory-for="coast">Superficie<select data-directory-field="surface">{options([(v,v) for v in surfaces],"Todas las superficies")}</select></label>
      <label data-directory-for="sport" hidden>Modalidad<select data-directory-field="sports">{options([(v,SPORTS[v]["name"]) for v in SPORTS],"Todas las modalidades")}</select></label>
      <label data-directory-for="sport" hidden>Nivel<select data-directory-field="level">{options([("iniciacion","Iniciación acompañada"),("intermedio","Intermedio"),("experto","Experto")],"Todos los niveles")}</select></label>
      <button type="reset" class="button outline">Limpiar filtros</button></form>
      <div class="directory-result-line"><p data-directory-count role="status">{len(beaches)} lugares costeros</p><a class="underlink" href="{"spots.html#mapa-playas" if iid else "#mapa-playas"}">Ver mapa de playas ↗</a></div>
      <div class="directory-results" data-directory-results="coast">{"".join(beaches)}</div>
      <div class="directory-results" data-directory-results="sport">{"".join(sports)}</div>
      <div class="directory-empty info-panel" data-directory-empty hidden><h3>No hay coincidencias</h3><p>Prueba otro municipio, modalidad o nombre. La ausencia de una ficha deportiva no significa que el lugar sea apto para practicar deporte.</p><button type="button" class="button outline" data-directory-clear>Limpiar filtros</button></div>
      <button type="button" class="button outline directory-more" data-directory-more hidden>Mostrar más</button>
      <noscript><p>Activa JavaScript para filtrar los registros. Todas las fichas del directorio están disponibles a continuación.</p></noscript>
      <p class="micro directory-note">Inventario de playas y zonas de baño de la Dirección General de Emergencias, consultado el {esc(OFFICIAL_CATALOG["retrieved"])}. Solo las fichas deportivas documentadas están clasificadas por modalidad. Las clasificaciones del catálogo no sustituyen las banderas, restricciones, avisos ni el estado real del mar.</p>
    </section>'''

# Rankings publicados por las entidades deportivas; no asignamos isla sin documentación.
RANKS=[
('2026','bodyboard','Internacional','IBC World Tour · categoría masculina','Armide Soliveres',3,'14.150','https://ibcworldtour.com/?page_id=1300'),
('2026','surf','Nacional','Liga Pro Surfing ES masculina','Luis Díaz',1,'2.590','https://www.fesurf.es/2026/12/13/luis-diaz-y-julieta-rodriguez-villamil-campeones-de-las-ligas-pro-surfing-es-e-iberdrola-2026/'),
('2026','surf','Nacional','Liga Pro Surfing ES masculina','Conor Donegan',2,'2.360','https://www.fesurf.es/2026/12/13/luis-diaz-y-julieta-rodriguez-villamil-campeones-de-las-ligas-pro-surfing-es-e-iberdrola-2026/'),
('2026','surf','Nacional','Liga Pro Surfing ES masculina','Kalani da Silva',4,'1.835','https://www.fesurf.es/2026/12/13/luis-diaz-y-julieta-rodriguez-villamil-campeones-de-las-ligas-pro-surfing-es-e-iberdrola-2026/'),
('2026','surf','Nacional','Liga Iberdrola femenina','Lucía Machado',2,'2.415','https://www.fesurf.es/2026/12/13/luis-diaz-y-julieta-rodriguez-villamil-campeones-de-las-ligas-pro-surfing-es-e-iberdrola-2026/'),
('2026','surf','Nacional','Liga Iberdrola femenina','Melania Suárez',3,'2.320','https://www.fesurf.es/2026/12/13/luis-diaz-y-julieta-rodriguez-villamil-campeones-de-las-ligas-pro-surfing-es-e-iberdrola-2026/'),
('2026','surf','Nacional','Liga Iberdrola femenina','Adriana Hidalgo',4,'2.010','https://www.fesurf.es/2026/12/13/luis-diaz-y-julieta-rodriguez-villamil-campeones-de-las-ligas-pro-surfing-es-e-iberdrola-2026/')]
def ranking_section():
    items=[]
    for y,sp,scope,circuit,athlete,pos,points,u in RANKS:
        items.append(f'<article class="destination-card destination-place"{portal_attrs(category="ranking",year=y,sports=sp,scope=scope)}><div class="destination-place-copy"><p class="eyebrow">{esc(scope)} · {y}</p><h3>{pos}º · {esc(athlete)}</h3><p>{esc(circuit)} · {esc(points)} puntos</p>{source(u,"Clasificación oficial")}</div></article>')
    return '<h2>Rankings de deportistas canarios</h2><p class="micro">Clasificaciones del archipiélago, no exclusivas de esta isla. Solo se incorporan puestos con fuente publicada.</p><div class="destination-grid">'+''.join(items)+'</div>'+source('https://fcsurf.es/','Federación Canaria de Surfing · consultar clasificaciones autonómicas e insulares')
def event_scope(e):
    v=e['category'].lower()
    for needle,scope in [('mundial','Internacional'),('internacional','Internacional'),('europe','Internacional'),('nacional','Nacional'),('españa','Nacional'),('canari','Autonómico'),('regional','Autonómico'),('insular','Insular')]:
        if needle in v:return scope
    return 'Sin verificar'
def event_portal(i,local):
    items=[]
    for e in sorted(local,key=event_order):
        y=(e.get('start') or '')[:4]
        if not y:
            import re
            match=re.search(r'\b20\d{2}\b',e.get('dateLabel','')+' '+e['name'])
            y=match.group(0) if match else 'Sin fecha'
        cat='archive' if is_archive(e) else 'upcoming'
        items.append(f'<div{portal_attrs(category=cat,year=y,sports=e["sport"],scope=event_scope(e),end=e.get("end") or e.get("start") or "")}>{event_card(e)}</div>')
    years=sorted({(e.get('start') or '')[:4] for e in local if e.get('start')}|{'2026','2027'},reverse=True)+['Sin fecha']
    inner='<h2>Agenda y archivo de eventos</h2><p class="micro">Las fechas en seguimiento o provisionales no equivalen a una competición confirmada.</p><div class="island-event-list">'+''.join(items)+'</div>'+ranking_section()
    return portal_filter('events',[('category','Categoría',[('upcoming','Próximos y en seguimiento'),('archive','Históricos'),('ranking','Rankings')]),('sports','Modalidad',[(v,SPORTS[v]['name']) for v in SPORTS]),('year','Año',[(v,v) for v in years]),('scope','Ámbito',[(v,v) for v in ['Internacional','Nacional','Autonómico','Insular','Sin verificar']])],inner)
# Especies: indicar rango de endemicidad; no sustituir imágenes de especies.
SPECIES={
'gran-canaria':[('Tajinaste azul','Echium callithyrsum','Endémica de Gran Canaria','Planta de floración azul asociada a laderas y ambientes húmedos de la isla.'),('Pino canario','Pinus canariensis','Endémica de Canarias','Su capacidad de rebrotar tras incendios es una adaptación notable.'),('Abubilla','Upupa epops','No endémica','Ave de cresta característica presente en ambientes abiertos.')],
'tenerife':[('Tajinaste rojo','Echium wildpretii','Endémica de Canarias','Sus inflorescencias sobresalen del paisaje de alta montaña.'),('Pino canario','Pinus canariensis','Endémica de Canarias','Forma extensos pinares en las medianías de la isla.'),('Abeja de la miel','Apis mellifera','No endémica','Polinizador de numerosas plantas; no debe confundirse con las abejas silvestres endémicas.')],
'lanzarote':[('Jameíto','Munidopsis polymorpha','Endémica de Lanzarote','Crustáceo pequeño adaptado al medio subterráneo de los Jameos del Agua.'),('Margarita de Famara','Argyranthemum maderense','Endémica de Lanzarote','Forma parte de la flora singular de los riscos de Famara.'),('Perenquén majorero','Tarentola angustimentalis','Endémica de Canarias orientales','Reptil adaptado a refugios rocosos.')],
'fuerteventura':[('Tarabilla canaria','Saxicola dacotiae','Endémica de Fuerteventura','Ave vinculada a ambientes secos y barrancos.'),('Perenquén majorero','Tarentola angustimentalis','Endémica de Canarias orientales','Reptil de hábitos principalmente nocturnos.'),('Abubilla','Upupa epops','No endémica','Busca insectos en ambientes abiertos.')],
'la-palma':[('Pino canario','Pinus canariensis','Endémica de Canarias','Sus bosques se extienden por parte de las laderas volcánicas.'),('Tajinaste rojo','Echium wildpretii','Endémica de Canarias','En La Palma cuenta con una forma propia de alta montaña.'),('Graja','Pyrrhocorax pyrrhocorax','Especie no endémica','La población palmera tiene especial singularidad biogeográfica.')],
'la-gomera':[('Lagarto gigante de La Gomera','Gallotia bravoana','Endémica de La Gomera','Su recuperación es uno de los ejemplos de conservación de reptiles insulares.'),('Margarita gomera','Argyranthemum callichrysum','Endémica de Canarias','Planta de la flora insular.'),('Ranita meridional','Hyla meridionalis','No endémica','Anfibio presente en ambientes húmedos; no pertenece a la fauna endémica.')],
'el-hierro':[('Lagarto gigante de El Hierro','Gallotia simonyi','Endémica de El Hierro','Reptil emblemático objeto de programas de recuperación.'),('Bejeque herreño','Aeonium hierrense','Endémica de Canarias','Planta suculenta adaptada a ambientes rocosos.'),('Delfín mular','Tursiops truncatus','No endémica','Cetáceo presente en las aguas canarias.')],
'la-graciosa':[('Perenquén majorero','Tarentola angustimentalis','Endémica de Canarias orientales','Reptil de la fauna del archipiélago Chinijo.'),('Pardela cenicienta','Calonectris borealis','No endémica','Ave marina migratoria que nidifica en islas del Atlántico.'),('Abubilla','Upupa epops','No endémica','Ave de ambientes abiertos.')]}
NATURE_PHOTOS=json.loads((ROOT/'data/nature-photos.json').read_text(encoding='utf-8'))
def species_photo(scientific):
    p=dict(NATURE_PHOTOS.get(scientific,{}))
    if not p:return ''
    local='places/coast-'+p['id']+'.webp'
    if (ROOT/'assets/img'/local).is_file():
        p['path']=local
        factor=min(1,960/p['width'],1200/p['height'])
        p['width'],p['height']=round(p['width']*factor),round(p['height']*factor)
    return directory_photo(p,scientific,'Fotografía documentada · '+p['locality'])
def species_section(i):
    groups={'Fauna y flora endémicas':[], 'Otras especies del entorno':[]}
    for common,scientific,kind,desc in SPECIES[i['id']]:
        link='https://www.biodiversidadcanarias.es/biota/'
        media=species_photo(scientific)
        group='Fauna y flora endémicas' if kind.startswith('Endémica') else 'Otras especies del entorno'
        groups[group].append(f'<article class="species-card directory-card {"has-photo" if media else "compact"}">{media}<div class="directory-card-copy"><span class="tag">{esc(kind)}</span><h3>{esc(common)}</h3><p><em>{esc(scientific)}</em></p><p>{esc(desc)}</p><p class="directory-links">{source(link,"Banco de Datos de Biodiversidad de Canarias")}</p></div></article>')
    return '<h2>Descubre la biodiversidad de la isla</h2>'+''.join(f'<h3>{title}</h3><div class="species-list">{"".join(cards)}</div>' for title,cards in groups.items() if cards)+source(island_wiki(i['id']),'CanariWiki · naturaleza de Canarias')
PORTAL_ASSETS=r'''<style>
.portal-town-list{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,170px),1fr));gap:.5rem 1.4rem;padding-left:1.2rem}.portal-territory{margin-bottom:2rem}.portal-filter{display:flex;flex-wrap:wrap;gap:.8rem;margin:1.5rem 0}.portal-filter label{flex:1 1 155px;min-width:0}.portal-filter input,.portal-filter select{width:100%;min-width:0}.island-sub-content .destination-grid{grid-template-columns:repeat(auto-fit,minmax(min(100%,310px),1fr))}.island-sub-content .destination-place-photo img{width:100%;height:auto;max-height:420px;object-fit:contain;aspect-ratio:auto}.island-portal-tile img{min-height:180px}.news-photo-credit{font-size:.76rem;opacity:.85;margin-top:1rem} .portal-registry{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,290px),1fr));gap:.8rem;margin:1rem 0}.portal-registry-item{border:1px solid #d5e0e6;border-radius:12px;padding:1rem;display:flex;flex-direction:column;justify-content:space-between;gap:.5rem}.portal-registry-item h3{margin:0 0 .4rem}.portal-registry-item p{margin:.25rem 0}.portal-registry-actions{display:flex;flex-wrap:wrap;gap:.75rem}[data-portal-more][hidden]{display:none!important}.portal-filter [hidden],[data-portal-item][hidden],[data-portal-empty][hidden]{display:none!important}
</style><script>
document.addEventListener('DOMContentLoaded',()=>{
 const norm=s=>(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
 const now=new Intl.DateTimeFormat('en-CA',{timeZone:'Atlantic/Canary',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date());
 const part=k=>now.find(x=>x.type===k).value;
 const today=part('year')+'-'+part('month')+'-'+part('day');
 document.querySelectorAll('[data-portal-panel]').forEach(panel=>{
  const form=panel.querySelector('[data-portal-form]'), query=form.querySelector('[data-portal-query]'), fields=[...form.querySelectorAll('[data-portal-field]')], cards=[...panel.querySelectorAll('[data-portal-item]')];
  cards.forEach(c=>{if(c.dataset.portalCategory==='upcoming'&&c.dataset.portalEnd&&c.dataset.portalEnd<today)c.dataset.portalCategory='archive';});
  let limit=32;const more=panel.querySelector('[data-portal-more]');
  const update=()=>{let count=0,registryCount=0;const q=norm(query.value);cards.forEach(c=>{
   const hay=norm(c.textContent+' '+Object.values(c.dataset).join(' '));
   const ok=q.split(/\s+/).every(word=>hay.includes(word))&&fields.every(f=>{if(!f.value)return true;const k=f.dataset.portalField;const values=(c.getAttribute('data-portal-'+k)||'').split('|');return values.includes(f.value)||(k==='surface'&&f.value==='Arena'&&values.some(v=>v.startsWith('Arena')))||(k==='surface'&&f.value==='Piedras'&&values.some(v=>v.includes('piedras')||v==='Roca'));});
   if(ok)count++;if(ok&&c.dataset.portalRegistry==='yes')registryCount++;c.hidden=!ok||(c.dataset.portalRegistry==='yes'&&registryCount>limit);
  });panel.querySelector('[data-portal-count]').textContent=count+' resultados de '+cards.length;panel.querySelector('[data-portal-empty]').hidden=count!==0;if(more){more.hidden=registryCount<=limit;more.textContent='Mostrar más registros ('+Math.min(limit,registryCount)+' de '+registryCount+')';}};
  const islandField=fields.find(f=>f.dataset.portalField==='island');if(islandField){const requested=new URLSearchParams(location.search).get('isla');if([...islandField.options].some(o=>o.value===requested))islandField.value=requested;}
  const reset=()=>{limit=32;update();};form.addEventListener('input',reset);form.addEventListener('change',reset);form.addEventListener('submit',e=>e.preventDefault());form.addEventListener('reset',()=>setTimeout(reset,0));if(more)more.addEventListener('click',()=>{limit+=32;update();});update();
 });
});
</script>'''

home_featured=editorial_events() or editorial_events(archive=True)
home_featured_title='Campeonatos que seguimos.' if editorial_events() else 'Últimos resultados.'
home=f'''<section class="hero"><img class="hero-photo" src="assets/img/hero.webp" alt="Una ola rompe en El Confital, Gran Canaria" fetchpriority="high" width="1800" height="1197"><div class="container hero-content"><p class="eyebrow">SURF ISLAS CANARIAS</p><h1>EL ATLÁNTICO<br>SE VIVE AQUÍ<span>.</span></h1><p>Olas, viento y una comunidad que mira al mar.<br>Descubre el surf de nuestras islas.</p><div class="actions">{button('islas.html','Elige tu isla','orange')}{button('prevision.html','Consultar previsión','glass')}</div></div><div class="hero-caption container"><span>EL CONFITAL · GRAN CANARIA</span><span>28° N · 15° O</span></div></section>
<section class="container reyes-destacado" aria-labelledby="reyes-titulo"><div class="reyes-copy"><p class="eyebrow">Próximo sorteo · Gran Canaria</p><h2 id="reyes-titulo">Sorteo de Reyes 2027<span>.</span></h2><p class="reyes-premio">50 € <span>en un vale regalo</span></p><p>Un tatuaje de 7 × 7 cm de estilo lineal, en colaboración con <a href="https://www.instagram.com/salai_333/" target="_blank" rel="noopener noreferrer">@salai_333</a>.</p><p class="reyes-fecha">Resultado previsto: 6 de enero de 2027.</p><div class="actions"><a class="button orange" href="sorteo-reyes-2027.html">Ver sorteo y bases</a></div><p class="reyes-aviso">Consulta la publicación oficial en Instagram.</p></div><a class="reyes-cartel" href="sorteo-reyes-2027.html" aria-label="Ver sorteo de Reyes y bases"><img src="assets/img/sorteo-reyes-2027/cartel-v2.webp" width="800" height="1000" alt="Cartel del sorteo de Reyes: vale de 50 euros para tatuaje lineal de 7 por 7 cm en Gran Canaria, con @salai_333" loading="lazy" decoding="async"></a></section>
<div class="quick-nav container"><a href="islas.html"><strong>08</strong><span>Islas para descubrir</span></a><a href="modalidades.html"><strong>{len(D["sports"]):02d}</strong><span>Formas de vivir el mar</span></a><a href="spots.html?tipo=deporte"><strong>{len(D['spots'])}</strong><span>Spots deportivos</span></a><a href="eventos.html"><strong>Agenda</strong><span>Encuentra la próxima cita</span></a></div>
<section class="section container">{heading('UN ARCHIPIÉLAGO. MUCHAS FORMAS DE SENTIRLO.','Elige tu isla.',('islas.html','Ver las ocho islas'))}{island_grid()}<div class="actions">{button('spots.html',str(len(OFFICIAL_ENTRIES))+' playas y zonas de baño del catálogo oficial','outline')}</div></section>
<section class="section section-pale"><div class="container">{heading('EN EL RADAR',home_featured_title,('eventos.html','Explorar la agenda'))}<div class="championship-grid">{''.join(event_card(e) for e in home_featured[:4])}</div><div class="actions">{button('eventos.html','Ver calendario completo','outline')}{button('blog.html','Últimas noticias','primary')}</div></div></section>
<section class="section container">{heading('SURF. BODYBOARD. VIENTO.','Encuentra tu manera.',('modalidades.html','Todas las modalidades'))}<div class="sport-band">{''.join(f'<a href="modalidades.html#{s["id"]}"><span>{s["tag"]}</span><h3>{s["name"]}</h3></a>' for s in D['sports'][:6])}</div></section>
<section class="section container split-about"><div>{image('instagram-brand.png','Identidad de Surf Islas Canarias','brand-poster')}</div><div><p class="eyebrow">DESDE LAS ISLAS, PARA SU COMUNIDAD</p><h2>Más que una previsión.<br>Una forma de conectar.</h2><p>Compartimos spots, eventos, imágenes y cultura del mar con una mirada canaria, cercana y respetuosa. Surf Islas Canarias conecta la comunicación deportiva con los proyectos de ANSA.</p><div class="actions">{button('about.html','Conoce Surf Islas Canarias','outline')}<a class="underlink" href="contact.html">Colabora con la comunidad</a></div></div></section>'''
page('index.html','Inicio',home,'Noticias de surf, bodyboard, windsurf, kitesurf y wingfoil en Canarias. Descubre spots, campeonatos y previsión de oleaje y viento de las ocho islas.','index.html')

page('sorteo-reyes-2027.html','Sorteo de Reyes 2027',"<section class=\"page-intro intro-dark\"><div class=\"container\"><p class=\"eyebrow\">SURF ISLAS CANARIAS × @salai_333 · GRAN CANARIA</p><h1>Sorteo de Reyes 2027.</h1><p class=\"intro-text\">Vale regalo de 50 € para un tatuaje de estilo lineal. Consulta la información y las bases de la campaña.</p></div></section><section class=\"section container reyes-bases\"><div class=\"reyes-notice\"><strong>Vale regalo de 50 € · Gran Canaria</strong> Consulta la publicación oficial en Instagram para conocer la apertura de la participación.</div>\n<div class=\"reyes-facts\"><div><strong>50 €</strong>Vale regalo</div><div><strong>7 × 7 cm</strong>Tatuaje</div><div><strong>6 enero 2027</strong>Entrega prevista</div><div><strong>6 febrero 2027</strong>Caducidad del vale</div></div>\n<p class=\"reyes-instagram-cta\"><a href=\"https://www.instagram.com/surfislascanarias/\" target=\"_blank\" rel=\"noopener noreferrer\">Ir al perfil oficial de Surf Islas Canarias <span aria-hidden=\"true\">↗</span></a></p><div class=\"reyes-gallery\" aria-label=\"Imágenes del sorteo\"><div class=\"reyes-gallery-item\"><a href=\"assets/img/sorteo-reyes-2027/cartel-v2.webp\"><img src=\"assets/img/sorteo-reyes-2027/cartel-v2.webp\" width=\"800\" height=\"1000\" alt=\"Cartel del sorteo de Reyes, vale de 50 euros en colaboración con @salai_333\" loading=\"lazy\" decoding=\"async\"></a><a class=\"reyes-download\" href=\"assets/img/sorteo-reyes-2027/cartel-v2.webp\" download aria-label=\"Descargar Cartel del sorteo\">Descargar imagen</a></div><div class=\"reyes-gallery-item\"><a href=\"assets/img/sorteo-reyes-2027/participar-v3.webp\"><img src=\"assets/img/sorteo-reyes-2027/participar-v3.webp\" width=\"800\" height=\"1000\" alt=\"Instrucciones para participar en Instagram; véanse las bases para conocer todas las condiciones\" loading=\"lazy\" decoding=\"async\"></a><a class=\"reyes-download\" href=\"assets/img/sorteo-reyes-2027/participar-v3.webp\" download aria-label=\"Descargar Cómo participar\">Descargar imagen</a></div><div class=\"reyes-gallery-item\"><a href=\"assets/img/sorteo-reyes-2027/fechas-final.webp\"><img src=\"assets/img/sorteo-reyes-2027/fechas-final.webp\" width=\"800\" height=\"1000\" alt=\"Calendario previsto del sorteo: 5 enero cierre, 6 enero resultado y 6 febrero caducidad\" loading=\"lazy\" decoding=\"async\"></a><a class=\"reyes-download\" href=\"assets/img/sorteo-reyes-2027/fechas-final.webp\" download aria-label=\"Descargar Fechas del sorteo\">Descargar imagen</a></div></div><div class=\"article-content\"><section><h2>1. Organización y objeto</h2><p>Vale regalo de Surf Islas Canarias, gestionado desde <a href=\"https://www.instagram.com/surfislascanarias/\">@surfislascanarias</a>, con la colaboración de <a href=\"https://www.instagram.com/salai_333/\">@salai_333</a>, que realizará el tatuaje en Gran Canaria. La participación no exige compra, pago ni aportación económica. Contacto de la campaña: mensajes privados de @surfislascanarias.</p></section>\n<section><h2>2. Fechas y personas participantes</h2><p>La apertura de la participación se anunciará en la publicación oficial de Instagram. Cierre previsto: 5 de enero de 2027 a las 23:59, hora de Canarias. Anuncio del resultado: 6 de enero de 2027. Podrán participar personas mayores de 18 años con cuenta de Instagram, que puedan acudir en Gran Canaria para canjear el vale. Se excluyen quienes gestionen la selección del ganador.</p></section>\n<section><h2>3. Cómo participar</h2><ol><li>Seguir a @surfislascanarias y @salai_333.</li><li>Dar Me gusta a la publicación oficial colaborativa.</li><li>Comentar qué tatuaje te harías y mencionar a una persona real que pueda tener interés en el sorteo. Puedes escribir la descripción y las menciones en comentarios separados desde la misma cuenta.</li><li>Compartir la publicación en una historia mencionando a ambas cuentas. Conserva una captura de la historia hasta el anuncio del ganador; no hace falta enviarla anticipadamente.</li></ol><p>Se permiten varias participaciones. Cada comentario válido que mencione a una persona diferente cuenta como una oportunidad; si incluye varias menciones, se contabiliza como máximo una oportunidad, escogiendo la primera mención admisible que no se haya contabilizado previamente para esa cuenta. La descripción sin mención sirve para acreditar el tatuaje elegido, pero no suma una oportunidad por sí sola. Esta aclaración se aplica por igual a todas las participaciones desde la apertura del sorteo. Se eliminan menciones repetidas de un mismo participante, comentarios vacíos, cuentas falsas, automatización y spam. Las historias se comparten una vez por participante y se comprobarán únicamente en los candidatos seleccionados, con captura si la historia ya ha caducado o la cuenta es privada. No es necesario escribir ningún código adicional.</p></section>\n<section><h2>4. Selección y comunicación</h2><p>Se prevé una selección aleatoria de las participaciones válidas de la publicación oficial, con dos suplentes. Se conservará constancia del procedimiento y no se publicarán los listados de participantes. Si una entrada no cumple las condiciones, incluida la descripción aportada en el mismo comentario o en otro por la misma cuenta, se descarta esa entrada. Si un candidato no acredita los requisitos generales, se descartan sus entradas y se pasa al siguiente candidato. Se seleccionarán personas distintas como ganador y suplentes. El ganador será contactado por la cuenta oficial el 6 de enero y dispondrá de 48 horas para responder; en caso contrario se podrá contactar con el siguiente suplente. Nunca se solicitarán pagos, datos bancarios o contraseñas para recibir el premio.</p></section>\n<section><h2>5. Premio y canje</h2><p>Un vale regalo de 50 € para un tatuaje de 7 × 7 cm de estilo lineal en Gran Canaria con @salai_333, válido del 6 de enero al 6 de febrero de 2027. No es canjeable por dinero. Se requiere concertar cita y acordar un diseño realizable dentro de las condiciones confirmadas con el profesional. No incluye transporte. El vale será personalizado tras verificar la mayoría de edad y aceptación del premio.</p></section>\n<section><h2>6. Datos personales y transparencia</h2><h3>Responsable y contacto</h3><p>Surf Islas Canarias gestiona el tratamiento de los datos del sorteo. Para cualquier consulta de privacidad y para ejercer tus derechos, puedes contactar mediante mensaje privado a la cuenta oficial <a href=\"https://www.instagram.com/surfislascanarias/\">@surfislascanarias</a>.</p><h3>Datos, finalidad y base jurídica</h3><p>Se tratarán el nombre de usuario de Instagram, los comentarios y menciones de la publicación, la comprobación de seguimiento y Me gusta, y, únicamente de los candidatos seleccionados, la acreditación de la historia compartida y de la mayoría de edad. Del ganador se solicitarán los datos imprescindibles para personalizar y entregar el vale. La finalidad es comprobar requisitos, gestionar las participaciones, seleccionar y contactar al ganador y suplentes, y facilitar el canje. La base jurídica es la ejecución de las bases aceptadas al participar (art. 6.1.b del RGPD); la prevención del fraude y la resolución de incidencias se apoyan en el interés legítimo de garantizar un sorteo justo (art. 6.1.f), y las obligaciones legales aplicables en el art. 6.1.c. La publicación identificativa del ganador requerirá su consentimiento (art. 6.1.a), que podrá retirar sin afectar al tratamiento anterior. No se utilizarán estos datos para publicidad.</p><h3>Destinatarios y servicios externos</h3><p>Los datos no se venderán ni se difundirán los listados de participantes. Solo se comunicarán a @salai_333 los datos imprescindibles del ganador para gestionar el canje, y a autoridades cuando exista obligación legal. Instagram es un servicio externo de Meta; los comentarios y las historias tienen la visibilidad que corresponda a tu cuenta y están sujetos a su <a href=\"https://privacycenter.instagram.com/policy/\">política de privacidad</a>, incluidas sus condiciones sobre transferencias internacionales. No publiques documentos identificativos ni datos sensibles en comentarios o historias. Los nombres de usuario de personas mencionadas por participantes solo se usarán para comprobar que las menciones cumplen las bases, por el interés legítimo de garantizar un sorteo justo; no se contactará ni incorporará a esas personas como participantes por el mero hecho de ser mencionadas.</p><h3>Conservación</h3><p>Los registros de participación y comprobación se conservarán durante la selección, entrega y canje del vale, y mientras sea necesario resolver incidencias o reclamaciones. Finalizada esa gestión se eliminarán los datos innecesarios y se conservarán, debidamente restringidos, los exigidos por obligaciones legales hasta que expiren los plazos aplicables.</p><h3>Derechos y reclamaciones</h3><p>Puedes solicitar acceso, rectificación, supresión, limitación, oposición y portabilidad cuando proceda, así como retirar tu consentimiento, mediante mensaje privado a la cuenta oficial. También puedes presentar una reclamación ante la <a href=\"https://www.aepd.es/\">Agencia Española de Protección de Datos (AEPD)</a>. La participación es voluntaria, pero sin los datos necesarios no podrá verificarse tu inscripción o entregarse el premio. La selección aleatoria se someterá a comprobación de requisitos y no comportará decisiones exclusivamente automatizadas con efectos jurídicos o equivalentes. Consulta también nuestra <a href=\"privacidad.html\">política de privacidad</a>.</p></section>\n</div></section>","Sorteo de Reyes 2027 de Surf Islas Canarias en colaboración con @salai_333: vale regalo de 50 € para tatuaje lineal en Gran Canaria. Información previa y bases.")

province_sections=''.join(f'<section class="section container"><h2>Provincia de {province}</h2>{island_grid([ISLANDS[k] for k in keys])}</section>' for province,keys in [('Las Palmas',['gran-canaria','lanzarote','fuerteventura','la-graciosa']),('Santa Cruz de Tenerife',['tenerife','la-palma','la-gomera','el-hierro'])])
page('islas.html','Las ocho islas',intro('DESCUBRE EL ARCHIPIÉLAGO','Ocho islas.<br>Un mismo océano.','Elige la isla que quieres explorar.')+province_sections,'Guía de las ocho Islas Canarias y su relación con el surf, los deportes náuticos y el territorio.','islas.html')
for i in D['islands']:
    body=island_portal(i)
    page(island_url(i),i['name'],body,GUIDES[i['id']]['intro'],'islas.html')
    if i['legacy']!=i['id']:
        page(f'islas/{i["legacy"]}.html',i['name'],body,GUIDES[i['id']]['intro'],'islas.html')


directory_body=intro('DIRECTORIO DE LAS OCHO ISLAS','Playas y spots de Canarias','Elige la isla y encuentra el lugar que buscas, sin cambiar de directorio.')+f'<section class="section container directory-wrap">{coastal_directory()}{beach_map_block()}</section>'
page('spots.html','Playas y spots',directory_body,'Directorio de playas, calas, piscinas naturales y spots deportivos de Canarias. Filtra por isla, municipio, superficie y deporte.','spots.html')
# The former litoral URL keeps its anchors, but its canonical location is the unified directory.
page('litoral.html','Playas y spots',directory_body,'Consulta el directorio unificado de playas, calas y spots de Canarias.','spots.html')
for s in D['spots']:
    coastal=spot_photo(s)
    detail_photo=coast_image(coastal,'spot-detail-photo')+f'<p class="micro">Entorno fotografiado: {esc(coastal["name"])}</p>'+coast_credit(coastal) if coastal else '<p class="micro photo-unavailable">Sin fotografía exacta documentada.</p>'
    body=intro(ISLANDS[s['island']]['name'].upper(),s['name'],s['text'],True)+f'<section class="section container spot-detail"><div>{detail_photo}<p class="eyebrow">FICHA DEL SPOT DEPORTIVO</p><dl class="facts"><div><dt>Isla</dt><dd>{ISLANDS[s["island"]]["name"]}</dd></div><div><dt>Modalidades</dt><dd>{", ".join(SPORTS[k]["name"] for k in s["sports"])}</dd></div><div><dt>Nivel orientativo</dt><dd>{s["level"]}</dd></div><div><dt>Entorno</dt><dd>{s["bottom"]}</dd></div></dl><p>Comprueba el oleaje, el viento, el acceso y las indicaciones locales antes de entrar. El nivel indicado depende de las condiciones y de tu experiencia.</p><div class="actions">{button("prevision.html?spot="+s["id"],"Consultar previsión")}{button("spots.html?spot="+s["id"],"Ver en el mapa","outline")}</div></div><aside class="info-panel"><h2>Conoce el entorno.</h2><p>Información contrastada con fuentes turísticas o de la organización correspondiente. Coordenadas orientativas de la zona, no un punto de entrada al agua.</p>{source(s["source"])}{f'<p class="micro"><a href="{esc(s["coordinateSource"])}" target="_blank" rel="noopener noreferrer">Fuente de las coordenadas orientativas</a></p>' if s.get("coordinateSource") else ''}<p class="micro">Ficha revisada: {esc(s.get("reviewed","2026-10-08"))}</p></aside></section>'
    page(f'spots/{s["id"]}.html',s['name'],body,s['text'],'spots.html')

sporthtml=''.join(f'<article class="sport-detail" id="{s["id"]}"><div class="sport-number">{str(n+1).zfill(2)}</div><div><p class="eyebrow">{s["tag"]}</p><h2>{s["name"]}</h2><p class="lead">{s["text"]}</p><p>{s["detail"]}</p><a class="underlink" href="spots.html?modalidad={s["id"]}">Explorar el directorio</a></div></article>' for n,s in enumerate(D['sports']))
page('modalidades.html','Modalidades',intro('DEPORTE Y CULTURA DEL MAR','Encuentra tu modalidad.','Olas, viento, remo e hidroalas. Conoce lo que hace distinta a cada forma de entrar en el agua.')+f'<section class="section container"><nav class="chip-list" aria-label="Elegir modalidad">{"".join(f"<a href=\"#{s['id']}\">{s['name']}</a>" for s in D["sports"])}</nav>{sporthtml}</section>','Surf, bodyboard, longboard, SUP, windsurf, kitesurf, wingfoil, surf foil y skimboard en Canarias.','modalidades.html')

def forecast_options():
    locations=[dict(s,kind='spot') for s in D['spots']]+D['forecastLocations']
    return ''.join(f'<optgroup label="{esc(i["name"])}">'+''.join(f'<option value="{esc(s["id"])}">{esc(s["name"])}'+(' · referencia costera' if s['kind']=='coast' else '')+'</option>' for s in locations if s['island']==i['id'])+'</optgroup>' for i in D['islands'])

body=intro('OLEAJE Y VIENTO','Mira el mar antes de salir.','Previsión de las ocho islas: datos horarios de Open-Meteo y mapas interactivos independientes de Windy.')+f'''<section class="section container forecast-dashboard"><div class="forecast-help"><a class="underlink" href="articulos/leer-la-prevision.html">Cómo interpretar estos datos <span aria-hidden="true">↗</span></a></div><form id="forecast-form" class="forecast-toolbar"><label>Elige un spot o zona costera<select id="forecast-spot">{forecast_options()}</select></label><button type="submit" class="button primary">Actualizar previsión</button></form><p id="forecast-status" role="status" aria-live="polite">Selecciona un spot y actualiza la previsión.</p><div class="forecast-values" aria-busy="false"><article><span>Altura de ola</span><strong id="wave-height">—</strong><small>Altura significativa en mar abierto</small></article><article><span>Periodo</span><strong id="wave-period">—</strong><small>Segundos entre olas</small></article><article><span>Dirección del oleaje</span><strong id="wave-direction">—</strong><small>Procedencia</small></article><article><span>Viento</span><strong id="wind-speed">—</strong><small id="wind-direction">Nudos · procedencia</small></article></div>
<div class="forecast-visual"><div class="section-heading"><div><p class="eyebrow">MAPAS INTERACTIVOS · WINDY</p><h2>Viento y oleaje.</h2></div></div><p class="forecast-visual-intro">Dos capas independientes centradas en la ubicación seleccionada. Puedes mover el mapa, ampliar y consultar la evolución temporal. Los modelos de Windy y Open-Meteo pueden diferir.</p><div class="forecast-widget-grid"><article class="forecast-widget"><div class="forecast-widget-head"><div><p class="eyebrow">ATMÓSFERA</p><h3>Mapa de viento</h3></div><span class="tag">Nudos</span></div><iframe id="windy-wind" title="Windy · mapa interactivo de viento" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe><div class="forecast-widget-footer"><a id="windy-wind-link" class="underlink" href="https://www.windy.com/" target="_blank" rel="noopener noreferrer">Abrir viento en Windy ↗</a></div></article><article class="forecast-widget"><div class="forecast-widget-head"><div><p class="eyebrow">ESTADO DEL MAR</p><h3>Mapa de olas</h3></div><span class="tag">Metros</span></div><iframe id="windy-waves" title="Windy · mapa interactivo de oleaje" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe><div class="forecast-widget-footer"><a id="windy-waves-link" class="underlink" href="https://www.windy.com/" target="_blank" rel="noopener noreferrer">Abrir oleaje en Windy ↗</a></div></article></div><p class="micro">Mapas externos de Windy.com; conservan sus controles, atribución y condiciones de servicio. Si no cargan, utiliza los enlaces directos.</p></div>
<div class="forecast-table-panel"><h2>Previsión de las próximas horas.</h2><p class="micro">Hasta 72 horas, en intervalos de tres horas, según disponibilidad del modelo.</p><div class="table-scroll"><table class="forecast-table"><caption>Previsión horaria en Atlantic/Canary</caption><thead><tr><th>Hora</th><th>Ola (m)</th><th>Periodo (s)</th><th>Oleaje</th><th>Viento (kn)</th><th>Dirección viento</th><th>Racha (kn)</th></tr></thead><tbody id="forecast-rows"><tr><td colspan="7">Los datos aparecerán al consultar la previsión.</td></tr></tbody></table></div></div><div class="forecast-notes" aria-label="Advertencias y fuentes de la previsión"><p class="forecast-notes-label">Advertencias y fuentes</p><p>La altura significativa en mar abierto no equivale a la altura de la ola que rompe en la playa. No sustituye a los avisos oficiales, banderas ni observación local. Consulta {source('https://www.aemet.es/','AEMET')} antes de entrar al agua.</p><p>Datos: {source('https://open-meteo.com/','Open-Meteo')} · Mapas: {source('https://www.windy.com/','Windy.com')}. Datos de modelo, no mediciones en tiempo real.</p><p>{len(D["spots"])+len(D["forecastLocations"])} ubicaciones agrupadas por isla. Las referencias costeras tienen coordenadas aproximadas para consultar modelos; no acreditan un spot deportivo ni un punto de entrada seguro.</p></div></section>'''
page('prevision.html','Previsión de oleaje y viento',body,'Previsión actualizada de oleaje, periodo, dirección de las olas y viento para spots de Canarias con Open-Meteo.','prevision.html')

body=intro('COMPETICIÓN Y CULTURA DEL MAR','Apunta la próxima cita.','Fechas anunciadas, eventos a seguir y proyectos en desarrollo. Consulta siempre la última información de la organización.')+f'''<section class="section container"><div class="agenda-layout"><div><div class="event-filter"><label>Filtrar por isla<select id="event-island"><option value="">Todas</option>{select_options(D['islands'])}</select></label><label>Modalidad<select id="event-sport"><option value="">Todas</option>{select_options(D['sports'])}</select></label></div><p class="micro agenda-editorial-note">Los campeonatos de seguimiento editorial de Surf Islas Canarias aparecen primero. El archivo conserva los resultados y convocatorias anteriores.</p><div class="event-status-filter"><label>Estado<select id="event-status-filter"><option value="all">Todos</option><option value="current" selected>Próximos y en espera</option><option value="archive">Archivo</option></select></label></div><div class="event-list">{''.join(event_card(e) for e in sorted(D['events'],key=event_order))}</div><p id="event-empty" class="info-panel" hidden>No hay eventos con esos filtros.</p></div><aside class="calendar-panel"><div class="calendar-top"><button id="calendar-prev" aria-label="Mes anterior">‹</button><h2 id="calendar-label">Octubre 2026</h2><button id="calendar-next" aria-label="Mes siguiente">›</button></div><div class="calendar-weekdays" aria-hidden="true"><span>L</span><span>M</span><span>X</span><span>J</span><span>V</span><span>S</span><span>D</span></div><div id="calendar-days"></div><p class="calendar-legend"><span aria-hidden="true"></span>Ventana anunciada</p><p id="calendar-status" role="status">Se muestran únicamente fechas confirmadas por la organización.</p><a class="underlink" href="campeonatos.html">Calendarios federativos</a></aside></div></section>'''
page('eventos.html','Eventos y calendario',body,'Agenda de eventos de surf y deportes náuticos en Canarias: Frontón King, Las Américas Pro, Quemao Class y proyecto LWF2027.','eventos.html')
for e in D['events']:
    link=e['source'];internal=link.startswith('proyectos')
    body=intro(e['category'].upper(),e['name'],e['place'],True)+f'<section class="section container event-detail"><div>{event_cover(e)}{editorial_mark(e)}<span class="tag tag-orange event-state" data-start="{e["start"] or ""}" data-end="{e["end"] or ""}" data-kind="{esc(e.get("kind","dated"))}">{e["status"]}</span><h2>{e["dateLabel"]}</h2><p class="lead">{e["text"]}</p>{editorial_detail(e)}<p>Consulta el programa, las jornadas, los resultados y las indicaciones de acceso en el canal de la organización. Los horarios de una competición en el mar pueden variar según las condiciones.</p><div class="actions">{button(link,"Conocer el proyecto" if internal else "Consultar organización","primary",not internal)}{button("eventos.html","Volver a la agenda","outline")}</div>'+(f'<button class="underlink calendar-download" data-event="{e["id"]}">Añadir ventana al calendario</button><p class="micro">El archivo incluye la ventana completa, no garantiza competición todos los días.</p>' if e['start'] and e.get('kind')!='archive' else '')+f'</div><aside class="info-panel"><h3>Información de referencia</h3><dl class="facts"><div><dt>Territorio</dt><dd>{ISLANDS[e["island"]]["name"]}</dd></div><div><dt>Disciplina</dt><dd>{e["category"]}</dd></div><div><dt>Revisión</dt><dd>{esc(e.get("reviewed","2026-10-08"))}</dd></div></dl><p>Surf Islas Canarias ofrece información y difusión. Para inscripciones y condiciones de participación, consulta a la organización del evento.</p></aside></section>'
    page(f'eventos/{e["id"]}.html',e['name'],body,e['text'],'eventos.html')

categories=[('Elite / Pro Surf','Pruebas de alto nivel y circuitos internacionales.'),('Campeonatos de España','Calendarios y convocatorias de la federación española.'),('Junior','Competiciones de cantera y categorías juveniles.'),('Kids','Encuentros y competiciones para los más jóvenes.'),('Bodyboard','Competiciones de bodyboard y seguimiento del circuito.'),('Longboard','Eventos dedicados al surf de tabla larga.'),('SUP','Stand Up Paddle de olas y de competición.'),('Eventos especiales','Festivales, cultura y encuentros de comunidad.'),('Windsurf','Competiciones de viento y tabla.'),('Wingfoil','Circuitos de hidroala y ala.'),('Kitesurf','Competiciones de cometa y tabla.'),('En espera','Pruebas sujetas a ventana o a nueva confirmación.')]
body=intro('CALENDARIOS Y CATEGORÍAS','Sigue la competición.','Encuentra las categorías de tu web y accede a las fuentes federativas para conocer convocatorias y reglamentos.')+'<section class="section container"><div class="category-grid">'+''.join(f'<article class="category-card"><span>{str(n+1).zfill(2)}</span><h2>{t}</h2><p>{txt}</p><a class="underlink" href="eventos.html">Explorar agenda</a></article>' for n,(t,txt) in enumerate(categories))+'</div>'+editorial_panel()+editorial_panel(archive=True)+'<h2 class="championship-heading">Resto de la agenda y archivo de competición</h2><div class="championship-grid">'+''.join(event_card(e) for e in sorted(D['events'],key=event_order) if not e.get('editorialPriority'))+'</div><div class="official-links"><h2>Consulta los calendarios oficiales.</h2>'+source('https://fcsurf.es/noticias/campeonatos/la-federacion-canaria-de-surf-presenta-el-calendario-oficial-2026/','Calendario Federación Canaria')+source('https://www.fesurf.es/competicion-2026/','Calendario Federación Española')+source('https://www.wingfoilworldtour.com/events/','GWA Wingfoil')+source('https://www.pwaworldtour.com/','PWA Windsurf')+source('https://www.worldsurfleague.com/','World Surf League')+source('https://ibcworldtour.com/','IBC World Tour')+'</div></section>'
page('campeonatos.html','Campeonatos',body,'Categorías de competición y acceso a calendarios oficiales de surf, bodyboard, longboard y SUP en Canarias.','eventos.html')

articles=[('leer-la-prevision','GUÍA PRÁCTICA','Cómo leer una previsión de mar.','Altura, periodo, dirección y viento: cuatro datos para empezar a entender el parte.','hero.webp'),('respeto-en-el-pico','CULTURA DEL MAR','El respeto también entra al agua.','Conocer el lugar, compartir las olas y cuidar el litoral forman parte de cada sesión.','confital.webp'),('fronton-king-2026','EN EL RADAR','Frontón King 2026: guía rápida.','Fechas, ubicación y resultado de la competición de Gáldar.','')]
def article_cover(slug,title,im):
    if slug in EDITORIAL_COVERS['events']:
        event=next(e for e in D['events'] if e['id']==slug)
        if slug=='fronton-king-2026':
            return linked_news_photo(NEWS_PHOTOS['fronton'],title,'IBC World Tour')
        return ''
    return ''  # Las guías sin fotografía específica no muestran una imagen genérica.

cards=''.join(f'<article class="news-card">{article_cover(slug,title,im)}<div><p class="eyebrow">{tag}</p><h2><a href="articulos/{slug}.html">{title}</a></h2><p>{txt}</p><a class="underlink" href="articulos/{slug}.html">Leer artículo</a></div></article>' for slug,tag,title,txt,im in articles)
news_reviewed=max((n.get('reviewed','') for n in ISLAND_NEWS),default='')
news_controls=f'<form id="news-filters" class="filter-bar news-filters" hidden role="search" aria-label="Filtrar noticias"><label>Buscar noticias<input id="news-search" type="search" placeholder="Campeonato, deportista, lugar…"></label><label>Isla<select id="news-island"><option value="">Todas las islas</option>{select_options(D["islands"])}</select></label><label>Modalidad<select id="news-sport"><option value="">Todas las modalidades</option>{select_options(D["sports"])}</select></label><label>Publicaciones<select id="news-status"><option value="">Todas</option><option value="current">Noticias y resultados</option><option value="archive">Archivo de convocatorias</option></select></label><button class="button outline" type="reset">Limpiar</button></form>'
body=intro('NOTICIAS DE LAS OCHO ISLAS','La conversación del mar.','Surf, bodyboard, SUP y deportes de viento: resultados, convocatorias y comunidad, con enlaces a las publicaciones originales.')+f'<section class="section container"><div class="news-editorial-note"><h2>Actualidad deportiva</h2><p>Última publicación incorporada o comprobada: <time datetime="{news_reviewed}">{news_reviewed}</time> · fecha de Canarias.</p><p>Cada novedad incluye su fuente y fecha de comprobación. Solo se ofrecen imágenes procedentes de la publicación enlazada e identificadas con la noticia; cuando no hay fotografía documentada, se conserva la noticia sin una imagen sustitutiva. Los titulares automáticos se identifican como tales y no sustituyen la revisión editorial. Distinguimos resultados, calendarios provisionales y convocatorias anteriores. La cobertura depende de las publicaciones oficiales accesibles.</p></div>{news_controls}<p id="news-count" class="result-count" role="status" aria-live="polite">{len(ISLAND_NEWS)} publicaciones · más recientes primero; las que no tienen fecha constan al final.</p><div id="news-results" class="news-grid">{"".join(verified_news_card(n) for n in sorted(ISLAND_NEWS,key=editorial_news_order))}</div><p id="news-empty" class="info-panel" hidden>No hay publicaciones que coincidan con estos filtros. Esto no implica que no haya actividad en la isla.</p><h2 class="news-archive-heading">Guías y archivo editorial</h2><div class="news-grid">{cards}</div><div class="official-links"><h2>Actualidad en sus fuentes.</h2><p>Consulta las publicaciones de las federaciones, organizadores y circuitos. Los periodos de espera no son fechas confirmadas de competición.</p>{source("https://fcsurf.es/","Federación Canaria de Surfing")}{source("https://www.fesurf.es/","Federación Española de Surfing")}{source("https://www.eurosurfing.org/","Federación Europea de Surf")}{source("https://www.worldsurfleague.com/","World Surf League")}{source("https://ibcworldtour.com/","IBC World Tour")}{source("https://www.wingfoilworldtour.com/events/","GWA Wingfoil")}{source("https://www.pwaworldtour.com/","PWA Windsurf")}{source("https://www.gkakiteworldtour.com/","GKA Kitesurf")}{source("https://quemaoclass.com/","Lanzarote Quemao Class")}</div></section>'
page('blog.html','Noticias y guías',body,'Noticias de surf, bodyboard, SUP, windsurf, kitesurf y wingfoil en Canarias: resultados y convocatorias con fuentes originales y fecha de comprobación.','blog.html')
article_contents={
 'leer-la-prevision':'<h2>Altura significativa</h2><p>El valor del modelo describe el oleaje del entorno marino. No mide directamente la pared de la ola en el spot: el fondo, la orientación y la marea cambian cómo rompe.</p><h2>Periodo</h2><p>Los segundos entre olas ayudan a interpretar el tipo de oleaje. No uses el periodo como una garantía de buenas condiciones: debe leerse junto con la altura, la dirección y el lugar.</p><h2>Dirección</h2><p>La dirección expresa de dónde llega el oleaje. El mismo mar puede afectar de forma diferente a dos playas con distinta orientación.</p><h2>Viento</h2><p>Consulta su intensidad y procedencia. Además de modificar la superficie, puede influir en la entrada y la salida, especialmente en deportes de viento y travesías.</p><h2>Antes de entrar</h2><p>Observa el mar desde tierra, escucha las indicaciones locales y elige una actividad adecuada a tu nivel.</p>'+source('https://open-meteo.com/en/docs/marine-weather-api','Documentación de la previsión marina'),
 'respeto-en-el-pico':'<h2>Conoce el lugar</h2><p>Dedica tiempo a observar el acceso, el recorrido de las olas y las salidas. Pregunta con respeto y no des por hecho que todos los spots funcionan igual.</p><h2>Comparte el espacio</h2><p>Respeta las prioridades, evita interrumpir la trayectoria de otros deportistas y mantén distancia al remar o preparar el material. Una sesión compartida necesita atención y comunicación.</p><h2>Elige según tu experiencia</h2><p>El aprendizaje con profesionales y un entorno adecuado permite progresar con criterio. Si las condiciones superan tu capacidad, busca otra actividad o espera.</p><h2>Cuida el litoral</h2><p>Llévate tus residuos, respeta los accesos y la fauna y no alteres las rocas ni el paisaje. El mar que disfrutamos también es un lugar que compartimos.</p>'+source('https://www.holaislascanarias.com/surf/gran-canaria/el-confital/','Información del entorno y sostenibilidad'),
 'fronton-king-2026':'<h2>Edición 2026 · resultados</h2><p>La ventana anunciada fue del 17 al 31 de octubre de 2026. La organización recoge a Armide Soliveres como ganador de la edición 2026. La competición se celebró en El Frontón, Gáldar.</p><h2>Dónde</h2><p>El Frontón, en Gáldar, Gran Canaria. Consulta las indicaciones oficiales de acceso, programa y seguimiento antes de desplazarte.</p><h2>Cómo seguirlo</h2><p>Utiliza la web y la aplicación oficial del evento para conocer las jornadas y resultados. Una fecha dentro de la ventana no implica que se compita ese día.</p>'+source('https://frontonking.com/es','Web de la organización')+source('https://app.frontonking.com/','Aplicación oficial')
}
for slug,tag,title,txt,im in articles:
    body=intro(tag,title,txt)+f'<article class="article-content container"><p class="article-meta">Surf Islas Canarias · Revisado el {next((e.get("reviewed", "2026-12-06") for e in D["events"] if e["id"]==slug), "2026-12-06") if slug=="fronton-king-2026" else "8 octubre 2026"}</p>{article_cover(slug,title,im) if slug in EDITORIAL_COVERS["events"] else ""}{article_contents[slug]}<div class="actions">{button("prevision.html" if slug=="leer-la-prevision" else "eventos.html" if slug=="fronton-king-2026" else "spots.html","Explorar la web","outline")}</div></article>'
    page(f'articulos/{slug}.html',title,body,txt,'blog.html')

# Catálogo editorial existente, sin inventar noticias ni fechas.
ARTICLE_ISLANDS={'fronton-king-2026':'gran-canaria'}
EVENT_SNAPSHOT=D['updated']
for i in D['islands']:
    g=GUIDES[i['id']]
    spots=[s for s in D['spots'] if s['island']==i['id']]
    forecast_id=spots[0]['id'] if spots else next(s['id'] for s in D['forecastLocations'] if s['island']==i['id'])
    visit=f'<p class="island-sub-lead">{esc(g["intro"])}</p><h2>Lugares imprescindibles</h2>{place_cards(i,{"Cultura"})}<div class="destination-planning island-practical"><article class="info-panel"><h3>Recomendaciones</h3><p>{esc(g["tip"])}</p>{source("https://www.holaislascanarias.com/","Turismo oficial de Canarias")}</article><article class="info-panel"><h3>Sabores locales</h3><p>{esc(g["food"])}</p>{source("https://www.holaislascanarias.com/directorio-de-servicios/","Directorio turístico oficial")}</article></div>'
    sport_cards=''.join(spot_card(s) for s in spots)
    sports_section=f'<div class="spot-grid">{sport_cards}</div>' if sport_cards else ('<p class="micro">Las fichas deportivas están enlazadas desde las tarjetas del litoral y del entorno natural. También puedes usar el directorio.</p>' if spots else '<p class="info-panel">Todavía no hay fichas deportivas verificadas de esta isla. Consulta profesionales locales antes de practicar actividades en el mar.</p>')
    beaches=f'<p class="island-sub-lead">{esc(g["sea"])}</p><div class="actions island-sub-actions">{button("prevision.html?spot="+forecast_id,"Consultar previsión marítima","primary")}{button("spots.html?isla="+i["id"],"Spots deportivos y mapa","outline")}{button("litoral.html?isla="+i["id"],"Directorio del litoral","outline")}</div><h2>Playas, calas y litoral</h2>{place_cards(i,{"Costa"})}{coast_cards(i["id"],extra_only=True)}{extra_coast_cards(i["id"])}<h2>Spots deportivos de la guía</h2>{sports_section}<p class="micro">Los lugares de visita no son necesariamente spots deportivos ni zonas seguras para el baño. Consulta condiciones, accesos y avisos oficiales.</p>'
    local_articles=[a for a in articles if ARTICLE_ISLANDS.get(a[0])==i['id']]
    news_cards=''.join(f'<article class="news-card">{article_cover(slug,title,im)}<div><p class="eyebrow">{tag} · ARCHIVO EDITORIAL</p><h2><a href="articulos/{slug}.html">{title}</a></h2><p>{txt}</p><a class="underlink" href="articulos/{slug}.html">Leer artículo</a></div></article>' for slug,tag,title,txt,im in local_articles)
    news_cards=''.join(verified_news_card(n) for n in sorted(ISLAND_NEWS,key=editorial_news_order) if n['island']==i['id'])+news_cards
    news=f'<div class="news-grid">{news_cards}</div>' if news_cards else '<div class="info-panel"><h2>Sin noticias locales publicadas</h2><p>Consulta los canales oficiales para conocer la actualidad de esta isla. No presentamos enlaces de seguimiento como noticias nuevas.</p></div>'
    news+='<h2>Fuentes de actualidad</h2><div class="island-source-grid">'+''.join(f'<a class="island-source-card" href="{esc(url)}" target="_blank" rel="noopener noreferrer"><strong>{esc(label)}</strong><span>{esc(desc)}</span><span aria-hidden="true">↗</span></a>' for label,desc,url in [('Federación Canaria de Surfing','Noticias y resultados del circuito canario','https://fcsurf.es/'),('Federación Española de Surfing','Actualidad nacional y calendarios','https://www.fesurf.es/'),('Surf Islas Canarias','Actualidad de nuestra comunidad',B['instagram'])])+'</div>'
    news+='<div class="actions island-sub-actions">'+button('blog.html','Ver todas las noticias y guías','outline')+'</div>'
    local=[e for e in D['events'] if e['island']==i['id']]
    confirmed=sorted([e for e in local if e['start'] and (e['end'] or e['start'])>=EVENT_SNAPSHOT and e.get('kind')!='archive'],key=event_order)
    pending=sorted([e for e in local if not e['start'] and e.get('kind') not in ('archive','watch')],key=event_order)
    watch=[e for e in local if e.get('kind')=='watch']
    archive=sorted([e for e in local if is_archive(e)],key=event_order)
    events='<div class="island-event-list" data-island-upcoming>'
    events+=''.join(f'<div data-event-until="{esc(e["end"] or e["start"])}">{event_card(e)}</div>' for e in confirmed)
    events+=f'<div class="info-panel" data-island-event-empty{" hidden" if confirmed else ""}><h2>Sin próximas fechas confirmadas</h2><p>No hay próximas fechas publicadas en nuestro calendario para esta isla.</p></div></div>'
    if pending:events+='<h2>En espera y fechas provisionales</h2><p class="micro">Los periodos de espera no son fechas de competición. Los proyectos no equivalen a eventos autorizados.</p><div class="island-event-list">'+''.join(event_card(e) for e in pending)+'</div>'
    if watch:events+='<h2>Seguimiento del calendario federativo</h2><p class="micro">Planificación inicial: no se ha verificado su celebración o una fecha definitiva.</p><div class="island-event-list">'+''.join(event_card(e) for e in watch)+'</div>'
    if archive:events+='<h2>Archivo de campeonatos y resultados</h2><div class="island-event-list">'+''.join(event_card(e) for e in archive)+'</div>'
    events+='<h2>Consultar calendarios oficiales</h2><div class="island-source-grid">'+''.join(f'<a class="island-source-card" href="{esc(url)}"><strong>{esc(label)}</strong><span>{esc(desc)}</span><span aria-hidden="true">→</span></a>' for label,desc,url in [('Agenda general','Eventos registrados en Surf Islas Canarias','eventos.html'),('Calendarios federativos','Consulta fechas y cambios de programación','campeonatos.html'),('Previsión marítima','Condiciones de viento y oleaje','prevision.html?spot='+forecast_id)])+'</div>'
    nature=f'<p class="island-sub-lead">{esc(EDITORIAL[i["id"]][1][1])}</p><h2>Paisajes y espacios naturales</h2>{place_cards(i,{"Naturaleza"})}<div class="info-panel island-practical"><h3>Antes de salir</h3><p>{esc(g["tip"])}</p>{source("https://www.holaislascanarias.com/","Información turística oficial")}</div>'
    visit=territory_section(i)+visit
    beaches=f'<p class="island-sub-lead">{esc(g["sea"])}</p>'+coastal_directory(i)
    events=event_portal(i,local)+'<div class="actions">'+button("eventos.html","Agenda general","outline")+button("campeonatos.html","Calendarios federativos","outline")+'</div>'
    nature+=species_section(i)
    for (slug,label,desc),section in zip(ISLAND_SECTIONS,[visit,beaches,news,events,nature]):
        page(island_url(i,slug),label+' · '+i['name'],island_subpage(i,slug,label,desc,section),desc+' '+i['name']+'.','islas.html')

body=intro('IMÁGENES Y CULTURA DEL MAR','Nuestra mirada, en imágenes.','Material visual de Surf Islas Canarias y acceso a la conversación en nuestras redes.')+f'<section class="section container"><div class="gallery"><button class="gallery-item" data-lightbox="assets/img/hero.webp" data-caption="El Confital · Archivo de la marca">{image("hero.webp","Ola en El Confital")}<span>El Confital · Gran Canaria</span></button>'+''.join(f'<button class="gallery-item" data-lightbox="assets/img/mapa-comunidad-{n}.jpg" data-caption="Mapa de {name} · Material del archivo de la marca">{image(f"mapa-comunidad-{n}.jpg",f"Mapa gráfico de spots de {name}")}<span>{name} · Mapas de la comunidad</span></button>' for n,name in [(2,'Lanzarote'),(3,'Fuerteventura'),(4,'Tenerife'),(5,'Gran Canaria'),(6,'Lanzarote')])+f'</div><div class="social-links">{button(B["instagram"],"Instagram","primary",True)}{button(B["tiktok"],"TikTok","outline",True)}{button(B["facebook"],"Facebook","outline",True)}</div></section><dialog id="lightbox" class="lightbox"><button class="dialog-close" aria-label="Cerrar imagen">×</button><img id="lightbox-image" alt=""><p id="lightbox-caption"></p></dialog>'
page('multimedia.html','Multimedia',body,'Fotografías, mapas gráficos y canales sociales de Surf Islas Canarias.','multimedia.html')

body=intro('SURF ISLAS CANARIAS','Una comunidad con el mar en común.','Spots, reports, cultura y proyectos. Tono canario, cercano y con respeto por el territorio.')+f'<section class="section container about-layout"><div>{image("instagram-brand.png","Logotipo original de Surf Islas Canarias","brand-poster")}</div><div><h2>Desde las islas.<br>Para quienes las viven.</h2><p>Surf Islas Canarias es una comunidad y un proyecto de comunicación alrededor del surf y los deportes náuticos del archipiélago. Compartimos información, imágenes y eventos para acercar su actividad a las personas que disfrutan del mar.</p><h3>Lo que encontrarás aquí</h3><p>Un directorio de spots, las ocho islas, modalidades, previsión, eventos, guías y nuestros canales de comunidad. Trabajamos con fuentes identificadas y distinguimos los anuncios de los proyectos todavía en preparación.</p><h3>La conexión con ANSA</h3><p>La marca acompaña los proyectos de la Asociación para la Innovación y el Desarrollo Social, con una mirada hacia el deporte inclusivo, la educación ambiental y la colaboración.</p><div class="actions">{button("proyectos.html","Conocer los proyectos","outline")}{button("contact.html","Colaborar","text-button")}</div></div></section>'
page('about.html','Sobre Surf Islas Canarias',body+'<section class="section container"><h2>Créditos fotográficos</h2><p>Consulta la autoría, las licencias y las fuentes de nuestras imágenes.</p><a class="button outline" href="creditos-fotograficos.html">Ver créditos fotográficos</a></section>','Conoce la comunidad Surf Islas Canarias y su conexión con ANSA, el deporte inclusivo y los proyectos náuticos.','index.html')

body=intro('ANSA · SURF ISLAS CANARIAS','Ideas que conectan deporte y territorio.','Comunicación, inclusión y sostenibilidad para desarrollar iniciativas en Canarias.')+f'''<section class="section container"><div class="project-intro"><div><p class="eyebrow">ASOCIACIÓN PARA LA INNOVACIÓN Y EL DESARROLLO SOCIAL</p><h2>ANSA.</h2></div><div><p>ANSA impulsa proyectos relacionados con innovación social, deporte inclusivo, educación, cultura y tecnología con impacto social. Surf Islas Canarias es la marca vinculada a la comunicación del proyecto LWF2027.</p><p>Atteneri Noelia Santana Armas, presidenta de ANSA, impulsa la preparación y las conexiones necesarias para desarrollar estas iniciativas.</p></div></div><div class="lwf-project" id="lwf2027"><div><p class="eyebrow">LANZAROTE WIND FESTIVAL</p><h2>LWF<br>2027<span>.</span></h2><span class="tag">Proyecto en desarrollo</span></div><div><h3>Deporte náutico, inclusión y sostenibilidad.</h3><p>Una propuesta de festival en Lanzarote que busca conectar deportes de viento, educación ambiental y participación social.</p><dl class="facts"><div><dt>Promotor</dt><dd>ANSA</dd></div><div><dt>Marca vinculada</dt><dd>Surf Islas Canarias</dd></div><div><dt>Territorio previsto</dt><dd>Arrecife · Lanzarote</dd></div><div><dt>Horizonte</dt><dd>2027</dd></div></dl><p>La sede, las fechas, el programa, las autorizaciones y los apoyos se comunicarán cuando estén confirmados. El proyecto se encuentra en fase de desarrollo.</p>{button("contact.html?tema=LWF2027","Explorar una colaboración","orange")}</div></div><div class="collaboration-cards"><article><h3>Entidades y clubes</h3><p>Experiencia deportiva, participación comunitaria y posibles actividades conjuntas.</p></article><article><h3>Marcas y profesionales</h3><p>Comunicación, logística y apoyos para estudiar cómo desarrollar la propuesta.</p></article><article><h3>Educación e inclusión</h3><p>Conocimiento y acciones que conecten el deporte con el entorno y las personas.</p></article></div></section>'''
page('proyectos.html','ANSA y LWF2027',body,'Proyectos vinculados a ANSA y Surf Islas Canarias. Lanzarote Wind Festival 2027, una propuesta deportiva en desarrollo.')

body=intro('CONTACTO Y COLABORACIÓN','Hablemos de mar.','Una idea, una escuela, un evento o una posible colaboración. Cuéntanos qué tienes en mente.')+f'''<section class="section container contact-layout"><div><h2>Encuéntranos en la comunidad.</h2><p>El contacto confirmado de Surf Islas Canarias es Instagram. También puedes seguir el contenido en Facebook y TikTok.</p><div class="social-links">{button(B['instagram'],'Abrir Instagram','primary',True)}{button(B['facebook'],'Facebook','outline',True)}{button(B['tiktok'],'TikTok','outline',True)}</div><div class="info-panel"><h3>¿Quieres aprender surf?</h3><p>Cuéntanos tu isla y tu nivel por Instagram para consultar opciones. La disponibilidad y los servicios se confirman con la escuela correspondiente.</p></div></div><form id="contact-builder" class="contact-form"><fieldset id="contact-fields" disabled><noscript><p>Activa JavaScript para preparar el mensaje o utiliza Instagram directamente.</p></noscript><h2>Prepara tu mensaje.</h2><p>Completa una propuesta y cópiala para enviarla por Instagram.</p><label>Tu nombre<input name="name" required autocomplete="name" maxlength="100"></label><label>Me interesa<select name="topic"><option>Información sobre surf</option><option>Escuelas y clases</option><option>Comunicar un evento</option><option>Colaboración con la marca</option><option>LWF2027</option><option>Corrección de una ficha</option></select></label><label>Mensaje<textarea name="message" rows="5" required maxlength="3000" placeholder="Cuéntanos tu idea, isla y lo que necesitas."></textarea></label><button type="submit" class="button primary">Preparar y copiar mensaje</button><p id="contact-status" role="status" aria-live="polite"></p><div id="message-result" hidden><label>Mensaje preparado<textarea id="contact-result" rows="6" readonly></textarea></label><a class="button outline" href="{B['instagram']}" target="_blank" rel="noopener noreferrer">Abrir Instagram y enviarlo</a></div></fieldset></form></section>'''
page('contact.html','Contacto',body,'Contacta con Surf Islas Canarias por Instagram para información, escuelas, eventos o colaboraciones.')

sources=sorted(set(s['source'] for s in D['spots'])|set(e['source'] for e in D['events'] if e['source'].startswith('http')))
body=intro('TRANSPARENCIA EDITORIAL','Fuentes y créditos.','Información identificada y una distinción clara entre datos publicados y proyectos en desarrollo.')+'<section class="section container article-content"><h2>Spots y eventos</h2><p>Las fichas se han preparado con información de Turismo de Canarias y de las organizaciones de los eventos. Las coordenadas de las fichas deportivas son orientativas.</p><ul class="source-list">'+''.join(f'<li>{source(u,u.replace("https://www.","").replace("https://",""))}</li>' for u in sources)+f'</ul><h2>Previsión</h2><p>Datos de {source("https://open-meteo.com/","Open-Meteo")} y sus proveedores de modelos, incluido {source("https://www.dwd.de/","DWD")}. Las previsiones no son observaciones directas de cada ola.</p><h2>Mapa</h2><p>Mapa de playas facilitado a Surf Islas Canarias, integrado mediante {source("https://www.google.com/maps/d/","Google My Maps")}. La cartografía y su disponibilidad dependen del servicio externo.</p><h2>Identidad e imágenes</h2><p>Logotipo, fotografías y mapas gráficos procedentes del archivo existente del repositorio oficial de Surf Islas Canarias. Se han optimizado los tamaños para la web. No se atribuye a Surf Islas Canarias la autoría de imágenes de terceros.</p><h2>Proyectos propios</h2><p>Información de ANSA y LWF2027 basada en la documentación de trabajo de la asociación. Las colaboraciones, autorizaciones y financiación no se presentan como concedidas.</p><p>Última revisión editorial: 8 octubre 2026.</p></section>'
page('fuentes.html','Fuentes y créditos',body,'Fuentes de los spots y eventos, créditos del mapa y la previsión y procedencia de los materiales visuales.')
credit_items=[]
for i in D['islands']:
    photos=PHOTOS[i['id']]+list(PLACE_PHOTOS[i['id']].values())+[coast_photo(c) for c in COASTAL if c['island']==i['id'] and c.get('photo')]
    credited={p['source']:p for p in photos if p.get('source')}
    credit_items.append(f'<h2>{esc(i["name"])}</h2><ul class="source-list">{"".join(f"<li>{photo_credit(p)}</li>" for p in credited.values())}</ul>')
credit_items.append('<h2>Fauna y flora</h2><ul class="source-list">'+''.join(f'<li>{photo_credit(p)} · {esc(p["locality"])}</li>' for p in NATURE_PHOTOS.values())+'</ul>')
page('creditos-fotograficos.html','Créditos fotográficos',intro('TRANSPARENCIA','Créditos fotográficos','Autoría, licencias, fuentes y transformaciones de las fotografías documentadas.')+'<section class="section container article-content">'+''.join(credit_items)+'<p>Las imágenes de portada de noticias externas se muestran como vistas previas enlazadas, sin copiar sus archivos al repositorio. Sus derechos corresponden a sus editores o autores. Los materiales históricos sin autoría documentada siguen pendientes de revisión. No se atribuye a Surf Islas Canarias la autoría de fotografías ajenas.</p></section>','Créditos y licencias de las fotografías de Surf Islas Canarias.')
body=intro('PRIVACIDAD','Tu conversación, por el canal que elijas.')+'<section class="section container article-content"><h2>Mensajes</h2><p>El preparador de mensajes funciona en tu navegador. No envía el texto ni lo guarda en una base de datos. Al copiarlo, pasa al portapapeles; tú decides si lo envías por Instagram.</p><h2>Servicios externos</h2><p>La página de spots incluye un mapa de playas de Google My Maps, un servicio externo que puede recibir datos de conexión y utilizar cookies conforme a su propia política de privacidad. La previsión solicita datos a Open-Meteo con las coordenadas del spot elegido; no solicita la ubicación de tu dispositivo. Estos servicios reciben las solicitudes habituales de conexión.</p><h2>Redes sociales</h2><p>Los enlaces externos abren Instagram, Facebook o TikTok. La interacción que realices allí se rige por sus respectivas políticas.</p><h2>Almacenamiento y seguimiento</h2><p>Esta versión no incorpora analítica publicitaria ni cookies propias y no almacena datos de formularios. El alojamiento y los servicios externos pueden gestionar registros de conexión conforme a sus políticas.</p><h2>Sorteo de Reyes 2027</h2><p>La información específica sobre los datos tratados en la campaña, la responsable, los derechos y los plazos de conservación se encuentra en el apartado 6 de las <a href="sorteo-reyes-2027.html">bases del sorteo</a>.</p><h2>Contacto</h2><p>Para consultar o corregir contenido, utiliza el canal de Instagram de Surf Islas Canarias.</p></section>'
page('privacidad.html','Privacidad',body,'Información sobre el preparador de mensajes, servicios externos y privacidad de esta web.')

# Buscador global estático: enlaces rastreables incluso sin JavaScript.
search_items=[]
for i in D['islands']:
    search_items.append((i['name'],'Islas',island_url(i),GUIDES[i['id']]['intro']))
for spot in D['spots']:
    search_items.append((spot['name'],'Spots','spots/'+spot['id']+'.html',ISLANDS[spot['island']]['name']+' · '+spot['text']))
for c in COASTAL:
    search_items.append((c['name'],'Litoral','spots.html#'+c['id'],ISLANDS[c['island']]['name']+' · '+c['kind']+' · '+c['description']))
for event in D['events']:
    search_items.append((event['name'],'Eventos','eventos/'+event['id']+'.html',event['place']+' · '+event['dateLabel']+' · '+event['status']))
for slug,tag,title,txt,im in articles:
    search_items.append((title,'Guías','articulos/'+slug+'.html',txt))
search_cards=''.join(f'<li data-search-category="{esc(category)}"><h2><a href="{esc(url)}">{esc(title)}</a></h2><p class="micro">{esc(category)}</p><p>{esc(desc)}</p></li>' for title,category,url,desc in search_items)
search_body=intro('EXPLORA CANARIAS','Buscar en Surf Islas Canarias','Encuentra islas, spots, playas, calas, campeonatos y guías.')+f'<section class="section container"><form id="global-search" role="search"><label for="global-query">Buscar contenido</label><input id="global-query" type="search" placeholder="Famara, bodyboard, Lanzarote…"><label for="global-category">Categoría</label><select id="global-category"><option value="">Todas</option><option>Islas</option><option>Spots</option><option>Litoral</option><option>Eventos</option><option>Guías</option></select></form><p id="global-count" aria-live="polite">{len(search_items)} contenidos</p><ul id="global-results" class="source-list">{search_cards}</ul><script src="assets/js/global-search.js" defer></script></section>'
page('buscar.html','Buscador de surf en Canarias',search_body,'Busca islas, spots, playas, calas, eventos y guías de Surf Islas Canarias.')
page('404.html','Página no encontrada',intro('404','Esta ola no está aquí.','Vuelve al inicio para explorar la web.')+'<div class="container section">'+button('index.html','Volver al inicio')+'</div>','Página no encontrada en Surf Islas Canarias.')
not_found=ROOT/'404.html'
not_found_html=not_found.read_text(encoding='utf-8')
if '<base href=' not in not_found_html:
    not_found_html=not_found_html.replace('<head>',f'<head><base href="https://{B["domain"]}/">',1)
if 'name="robots"' not in not_found_html:
    not_found_html=not_found_html.replace('<head>','<head><meta name="robots" content="noindex">',1)
not_found.write_text(not_found_html,encoding='utf-8')
aliases={f'islas/{i["legacy"]}.html' for i in D['islands'] if i['legacy']!=i['id']}|{'litoral.html'}
urls=[p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*.html') if not set(p.relative_to(ROOT).parts).intersection({'legacy','assets','scripts'}) and p.name not in ('404.html','buscar.html','sorteo-reyes-2027.html') and p.stat().st_size>1 and p.relative_to(ROOT).as_posix() not in aliases]
urls=sorted(set(public_path(u) for u in urls))
(ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>https://{B["domain"]}/{u}</loc></url>' for u in sorted(urls))+'</urlset>')
(ROOT/'robots.txt').write_text('User-agent: *\nAllow: /\nDisallow: /legacy/\nSitemap: https://'+B['domain']+'/sitemap.xml\n')
(ROOT/'.nojekyll').touch()
print(f'Generated {len(urls)+1} static pages, metadata, sitemap and browser content data.')
