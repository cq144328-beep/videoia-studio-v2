# VideoIA Studio

Backend inicial para crear videos MP4 de diapositivas con texto a partir de una idea.

## Ejecutar localmente

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

Abre `/docs` para probar `POST /api/generate`.

## Despliegue

Este repositorio incluye `render.yaml` para Render. El plan gratuito tiene límites; los archivos generados en el disco local pueden perderse al reiniciar el servicio.

**Nota:** esta versión genera escenas de texto en MP4; todavía no integra un modelo generativo de video ni narración de voz.