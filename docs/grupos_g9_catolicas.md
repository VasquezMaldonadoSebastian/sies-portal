# Grupos curados: Red G9 y universidades católicas de Chile

Fecha de consulta de todas las fuentes: 2026-12-21.
Cruce con `outputs/instituciones.parquet` (columnas `codigo_ies`, `nombre`), lectura en solo lectura; los 14 códigos listados existen en la tabla.
Los códigos SIES son el `CODIGO DE INSTITUCION` de la tabla maestra del proyecto.

## Criterios

- **G9**: miembro de la Red de Universidades Públicas No Estatales G9, según la propia red (redg9.cl). Son 9 universidades, todas del CRUCH y clasificadas en SIES como "Universidades Privadas CRUCH".
- **Católicas (a)**: universidades pontificias o canónicamente erigidas por la Iglesia (erección o aprobación de la Santa Sede / obispado, estatutos aprobados por autoridad eclesiástica, derecho público eclesiástico).
- **Católicas (b)**: universidades de inspiración católica o vinculadas a una congregación o movimiento eclesial, sin erección canónica como universidad católica. Se consideran las 11 que la Conferencia Episcopal de Chile lista en su página de Educación Superior; el carácter se contrasta con el estatuto o sitio de cada institución.

La lista de la Conferencia Episcopal (iglesia.cl/educacion_superior.php) es la fuente primaria común del grupo católico. No hay lista oficial única distinta de esta.

## Red G9 (9 universidades)

| Nombre oficial | codigo_ies | Nombre en `instituciones.parquet` | Criterio | Fuente |
|---|---|---|---|---|
| Pontificia Universidad Católica de Chile | 86 | PONTIFICIA UNIVERSIDAD CATOLICA DE CHILE | G9 | https://redg9.cl/ |
| Universidad de Concepción | 87 | UNIVERSIDAD DE CONCEPCION | G9 | https://redg9.cl/ |
| Universidad Técnica Federico Santa María | 88 | UNIVERSIDAD TECNICA FEDERICO SANTA MARIA | G9 | https://redg9.cl/ |
| Pontificia Universidad Católica de Valparaíso | 89 | PONTIFICIA UNIVERSIDAD CATOLICA DE VALPARAISO | G9 | https://redg9.cl/ |
| Universidad Austral de Chile | 90 | UNIVERSIDAD AUSTRAL DE CHILE | G9 | https://redg9.cl/ |
| Universidad Católica del Norte | 91 | UNIVERSIDAD CATOLICA DEL NORTE | G9 | https://redg9.cl/ |
| Universidad Católica del Maule | 92 | UNIVERSIDAD CATOLICA DEL MAULE | G9 | https://redg9.cl/ |
| Universidad Católica de la Santísima Concepción | 93 | UNIVERSIDAD CATOLICA DE LA SANTISIMA CONCEPCION | G9 | https://redg9.cl/ |
| Universidad Católica de Temuco | 94 | UNIVERSIDAD CATOLICA DE TEMUCO | G9 | https://redg9.cl/ |

Respaldo adicional de la membresía: Cuenta del Presidente G9 2025-2026 (https://redg9.cl/wp-content/uploads/2026/06/CUENTA-G9-2025-2026-Digital-1.pdf), que nombra las nueve y las describe como "universidades públicas no estatales miembros del CRUCH".

## Universidades católicas (11 universidades)

| Nombre oficial | codigo_ies | Nombre en `instituciones.parquet` | Criterio | Fuente |
|---|---|---|---|---|
| Pontificia Universidad Católica de Chile | 86 | PONTIFICIA UNIVERSIDAD CATOLICA DE CHILE | (a) pontificia, erigida canónicamente por la Santa Sede | https://fadeu.uc.cl/wp-content/uploads/2023/08/Estatutos-Generales-UC.pdf |
| Pontificia Universidad Católica de Valparaíso | 89 | PONTIFICIA UNIVERSIDAD CATOLICA DE VALPARAISO | (a) pontificia | https://www.iglesia.cl/educacion_superior.php |
| Universidad Católica del Norte | 91 | UNIVERSIDAD CATOLICA DEL NORTE | (a) aprobada por la Santa Sede, estatutos aprobados por la Congregación para la Educación Católica | https://www.ucn.cl/content/uploads/2024/12/ESTATUTOS-DE-LA-UNIVERSIDAD-CATOLICA-DEL-NORTE_compressed-1.pdf |
| Universidad Católica de la Santísima Concepción | 93 | UNIVERSIDAD CATOLICA DE LA SANTISIMA CONCEPCION | (a) erigida por decreto del Arzobispo de Concepción (10-07-1991) | https://ucsc.cl/la-universidad/historia/ |
| Universidad Católica del Maule | 92 | UNIVERSIDAD CATOLICA DEL MAULE | (a) erigida por decreto del Obispado de Talca (10-07-1991) | https://portal.ucm.cl/la-universidad |
| Universidad Católica de Temuco | 94 | UNIVERSIDAD CATOLICA DE TEMUCO | (a) decreto fundacional del Obispado de Temuco y universidad autónoma desde 1991 | https://uct.cl/content/uploads/discurso-inauguracion-2019-1.pdf |
| Universidad Alberto Hurtado | 69 | UNIVERSIDAD ALBERTO HURTADO | (b) inspiración jesuita, fundada por la Compañía de Jesús (1997) | https://www.uahurtado.cl/nuestra-historia-2/ |
| Universidad Católica Cardenal Raúl Silva Henríquez | 42 | UNIVERSIDAD CATOLICA CARDENAL RAUL SILVA HENRIQUEZ | (b) reconocida como católica por la Conferencia Episcopal (1993); vinculada a la Congregación Salesiana | https://www.ucsh.cl/historia |
| Universidad Santo Tomás | 13 | UNIVERSIDAD SANTO TOMAS | (b) inspiración cristiana y tomista; listada por la Conferencia Episcopal | https://www.iglesia.cl/educacion_superior.php |
| Universidad de Los Andes | 34 | UNIVERSIDAD DE LOS ANDES | (b) inspiración católica, con garantía moral de la Prelatura del Opus Dei; no confesional según su historia institucional | https://uandes.cl/wp-content/uploads/2024/08/Libro-uandes-25-anios.pdf |
| Universidad Finis Terrae | 2 | UNIVERSIDAD FINIS TERRAE | (b) identidad católica declarada en estatutos; vinculada a los Legionarios de Cristo / Regnum Christi | https://finis.cl/wp-content/uploads/2026/08/2026.08.05-Estatutos-UFT.pdf |

## Notas y casos dudosos

- **Universidad San Sebastián (39)** — dudoso, no se incluye en la tabla. Su sitio declara inspiración "humanista cristiana" y no se presenta como universidad católica ni aparece en la lista de la Conferencia Episcopal (https://www.uss.cl/institucion/conocenos-uss). Criterio (b) discutible; queda marcado como dudoso para no decidirlo aquí.
- **Universidad Academia de Humanismo Cristiano (11)** — no se incluye: su carácter declarado es cristiano, no católico, y no está en la lista de la Conferencia Episcopal.
- **Universidad Adventista de Chile (38)** — no se incluye: es adventista, no católica.
- **Solapamiento G9 / católicas**: 6 de las 9 del G9 están en la lista católica (códigos 86, 89, 91, 92, 93, 94). Las 3 del G9 no católicas son 87, 88 y 90. Para T2c, los grupos no son disjuntos.

## CSV

```csv
grupo,codigo_ies,nombre,criterio,fuente_url
G9,86,PONTIFICIA UNIVERSIDAD CATOLICA DE CHILE,G9,https://redg9.cl/
G9,87,UNIVERSIDAD DE CONCEPCION,G9,https://redg9.cl/
G9,88,UNIVERSIDAD TECNICA FEDERICO SANTA MARIA,G9,https://redg9.cl/
G9,89,PONTIFICIA UNIVERSIDAD CATOLICA DE VALPARAISO,G9,https://redg9.cl/
G9,90,UNIVERSIDAD AUSTRAL DE CHILE,G9,https://redg9.cl/
G9,91,UNIVERSIDAD CATOLICA DEL NORTE,G9,https://redg9.cl/
G9,92,UNIVERSIDAD CATOLICA DEL MAULE,G9,https://redg9.cl/
G9,93,UNIVERSIDAD CATOLICA DE LA SANTISIMA CONCEPCION,G9,https://redg9.cl/
G9,94,UNIVERSIDAD CATOLICA DE TEMUCO,G9,https://redg9.cl/
catolicas,86,PONTIFICIA UNIVERSIDAD CATOLICA DE CHILE,a: pontificia,https://fadeu.uc.cl/wp-content/uploads/2023/08/Estatutos-Generales-UC.pdf
catolicas,89,PONTIFICIA UNIVERSIDAD CATOLICA DE VALPARAISO,a: pontificia,https://www.iglesia.cl/educacion_superior.php
catolicas,91,UNIVERSIDAD CATOLICA DEL NORTE,a: aprobada por la Santa Sede,https://www.ucn.cl/content/uploads/2024/12/ESTATUTOS-DE-LA-UNIVERSIDAD-CATOLICA-DEL-NORTE_compressed-1.pdf
catolicas,93,UNIVERSIDAD CATOLICA DE LA SANTISIMA CONCEPCION,a: erigida por decreto arzobispal,https://ucsc.cl/la-universidad/historia/
catolicas,92,UNIVERSIDAD CATOLICA DEL MAULE,a: erigida por decreto del Obispado de Talca,https://portal.ucm.cl/la-universidad
catolicas,94,UNIVERSIDAD CATOLICA DE TEMUCO,a: decreto fundacional del Obispado de Temuco,https://uct.cl/content/uploads/discurso-inauguracion-2019-1.pdf
catolicas,69,UNIVERSIDAD ALBERTO HURTADO,b: inspiracion jesuita,https://www.uahurtado.cl/nuestra-historia-2/
catolicas,42,UNIVERSIDAD CATOLICA CARDENAL RAUL SILVA HENRIQUEZ,b: reconocida catolica por la Conferencia Episcopal; salesiana,https://www.ucsh.cl/historia
catolicas,13,UNIVERSIDAD SANTO TOMAS,b: inspiracion cristiana y tomista; listada por la Conferencia Episcopal,https://www.iglesia.cl/educacion_superior.php
catolicas,34,UNIVERSIDAD DE LOS ANDES,b: inspiracion catolica; Prelatura del Opus Dei,https://uandes.cl/wp-content/uploads/2024/08/Libro-uandes-25-anios.pdf
catolicas,2,UNIVERSIDAD FINIS TERRAE,b: identidad catolica; Legionarios de Cristo / Regnum Christi,https://finis.cl/wp-content/uploads/2026/08/2026.08.05-Estatutos-UFT.pdf
```
