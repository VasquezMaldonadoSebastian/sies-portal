# Indicadores derivados y pares (fase 4, T6)

Corte: matrícula y personal 2026; titulados y retención 2025. Se regenera con `uv run sies-pipeline procesar indicadores`,
que lee las tablas de `outputs/` (antes hay que correr `procesar instituciones` y `procesar tablero`).

## Indicadores (`outputs/indicadores_ies.parquet`, institución × año)

| Columna | Definición | Cuidado al leerla |
|---|---|---|
| `retencion` | % de la cohorte que ingresó ese año y siguió al siguiente (alcance total) | sin ponderar por tamaño de cohorte |
| `titulados_por_100` | titulaciones de pregrado por cada 100 estudiantes de pregrado del mismo año | es una razón de flujos, **no** titulación oportuna: crecer rápido la baja y una institución en cierre la infla; 2020–2021 son anómalos |
| `estudiantes_por_jce` | matrícula total / jornadas completas equivalentes | desde 2013 |
| `pct_mujeres`, `mujeres_vs_esperado_pp` | % de mujeres en pregrado y distancia a lo esperado por su mezcla de áreas | misma definición que la Ficha |
| `pct_no_presencial` | no presencial + semipresencial | sin dato 2007–2010 |
| `pct_posgrado` | posgrado + postítulo sobre la matrícula total | |
| `pct_jce_doctores` | JCE con doctorado / JCE | desde 2013 |

La titulación oportuna que menciona el plan necesita seguir cohortes individuales; las bases usadas no lo permiten.

## Pares y conglomerados

- **Los pares se eligen por perfil, no por resultados.** Entran tamaño (logaritmo), % no presencial, % posgrado, % de JCE
  con doctorado y mezcla de áreas. Retención, titulados y estudiantes por JCE quedan fuera: si definieran a los pares,
  comparar contra ellos sería circular.
- **Dos familias:** universidades (51) y técnico-profesional, IP y CFT juntos (51). En la segunda solo entran tamaño,
  % no presencial y áreas, porque posgrado y doctorado son casi siempre cero.
- **Fuera:** 14 instituciones vigentes con menos de 200 estudiantes, varias en cierre.
- **`pares_ies.parquet`:** las 8 más cercanas de cada una. Al repetir el cálculo con 2025 se conservan 7 de 8 (mediana).
- **`conglomerados_ies.parquet`:** k-means, 5 grupos de universidades y 3 técnico-profesionales.

| Familia | Silueta media | Acuerdo con 2025 (ARI) |
|---|---:|---:|
| Universidades (k = 5) | 0,24 | 0,77 |
| Técnico-profesional (k = 3) | 0,31 | 1,00 |

La silueta es baja: las instituciones forman un continuo más que grupos separados. **Para comparar conviene usar los
8 pares**; el conglomerado sirve como mapa general. `k` se eligió mirando silueta, estabilidad y si los grupos se
entienden; con k = 4 las universidades son algo más estables (ARI 0,84), pero mezcla U. de Chile y PUC con las privadas
masivas. El conglomerado 3 de universidades tiene solo dos casos atípicos (U. de los Andes y U. Miguel de Cervantes).
