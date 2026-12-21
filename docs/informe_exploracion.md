# Informe de exploración (fase 2, T4)

Fecha: 2026-12-21. Fuentes: las cinco bases SIES procesadas en `data/interim/`, el cuaderno
`notebooks/01_matricula_grupos_genero_region.ipynb`, la auditoría `outputs/exploracion/calidad.csv` y el contraste
con cifras oficiales de `docs/contraste_cifras_oficiales.md`.

## 1. Las bases cuadran con lo publicado

| Cifra | Nuestro valor | Oficial | Resultado |
|---|---:|---:|---|
| Matrícula total 2007–2026 (20 años) | 776.838 … 1.497.548 | igual | coincide año a año |
| Matrícula 2026 por tipo (U / IP / CFT) | 882.893 / 510.532 / 104.123 | igual | coincide |
| Titulaciones 2025 (pregrado / posgrado / postítulo) | 238.716 / 22.424 / 67.871 | igual | coincide |
| JCE académicas 2026 | 53.726,7 | 53.726,7 | coincide |
| Académicos 2026 | 109.768 | 94.650 | difiere por definición |
| Retención 1er año, cohorte 2025, universidades | 83,2 % | 84,7 % | difiere por definición |

- **Académicos:** la base por institución cuenta a cada persona una vez por institución; la cifra oficial cuenta
  personas únicas. La diferencia (15.118) es la de quienes trabajan en dos o más instituciones. Para comparar
  instituciones sirve la base; para el total nacional se usa la cifra oficial.
- **Retención:** el 83,2 % es el promedio simple de las 51 universidades; el oficial pondera por tamaño de cohorte,
  dato que la hoja por institución no trae. El tablero muestra tasas por institución y no recalcula el total
  nacional.

## 2. Hallazgos

1. **Todo el crecimiento de la última década es no presencial.** Entre 2016 y 2026 la matrícula no presencial pasa
   de 32.444 a 265.310; la presencial se mantiene en torno a 1,19 millones.
2. **La región de la sede distorsiona la comparación regional si no se filtra la modalidad.** Casi toda la matrícula
   no presencial (244.951 en 2026) está asignada a sedes de la Región Metropolitana, que por eso crece 34,7 %. Aun
   contando todas las modalidades, Antofagasta, Ñuble, Magallanes y Biobío decrecen entre 2016 y 2026.
3. **Feminización sostenida.** Las mujeres pasan de 49,6 % (2007) a 53,3 % (2026). En los CFT pasan de 51,0 % a
   68,4 %. Las universidades no CRUCH tienen 60,1 % de mujeres frente a 52,4 % en el CRUCH.
4. **La brecha de género es sobre todo por área.** En pregrado 2026, Tecnología tiene 21,1 % de mujeres (brecha
   −57,8 pp) y Educación 75,2 % (+50,3 pp). Comparar instituciones por brecha sin controlar por su oferta de áreas
   mide la mezcla de carreras, no la institución.
5. **La matrícula no binaria es marginal y reciente:** existe desde 2023 (40 personas en 2026) y queda fuera de la
   brecha, que se calcula entre mujeres y hombres.

## 3. Calidad y quiebres de serie

- Matrícula: la suma por sexo coincide con el total en las 280.160 filas. Ñuble aparece desde 2007 porque SIES
  recodifica la región hacia atrás; la serie regional es consistente.
- Titulados: caída de 17,4 % en 2020 y alza de 38,3 % en 2021 (pandemia). Cualquier modelo sobre titulados debe
  tratar 2020–2021 como anómalos.
- JCE: salto de 28,1 % en 2013 (30.373 → 38.921), probable cambio de medición; la serie de JCE se usa desde 2013.
  En 181 filas la suma por edad no coincide con el total, y en 5 filas de 2011 la suma por región
  tampoco.
- Instituciones con saltos o cierres que mueven promedios de grupo: código 100 (61.410 → 114.680 en 2026), cierre
  del 27 (2013–2015) y del 126 (2018–2019). En total, 95 casos de institución y año con variación mayor a 50 %.
- Retención: 412 combinaciones de institución y cohorte sin tasa.

## 4. Decisiones para las fases siguientes

| Fase | Decisión |
|---|---|
| T5 tablero | El comparador ofrece filtro de modalidad (presencial por defecto en la vista regional) y de nivel (pregrado por defecto). |
| T5 tablero | La brecha de género se muestra junto a la de su área del conocimiento, para no atribuir a la institución el efecto de su oferta. |
| T5 tablero | Totales nacionales de académicos y de retención se citan de la cifra oficial; la base se usa para comparar instituciones. |
| T6 indicadores | Retención de 1er año por institución, titulados por matrícula, estudiantes por JCE (desde 2013), % mujeres y brecha por área. |
| T7 pronóstico | Candidato principal: matrícula de 1er año por grupo y modalidad. Titulados exige marcar 2020–2021; JCE parte en 2013. La elección del objetivo es de Sebastián. |
