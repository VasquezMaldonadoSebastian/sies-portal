# SIES-Portal

**¿Cómo se comparan las universidades chilenas en matrícula, oferta, cuerpo académico y resultados, y hacia dónde van?**

Proyecto de ciencia de datos sobre las bases abiertas del Servicio de Información de Educación Superior
(SIES / [MiFuturo](https://www.mifuturo.cl)). Avanza por fases, y cada una deja un producto usable antes de la
siguiente:

| Fase | Producto | Estado |
|---|---|---|
| 1. Datos | Pipeline reproducible: descarga, limpieza y unión por institución × año → `outputs/` | hecho |
| 2. Exploración | Notebooks de análisis exploratorio y calidad de datos | hecho |
| 3. Tablero | Streamlit: Inicio, Ficha por institución, Comparador (instituciones, grupos, regiones), Pares, Pronóstico, Explorador y Grafo | hecho |
| 4. Indicadores | Retención, titulados por matrícula, estudiantes por JCE, pares y conglomerados ([detalle](docs/indicadores_pares.md)) | hecho |
| 5. Pronóstico | Matrícula de primer año a 3 años por grupo y modalidad, con validación temporal e intervalos ([detalle y límites](docs/pronostico.md)) | hecho |

El detalle de cada fase está en [`docs/00_plan.md`](docs/00_plan.md).

## Estructura

```
config/fuentes.toml        catálogo de fuentes oficiales (URL, formato, años, fecha de publicación)
src/sies_portal/pipeline/  ingesta, limpieza y publicación
src/sies_portal/tablero/   aplicación Streamlit (solo lee outputs/)
data/raw, data/interim     datos crudos e intermedios (no se versionan; los regenera el pipeline)
outputs/                   datos curados que consume el tablero (único contrato entre capas)
notebooks/                 análisis exploratorio
docs/                      plan, diccionario de datos y decisiones
tests/                     pruebas de reglas del pipeline
```

## Uso

Requiere [uv](https://docs.astral.sh/uv/) y `bsdtar` (libarchive) para abrir el RAR que publica SIES; en Windows ya viene como `tar.exe`.

```bash
uv sync                                       # dependencias
uv run sies-pipeline fuentes                  # lista las fuentes configuradas
uv run sies-pipeline descargar matricula      # baja a data/raw con manifiesto sha256 (no repite si está intacto)
uv run sies-pipeline procesar matricula       # extrae ZIP/RAR y escribe data/interim/matricula.parquet
uv run sies-pipeline procesar instituciones   # tabla maestra de IES (una fila por código) en outputs/
uv run sies-pipeline procesar grupos          # grupos para comparar (tipo, CRUCH, propiedad, G9, católicas)
uv run sies-pipeline procesar oferta          # también personal_academico, titulados, retencion -> data/interim
uv run sies-pipeline procesar tablero         # tablas por institución que lee el tablero -> outputs/*_ies.parquet
uv run sies-pipeline procesar indicadores     # indicadores, pares y conglomerados (después de tablero) -> outputs/
uv run sies-pipeline procesar pronostico      # pronóstico y backtest (después de tablero) -> outputs/
uv run pytest -m lento                        # pruebas sobre las bases reales grandes (oferta ~7 min, titulados ~2,5)
uv run pytest                                 # pruebas
uv run streamlit run src/sies_portal/tablero/app.py   # tablero en http://localhost:8501 (solo local)
```

## Fuentes

Datos abiertos de la Subsecretaría de Educación Superior (SIES), publicados en mifuturo.cl. Este proyecto no es
un producto oficial del Ministerio de Educación.

## Dedicatoria

Dedicado al equipo DGOB de la Universidad Católica de Temuco, con cariño y gratitud.

![Dibujo en pizarra del equipo DGOB](src/sies_portal/tablero/dgob.jpg)
