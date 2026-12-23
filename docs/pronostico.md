# Pronóstico de matrícula de primer año (fase 5, T7)

Corte: matrícula 2026. Se regenera con `uv run sies-pipeline procesar pronostico`, que lee `outputs/matricula_ies.parquet`
y `outputs/grupos.parquet`. Código en `src/sies_portal/analisis/pronostico.py`; página Pronóstico en el tablero.

## Qué se pronostica

Estudiantes de primer año de **pregrado**, 2027–2029, en cinco series que suman el total nacional:

| Serie | Por qué así |
|---|---|
| Universidades CRUCH, presencial | |
| Universidades fuera del CRUCH, presencial | |
| Universidades, a distancia | todas juntas: en el CRUCH son apenas cientos de estudiantes |
| Técnico-profesional, presencial | IP y CFT juntos |
| Técnico-profesional, a distancia | IP y CFT juntos |

«A distancia» suma no presencial y semipresencial. La historia parte en 2011, primer año con modalidad.

**IP y CFT van juntos por un traspaso.** Entre 2025 y 2026 el CFT INACAP pasa de 26.602 a 0 estudiantes de primer año y
el IP INACAP sube 25.912. Por separado, el modelo leería una caída de los CFT y un salto de los IP que no existieron.
En el modelo por institución, el código 430 continúa en el 100. El mismo corte afecta a cualquier comparación entre IP
y CFT en 2026 dentro del tablero.

## Cómo se evaluó

- Desde cada año entre 2016 y 2025 se pronostican los tres siguientes usando **solo datos hasta ese año**
  (`test_no_model_sees_beyond_its_origin` lo comprueba para cada método). Son 135 casos por método.
- WAPE: suma de errores absolutos sobre suma de estudiantes. MAPE: promedio del error porcentual de cada caso.
- Los cinco métodos y el criterio de elección (menor WAPE) se fijaron antes de ver resultados, y no se ajustaron después.

| Método | WAPE | 1 año | 2 años | 3 años | MAE | MAPE |
|---|---:|---:|---:|---:|---:|---:|
| **Promedio de tres métodos** | **7,1 %** | 4,2 | 7,3 | 10,5 | 4.772 | 12,3 % |
| Tendencia amortiguada (Holt) | 7,5 % | 4,3 | 7,9 | 11,2 | 5.080 | 12,8 % |
| Ingenuo: repite el último año | 7,5 % | 4,2 | 7,9 | 11,3 | 5.083 | 13,6 % |
| Crecimiento medio de 5 años | 7,8 % | 4,5 | 8,2 | 11,6 | 5.270 | 15,7 % |
| Gradient boosting por institución | 8,3 % | 5,1 | 8,7 | 11,8 | 5.585 | 13,8 % |

El promedio combina tendencia amortiguada, crecimiento medio y gradient boosting.

## Qué se puede concluir

- **La ventaja sobre repetir el último año es pequeña** (7,1 % contra 7,5 %). Si el método se hubiera elegido cada año
  sin conocer el futuro, desde 2019 habría empatado: 7,96 % contra 7,98 %.
- **Donde sí aporta es en la educación técnico-profesional a distancia**, que crece sostenidamente: 14,5 % de MAPE
  contra 22,4 %. En las series presenciales, repetir el último año es igual o algo mejor.
- **El machine learning por sí solo no gana.** Hay unos 15 años de historia y los grandes movimientos vienen de fuera
  de los datos (pandemia, políticas, fusiones).
- El total nacional se pronostica con un error medio de 5,4 %, igual que con el método ingenuo.

## Intervalos

Son de 80 % y salen de los errores pasados del mismo método, agrupados en tres clases (presencial, a distancia y total)
porque cada serie sola tiene diez casos o menos. Calculados sin los errores del origen que se prueba, contuvieron el 84 %
de los valores. El intervalo del total se apoya en solo 8 a 10 casos por horizonte: es orientativo.

## Límites

- Supone continuidad. No incorpora egresados de enseñanza media, becas, gratuidad ni cambios regulatorios: el proyecto
  usa solo datos SIES, y los egresados de media son la variable externa que más podría ayudar.
- No es un pronóstico por institución.
- Conviene repetir el proceso cuando SIES publique 2027 y comparar con lo aquí pronosticado.
