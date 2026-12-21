# Fuente de retención de 1er año — mifuturo.cl (SIES, MINEDUC)

Verificado el 20-12-2026. Solo lectura: encabezados HTTP (rango `0-0` / GET) y
lectura de los XLSX (todos < 0,4 MB). Sin cambios en código ni configuración.

## Dónde está

La retención de 1er año **no** está en el menú «Bases de datos» (Matrícula,
Titulación, Personal Académico, Oferta Académica, Buscadores). Está en
**Informes Anuales → Retención primer año**:

- Página índice: https://www.mifuturo.cl/informes-retencion-de-primer-ano/ — HTTP 200
- La página publica, por cada año, un **XLSX con las tablas** y un **PDF con el informe**.
  Hay 13 XLSX (2013–2026) y 12 PDF (2013–2026). Todos verificados con HTTP 206
  (Range) y 200 (GET).

## Fuente principal (recomendada)

**Informe Retención SIES 2026 — cohortes 2007–2025**

- URL: https://www.mifuturo.cl/wp-content/uploads/2026/09/Informe_Retencion_SIES_2026_270702026.xlsx
- HTTP: 200 (GET) / 206 (Range). Formato: XLSX (OOXML).
- Peso: 332.170 bytes (324,4 KB).
- Años que cubre: cohortes **2007 a 2025** (19 columnas de año).
- Nivel: **institución** (CFT, IP y universidades) y también agregados por
  carrera genérica, tipo de institución, sexo, origen secundario, jornada, edad,
  región y acreditación. **No** hay nivel institución × carrera.
- Nota: la tasa de la cohorte 2025 se calcula con la matrícula 2026 (año t+1);
  el informe se publicó en agosto de 2026.

### Hojas del XLSX 2026

| Hoja | Contenido |
|---|---|
| `Indice` | Índice de tablas, notas metodológicas y cita obligatoria |
| `Comparación Tasas` | Retención, persistencia en la institución y persistencia en ES, por tipo de institución (cohortes 2007–2025) |
| `Retención 1er año general` | Por tipo de institución, tipo de carrera, área, jornada, edad, región, acreditación |
| `Retención 1er año Carreras ` | Carreras genéricas (20 CFT, 20 IP, 30 universidades), mayores/menores tasas 2025 y pedagogías |
| `Retención 1er año Sexo` | Por sexo |
| `Retención 1er año Origen Sec.` | Por dependencia/enseñanza del establecimiento de origen |
| `Retención 1er año x IES` | **Por institución**: 7 bloques (CFT, IP, Universidad; y carreras técnicas / profesionales dentro de IP y Universidades) |

### Columnas relevantes (`Retención 1er año x IES`)

La hoja es una matriz «ancha»: una fila por institución y una columna por año de
cohorte. No existe una columna `anio` ni `cohorte`; el año es el nombre de la
columna.

- `Cod. Institución` — entero (p. ej. `1` = UNIVERSIDAD GABRIELA MISTRAL, `111` = IP DUOC UC, `959` = CFT ACADEMIA CHILENA DE YOGA). Es la clave de cruce.
- `Nombre de la institución` — texto en mayúsculas.
- Columnas `2007` … `2025` — **tasa de retención de 1er año de la cohorte de ese año**, como proporción decimal (0–1; p. ej. `0.8809` = 88,1 %). `n/a` cuando no hay dato.

Bloques de la hoja (filas de encabezado): CFT (fila 6), IP (41), Universidad
(68), carreras técnicas - IP (123), carreras profesionales - IP (145), carreras
técnicas - Universidades (172), carreras profesionales - Universidades (194).
Cada bloque trae su propia fila de encabezado `Cod. Institución | Nombre de la
institución | 2007 … 2025` y una nota al pie.

Reglas metodológicas impresas en la propia hoja:
- «Programas regulares desde 4 semestres para Carreras Técnicas, Bachillerato y
  Planes comunes, 6 para Carreras Profesionales sin Licenciatura y 8 para
  Carreras Profesionales con Licenciatura.»
- «Se considera tasa desde 10 casos identificados de la cohorte respectiva» /
  «Considera cohortes desde 10 casos para cada año de referencia. Se informa
  solo si tiene datos de retención de primer año cohorte 2025.»
- Cita obligatoria: «Servicio de Información de Educación Superior (SIES), de
  Mineduc».

Definición (PDF 2026, p. 3–4): estudiantes que ingresan como estudiantes de
primer año a una carrera o programa en el año t y siguen matriculados en la
misma institución como estudiantes de la misma cohorte en el año t+1, sobre el
total de estudiantes de primer año que ingresaron en el año t.

### PDF del informe (contexto y metodología)

- https://www.mifuturo.cl/wp-content/uploads/2026/08/Informe-de-Retención-de-1er-Año-de-Pregrado-2026.pdf
- HTTP 206/200. PDF, 399.788 bytes, 33 páginas, «Cohortes 2021–2025, agosto 2026».

## Retención dentro de los Buscadores (verificado)

### Buscador de Instituciones 2026–2027

- URL: https://www.mifuturo.cl/wp-content/uploads/2026/11/Buscador_Instituciones_2026_2027_SIES.xlsx
- HTTP 200. XLSX, 123.024 bytes. Hoja `Buscador de IES 26-27`, 118 instituciones.
- Clave: `Código institución` (mismos códigos que `Cod. Institución` de la base de retención).
- Columnas de retención:
  - `Retención 1er año (acorde a metodología histórica del buscador)` (108/118 con dato)
  - `Retención 2° año` (77/118 con dato)
  - `Retención 1er año (carreras profesionales y técnicas) Cohorte 2025 (no está en el buscador)` (105/118 con dato)
- Además trae `Matrícula Pregrado 2021` … `Matrícula Pregrado 2026` en la misma fila,
  así que permite cruzar retención y matrícula por código sin otro archivo.

### Buscador de Estadísticas por Carrera 2026–2027

- URL: https://www.mifuturo.cl/wp-content/uploads/2026/11/Buscador_Estadísticas_Carreras_2026_2027_SIES.xlsx
- HTTP 200. XLSX, 178.314 bytes. 255 filas.
- Columnas: `ID`, `Área`, `Tipo de institución`, `Carrera genérica`, `Retención 1er año`, `Retención 2° año` (grupo «Retención (cohorte 2024)»).
- Nivel: **agregado** por área × tipo de institución × carrera genérica. **No** trae código de institución ni institución individual; sirve para contexto, no para cruzar por IES.

## Cruce con la matrícula (verificado con la base 2026)

Se descargó la Base Matrícula 2026 (ZIP 711.431 bytes; contiene un RAR con
`Matricula_2026_WEB_10_07_2026.csv`, 8,9 MB) y se comparó con la hoja
`Retención 1er año x IES` del XLSX 2026:

- La base de matrícula trae `CÓDIGO DE INSTITUCIÓN` (entero) y `NOMBRE INSTITUCIÓN`.
- **105 de 105** instituciones con retención (CFT 31, IP 23, universidades 51) tienen
  código y nombre coincidente en la matrícula 2026 (0 diferencias de nombre).
- La matrícula 2026 tiene 116 códigos: 11 instituciones aparecen en matrícula y no
  en retención (sin dato de retención para la cohorte 2025).
- Conclusión: el cruce por **código de institución** funciona directo; el nombre
  sirve como control de integridad.

## Advertencias

- Para la serie histórica por institución, usar el XLSX 2026 (que ya trae 2007–2025
  por IES). Los XLSX anuales antiguos cambian de estructura: el de 2019 y el de
  2013–2015 usan **nombres** de institución sin código y otras aperturas
  (jornada, región, acreditación, etc.); no son concatenables tal cual.
- La tasa viene como proporción 0–1, no como porcentaje.
- `n/a` es dato suprimido por la regla de «desde 10 casos».
- La página enlaza los archivos de 2025 con `https://mifuturo.cl/...` (sin `www`);
  con `https://www.mifuturo.cl/...` descargan igual (verificado).
- Los bloques «carreras técnicas / profesionales» de la hoja x IES son retención
  por institución **separando tipo de carrera**, no por carrera individual.

## Anexo — XLSX publicados en la página (todos HTTP 206/200)

| Año | Cohorte del informe | Peso (bytes) | URL |
|---|---|---|---|
| 2026 | 2007–2025 (foco 2021–2025) | 332.170 | https://www.mifuturo.cl/wp-content/uploads/2026/09/Informe_Retencion_SIES_2026_270702026.xlsx |
| 2025 | 2007–2024 | 320.197 | https://www.mifuturo.cl/wp-content/uploads/2025/08/Informe_Retencion_SIES_2025.xlsx |
| 2024 | 2007–2023 | 304.204 | https://www.mifuturo.cl/wp-content/uploads/2024/08/Informe_Retencion_SIES_2024.xlsx |
| 2023 | 2007–2022 | 277.866 | https://www.mifuturo.cl/wp-content/uploads/2023/09/Informe_Retencion_SIES_2023.xlsx |
| 2022 | 2007–2021 | 264.896 | https://www.mifuturo.cl/wp-content/uploads/2022/09/Informe_retención_SIES_2022.xlsx |
| 2021 | 2007–2020 | 252.373 | https://www.mifuturo.cl/wp-content/uploads/2021/08/Informe_retención_SIES_2021.xlsx |
| 2020 | 2007–2019 | 237.977 | https://www.mifuturo.cl/wp-content/uploads/2020/11/Informe_retención_SIES_2020.xlsx |
| 2019 | 2009–2018 | 250.269 | https://www.mifuturo.cl/wp-content/uploads/2019/10/Retencion_1er_sies_2019.xlsx |
| 2018 | — | 217.489 | https://www.mifuturo.cl/wp-content/uploads/2019/03/retencion_1er_sies_2018-02102018.xlsx |
| 2017 | — | 215.219 | https://www.mifuturo.cl/wp-content/uploads/2018/SIES/informes_anuales/retencion/retencion_1er_sies_2017.xlsx |
| 2016 | — | 118.713 | https://www.mifuturo.cl/wp-content/uploads/2018/SIES/informes_anuales/retencion/retencion%201er%20ao_sies_2016.xlsx |
| 2014 | 2010–2014 | 125.117 | https://www.mifuturo.cl/wp-content/uploads/2018/SIES/informes_anuales/retencion/informe%20de%20retencin%201%20er%20ao%20de%20las%20cohortes%202010-2014.xlsx |
| 2013 | 2009–2013 | 117.103 | https://www.mifuturo.cl/wp-content/uploads/2018/SIES/informes_anuales/retencion/evolucion%20retencion%20de%20primer%20ao%20cohortes%202009-2013.xlsx |

Las filas con espacios se muestran codificadas (`%20`); el enlace original de la
página los lleva sin codificar y el servidor los resuelve igual.

PDF de cada año (mismo patrón, junto al XLSX): 2026, 2025, 2024, 2023, 2022,
2021, 2020, 2019, 2018, 2017, 2016, y dos de «principales resultados»
2009–2013 / 2010–2014. Tamaños entre 236 KB y 812 KB.
