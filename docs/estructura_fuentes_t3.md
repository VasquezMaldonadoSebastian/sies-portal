# Estructura de las bases de T3 — oferta académica, personal académico y titulados

Verificado el 20-12-2026 por Hermes (encargo H2). Se descargaron las tres bases
desde `www.mifuturo.cl` a una carpeta temporal fuera del repo
(`%LOCALAPPDATA%\hermes\cache\scratch\sies_h2`), se leyeron con
`openpyxl`/`calamine` y se cruzaron por código contra `data/interim/matricula.parquet`
(solo lectura). No se tocó código, configuración ni `data/interim`.

## Resumen operativo

| Base | Archivo descargado | Bytes | SHA-256 | Hojas de datos |
|---|---|---|---|---|
| Oferta académica 2010–2026 | `oferta.xlsx` (URL `.../2026/06/Oferta_Academica_2010_al_2026_SIES_05_06_2026_WEB_E.xlsx`) | 92.069.805 | `94d51a6752b40adb45c8eba65786ee8aad9f6667d15b3d07273a969ec4faed77` | 1 (`in`) |
| Personal académico 2008–2026 | `personal_academico.xlsx` (URL `.../2026/11/PAC_web_2008_2026_SIES_EE.xlsx`) | 2.270.403 | `cd63072f2cea0aa82c3a4cef6bd7c57e73686e690a8a23e9e65122dd11f0634a` | 2 (`BD_Acádemicos_Número`, `BD_Académicos_JCE`) |
| Titulados 2007–2025 | `titulados.xlsx` (URL `.../2026/05/TITULADO_2007-2025_web_27_05_2026_E-1.xlsx`) | 40.884.258 | `6da4c232d4dc753ab1db0a1a5f46ee53f4f4cb2835090b398ed2de7e1fb2b88a` | 1 (`in`) |

Las tres son XLSX reales (no ZIP, no RAR adentro). URLs y tamaños coinciden con
`config/fuentes.toml` y `docs/catastro_bases_de_datos_sies.md`.

| Base | Fila de encabezado | Primer fila de datos | Filas de datos | Columna de año (formato) | Columna código IES | Columna nombre IES |
|---|---|---|---|---|---|---|
| Oferta | 1 | 2 | 396.003 | `Año` → `OFE_2026` … `OFE_2010` | `Código IES` (entero) | `Nombre IES` |
| PAC · Número | 1–3 (3 niveles) | 4 | 2.820 | `Periodo` → `PAC_2026` … `PAC_2008` | `Código institución` (entero) | `Nombre institución` |
| PAC · JCE | 2–4 (fila 1 = nota) | 5 | 2.820 | `Periodo` → `PAC_2026` … `PAC_2008` | `Código institución` (entero) | `Nombre institución` |
| Titulados | 1 | 2 | 234.074 | `AÑO` → `TIT_2025` … `TIT_2007` | `CÓDIGO INSTITUCIÓN` (entero) | `NOMBRE INSTITUCIÓN` |

En las tres bases el año no es un número: es texto con prefijo
(`OFE_AAAA`, `PAC_AAAA`, `TIT_AAAA`). Se extrae con `str[-4:]` o regex `(\d{4})`.
Las hojas están ordenadas por año **descendente** (año más nuevo primero) en
bloques contiguos: oferta 2026→2010 (17 bloques), PAC 2026→2008 (19 bloques),
titulados 2025→2007 (19 bloques).

---

## 1. Oferta académica 2010–2026 (`oferta.xlsx`)

### Hojas

| Hoja | Filas × columnas | Contenido |
|---|---|---|
| `in` | 396.004 × 69 (fila 1 encabezado + 396.003 datos) | Única hoja de datos. No hay hojas de glosario ni notas; el glosario es el PDF aparte del catastro. |

### Columnas (69, en orden; nombres exactos)

1 `Año`, 2 `Código Único`, 3 `Tipo Institución 1`, 4 `Tipo Institución 2`,
5 `Tipo Institución 3`, 6 `Región Sede`, 7 `Provincia Sede`, 8 `Comuna Sede`,
9 `Área del conocimiento`, 10 `Cine-F 97 Área`, 11 `Cine-F 97 Subárea`,
12 `Área Carrera Genérica`, 13 `Cine-F 13 Área`, 14 `Cine-F 13 Subárea`,
15 `Tipo de institución`, 16 `Código IES`, 17 `Nombre IES`, 18 `Código Sede`,
19 `Nombre Sede`, 20 `Código Carrera`, 21 `Nombre Carrera`, 22 `Modalidad`,
23 `Jornada`, 24 `Versión`, 25 `Tipo Carrera`, 26 `Plan Especial`,
27 `Duración Estudios`, 28 `Duración Titulación`, 29 `Duración Total`,
30 `Régimen`, 31 `Duración formal del Régimen`, 32 `Nombre Título`,
33 `Grado Académico`, 34 `Nivel Global`, 35 `Nivel Carrera`, 36 `Demre`,
37 `Año Inicio`, 38 `Acreditación Carrera o Programa`, 39 `Elegibilidad Beca Pedagogía`,
40 `Pedagogía Medicina Odontología, Otro`, 41 `Requisito Ingreso`,
42 `Semestres reconocidos`, 43 `Área Actual o Área Origen del programa`,
44 `Área destino de Administración de Empresas y Derecho`,
45 `Área destino de Agricultura, Silvicultura, Pesca y Veterinaria`,
46 `Área destino de Artes y Humanidades`,
47 `Área destino de Ciencias naturales, matemáticas y estadística`,
48 `Área destino de Ciencias Sociales, Periodismo e Información`,
49 `Área destino de Educación`,
50 `Área destino de Ingeniería, Industria y Construcción`,
51 `Área destino de Salud y Bienestar`, 52 `Área destino de Servicios`,
53 `Área destino de Tecnología de la Información y la Comunicación (TIC)`,
54 `Ponderación Notas`, 55 `Ponderación Ranking Notas`, 56 `Ponderación Lenguaje`,
57 `Ponderación Matemáticas`, 58 `Ponderación Matemáticas 2`,
59 `Ponderación Historia`, 60 `Ponderación Ciencias`, 61 `Ponderación Otros`,
62 `Vacantes Semestre Uno`, 63 `Vacantes Semestre Dos`, 64 `Formato Valor`,
65 `Matrícula Anual`, 66 `Costo Titulación`, 67 `Costo Certificado Diploma`,
68 `Arancel Anual`, 69 `Vigencia`.

### Filas por año

| Año | Filas | Año | Filas | Año | Filas |
|---|---|---|---|---|---|
| 2010 | 17.295 | 2016 | 21.694 | 2022 | 25.568 |
| 2011 | 19.512 | 2017 | 20.823 | 2023 | 27.120 |
| 2012 | 19.678 | 2018 | 22.335 | 2024 | 28.204 |
| 2013 | 20.611 | 2019 | 23.251 | 2025 | 28.946 |
| 2014 | 21.547 | 2020 | 23.730 | 2026 | 29.911 |
| 2015 | 21.466 | 2021 | 24.312 | | |

### Claves y códigos

- `Código Único` = `I{Código IES}S{Código Sede}C{Código Carrera}J{n}V{Versión}`.
  Se verificó el patrón en el 100 % de las 396.003 filas y la coincidencia exacta
  de sus cinco partes con `Código IES`, `Código Sede`, `Código Carrera` y
  `Versión`. `J` codifica `Jornada`: `1`=Diurna, `2`=Vespertina,
  `3`=Semipresencial, `4`=A Distancia, `5`=Otra (coincide 100 %).
- `Código Único` es único **dentro de cada año** (0 duplicados en `Año`+`Código Único`);
  se repite entre años para el mismo programa (64.530 códigos distintos en 396.003 filas).
- `Tipo de institución` es una letra: `A` Universidades Estatales CRUCH,
  `B` Universidades Privadas CRUCH, `C` Universidades Privadas,
  `D` Institutos Profesionales, `E` CFT Privados, `F` FFAA, `G` CFT Estatales.
  Se corresponde uno a uno con `Tipo Institución 1` (`Universidades`,
  `Institutos Profesionales`, `Centros de Formación Técnica`, `FFAA`).

### Formato de los datos

- Números nativos de Excel (formato de celda `General`), punto decimal. Sin
  porcentajes en texto y sin coma decimal en ninguna celda.
- Conductas del tipo `object` (revisar al leer):
  - `Plan Especial`: texto (`NO APLICA` en 367.531 filas) pero con 37 celdas `0`
    entero en 2010.
  - `Nombre Título`: texto, con 10 celdas `0` entero (2010: 7, 2015: 1, 2016: 2).
  - `Matrícula Anual`, `Costo Titulación`, `Costo Certificado Diploma`,
    `Arancel Anual`: mezcla de entero/float nativo y el texto
    `No informado por Institución` (408 filas, todas de `OFE_2022`, todas de
    `Código IES` 16 = UNIVERSIDAD LA REPUBLICA). Hay que coercer con
    `pd.to_numeric(..., errors="coerce")` conservando la marca.
- `Formato Valor`: vacío en 2010–2021; desde 2022 vale `Monto en Pesos`
  (135.528 filas) o `Monto en UF` (4.221). Los montos vienen sin normalizar:
  `Arancel Anual` llega a 42.750.000 en pesos y a 800 en UF. No comparable entre
  formatos sin convertir.
- `Demre`: entero (0–60.250); nulo en parte de 2022–2026 (2022: 13.875/25.568 con
  dato; 2026: 15.996/29.911). En 2010–2021 siempre presente.
- Ponderaciones: 0–100 (algunas hasta 60/40/20 según prueba); la suma de las ocho
  columnas de ponderación es 0 en 349.635 filas, 100 en 29.552, y mayor a 100 en
  el resto (hasta 200; puede haber ponderaciones por etapa). No asumir que suman 100.
- `Año Inicio` = 0 en 51.766 filas (concentradas en 2010–2016); `Duración Estudios`
  = 0 en 31 filas. Son ceros, no nulos.
- Celdas vacías = vacías reales (`None`), no texto ni `"s/i"`.

### Columnas que existen solo en algunos años

El encabezado es único para toda la base (no cambia de nombre entre años), pero
24 de las 69 columnas están completamente vacías en algunos años:

| Columna(s) | Años sin datos |
|---|---|
| `Área Actual o Área Origen del programa` y las 10 columnas `Área destino de …` | 2010–2025 (solo 2026) |
| `Modalidad`, `Acreditación Carrera o Programa`, `Elegibilidad Beca Pedagogía` | 2010 |
| `Régimen`, `Duración formal del Régimen` | 2010–2020 |
| `Pedagogía Medicina Odontología, Otro`, `Requisito Ingreso` | 2010–2016 |
| `Semestres reconocidos` | 2010–2018 |
| `Ponderación Matemáticas 2` | 2010–2022 |
| `Ponderación Ranking Notas` | 2010–2013 |
| `Formato Valor` | 2010–2021 |
| `Costo Titulación` | 2010–2012 |
| `Costo Certificado Diploma` | 2010–2016 |

45 de 69 columnas tienen datos en todos los años.

### Rarezas de oferta

- **Códigos fuera de la matrícula**: 14 códigos son de tipo `F` (FFAA):
  627, 658, 671, 672, 673, 674, 675, 728, 740, 741, 961, 966, 969, 970. No
  existen en `matricula.parquet` (la matrícula no cubre FFAA). El resto (206
  códigos) está en matrícula.
- **Reutilización de código para otra institución** (el código no es identidad
  estable en toda la serie):
  - `48`: 2010 UNIVERSIDAD MARITIMA DE CHILE → 2011–2024 UNIVERSIDAD LOS LEONES.
  - `113`: 2010 IP IPROC GAMMA → 2011–2026 IP IPG.
  - `162`: 2010–2023 IP CIISA → 2024–2026 IP SAN SEBASTIAN.
  - `171`: 2010–2014 IP ARTURO PRAT → 2015–2022 IP DEL COMERCIO → 2023–2026 IP ESCUELA DE COMERCIO DE SANTIAGO.
  - `280`: 2010–2014 CFT ALEXANDER VON HUMBOLDT → 2015–2024 CFT LOS LAGOS.
  - `498`: 2010–2011 CFT SOEDUC ACONCAGUA → 2012–2022 CFT PROANDES.
  - `534`: 2010–2018 CFT ESCUELA DE ARTES APLICADAS OFICIOS DEL FUEGO → 2019–2023 CFT ACCIOMA → 2024–2026 CFT ASISTE.
  - `754`: 2014–2018 IP MAR FUTURO → 2019–2026 IP ESCUELA DE MARINA MERCANTE PILOTO PARDO.
  - Renombres: `117` (IP INSTITUTO SUPERIOR DE ARTES Y CIENCIAS DE LA COMUNICACION → IP IACC, 2024), `144` (IP DE ARTE Y COMUNICACION ARCOS → IP ARCOS, 2024), `426` (CFT CAMARA DE COMERCIO DE SANTIAGO → CFT ESCUELA DE COMERCIO, 2024), `754` y varios FFAA (`671`–`675`, `728`) con nombre nuevo desde 2024; `71`, `85`, `92` agregan sufijo `(* CARRERA EN CONVENIO …)` en años recientes.
- No hay filas de totales al pie ni filas con código/nombre vacío.

---

## 2. Personal académico 2008–2026 (`personal_academico.xlsx`)

### Hojas

| Hoja | Filas × columnas | Contenido |
|---|---|---|
| `BD_Acádemicos_Número` | 2.823 × 65 (encabezados 1–3 + 2.820 datos desde fila 4) | Académicos contados por persona (headcount). |
| `BD_Académicos_JCE` | 2.824 × 61 (fila 1 = nota, encabezados 2–4 + 2.820 datos desde fila 5) | Académicos en JCE (Jornada Completa Equivalente). |
| `Instituciones Participantes` | 83 × 3 | Tres listas apiladas de nombres de instituciones (CFT / IP / Universidades) sin códigos. Solo referencia. |
| `Glosario Acádemicos_Número` | 69 × 6 | Diccionario de campos de la hoja Número. |
| `Glosario Acádemicos_JCE` | 65 × 6 | Diccionario de campos de la hoja JCE. |

Ojo con los tildes en los nombres de hoja: `Acádemicos` (Número) lleva tilde en la
"a" y `Académicos` (JCE) no. Copiar los nombres literales.

Nota de la fila 1 de `BD_Académicos_JCE` (columna A, aplica a toda la hoja):
«*A partir de este año, las JCE consideran un límite individual (registro de horas
por académico e institución) de JCE=1 (42 horas por registro), donde el total de
horas consideradas en una institución se divide por 42 para generar el indicador
de JCE. Para efectos de comparación, en las tablas de evolución de JCE esta
fórmula se aplicará para todos los años anteriores.»

### Claves

- `Periodo` (`PAC_2026` … `PAC_2008`) y `Código institución` (entero) forman la
  clave: 2.820 filas, 0 duplicados, 0 nulos. Ambas hojas de datos tienen exactamente
  las mismas 2.820 claves en el mismo orden.
- `Código institución` es el mismo código SIES de matrícula (208 códigos; todos
  existen en `matricula.parquet`).
- `Tipo institución I`: `Universidades` (1.091 filas), `Centros de Formación Técnica`
  (1.009), `Institutos Profesionales` (720).
  `Tipo institución II`: agrega `Universidades Privadas` / `Universidades CRUCH`.
  `Tipo institución III`: `Universidades Estatales CRUCH`, `Universidades Privadas CRUCH`,
  `Universidades Privadas`, `Institutos Profesionales`, `Centros de Formación Técnica`,
  `Centros de Formación Técnica Estatales`.

### Filas por año (igual en ambas hojas)

| Año | Filas | Año | Filas | Año | Filas |
|---|---|---|---|---|---|
| 2008 | 180 | 2015 | 154 | 2022 | 134 |
| 2009 | 176 | 2016 | 151 | 2023 | 127 |
| 2010 | 170 | 2017 | 148 | 2024 | 126 |
| 2011 | 169 | 2018 | 147 | 2025 | 123 |
| 2012 | 161 | 2019 | 142 | 2026 | 117 |
| 2013 | 161 | 2020 | 140 | | |
| 2014 | 160 | 2021 | 134 | | |

### Encabezado de 3 niveles (hoja Número)

El encabezado real está en las filas 1–3 y tiene celdas combinadas:

- Fila 1 (grupos): c7 `N° de académicos por insitución` (sic, sin "t" en
  "insitución"), c11 `Promedio de edad de los acádemicos` (sic), c14
  `Rango de edad de académicos`, c26 `N° de instituciones en que trabajan los
  académicos de la institución`, c29 `N° de académicos por nivel de formación`,
  c39 `N° de académicos por región en que se desempeña (orden geográfico)`,
  c56 `N° de académicos por nacionalidad`, c58 `Promedio de horas acádemicas
  contratadas a la semana por académico`, c61 `N° de académicos por rango de horas
  contratadas`.
- Fila 2: solo c14 `N° acádemicos por rango de edad - Mujeres` y c20
  `N° académicos por rango de edad - Hombres`.
- Fila 3 (nombres de hoja/columna, celdas combinadas c1–c6 en fila 1):

Columnas 1–6 (literal en fila 1):
`Periodo`, `Código institución`, `Nombre institución`, `Tipo institución I`,
`Tipo institución II`, `Tipo institución III`.

Columnas 7–65 (literal en fila 3, en orden):

| # | Nombre | # | Nombre |
|---|---|---|---|
| 7 | `Total Mujeres` | 37 | `Sin Título ni Grado Académico` |
| 8 | `Total Hombres` | 38 | `Sin información` |
| 9 | `Total No Binarios o Indefinidos` | 39 | `Región de Arica y Parinacota` |
| 10 | `Total General` | 40 | `Región de Tarapacá` |
| 11 | `Promedio Edad Mujeres` | 41 | `Región de Antofagasta` |
| 12 | `Promedio Edad Hombres` | 42 | `Región de Atacama` |
| 13 | `Promedio Edad por institución` | 43 | `Región de Coquimbo` |
| 14 | `Menos de 35` | 44 | `Región de Valparaíso` |
| 15 | `Entre 35 y 44` | 45 | `Región Metropolitana` |
| 16 | `Entre 45 y 54` | 46 | `Región de O'Higgins` |
| 17 | `Entre 55 64` | 47 | `Región del Maule` |
| 18 | `Entre 65 y mas` | 48 | `Región del Ñuble` |
| 19 | `Sin información` | 49 | `Región del Bíobío` |
| 20 | `Menos de 35` | 50 | `Región de la Araucanía` |
| 21 | `Entre 35 y 44` | 51 | `Región de los Ríos` |
| 22 | `Entre 45 y 54` | 52 | `Región de los Lagos` |
| 23 | `Entre 55 y 64` | 53 | `Región de Aysén` |
| 24 | `Entre 65 y más` | 54 | `Región de Magallanes y la Antártica` |
| 25 | `Sin información` | 55 | `Sin información` |
| 26 | `En 1 institución` | 56 | `Chileno` |
| 27 | `En 2 instituciones` | 57 | `Extranjero` |
| 28 | `En 3 o más instituciones` | 58 | `Promedio de la institución Mujeres ` (espacio final) |
| 29 | `Doctor` | 59 | `Promedio de la institución Hombres` |
| 30 | `Magíster` | 60 | `Promedio general de la institución` |
| 31 | `Especialidad Médica u Odontológica` | 61 | `Menos de 11` |
| 32 | `Título Profesional` | 62 | `Entre 11 y menos de 23` |
| 33 | `Licenciatura` | 63 | `Entre 23 y menos de 38` |
| 34 | `Técnico de Nivel Superior` | 64 | `Entre 38 y más` |
| 35 | `Técnico de Nivel Medio` | 65 | `Sin información` |
| 36 | `Licencia de Enseñanza Media` | | |

Hay **nombres de columna repetidos** dentro de la hoja: `Sin información` (5 veces:
19, 25, 38, 55, 65), `Menos de 35` (14 y 20), `Entre 35 y 44` (15 y 21),
`Entre 45 y 54` (16 y 22), `Sin información` de sexo. Leer por posición o
combinando grupo + nombre (p. ej. `Mujeres · Sin información`);
`pandas.read_excel(header=2)` los renombra a `Sin información.1` … `.4`, lo que
oculta el grupo, así que conviene construir nombres compuestos.

### Encabezado de 4 niveles (hoja JCE)

- Fila 1: solo A1 con la nota metodológica (párrafo citado arriba).
- Fila 2 (grupos): c7 `N° de JCE por Institución`, c11 `Promedio de edad ponderado
  por JCE`, c14 `Rango de edad por JCE`, c26 `N° de JCE de la institución que
  trabajan en 1 o más instituciones`, c29 `N° de JCE por nivel de formación`,
  c39 `N° de JCE de la institución por región en que se desempeña (orden geográfico)`,
  c56 `N° de JCE por nacionalidad`, c58 `N° de JCE por rango de horas contratadas`.
- Fila 3: c14 `N° JCE por rango edad mujer`, c20 `N° JCE por rango edad hombre`.
- Fila 4 (nombres): columnas 1–6 = `Periodo`, `Código institución`,
  `Nombre institución`, `Tipo institución I`, `Tipo institución II`,
  `Tipo institución III`. Columnas 7–61:

| # | Nombre | # | Nombre |
|---|---|---|---|
| 7 | `Total Mujeres` | 34 | `Técnico de Nivel Superior` |
| 8 | `Total Hombres` | 35 | `Técnico de Nivel Medio` |
| 9 | `Total No Binarios o Indefinidos` | 36 | `Licencia de Enseñanza Media` |
| 10 | `Total General` | 37 | `Sin Título ni Grado Académico` |
| 11 | `Promedio de Edad Mujer` | 38 | `Sin información` |
| 12 | `Promedio de Edad Hombre` | 39 | `Región de Arica y Parinacota` |
| 13 | `Promedio de Edad por Institución` | 40 | `Región  de Tarapacá` (doble espacio) |
| 14 | `Menos de 35` | 41 | `Región de Antofagasta` |
| 15 | `Entre 35 y 44` | 42 | `Región de Atacama` |
| 16 | `Entre 45 y 54` | 43 | `Región de Coquimbo` |
| 17 | `Entre 55 y 64` | 44 | `Región de Valparaíso` |
| 18 | `Entre 65 y mas` | 45 | `Región Metropolitana` |
| 19 | `Sin información` | 46 | `Región de O'Higgins` |
| 20 | `Menos de 35` | 47 | `Región del Maule` |
| 21 | `Entre 35 y 44` | 48 | `Región del Ñuble` |
| 22 | `Entre 45 y 54` | 49 | `Región del Biobío` |
| 23 | `Entre 55 y 64` | 50 | `Región de la Araucanía` |
| 24 | `Entre 65 y mas` | 51 | `Región de los Ríos` |
| 25 | `Sin información` | 52 | `Región de los Lagos` |
| 26 | `En 1 institución` | 53 | `Región de Aysén` |
| 27 | `En 2 instituciones` | 54 | `Región de Magallanes y la Antártica` |
| 28 | `En 3 o mas instituciones` | 55 | `Sin información` |
| 29 | `Doctor` | 56 | `Chileno` |
| 30 | `Magíster` | 57 | `Extranjero` |
| 31 | `Especialidad Médica u Odontológica` | 58 | `Menos de 11` |
| 32 | `Título Profesional` | 59 | `Entre 11 y menos de 23` |
| 33 | `Licenciatura` | 60 | `Entre 23 y menos de 38` |
| | | 61 | `Entre 38 y más` |

Diferencias de nombre entre las dos hojas (mismo concepto, distinta grafía):
`Promedio Edad Mujeres` vs `Promedio de Edad Mujer`; `Región del Bíobío` vs
`Región del Biobío`; `Región de Tarapacá` vs `Región  de Tarapacá`;
`En 3 o más instituciones` vs `En 3 o mas instituciones`; JCE no trae las tres
columnas de promedio de horas contratadas que sí trae Número.

### Valores y formato

- Cantidades: enteros (`Total General`, totales por sexo, rangos, formación,
  región, nacionalidad, horas). `Total General = Total Mujeres + Total Hombres +
  Total No Binarios o Indefinidos` en el 100 % de las filas (2.820/2.820).
- `Total No Binarios o Indefinidos` solo tiene dato en 5 filas (2025–2026).
- Celdas vacías en las celdas de conteo significan **cero**: al sumar con
  `fillna(0)` cada grupo (formación, regiones, nacionalidad, nº de instituciones,
  rango de horas) reproduce exactamente `Total General` en el 100 % de las filas.
  No confundir con las columnas llamadas `Sin información`, que sí son una
  categoría declarada.
- Promedios de edad: float de precisión completa (p. ej. `43.4201388888889`);
  en pantalla Excel muestra formato `#,##0.0` para los promedios de edad. Punto
  decimal, sin porcentajes ni texto numérico.
- En JCE los valores son fraccionarios (JCE = horas / 42), con muchos decimales:
  `Total General` suma p. ej. 53.726,7 JCE en 2026 y 24.173,0 en 2008.
- Conteos por año (suma de `Total General`):

| Número (académicos) | | JCE | |
|---|---|---|---|
| 2008: 72.765 | 2018: 107.383 | 2008: 24.173,03 | 2018: 45.043,68 |
| 2009: 78.108 | 2019: 105.929 | 2009: 25.975,47 | 2019: 46.300,14 |
| 2010: 83.563 | 2020: 102.262 | 2010: 26.265,16 | 2020: 46.866,49 |
| 2011: 88.275 | 2021: 99.065 | 2011: 27.491,28 | 2021: 45.752,50 |
| 2012: 91.637 | 2022: 102.935 | 2012: 30.373,41 | 2022: 48.570,54 |
| 2013: 98.328 | 2023: 106.714 | 2013: 38.920,78 | 2023: 50.652,97 |
| 2014: 103.024 | 2024: 109.064 | 2014: 42.858,26 | 2024: 51.606,48 |
| 2015: 105.080 | 2025: 110.767 | 2015: 44.522,50 | 2025: 52.304,68 |
| 2016: 109.454 | 2026: 109.768 | 2016: 44.270,41 | 2026: 53.726,70 |
| 2017: 108.451 | | 2017: 44.902,25 | |

### Columnas que existen solo en algunos años (mismas ventanas en ambas hojas)

| Columna(s) | Años sin datos |
|---|---|
| `Total No Binarios o Indefinidos` | 2008–2024 (solo 2025–2026) |
| `Licencia de Enseñanza Media` | 2008–2019 |
| `Sin Título ni Grado Académico` | 2020–2026 |
| `Región del Ñuble` | 2008–2018 (desde 2019) |
| `Sin información` (rangos de edad) / `.1` (Hombres) | Número: 2018–2026; JCE: todos los años |
| `Sin información.2` (formación) | 2017–2018 |
| `Sin información.3` (región) | 2008 y 2012–2026 (solo 2009–2011 en Número; ninguno en JCE) |
| `Sin información.4` (rango de horas, solo Número) | 2019–2026 |

En JCE hay 3 columnas completamente vacías en toda la base: `Sin información`
(edad mujer), `Sin información.1` (edad hombre) y `Sin información.3` (región).

### Rarezas de personal académico

- No hay filas de totales al pie, ni códigos/nombres vacíos, ni duplicados.
- El nombre del código de institución cambia de grafía entre bases:
  `Código institución` (PAC) vs `Código IES` (oferta) vs `CÓDIGO INSTITUCIÓN`
  (titulados) vs `codigo_de_institucion` (matrícula).
- `Instituciones Participantes` no tiene encabezado ni códigos; las categorías
  están como fila de título (`Centros de Formación Técnica `, `Institutos
  Profesionales `, `Universidades `) y los nombres en tres columnas. Sirve solo
  para referencia, no para cruzar.

---

## 3. Titulados 2007–2025 (`titulados.xlsx`)

### Hojas

| Hoja | Filas × columnas | Contenido |
|---|---|---|
| `in` | 234.075 × 42 (fila 1 encabezado + 234.074 datos) | Única hoja; sin glosario ni notas (el glosario es el PDF aparte). |

### Columnas (42, en orden; nombres exactos)

1 `AÑO`, 2 `TOTAL TITULACIONES`, 3 `TITULACIONES MUJERES POR PROGRAMA`,
4 `TITULACIONES HOMBRES POR PROGRAMA`,
5 `TITULACIONES NB E INDEFINIDO POR PROGRAMA`,
6 `CLASIFICACIÓN INSTITUCIÓN NIVEL 1`, 7 `CLASIFICACIÓN INSTITUCIÓN NIVEL 2`,
8 `CLASIFICACIÓN INSTITUCIÓN NIVEL 3`, 9 `CÓDIGO INSTITUCIÓN`,
10 `NOMBRE INSTITUCIÓN`, 11 `COMUNA`, 12 `PROVINCIA`, 13 `REGIÓN`,
14 `NOMBRE SEDE`, 15 `NOMBRE CARRERA`, 16 `ÁREA DEL CONOCIMIENTO`,
17 `CINE-F_97 ÁREA`, 18 `CINE-F_97 SUBAREA`, 19 `ÁREA CARRERA GENÉRICA`,
20 `CINE-F_13 ÁREA`, 21 `CINE-F_13 SUBAREA`, 22 `NIVEL GLOBAL`,
23 `CARRERA CLASIFICACIÓN NIVEL 1`, 24 `CARRERA CLASIFICACIÓN NIVEL 2`,
25 `MODALIDAD`, 26 `JORNADA`, 27 `TIPO DE PLAN DE LA CARRERA`,
28 `DURACIÓN ESTUDIO CARRERA`, 29 `DURACIÓN TOTAL DE LA CARRERA`,
30 `CÓDIGO PROGRAMA`, 31 `TOTAL RANGO EDAD`, 32 `RANGO DE EDAD 15 A 19 AÑOS`,
33 `RANGO DE EDAD 20 A 24 AÑOS`, 34 `RANGO DE EDAD 25 A 29 AÑOS`,
35 `RANGO DE EDAD 30 A 34 AÑOS`, 36 `RANGO DE EDAD 35 A 39 AÑOS`,
37 `RANGO DE EDAD 40 Y MÁS AÑOS`, 38 `RANGO DE EDAD SIN INFORMACIÓN`,
39 `PROMEDIO EDAD PROGRAMA`, 40 `PROMEDIO EDAD MUJER`,
41 `PROMEDIO EDAD HOMBRE`, 42 `PROMEDIO EDAD NB E INDEFINIDO`.

### Filas por año

| Año | Filas | Año | Filas | Año | Filas |
|---|---|---|---|---|---|
| 2007 | 8.591 | 2014 | 12.496 | 2021 | 13.571 |
| 2008 | 9.419 | 2015 | 13.713 | 2022 | 14.554 |
| 2009 | 9.681 | 2016 | 12.810 | 2023 | 14.681 |
| 2010 | 9.190 | 2017 | 13.715 | 2024 | 14.898 |
| 2011 | 9.669 | 2018 | 13.847 | 2025 | 15.469 |
| 2012 | 10.868 | 2019 | 12.943 | | |
| 2013 | 11.522 | 2020 | 12.437 | | |

Suma de `TOTAL TITULACIONES` por año (control): 2007 = 97.624; 2009 = 123.519;
2015 = 216.587; 2019 = 246.619; 2020 = 203.598; 2021 = 281.491; 2025 = 329.011.

### Claves y códigos

- Una fila = un programa (institución + sede + carrera + jornada + versión) en un
  año. Sin duplicados en `(AÑO, CÓDIGO INSTITUCIÓN, CÓDIGO PROGRAMA)`; 59.373
  `CÓDIGO PROGRAMA` distintos en 234.074 filas.
- `CÓDIGO PROGRAMA` tiene tres formas:
  1. `I{IES}S{sede}C{carrera}J{jornada}V{versión}` — 89,5 % de las filas; la
     parte `I` coincide con `CÓDIGO INSTITUCIÓN` en el 100 % de esas filas.
  2. `I{IES}T{año}N{n}` — 10,4 % (p. ej. `I2T2025N6`); la parte `I` coincide con
     `CÓDIGO INSTITUCIÓN`. Mezcla Pregrado (18.016 filas), Postítulo (4.071) y
     Posgrado (2.534).
  3. `I25T2025NX{n}` — 196 filas (universidad 25, año 2025).
- `TOTAL TITULACIONES` = mujeres + hombres + NB en el 100 % de las filas (0
  discrepancias). Nunca hay 0 titulaciones por fila (mínimo 1).
- `CÓDIGO INSTITUCIÓN`: 207 códigos (entero, 1–959). Todos existen en
  `matricula.parquet`. La matrícula tiene 10 códigos que no aparecen en titulados:
  208, 303, 325, 349, 401, 409, 448, 531, 634, 759.

### Formato de los datos

- Números nativos (formato `General`), punto decimal, sin porcentajes en texto ni
  coma decimal. No hay celdas de texto dentro de columnas numéricas.
- Celdas vacías = vacías reales (`None`). Significan "no hay casos en esa
  categoría" (p. ej. sin tituladas mujeres en el programa), no dato perdido.
- `TITULACIONES NB E INDEFINIDO POR PROGRAMA` y `PROMEDIO EDAD NB E INDEFINIDO`
  están vacías en 234.056 de 234.074 filas (solo 18 filas con dato, todas con
  valor 1 / 22–50 años) y completamente vacías en 2007–2022.
- `MODALIDAD` tiene 26.554 nulos; es la única columna categórica con nulos.
  `DURACIÓN ESTUDIO CARRERA` y `DURACIÓN TOTAL DE LA CARRERA`: 393 nulos cada una.
- `PROMEDIO EDAD *`: float de precisión completa (p. ej. `34.66666667`), nulos
  cuando no hay titulados del sexo correspondiente.

### Columnas que existen solo en algunos años

El encabezado no cambia entre años; 40 de 42 columnas tienen datos en todos los
años. Las únicas variables con ventana son:

| Columna | Años sin datos |
|---|---|
| `TITULACIONES NB E INDEFINIDO POR PROGRAMA` | 2007–2022 |
| `PROMEDIO EDAD NB E INDEFINIDO` | 2007–2022 |

### Rarezas de titulados

- No hay filas de totales al pie ni filas con código o nombre vacío.
- **Nombres institucionales que cambian por año** (mismo código):
  - `25`: 2007–2017 `UNIVERSIDAD IBEROAMERICANA DE CIENCIAS Y TECNOLOGIA, UNICIT` → 2018–2025 `…, UNICYT (*CARRERA EN CONVENIO USACH)`.
  - `40`: 2007–2016 `UNIVERSIDAD DE ARTE Y CIENCIAS SOCIALES ARCIS` → 2019–2024 `… (* CARRERA EN CONVENIO U. CATOLICA DEL MAULE)`.
  - `47`: 2007–2020 `UNIVERSIDAD DEL PACIFICO` → 2020–2025 `UNIVERSIDAD DEL PACIFICO (*CARRERA EN CONVENIO UTEM)` (2020 aparece con ambas grafías).
- `CLASIFICACIÓN INSTITUCIÓN NIVEL 1/2/3` trae 3 / 4 / 6 categorías; el nivel 1 es
  `Universidades`, `Institutos Profesionales`, `Centros de Formación Técnica`.
- `NOMBRE CARRERA` tiene 16.001 valores distintos; `ÁREA CARRERA GENÉRICA` 307.
  No usar el nombre de carrera como clave de cruce entre años sin normalizar.

---

## Cruce por código de institución con la matrícula

Leído `data/interim/matricula.parquet` (280.160 filas, 2007–2026, 217 códigos
distintos en `codigo_de_institucion`, sin nulos; nombre en `nombre_institucion`).

| Base | Códigos | En matrícula | Sólo en la base | Nombres distintos al de matrícula |
|---|---|---|---|---|
| Oferta | 220 | 206 | 14 (todos FFAA, tipo `F`) | 17 pares código–nombre |
| PAC Número / JCE | 208 | 208 | 0 | 3 (`71`, `85`, `92`) |
| Titulados | 207 | 207 | 0 | 7 |

- **Cruce por código: válido en las tres bases**. Ningún código de PAC ni de
  titulados falta en la matrícula. En oferta, los 14 que faltan son FFAA
  (627, 658, 671–675, 728, 740, 741, 961, 966, 969, 970), ausentes también de la
  matrícula; para T3 quedan como "sin par en matrícula" y no se cruzan.
- **Cruce por nombre: no usar como verdad**. Las diferencias son de dos tipos:
  1. Matrícula agrega sufijo de convenio: `71`, `85`, `92` en matrícula llevan
     `(* CARRERA EN CONVENIO U. …)`; PAC los trae sin sufijo y titulados igual
     (salvo los casos de convenio citados en titulados).
  2. Siglas/renombres: matrícula `117` = `IP IACC` vs oferta 2010–2023
     `IP INSTITUTO SUPERIOR DE ARTES Y CIENCIAS DE LA COMUNICACION`; `144`
     `IP ARCOS` vs `IP DE ARTE Y COMUNICACION ARCOS`; `162` `IP SAN SEBASTIAN`
     vs oferta 2010–2023 `IP CIISA`; `426` `CFT ESCUELA DE COMERCIO` vs
     `CFT CAMARA DE COMERCIO DE SANTIAGO`; `171` `IP ESCUELA DE COMERCIO DE
     SANTIAGO` vs `IP DEL COMERCIO`/`IP ARTURO PRAT`; `534` `CFT ASISTE` vs
     `CFT ACCIOMA`/`CFT ESCUELA DE ARTES APLICADAS OFICIOS DEL FUEGO`;
     `280` `CFT LOS LAGOS` vs `CFT ALEXANDER VON HUMBOLDT`; `498` `CFT PROANDES`
     vs `CFT SOEDUC ACONCAGUA`; `754` `IP ESCUELA DE MARINA MERCANTE PILOTO
     PARDO` vs `IP MAR FUTURO`; `602` titulados `CFT INSTITUTO POLITECNICO DE LA
     UNIVERSIDAD DE CHILE - ITPUCH` vs matrícula `CFT ITPUCH`; `48` matrícula
     `UNIVERSIDAD LOS LEONES` vs oferta 2010 `UNIVERSIDAD MARITIMA DE CHILE`.
- Cobertura por año (códigos por año vs 217 de matrícula), útil para saber cuántas
  instituciones caen fuera de matrícula cada año:
  - PAC: 2008: 180 códigos; 2026: 117 (100 de matrícula sin PAC ese año).
  - Titulados: 2007: 167; 2025: 123 (94 de matrícula sin titulados).
  - Oferta: 2010: 188 (7 FFAA fuera de matrícula); 2026: 131 (14 FFAA fuera de
    matrícula, 99 códigos de matrícula sin oferta en 2026).

---

## Rarezas transversales (para los lectores de T3)

1. **Estructura de archivo**: las tres son XLSX OOXML planos (sin ZIP/RAR
   anidado, sin macros ni hojas ocultas relevantes). Oferta y titulados tienen una
   sola hoja llamada literalmente `in`; PAC tiene 5 hojas con nombres acentuados.
2. **Encabezados en varias filas solo en PAC** (3 en Número, 4 en JCE, con la
   fila 1 del JCE siendo una nota en una sola celda). Leer con
   `header=2` (Número) y `header=3` (JCE) o a mano con `openpyxl`, pero en PAC los
   nombres de columna se repiten: hay que construir nombres compuestos
   (grupo + sexo + etiqueta).
3. **Año como texto**: `Año` (`OFE_AAAA`), `Periodo` (`PAC_AAAA`), `AÑO`
   (`TIT_AAAA`). No existe una columna de año numérica en ninguna base.
4. **Nombres de columnas de código distintos** entre bases:
   `Código IES`, `Código institución`, `CÓDIGO INSTITUCIÓN`; en matrícula,
   `codigo_de_institucion`. Todos enteros y comparables directo.
5. **Espacios y tildes en encabezados**: `Promedio de la institución Mujeres `
   tiene espacio final; `Región  de Tarapacá` tiene doble espacio en JCE;
   `Región del Bíobío` (oferta/PAC Número) vs `Región del Biobío` (JCE).
6. **Formatos numéricos**: punto decimal, números nativos, sin porcentajes como
   texto en estas tres bases (a diferencia de la base de retención, donde la tasa
   viene 0–1 y hay `n/a`). Las celdas vacías son vacías reales; en columnas de
   conteo de PAC, vacío = 0 (verificado por suma exacta a `Total General`); en
   titulados, vacío = sin casos en esa categoría.
7. **Montos de oferta**: cuatro columnas de dinero son `object` (números + texto
   `No informado por Institución` en 408 filas de 2022, institución 16) y
   `Formato Valor` distingue `Monto en Pesos` / `Monto en UF` solo desde 2022.
8. **Código de institución no siempre es identidad estable**: hay códigos
   reutilizados para otra institución (ver listas en oferta y titulados). Si T3
   arma series largas por institución, conviene usar código + nombre (o documentar
   el quiebre) para esos casos.
9. **La oferta incluye FFAA** (14 códigos) que no están en matrícula ni en PAC ni
   en titulados.
10. **Sin filas de totales ni subtotales** al pie en ninguna de las tres bases; no
    hay filas con código o nombre en blanco.

## Cómo se verificó

- Descarga con `curl` desde `www.mifuturo.cl` el 20-12-2026; tamaños y SHA-256 en
  la tabla inicial.
- Lectura de hojas y encabezados con `openpyxl` (read_only) y conversión completa
  a DataFrames con `python-calamine` para conteos, tipos, nulos, sumas de control
  y cruce de códigos. Los archivos de trabajo quedaron en la carpeta temporal
  `C:\Users\Luz\AppData\Local\hermes\cache\scratch\sies_h2` (fuera del repo).
- No se modificó código, configuración, tests ni `data/interim`.
