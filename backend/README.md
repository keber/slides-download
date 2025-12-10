Backend para conversión SVG -> PDF y compresión con Ghostscript

Requisitos:
- Docker instalado en el VPS (recomendado)
- Si no usa Docker: Python 3.12, pip y Ghostscript instalado

Construir con Docker:

```bash
docker build -t slides-convert:latest .
docker run -p 5000:5000 --rm slides-convert:latest
```

Endpoint:
- POST /convert
  - JSON body { "slides": ["<svg...>", ...], "filename": "out.pdf" }
  - Responds with application/pdf as attachment

Notas:
- Para VPS con 1GB RAM, limitar concurrencia y número de slides por trabajo.
- Se recomienda configurar un proxy/https (nginx) y añadir autenticación si es público.
