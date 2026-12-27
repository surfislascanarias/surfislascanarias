#!/usr/bin/env python3
"""Comprueba integridad de páginas y rutas de la entrega. Solo Python estándar."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import json,re
ROOT=Path(__file__).resolve().parents[1]
class Parser(HTMLParser):
    def __init__(self):super().__init__();self.nodes=[]
    def handle_starttag(self,tag,attrs):self.nodes.append((tag,dict(attrs)))
def parse(path):
    parser=Parser();parser.feed(path.read_text(encoding='utf-8'));return parser
errors=[]
placeholders={'assets/vendor/leaflet/images/index.html','scripts/index.html','spots/index.html'}
pages=[p for p in ROOT.rglob('*.html') if 'legacy' not in p.relative_to(ROOT).parts and not (p.relative_to(ROOT).as_posix() in placeholders and p.stat().st_size<=1)]
cache={p.resolve():parse(p) for p in pages}
for page in pages:
    nodes=cache[page.resolve()].nodes
    ids=[a['id'] for _,a in nodes if 'id' in a]
    if len(ids)!=len(set(ids)):errors.append(f'{page.name}: ID repetido')
    if sum(t=='h1' for t,a in nodes)!=1:errors.append(f'{page.name}: debe tener un h1')
    for tag,attrs in nodes:
        for key in ['href','src']:
            value=attrs.get(key,'')
            if not value or value.startswith(('http:','https:','data:','mailto:','tel:')):continue
            url=urlsplit(value);path=unquote(url.path)
            target=(page.parent/path).resolve() if path else page.resolve()
            if path and not target.is_file():errors.append(f'{page.relative_to(ROOT)}: falta {value}')
            if url.fragment and target in cache and not any(a.get('id')==url.fragment for _,a in cache[target].nodes):errors.append(f'{page.relative_to(ROOT)}: falta ancla {value}')
        if tag=='img' and 'alt' not in attrs:errors.append(f'{page.name}: imagen sin atributo alt')
for css in ROOT.rglob('*.css'):
    if 'legacy' in css.relative_to(ROOT).parts:continue
    for value in re.findall(r'url\([\'\"]?([^\)\'\"]+)',css.read_text()):
        if value.startswith(('http:','https:','data:','#')):continue
        if not (css.parent/value.split('?')[0]).is_file():errors.append(f'{css.relative_to(ROOT)}: falta {value}')
data=json.loads((ROOT/'data/content.json').read_text())
for key in ['islands','sports','spots','events']:
    items=data[key]
    if len({i['id'] for i in items})!=len(items):errors.append(f'IDs repetidos en {key}')
for spot in data['spots']:
    if spot['island'] not in {i['id'] for i in data['islands']}:errors.append(f'Isla desconocida en {spot["id"]}')
    if not set(spot['sports']).issubset({i['id'] for i in data['sports']}):errors.append(f'Modalidad desconocida en {spot["id"]}')
slugs=['visitar-la-isla','spots-y-playas','ultimas-noticias','proximos-eventos','naturaleza']
for island in data['islands']:
    iid=island['id']
    home=ROOT/'islas'/f'{iid}.html'
    nodes=parse(home).nodes
    tiles=[a for t,a in nodes if t=='a' and 'island-portal-tile' in a.get('class','').split()]
    if len(tiles)!=5:errors.append(f'{iid}: portada sin cinco tarjetas')
    if any('destination-chapter' in a.get('class','').split() for t,a in nodes):errors.append(f'{iid}: capítulos antiguos en portada')
    for slug in slugs:
        sub=ROOT/'islas'/iid/f'{slug}.html'
        if not sub.is_file():errors.append(f'{iid}: falta {slug}');continue
        if not any(a.get('href')==f'../islas/{iid}/{slug}.html' for a in tiles):errors.append(f'{iid}: falta enlace {slug}')
        if not any(a.get('href')==f'../../islas/{iid}.html' for t,a in parse(sub).nodes if t=='a'):errors.append(f'{iid}/{slug}: sin enlace de regreso')
# Las guías de lugares se excluyen entre sí y cada recurso tiene un crédito en el footer.
guides=json.loads((ROOT/'data/island-guides.json').read_text())
photos=json.loads((ROOT/'data/place-photos.json').read_text())
for iid,g in guides.items():
    names=[p[0] for p in g['places']]
    if len(set(names))!=len(names):errors.append(f'{iid}: lugares repetidos')
    seen=set()
    for slug in ['visitar-la-isla','spots-y-playas','naturaleza']:
        nodes=parse(ROOT/'islas'/iid/f'{slug}.html').nodes
        for t,a in nodes:
            if 'data-place-key' not in a:continue
            key=a['data-place-key']
            if key in seen:errors.append(f'{iid}: lugar repetido entre categorías: {key}')
            seen.add(key)
            if key not in photos[iid]:errors.append(f'{iid}: fotografía ausente {key}')
    if seen!=set(names):errors.append(f'{iid}: lugares no distribuidos correctamente')
for p in pages:
    if 'Todos los créditos fotográficos' not in p.read_text():errors.append(f'{p.name}: falta enlace de créditos en footer')
forecast_ids=[x['id'] for x in data['spots']+data['forecastLocations']]
if len(forecast_ids)!=len(set(forecast_ids)):errors.append('IDs duplicados en previsión')
for e in data['events']:
    if e.get('kind') in ('waiting','provisional','watch') and e['start']:errors.append(f'{e["id"]}: no convertir espera en fecha confirmada')
    if e['start'] and (not e['end'] or e['end']<e['start']):errors.append(f'{e["id"]}: fechas inválidas')
covers=json.loads((ROOT/'data/editorial-covers.json').read_text())
news=json.loads((ROOT/'data/island-news.json').read_text())
auto_path=ROOT/'data/official-news-auto.json'
auto=json.loads(auto_path.read_text()) if auto_path.exists() else []
manual_urls={n['url'].rstrip('/') for n in news}
news += [n for n in auto if n['url'].rstrip('/') not in manual_urls]
from hashlib import sha256
if set(covers['events'])!={x['id'] for x in data['events']}:errors.append('Faltan portadas de eventos')
if set(covers['news'])!={sha256((n['url']+'\n'+n['title']).encode()).hexdigest()[:16] for n in news if not n.get('automatic')}:errors.append('Faltan portadas de noticias')
for group in covers.values():
    for item in group.values():
        if not (ROOT/'assets/img'/item['fallback']).is_file():errors.append('Falta guía local')
        if item.get('preview') and not item['preview']['image'].startswith('https://'):errors.append('Vista previa no segura')
for n in news:
    if n.get('eventId') and n['eventId'] not in {e['id'] for e in data['events']}:errors.append('Noticia con evento inexistente')
    if n.get('verification')=='official' or n.get('automatic'):
        from datetime import date
        try:
            reviewed=date.fromisoformat(n['reviewed'])
            if n.get('date') and date.fromisoformat(n['date'])>reviewed:
                errors.append(f'{n["title"]}: publicación posterior a la comprobación')
        except (ValueError,KeyError):errors.append(f'{n["title"]}: comprobación sin fecha válida')
        if not n.get('publisher') or not n.get('eventDateLabel') or not n['url'].startswith('https://'):
            errors.append(f'{n["title"]}: faltan fuente, fecha del evento o enlace seguro')
    if n.get('superseded') and not n['superseded'].startswith('https://'):
        errors.append(f'{n["title"]}: enlace de actualización inválido')
news_nodes=parse(ROOT/'blog.html').nodes
for required in ('news-filters','news-results','news-search','news-island','news-sport','news-count','news-empty'):
    if not any(a.get('id')==required for _,a in news_nodes):errors.append(f'Noticias: falta {required}')
if len([1 for t,a in news_nodes if t=='article' and 'data-news-island' in a])!=len(news):
    errors.append('Noticias: publicaciones incompletas en HTML')
# Mapa de playas independiente, sin eliminar los spots ni sus filtros.
spot_nodes=parse(ROOT/'spots.html').nodes
beach_frames=[a for tag,a in spot_nodes if tag=='iframe' and a.get('src','').startswith('https://www.google.com/maps/d/embed?')]
if len(beach_frames)!=1 or 'mid=1CzK9hGZ8UoMrjaT1syi_Wbpm0ESUG_A' not in beach_frames[0].get('src',''):errors.append('Mapa de playas ausente o incorrecto')
elif not beach_frames[0].get('title') or beach_frames[0].get('loading')!='lazy':errors.append('Mapa de playas sin accesibilidad o carga diferida')
if not any(a.get('id')=='mapa-playas' for _,a in spot_nodes) or not any('data-directory-form' in a for _,a in spot_nodes):errors.append('Falta el mapa de playas o filtros unificados')
registry=json.loads((ROOT/'data/official-coastal-catalog.json').read_text())['entries']
for path,rows in [('spots.html',registry)]+[(f'islas/{i["id"]}/spots-y-playas.html',[r for r in registry if r[3]==i['id']]) for i in data['islands']]:
    nodes=parse(ROOT/path).nodes
    ids={a.get('id') for _,a in nodes}
    if any('dge-'+r[0] not in ids for r in rows):errors.append(path+': registro oficial incompleto')
    if not any('data-directory-form' in a for _,a in nodes):errors.append(path+': buscador ausente')
if any(a.get('id') in ('mapa-spots','spot-map') or 'vendor/leaflet/' in a.get('src','') or 'vendor/leaflet/' in a.get('href','') for tag,a in spot_nodes):errors.append('El mapa anterior no se ha retirado')
# La selección editorial es un subconjunto del catálogo, sin afirmar que se verificó la publicación en Instagram.
priorities=[e for e in data['events'] if e.get('editorialPriority')]
if len({e['editorialPriority'] for e in priorities})!=len(priorities):errors.append('Prioridad editorial repetida')
home=parse(ROOT/'index.html').nodes
featured=[a for tag,a in home if tag=='article' and a.get('data-event-priority','0')!='0']
if not featured:errors.append('Falta selección editorial en portada')
for e in priorities:
    if 'Seguimiento de Surf Islas Canarias' not in (ROOT/'eventos'/f'{e["id"]}.html').read_text():errors.append(f'{e["id"]}: falta seguimiento editorial')
# Fotografía vinculada a la publicación original, sin SVG sustitutivo ni imagen de otra noticia.
news_photos=json.loads((ROOT/'data/news-photographs.json').read_text())
for path in ('blog.html','islas/gran-canaria/ultimas-noticias.html','articulos/fronton-king-2026.html'):
    nodes=parse(ROOT/path).nodes
    imgs=[a for tag,a in nodes if tag=='img']
    if not any(a.get('src')==news_photos['fronton']['image'] for a in imgs):errors.append(f'{path}: falta imagen del artículo oficial del Frontón King')
    if any(a.get('src','').endswith('/gran-canaria.webp') or a.get('data-cover-fallback') for a in imgs):errors.append(f'{path}: imagen genérica o sustitución gráfica en noticias')
for key,p in news_photos['approved'].items():
    if key not in covers['news'] or p!=covers['news'][key].get('preview'):errors.append('Fotografía de noticia sin vista previa documentada: '+key)
coast=json.loads((ROOT/'data/coastal-directory.json').read_text())['entries']
coast_nodes=parse(ROOT/'litoral.html').nodes
actual=[a for t,a in coast_nodes if t=='article' and a.get('data-coast-island')]
if len(actual)!=len(coast) or {a['id'] for a in actual}!={c['id'] for c in coast}:errors.append('Directorio litoral incompleto')
if len({c['id'] for c in coast})!=len(coast):errors.append('IDs litorales repetidos')
if {c['island'] for c in coast}!={i['id'] for i in data['islands']}:errors.append('Falta una isla del litoral')
for c in coast:
    if not c.get('kind') or not c.get('description'):errors.append('Lugar sin clasificación: '+c['id'])
    if any(sid not in {s['id'] for s in data['spots'] if s['island']==c['island']} for sid in c['spots']):errors.append('Ficha deportiva de otra isla: '+c['id'])
    p=photos[c['island']].get(c.get('photoKey')) if c.get('photoKey') else c.get('photo')
    if not p or not p.get('author') or not p.get('licenseUrl') or not p.get('source','').startswith('https://'):errors.append('Foto sin autor, licencia o fuente: '+c['id'])
    if p and p.get('remote') and not p['source'].startswith('https://commons.wikimedia.org/wiki/File:'):errors.append('Archivo nuevo sin fuente Commons: '+c['id'])
if {a['id'] for a in actual}!={a.get('id') for t,a in spot_nodes if t=='article' and a.get('data-coast-island')}:errors.append('La ruta antigua y el directorio principal no coinciden')
if errors:
    print('\n'.join(errors));raise SystemExit(1)
print(f'OK: {len(pages)} páginas; rutas, anclas, recursos e integridad del contenido comprobados.')
