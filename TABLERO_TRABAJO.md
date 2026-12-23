# Tablero de trabajo — sies-portal

Quién hace qué y en qué estado está. Lo actualiza **quien trabaja la fila**, en el momento en que cambia el estado.
Especificación y bitácora detallada: `odd/tasks/sies-portal.md`.

**Estados:** `por asignar` · `por iniciar` · `en curso` · `bloqueado` · `en revisión` · `hecho`
**Responsables:** Claude (Claude Code) · Hermes · Sebastián

| ID | Tarea | Responsable | Estado | Última actualización | Entregable / evidencia |
|---|---|---|---|---|---|
| T0 | Andamiaje, catálogo de fuentes, CLI `fuentes` | Claude | hecho | 2026-12-20 | commit `4599dfa`, 3 tests |
| H0 | Catastro de bases descargables de mifuturo.cl | Hermes | hecho | 2026-12-20 | `docs/catastro_bases_de_datos_sies.md` y `.csv` (101 archivos) |
| T1 | Descarga con sha256 y lectura de matrícula 2007–2026 | Claude | hecho | 2026-12-20 | `sies-pipeline descargar/procesar matricula`; 280.160 filas 2007–2026; control 2026 = 1.497.548; 14 tests |
| T1b | Endurecer T1 según la revisión: CSV viejo, descarga vacía, manifiesto corrupto, test del RAR | Claude | hecho | 2026-12-20 | revisión gentle-ai aprobada; 8 tests nuevos (21 en total) |
| H1 | Ubicar la fuente de retención de 1er año (URL y columnas, sin descargar bases pesadas) | Hermes | hecho | 2026-12-20 | `docs/fuente_retencion.md`; XLSX 2026 cohortes 2007–2025 por IES, cruce 105/105 por código (revisado por Claude) |
| T2 | Tabla maestra de instituciones (clave IES) | Claude | hecho | 2026-12-20 | `outputs/instituciones.parquet`: 217 IES, 116 vigentes; suma vigentes = matrícula 2026 (1.497.548); 28 tests |
| H2 | Estructura de las bases de T3 (oferta, personal académico, titulados): hojas, encabezados, codificación, clave de institución, filas por año | Hermes | hecho | 2026-12-20 | `docs/estructura_fuentes_t3.md` (hojas, encabezados, 69/65/61/42 columnas, filas por año, cruce de códigos con matrícula) (revisado por Claude: códigos con cambio de nombre confirmados; la matrícula muestra solo el nombre vigente) |
| T2c | Tabla de grupos para comparar (tipo, CRUCH, estatal/privada, G9, católicas) | Claude | hecho | 2026-12-21 | `config/grupos.toml` + `outputs/grupos.parquet` (tipo, cruch, propiedad, red); `procesar grupos` |
| H3 | Listas curadas de G9 y de universidades católicas, con fuente y código SIES | Hermes | hecho | 2026-12-21 | `docs/grupos_g9_catolicas.md`; revisado por Claude (14 códigos y redg9.cl OK); Sebastián eligió católicas = solo las 6 de la Iglesia |
| T3 | Oferta, personal académico, titulados y retención | Claude (3 lectores en paralelo + retención) | hecho | 2026-12-21 | `procesar oferta|personal_academico|titulados|retencion` → data/interim; oferta 396.003, titulados 234.074, personal 2×2.820, retención 4.085 filas |
| T4a | Agregados: matrícula por grupo, brecha de género y región de sede + notebook | Claude | hecho | 2026-12-21 | notebook 01 + `outputs/exploracion/*.csv` (71def29) |
| T4b | Auditoría de calidad: faltantes, sumas que no cuadran, quiebres de serie | Claude (ayudante) | hecho | 2026-12-21 | `outputs/exploracion/calidad.csv` (76a00f7) |
| H4 | Cifras oficiales publicadas por SIES (matrícula, titulados, personal, retención) para contrastar | Hermes | hecho | 2026-12-21 | `docs/contraste_cifras_oficiales.md` |
| T4c | Informe de hallazgos que fija los indicadores de las fases 3–5 | Claude | hecho | 2026-12-21 | `docs/informe_exploracion.md` |
| T5a | Tablas por institución en outputs/ para el tablero | Claude | hecho | 2026-12-21 | `procesar tablero` (8f3f27e) |
| T5b | Tablero: Ficha, Comparador, Explorador | Claude | hecho | 2026-12-21 | Inicio, Ficha, Comparador, Explorador (2ff1570, fb16d88, 8ad1aae) |
| T5c | Página Grafo rescatada de sies-dashboard | Claude | hecho | 2026-12-21 | Grafo sin chat ni diagnóstico (b546195) |
| T6 | Indicadores derivados, pares y conglomerados | Claude | hecho | 2026-12-23 | `procesar indicadores`, página Pares, `docs/indicadores_pares.md` |
| T7 | Pronóstico con backtesting | Claude | hecho | 2026-12-23 | `procesar pronostico`, página Pronóstico, `docs/pronostico.md` |
| S1 | Confirmar que la API key de OpenCode de `sies-dashboard` está revocada | Sebastián | hecho | 2026-12-21 | revocada según Sebastián; línea quitada en `sies-dashboard` rama `fix/remove-hardcoded-api-key` (commit 36b48c3, sin push) |

## Bitácora de cambios

- 2026-12-20 — Se crea el tablero. T1 queda para Claude y H1 para Hermes, según el reparto propuesto.
- 2026-12-20 — T1 hecho (Claude): matrícula 2007–2026 descargada con sha256 y leída a `data/interim/matricula.parquet`.
- 2026-12-20 — H1 en revisión: informe en `docs/fuente_retencion.md` (retención 1er año en Informes Anuales, XLSX 2026 cohortes 2007–2025 por institución; cruce por código con matrícula verificado).
- 2026-12-20 — H1 revisado por Claude (URL principal responde 206, XLSX): hecho. Retención entra a T3.
- 2026-12-20 — T1 revisado (gentle-ai: aprobado) y T1b hecho (Claude): se corrigieron el CSV viejo, la descarga vacía o truncada y el manifiesto corrupto.
- 2026-12-20 — T1b revisado (gentle-ai: aprobado). Queda una observación: el control de Content-Length puede rechazar una descarga comprimida (gzip) que llegó completa.
- 2026-12-20 — T2 hecho (Claude): tabla maestra de instituciones en `outputs/instituciones.parquet`.
- 2026-12-20 — H2 en revisión: `docs/estructura_fuentes_t3.md` (descarga de las 3 bases a carpeta temporal; hojas, encabezados, columnas literales, filas por año, formatos numéricos, rarezas y cruce de códigos de institución con `data/interim/matricula.parquet` verificado).
- 2026-12-21 — H2 aceptado. Revisión de gzip+T2 aprobada tras corregir `--salidas` ignorado en `procesar matricula`. S1 cerrado: clave fuera del código de sies-dashboard.
- 2026-12-21 — Nuevo requisito S7 (comparar por grupos, brecha de género y regiones): se abren T2c (Claude) y H3 (Hermes).
- 2026-12-21 — H3 en revisión: `docs/grupos_g9_catolicas.md` (G9 según redg9.cl, 9; católicas según Conferencia Episcopal + estatutos/sitios, 11 separadas en criterio (a) pontificias/canónicamente erigidas y (b) inspiración católica o congregación; USS marcada como dudosa; 6 de las 9 del G9 son católicas).
- 2026-12-21 — H3 aceptado y T2c hecho: grupos G9 (9) y Católicas (6, criterio Iglesia) en `config/grupos.toml`. Retención (parte de T3) lista.
- 2026-12-21 — T3 hecho (Claude): las 5 bases SIES se leen y quedan en `data/interim`. Fase 1 (datos) lista para explorar (T4).
- 2026-12-21 — H4 hecho (Hermes): `docs/contraste_cifras_oficiales.md` contrasta matrícula, titulados, personal académico y retención con los informes SIES 2026; los cinco valores de control coinciden.

- 2026-12-21 — T4 hecho (Claude + ayudante + Hermes): agregados, auditoría de calidad, contraste oficial e informe. Próximo: T5 tablero.

- 2026-12-21 — T5 hecho (Claude + 3 ayudantes): tablero completo, se abre con `uv run streamlit run src/sies_portal/tablero/app.py`.

- 2026-12-23 — T6 hecho (Claude): indicadores por institución, 8 pares por perfil y conglomerados; página Pares en el tablero.
- 2026-12-23 — Auditoría UX/UI corregida (Claude): institución elegida en todas las páginas, Inicio y Grafo rehechos.
- 2026-12-23 — T7 hecho (Claude): matrícula de primer año 2027–2029 por grupo y modalidad, con backtesting e intervalos.
