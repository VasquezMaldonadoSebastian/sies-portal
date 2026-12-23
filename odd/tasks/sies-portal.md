Proyecto de ciencia de datos SIES por fases hasta un modelo de pronóstico. Rama `main`; entrega ask-on-risk;
pruebas con `uv run pytest`. Fase 1 en rama `feat/fase1-datos`. Tablero compartido con Hermes: `TABLERO_TRABAJO.md`.

## Specs

- **S1** Proyecto nuevo, solo SIES: «solo sera SIES, nuevo repo. sera nuestro proyecto de ciencia de datos».
- **S2** Completo hasta ML: «lo que busco es que sea lo mas completo posible llegando a implementar un modelo de
  machine learning que pronostique a futuro».
- **S3** Etapas intermedias: «debe tener etapas intermedias como la comparativa entre universidades mediante un
  dashboard interactivo antes de llear por completo al machine learning».
- **S4** Vista tipo `anid-portal` para comparar universidades: «recolectar los datos de las universidades y darles
  una vista mas como el dashboard de anid, y poder compararlas».
- **S5** Chat deshabilitado; grafo sí; sin diagnóstico: «dejaremos el chat desabilitado mientras tanto pero el grafo
  no (no debe ir el diagnostico ahi)».
- **S6** Creación: «crea un proyecto en la carpeta de proyectos, con todo lo que conlleva».
- **S7** Comparar por grupos, matrícula, brecha de género y regiones: «podriamos comparar por grupo al que
  pertenecen, universidad, cft, etc. privados, publicos, g9, cruch, etc. catolicas de chile. compararemos
  matricula, brecha de genero, podriamos comparar entre regiones». Supuesto: la región es la de la sede, no la de
  la casa central (42 IES tienen sedes en varias regiones).
- **S8** Fase 4, propuesta aceptada con «dale arranca» (L27): (1) retención, titulados sobre matrícula y estudiantes
  por JCE (desde 2013) por institución; (2) agrupar instituciones parecidas para comparar contra pares reales.
  Supuestos: los pares salen del perfil y no de los resultados (evita circularidad); universidades aparte de IP+CFT;
  mínimo 200 estudiantes.
- **S9** Fase 5, propuesta aceptada con «dale» (L36): matrícula de primer año por grupo y modalidad, a 3 años y probada
  primero contra años ya conocidos. Supuestos: pregrado; IP y CFT juntos (traspaso de INACAP en 2026); historia desde 2011.

## Tasks

| ID | S# | Ruta | Estado | Evidencia |
|---|---|---|---|---|
| T0 | S1, S6 | inline | hecho | andamiaje, catálogo de fuentes, CLI `fuentes`, 3 tests |
| T1 | S2, S4 | inline | hecho | RED (módulos inexistentes) → GREEN 14 tests; control 2026 = 1.497.548 |
| T1b | S2 | inline | hecho | RED 5 fallas → GREEN 21 tests; reproceso real doble OK |
| T2 | S4 | inline | hecho | RED (módulo inexistente) → GREEN 28 tests; 217 IES, 116 vigentes |
| T2c | S7 | inline | hecho | tabla de grupos: tipo, CRUCH, estatal/privada (SIES) + G9 y católicas (lista curada) |
| T3 | S4 | delegado (3 escritores) + inline | hecho | oferta y personal académico; ubicar titulados y retención |
| T4a | S3, S7 | inline | hecho (71def29) | `analisis/agregados.py` (matrícula por grupo, sexo y región de sede) + notebook |
| T4b | S3 | delegado (escritor paralelo a T4a) | hecho (76a00f7) | `analisis/calidad.py`: faltantes, sumas, quiebres de serie |
| H4 | S3 | Hermes | hecho | cifras oficiales publicadas por SIES para contrastar totales |
| T4c | S3, S7 | inline | hecho | informe de hallazgos que fija indicadores para T5–T7 |
| T5a | S4, S7 | inline | hecho (8f3f27e) | `procesar tablero`: tablas curadas en outputs/ (matrícula, titulados, personal, retención por IES) |
| T5b | S3, S4, S7 | inline (base + Explorador) y 2 escritores paralelos (Ficha, Comparador) | hecho (2ff1570, fb16d88, 8ad1aae) | app con tema de sies-dashboard |
| T5c | S5 | escritor paralelo | hecho (b546195) | página Grafo rescatada de sies-dashboard; sin chat ni diagnóstico |
| T6a | S8 | inline | hecho (8fc7262) | `analisis/indicadores.py` + `procesar indicadores` -> outputs/indicadores_ies |
| T6b | S8 | inline | hecho (e23503c) | `analisis/pares.py`: conglomerados y pares; dependencia nueva scikit-learn |
| T6c | S3, S8 | inline | hecho | página Pares en el tablero |
| T6d | S3 | inline | hecho (514c4eb, 47ac7e6) | correcciones de la auditoría UX/UI en 4 tandas (L31, L33) y observaciones de L32 |
| T7 | S2, S9 | inline | hecho | `analisis/pronostico.py`, `procesar pronostico`, página Pronóstico, `docs/pronostico.md` |

## Log

- **L1** (2026-12-20) «ahora busco otra cosa, lo que tiene es informacion de sies y extraccion de el, la api esta
  desabilitada, busco ahora recolectar los datos de las universidades y darles una vista mas como el dashboard de
  anid, y poder compararlas, dejaremos el chat desabilitado mientras tanto pero el grafo no (no debe ir el
  diagnostico ahi), revisa y audita preguntame si no entiendes mi idea»
- **L2** (2026-12-20) «solo sera SIES, nuevo repo. sera nuestro proyecto de ciencia de datos. lo que busco es que
  sea lo mas completo posible llegando a implementar un modelo de machine learning que pronostique a futuro, ademas
  debe tener etapas intermedias como la comparativa entre universidades mediante un dashboard interactivo antes de
  llear por completo al machine learning»
- **L3** (2026-12-20) «crea un proyecto en la carpeta de proyectos, con todo lo que conlleva»
- **L4** (2026-12-20) Auditoría de `sies-dashboard`: el dashboard solo tenía agregados nacionales
  (`dashboard_data.json`); la base `mifuturo_sies.db` (563 MB) no está en el repo ni en el equipo. El repo es público
  y `sies_engine.py:82` trae una API key de OpenCode escrita en el código (commit a092560): queda pendiente
  confirmar que fue revocada y sacarla.
- **L5** (2026-12-20) T0 hecho: el RED se observó (no se podía importar el módulo) y luego GREEN. Fuentes verificadas
  en mifuturo.cl el mismo día. Próximo paso: T1.
- **L6** (2026-12-20) «trabajaras junto a hermes, hermes ha hecho un catastro puedes pedrile tareas tambien».
  Catastro de Hermes en `docs/catastro_bases_de_datos_sies.{md,csv}` (sin commitear): 101 archivos, ~236,5 MB, 5
  secciones. Resuelve la fuente de titulados para T3 (Titulación 2007–2025). Retención no aparece como sección
  propia. Las URLs de `config/fuentes.toml` ya usan `www` y coinciden con el catastro.
- **L7** (2026-12-20) «dale trabajen en equipo». Reparto: Claude T1, Hermes H1 (fuente de retención). T1 hecho:
  el ZIP de SIES trae un RAR5 con un CSV latin-1 `;` de 156 MB (280.160 filas, 58 columnas, año como `MAT_<año>`,
  decimales con coma). Se abre con bsdtar (`tar.exe` de Windows). Comandos nuevos `descargar` (manifiesto sha256,
  no repite si está intacto, rechaza HTML) y `procesar matricula` → `data/interim/matricula.parquet`.
  Cifra de control: matrícula total 2026 = 1.497.548 (sha256 4ac169c2…e236). Próximo: T2 tabla maestra de IES.
- **L8** (2026-12-20) H1 de Hermes hecho y revisado: la retención de 1er año está en Informes Anuales
  (`docs/fuente_retencion.md`), XLSX 2026 con cohortes 2007–2025 por institución en formato ancho; el cruce con la
  matrícula por código de institución da 105/105. Se suma a T3.
- **L9** (2026-12-20) Revisión nativa de T1 (riesgo, resiliencia, confiabilidad): aprobada, receipt quemado, 8
  observaciones no bloqueantes. Con «dale» se abrió T1b: el RAR se extrae en carpeta temporal propia (no toma un
  CSV de una corrida anterior, rechaza 0 o >1 CSV), la descarga rechaza cuerpo vacío o truncado (Content-Length),
  el manifiesto se escribe atómico y uno ilegible provoca nueva descarga. Pendiente menor sin tocar: R4-003
  (validar firma ZIP). Próximo: T2.
- **L10** (2026-12-20) Revisión nativa de T1b: aprobada, receipt quemado. Observación compartida por 3 lentes
  (R1-001/R3-001/R4-001): el control de Content-Length compara bytes ya descomprimidos con el tamaño comprimido si
  el servidor responde con gzip, y un header malformado da ValueError en vez de DescargaInvalida. R3-002 es falso
  positivo (`destino.mkdir` en matricula.py:40). Sin corregir: R3-003 (rglob vs. metadatos de macOS), R3-004 (más
  casos de manifiesto).
- **L11** (2026-12-20) «continua». Corregido R1-001/R3-001/R4-001: el largo se compara con los bytes del cable
  (`num_bytes_downloaded`), no con los descomprimidos; Content-Length inválido → DescargaInvalida. Los tests usan
  respuestas en streaming como un servidor real. 23 tests; redescarga real OK. H2 encargado a Hermes; sigue T2.
- **L12** (2026-12-20) T2 hecho: `procesar instituciones` → `outputs/instituciones.parquet` (codigo_ies, nombre,
  tipo, clasificaciones, acreditación, años, vigente, matrícula del último año, nombres históricos). Nombre,
  clasificación y acreditación salen del último año (verificado: un solo valor por código en ese año). El sufijo
  «(* CARRERA EN CONVENIO …)» se normaliza al nombre base (3 universidades). Control: 217 códigos, 116 vigentes,
  suma de vigentes = 1.497.548 = matrícula 2026. Próximo: T3 con la estructura que documenta Hermes (H2).
- **L13** (2026-12-21) «confirmo que esta revocada, revisalos». Revisión nativa de 8fbee6e+3e8d1e3 (resiliencia,
  confiabilidad): corrección pedida, R3-001/R4-001 CRITICAL determinista: `--salidas` quedó en el subparser compartido
  y `procesar matricula` la aceptaba e ignoraba. Corregido en 9734534 (ahora la rechaza con exit 2); chequeo
  diferencial contra 05b23e2: `fuentes` y `procesar matricula` idénticos. Validación dirigida aprobada, receipt quemado.
  H2 de Hermes aceptado (`docs/estructura_fuentes_t3.md`): 8 códigos cambian de nombre entre años en oferta y
  titulados; la matrícula histórica muestra solo el nombre vigente. S1: key revocada (Sebastián); línea quitada en
  sies-dashboard rama `fix/remove-hardcoded-api-key` commit 36b48c3, sin push. Próximo: T3.
- **L14** (2026-12-21) «podriamos comparar por grupo al que pertenecen, universidad, cft, etc. privados, publicos,
  g9, cruch, etc. catolicas de chile. compararemos matricula, brecha de genero, podriamos comparar entre regiones».
  Medido en matrícula 2026: SIES trae tipo (U/IP/CFT), CRUCH (30) vs. privadas (23) y estatal/privada (U y CFT);
  G9 y católicas no vienen y se curan con fuente (H3, Hermes); 16 regiones, 42 IES multirregión; mujeres+hombres+nb
  = total exacto, nb solo desde 2023. Nuevo S7 y T2c.
- **L15** (2026-12-21) Decisión de Sebastián sobre «católicas» (pregunta con opciones): «Solo las 6 de la Iglesia»
  (PUC, PUCV, UCN, UCSC, UCM, UCT). H3 de Hermes aceptado. T2c hecho: `procesar grupos` → `outputs/grupos.parquet`,
  formato largo codigo_ies × dimensión (tipo, cruch, propiedad, red) × grupo; los grupos curados se validan contra
  la tabla de instituciones y deben ser universidades. Retención: `leer_retencion` (formato largo, n/a y celda
  vacía → nulo; control 31 CFT, 23 IP, 51 U). T3: oferta, personal y titulados en paralelo con 3 escritores.
- **L16** (2026-12-21) T3: 3 escritores en paralelo (oferta, personal, titulados; disparador de paralelismo) + retención
  inline; reglas comunes en `comun.py`. Controles reales: oferta 396.003 filas 2010–2026, 131 IES en 2026 (~7 min de
  lectura); personal 2.820 filas por hoja 2008–2026, 117 IES en 2026; titulados 234.074 filas 2007–2025, 329.011
  titulaciones y 123 IES en 2025 (~2,5 min); retención 4.085 filas, cohortes 2007–2025. Avisos para T4: en titulados
  el desglose por sexo viene vacío (no cero) en muchos programas; en personal-JCE la suma por región y por edad no
  cuadra con el total en 5 y 181 filas. `procesar <fuente>` escribe en data/interim; tests de bases grandes marcados
  `lento` (`uv run pytest -m lento`); suite rápida 60 tests en ~38 s. Assess 9734534..4723d9f: medium, under_budget.
- **L17** (2026-12-21) «arranca» (respuesta a «¿Arranco T4?»). T4 se parte en T4a (agregados + notebook, inline),
  T4b (auditoría de calidad, escritor paralelo con superficie disjunta), H4 (Hermes: cifras oficiales para contrastar)
  y T4c (informe). Las funciones de agregación quedan en `src/` con tests para que T5 las reutilice; los notebooks
  solo las llaman y grafican. Control previo: en matrícula, mujeres + hombres + no binarios = total en las 280.160
  filas; serie nacional 776.838 (2007) a 1.497.548 (2026), caída única en 2020.
- **L18** (2026-12-21) T4a hecho (71def29): `con_grupos` y `matricula_por` con 4 tests; notebook 01 ejecutado; tablas
  en `outputs/exploracion/`. Hallazgos para T4c: (1) todo el crecimiento 2016→2026 es no presencial (32.444 →
  265.310); la presencial está plana (1,19 M); (2) por eso la Metropolitana crece 34,7% y lidera: casi toda la
  matrícula no presencial se asigna a sedes de la RM, así que el comparador regional debe poder filtrar
  modalidad presencial; (3) Ñuble aparece desde 2007 (SIES recodifica la región hacia atrás), la serie regional
  es consistente; (4) mujeres 49,6% (2007) → 53,3% (2026); brecha más negativa en Tecnología (21,1% mujeres) y
  más positiva en Educación (75,2%); CFT 68,4% mujeres en 2026 (51,0% en 2007).
- **L19** (2026-12-21) T4b hecho (76a00f7): `auditar()` con 9 tests rápidos + 1 lento; suite rápida 73 tests en 26 s.
  El escritor no observó RED (escribió el código antes que los tests); se acepta con el test real como evidencia.
  Tolerancia JCE fijada en 0,01 (con 0,5 no se reproducen los 181/5 conocidos). Tabla en
  `outputs/exploracion/calidad.csv`. Quiebres: titulados 2020 −17,4% y 2021 +38,3% (pandemia); JCE 2013 +28,1%;
  saltos por institución, p. ej. código 100 en 2026 (61.410 → 114.680), cierres de 27 (2013–2015) y 126 (2018–2019).
- **L20** (2026-12-21) H4 (Hermes) y T4c hechos. Contraste verificado por Claude contra las bases: matrícula 2007–2026,
  matrícula 2026 por tipo, titulaciones 2025 por nivel y JCE 2026 coinciden exacto; académicos 2026 difieren
  (109.768 por institución vs 94.650 personas únicas) y retención universitaria (83,2 % promedio simple vs 84,7 %
  ponderado) por definición. Informe en `docs/informe_exploracion.md` con decisiones para T5–T7; el objetivo de T7
  queda para Sebastián.
- **L21** (2026-12-21) «arranca» (respuesta a «¿Arranco T5?»). T5 se parte en T5a (publicar tablas curadas en
  `outputs/`, porque el tablero solo lee ahí y `data/interim` no se versiona), T5b (Ficha, Comparador, Explorador) y
  T5c (Grafo). Explorador read-only mapea el molde `anid-portal` (no está en las rutas conocidas) y el grafo de
  `sies-dashboard`. Dato nuevo: la matrícula no trae modalidad en 2007–2010 (todas las filas); el filtro presencial
  de la vista regional parte en 2011 y esos años se publican como «Sin información».
- **L22** (2026-12-21) T5a hecho (8f3f27e): `procesar tablero` publica matricula_ies (52.178 filas), titulados_ies
  (22.378), personal_ies (2.820) y retencion_ies (4.085) en ~3 s; controles: matrícula 2007 776.838 y 2026
  1.497.548, titulaciones 2025 329.011. Suite 79 tests. Mapeo: `anid-portal` no existe en el equipo (sin repo,
  sin `fichas.json`); el grafo de sies-dashboard es `grafo/grafo_sies.json` (89 entidades, 5 relaciones, aristas de
  co-mención) dibujado con pyvis a un HTML; tema terracota en su `.streamlit/config.toml`. Pregunta abierta a
  Sebastián: qué tablero es la referencia visual de S4.
- **L23** (2026-12-21) Decisión de Sebastián (molde visual): «Tema de sies-dashboard (Recommended)». Base del
  tablero hecha inline: tema terracota, `datos.py` (lee solo `outputs/`), `consultas.py` (filtros puros, 3 tests;
  escritos junto al código, sin RED previo), `ui.py`, navegación con Inicio y Explorador (3 pruebas AppTest).
  Ficha, Comparador y Grafo van a 3 escritores en paralelo con superficies disjuntas; el padre maneja git y app.py.
- **L24** (2026-12-21) T5c hecho (b546195): página Grafo con vis-network (versión fijada 9.1.9 por el padre; el
  escritor la dejó sin versión), 7 tests (RED observado: ImportError). Copia byte a byte del JSON (sha256 397e95cb…).
  89 nodos, 1.803 aristas de co-mención (238 con peso ≥ 2), 3 de 5 relaciones directas válidas (las otras 2 apuntan
  a entidades inexistentes o a sí mismas). Sin chat, sin diagnóstico, sin llamadas a modelos.
- **L25** (2026-12-21) T5b hecho. Ficha (fb16d88; RED ImportError; 12 tests): % mujeres real vs esperado por mezcla
  de áreas, p. ej. UCT 2026 pregrado 56,5 % vs 57,0 %. Comparador (8ad1aae; RED ImportError; 10 tests): modos
  instituciones, grupos y regiones (presencial por defecto); G9 vs católicas 2026 presencial pregrado: 172.598 vs
  107.915, 50,8 % vs 53,7 % mujeres. Costura: suite 114 tests en 43 s; app completa navega las 5 páginas sin
  excepciones (AppTest); servidor real respondió `ok`/200. Ajustes del padre: `st.iframe` en vez de
  `components.html` (obsoleto), `width="stretch"`, y `server.address = "localhost"` porque Streamlit escuchaba en
  todas las interfaces (mostraba URL externa).
- **L26** (2026-12-21) «buen trabajo guardemos mientras continuamos luego». Pausa con T1–T5 hechos y commiteados en
  `feat/fase1-datos` (sin push). Al retomar: T6 indicadores (retención, titulados/matrícula, estudiantes por JCE desde
  2013, conglomerados de pares); después T7, cuyo objetivo elige Sebastián (candidato: matrícula de 1er año por grupo
  y modalidad). Revisión RDD pendiente desde 9734534 (tramo medium, under_budget).
- **L27** (2026-12-23) «retomemos el proyecto de sies» y «dale arranca» (respuesta a arrancar T6 y actualizar la fila
  del registro). La rama ya estaba en origin (L26 decía sin push). Prototipo con matrícula 2026: silueta 0,24
  (universidades, k=5) y 0,31 (IP+CFT, k=3), es decir, bordes difusos; por eso se publican además los 8 pares más
  cercanos de cada institución. T6 va en tres unidades dependientes, inline.
- **L28** (2026-12-23) T6a hecho: RED (módulo inexistente) → GREEN 7 tests; `procesar indicadores` publica 3.011 filas
  (institución × año); suma 2026 = 1.497.548; % mujeres y diferencia con lo esperado coinciden con la Ficha en las 116
  instituciones de 2026. **Corrección a L25:** «56,5 % vs 57,0 %» es la U. Católica de la Santísima Concepción (93), no
  la UCT (94), que tiene 60,7 % vs 58,7 % esperado. `titulados_por_100` es una razón de flujos, no titulación oportuna.
- **L29** (2026-12-23) T6b hecho (e23503c): RED (módulo inexistente) → GREEN 8 tests. Universidades 51 en 5 grupos (silueta
  0,24; ARI 0,77 con 2025), IP+CFT 51 en 3 (0,31; ARI 1,00); 14 vigentes fuera por tener menos de 200 estudiantes. Pares:
  7 de 8 (mediana) se conservan entre 2025 y 2026. Dependencia nueva: scikit-learn (la usará también T7).
  T6c hecho: página Pares, RED → GREEN 6 tests; revisada con capturas reales, que mostraron que Streamlit reemplazaba
  la paleta terracota en todas las líneas del tablero: corregido en `ui.linea` con test. Suite 136 tests. UCT 2025–2026
  frente a la mediana de sus pares: retención 84,6 vs 84,1 %, titulados por 100 12,2 vs 14,2, estudiantes por JCE 18,0
  vs 23,4. Risk: item 5 (dependencia nueva). Próximo: T7, objetivo por elegir (Sebastián).
- **L30** (2026-12-23) Verificación independiente de T6 (54deca3..ea65147): S8 cumplido, sin bloqueos; 3.011 filas de
  indicadores y 816 pares recalculados con código propio coinciden; página Pares sin errores en las 102 instituciones;
  solo se agregan scikit-learn y sus transitivas. Corregido: el ARI con k = 4 es 0,84, no 0,94 (venía del prototipo).
  Menor sin tocar: `procesar indicadores` sin tablas previas muestra un FileNotFoundError crudo, igual que `tablero`.
- **L31** (2026-12-23) «envia un sub agente a auditar, lo que buscamos en navegabilidad ux y ui, con el informe en mano
  corregiremos». Auditoría de solo lectura en curso; entrega `docs/auditoria_ux_ui.md`.
- **L32** (2026-12-23) Revisión nativa de 54deca3..42d069a (legibilidad y confiabilidad, con consentimiento de Sebastián):
  aprobada y acusada, 8 observaciones no bloqueantes. Por corregir junto con la auditoría UX: R3-002 (si la matrícula de
  un año nuevo se publica antes que el personal académico, `procesar indicadores` falla: el perfil debe usar el último año
  con ambas bases), R3-001 (el tablero entero se bloquea si faltan solo las tablas de Pares), R2-001 (argumentos por
  posición en el CLI), R2-002 (constantes repetidas en la página). Límite revisado: 42d069a.
- **L33** (2026-12-23) «dale corrige»: 4 tandas y estas decisiones: institución inicial UCT y después la última elegida;
  Inicio con «Tu institución» arriba y panorama debajo; Grafo se mantiene, explicado y sin nodos sueltos; móvil no se
  prioriza; nombres en mayúsculas como los publica SIES. El informe (`docs/auditoria_ux_ui.md`) no se versiona (regla 4
  del hub). Tanda 1 hecha: `institucion.py` (`?ies=` manda, sesión, UCT), enlaces Ficha/Pares/Comparador, sin cifras de
  otra institución; perfil de pares en el último año con personal académico; Pares ausente no bloquea el resto.
  RED → GREEN 17 tests; recorrido real en Edge correcto; pares publicados sin cambios.
- **L34** (2026-12-23) Tandas 2, 3 y 4 hechas (47ac7e6). Páginas revisadas en Edge; 178 tests en verde y ruff limpio. Hallazgo en
  Grafo: de 506 «hechos» extraídos por el modelo local, 259 vienen vacíos y hay cifras falsas (atribuye 184.563
  estudiantes a la UCT, que tiene 12.592). La página ya no muestra esas cifras: solo temas, vínculos e informes donde
  aparecen; el tamaño del punto pasa a ser el número de informes. Se descarta el tema «ENTIDAD» (resto de plantilla).
  No se hizo: móvil (U18, no priorizado), fila de filtros dentro del CSV (rompería su lectura), idioma declarado de la
  página y textos propios de Streamlit en inglés. U22 era incorrecto en un punto: el Comparador sí permite elegir
  instituciones históricas. Próximo: T7, a la espera del objetivo.
- **L35** (2026-12-23) «creo que no se ve del todo atractivo, con enfasis en el grafo». Causa en Grafo: unir temas por
  coincidir en cinco informes conecta casi todo con todo (238 líneas). Ahora la vista principal es la red de 102
  instituciones unidas a sus 8 pares (datos propios), y la segunda une informes con sus temas. Dibujo propio en SVG
  (`red.py`, `red.html`), posiciones fijas, sin librería externa. En todas las páginas: tarjetas, tipografía (Bricolage
  Grotesque y DM Sans), logo, curvas de historia en Inicio y líneas continuas (trazos solo con más de 4 series).
- **L36** (2026-12-23) «buen trabajo ahoa commit push y merge»: fases 1 a 4 en `main` (c138fe7), avance directo. Después,
  «dale» al objetivo de T7. Rama `feat/fase5-pronostico`.
- **L37** (2026-12-23) T7 hecho. RED (módulo inexistente) → GREEN. Backtest 2016–2025, 135 casos por método: promedio de tres
  métodos WAPE 7,1 %, ingenuo 7,5 %, gradient boosting solo 8,3 %. Elegido en vivo desde 2019: 7,96 % contra 7,98 %, es
  decir, empate. No se ajustó nada después de ver resultados. Hallazgo: en 2026 el CFT INACAP (430) pasó al IP INACAP
  (100); por eso IP y CFT se pronostican juntos, y el salto de % de mujeres en CFT de Inicio era solo ese traspaso (sin
  INACAP: 68,1 % en 2025 y 68,4 % en 2026). Se aclara en Inicio.
- **L38** (2026-12-23) «si, ademas deja una dedicatoria al equipo de dgob de la UCT con la siguiente imagen»: autoriza subir y
  fusionar `feat/fase5-pronostico` en `main`. Dedicatoria al final de Inicio y del README, con el dibujo recortado (`dgob.jpg`).
