# Auditoría técnica — 30/11/2026

Cambios propuestos en rama independiente, sin despliegue ni fusión:
- Alineación de canonical, Open Graph, JSON-LD, sitemap y robots con el CNAME www existente.
- Alias de islas conservados para enlaces antiguos y excluidos del sitemap.
- Formulario deshabilitado hasta que JavaScript instala el manejador local.
- Alternativa de ficha cuando no carga Leaflet; navegación de 404 anidadas.
- Evento de octubre marcado como archivo, sin inventar resultados.
- Validador excluye tres placeholders vacíos conocidos; .nojekyll explícito.

## Pendiente antes de fusionar
- Verificar GitHub Pages, origen DNS, redirecciones y TLS en Cloudflare. El host www es una propuesta coherente con el CNAME actual, no una confirmación del origen.
- Ejecutar python scripts/build.py, python scripts/validate.py, node --check assets/js/app.js, node --check assets/js/content.js y git diff --exit-code; comprobar que la regeneración no cambia archivos.
- Probar formulario sin JS, mapa sin Leaflet, previsión sin red, rutas 404 y navegación móvil/teclado; Lighthouse y cabeceras HTTP.
- Optimizar imágenes tras comparación visual, revisar licencias y privacidad, actualizar calendario con fuentes oficiales y confirmar visibilidad del proyecto LWF2027.
- El contenido de legacy sigue siendo público si se publica desde la raíz; robots.txt no es un control de acceso.
