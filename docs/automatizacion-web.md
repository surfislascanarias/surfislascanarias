# SEO, rendimiento y automatización

El flujo de Pages construye HTML estático para Google, valida rutas y optimiza imágenes. Se comprueba que www.surfislascanarias.com sirve el commit desplegado. Cada hora, a los 17 minutos UTC, se consultan RSS/API de fuentes oficiales; solo pasan titulares con fecha explícita, deporte e isla inequívocos y enlace HTML del mismo editor. La cobertura depende de las fuentes disponibles. No se fabrican resultados ni fechas de eventos; los titulares automáticos se distinguen de la revisión manual. Si todos los servicios fallan, se conserva lo existente. Las novedades se guardan en data/official-news-auto.json y se despliegan únicamente cuando hay cambios.

## Secretos de Actions
- CLOUDFLARE_API_TOKEN: token limitado a la zona surfislascanarias.com con permiso Cache Purge.
- CLOUDFLARE_ZONE_ID: identificador de la zona.
- PAGESPEED_API_KEY (opcional): clave de la API de PageSpeed Insights de Google, con restricciones de API.

No introducir credenciales en el código o en el chat. La purga solo afecta a URLs HTML del dominio www; no modifica DNS, reglas ni configuración TLS. El informe móvil queda en el resumen de cada ejecución de despliegue. Los datos de campo de Search Console requieren tiempo y visitas reales.
