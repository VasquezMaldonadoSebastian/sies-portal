# Plan del proyecto SIES-Portal

Creado el 2026-12-20. Proyecto nuevo, solo con datos SIES. Reemplaza la línea de `sies-dashboard`, que queda
archivado: su chat queda deshabilitado y de él solo se rescata el grafo de conocimiento (`grafo_sies.json`).
El molde de arquitectura es `anid-portal`: el pipeline publica en `outputs/` y el tablero solo lee de ahí.

## Principios

- **Una capa no salta a la otra.** El tablero nunca descarga ni transforma; el pipeline nunca dibuja.
- **Reproducible.** Cada corte se identifica por la fecha de publicación SIES y el sha256 de cada archivo.
- **Reglas como código.** Toda homologación (nombres de institución, códigos, áreas) es código versionado y testeado.
- **Cifras de control.** Cada tabla curada se cuadra contra totales publicados por SIES antes de usarse.

## Fases

### 1. Datos
- Descarga de las bases (matrícula, oferta, personal académico; ubicar titulados y retención) con su sha256.
- Lectura y normalización de columnas entre años (SIES cambia nombres y formatos).
- Clave única de institución (código IES SIES) y tabla maestra de instituciones con tipo, acreditación y región.
- Publicación en `outputs/` como parquet por tema + `_meta.json` con el corte.
- Diccionario de datos en `docs/01_diccionario.md`.

### 2. Exploración
- Notebooks con tendencias nacionales y por tipo de institución, calidad de datos (faltantes, quiebres de serie).
- Informe corto de hallazgos que fija qué indicadores sostienen las fases 3–5.

### 3. Tablero comparativo
- **Ficha** de una universidad: cifras clave con su variación y capítulos de evolución.
- **Comparador**: dos o más universidades lado a lado en los mismos indicadores.
- **Explorador**: filtros combinables y tablas descargables.
- **Grafo**: el grafo de conocimiento de informes SIES, rescatado de `sies-dashboard`.
- Sin página de diagnóstico ni chat.

### 4. Indicadores y pares
- Indicadores derivados: retención de primer año, titulación oportuna, estudiantes por jornada completa equivalente.
- Conglomerados de universidades comparables (clustering) para comparar contra pares.

### 5. Pronóstico
- Objetivo a definir al cerrar la fase 4 (candidatos: matrícula total y de primer año, retención).
- Línea base ingenua → modelos de series de tiempo → gradient boosting con variables de la institución.
- Validación temporal (backtesting con ventanas que avanzan), métricas MAE/MAPE e intervalos de predicción.
- Página de Pronóstico en el tablero.
