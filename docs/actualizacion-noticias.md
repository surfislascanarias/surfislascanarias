# Actualización editorial de noticias

La web se publica desde `surfislascanarias/surfislascanarias`, rama `main`, mediante el workflow `static.yml`. El workflow genera y valida el HTML antes del despliegue. El dominio principal usa también Cloudflare: incluir en cada publicación el HTML y los assets generados en la raíz y comprobar los checks de Cloudflare Pages y Workers Builds, además de GitHub Pages. Los datos se mantienen en `data/island-news.json` y `data/content.json`; no publicar editando solamente el HTML generado.

## Cobertura y comprobación

Revisar las ocho islas: Gran Canaria, Tenerife, Lanzarote, Fuerteventura, La Palma, La Gomera, El Hierro y La Graciosa. Cubrir surf, bodyboard, longboard, SUP, parasurfing, windsurf, kitesurf, wingfoil y disciplinas afines. Buscar también convocatorias, inscripciones, jornadas, clubes, cantera y comunidad, además de resultados.

Abrir y leer cada fuente antes de publicar: federaciones FCS, FESURF, ESF e ISA; WSL, IBC, PWA, GKA y GWA; organizadores, clubes e instituciones responsables. Una noticia de prensa puede servir para localizar el anuncio, pero los resultados y fechas se comprueban en el organizador o la federación. Un extracto de buscador no basta. Instagram se usa si la publicación original oficial es accesible; no asumir su contenido si no se puede leer.

No inventar noticias para completar una isla sin novedades verificadas. No convertir una búsqueda sin resultados en ausencia de actividad. No presentar inscripciones cerradas como abiertas ni fechas TBC o ventanas de espera como competición confirmada. Si dos fuentes oficiales discrepan, explicar la discrepancia y conservar el estado provisional hasta aclararla. No adoptar posiciones en conflictos entre entidades.

## Registro de cada novedad

- `island`, `title`, `text`, `url`, `publisher` y `type`: resumen propio breve con enlace directo al comunicado original.
- `date`: fecha real de publicación, `AAAA-MM-DD`; usar `null` si no consta. Nunca sustituirla por la fecha de consulta.
- `eventDateLabel`: fecha de la prueba, ventana, temporada o periodo de espera. Separar evento y publicación.
- `reviewed`: día de lectura efectiva de la fuente en Atlantic/Canary. `verification: "official"` solo tras esa lectura.
- `sports`: IDs de modalidades existentes en `data/content.json`. Para noticias sobre deportistas de otra isla, la isla principal indica la sede del evento; explicar la vinculación local en el texto.
- `eventId`: ficha asociada, si existe. Corregir también su estado, resultados y fechas en `content.json` cuando una convocatoria termine.
- `superseded`: enlace al resultado o modificación oficial posterior para conservar una convocatoria anterior como archivo.

No duplicar una noticia por aparecer en varias fuentes. Las novedades se ordenan por fecha de publicación; las que no tienen fecha aparecen al final. Las fechas de revisión son por noticia, no un sello global de comprobación de todo el archivo.

## Imágenes y publicación

Conservar las portadas ya revisadas. Para noticias nuevas, crear su guía editorial local y la entrada correspondiente en `data/editorial-covers.json`, o ejecutar `scripts/build-editorial-covers.py` y revisar el cambio completo antes de publicarlo. No usar una fotografía de otro lugar o evento. Las guías son material editorial de Surf Islas Canarias, no carteles oficiales.

Antes de actualizar `main`, ejecutar `python scripts/build.py`, `python scripts/validate.py`, `node --check assets/js/app.js` y `node --check assets/js/content.js`. Revisar cambios, filtros y fechas. La generación debe ser reproducible. Publicar mediante un commit que conserve los cambios ajenos y comprobar el resultado del workflow y la web pública. Si falla, informar de lo que quedó preparado o publicado sin afirmar éxito.

## Incorporación del 16 de diciembre de 2026

Se incorporaron siete publicaciones originales comprobadas: resultados de LPA Surf City, clasificación final de las Ligas PRO, Las Conchas, Eurokids, Punta Blanca Surf, Punta Blanca Bodyboard y primeros participantes del Quemao Class. Se revisó la distinción entre el calendario GWA 2027 y la parada de Gran Canaria aún marcada TBC. Los registros anteriores conservan sus fuentes sin atribuirles una nueva fecha de comprobación.

En la comprobación final del 16 de diciembre, el listado GWA también marca Fuerteventura como TBC: ambas paradas canarias quedan provisionales. Se corrigió asimismo la isla de los Juegos Escolares de Playa Blanca de junio: la crónica sitúa la entrega de premios en Puerto del Rosario, Fuerteventura.
