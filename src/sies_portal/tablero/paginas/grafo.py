"""Two networks: institutions linked to their peers, and topics linked to the SIES reports naming them."""

import pandas as pd
import streamlit as st

from sies_portal.tablero import grafo_datos as gd
from sies_portal.tablero import red
from sies_portal.tablero.datos import OUTPUTS, TABLAS_PARES, faltantes, tabla
from sies_portal.tablero.institucion import COMPARADOR, FICHA, PARES, enlace, selector
from sies_portal.tablero.ui import fuente, nombre_corto

INSTITUCIONES, TEMAS = "Instituciones", "Temas de los informes"

st.title("Grafo")
datos = gd.cargar(OUTPUTS / "grafo" / "grafo_sies.json")
vistas = [INSTITUCIONES] * (not faltantes(TABLAS_PARES)) + [TEMAS] * (datos is not None)
if not vistas:
    st.info("No hay redes publicadas en `outputs/`.")
    st.stop()
vista = st.radio("Ver", vistas, horizontal=True, label_visibility="collapsed")

if vista == INSTITUCIONES:
    st.markdown(
        "Cada círculo es una institución, unida a las 8 de perfil más parecido. Mientras más grande, más "
        "estudiantes. Pasa el cursor para recorrer la red."
    )
    codigo = selector("sel_grafo")
    familias = tabla("conglomerados_ies")
    if codigo not in set(familias["codigo_ies"]):
        st.info("Esta institución no tiene pares calculados, por eso no aparece en la red.")
    matricula = tabla("matricula_ies")
    anio = int(familias["anio"].max())
    totales = matricula[matricula["anio"] == anio].groupby("codigo_de_institucion")["total_matricula"].sum()
    nombres = tabla("instituciones").set_index("codigo_ies")["nombre"].map(nombre_corto).to_dict()
    st.iframe(
        red.html(
            red.instituciones(tabla("pares_ies"), familias, nombres, totales, codigo),
            "Red de instituciones unidas a sus pares; el detalle está en la página Pares",
        ),
        height="content",
    )
    with st.container(horizontal=True):
        enlace(FICHA, codigo)
        enlace(PARES, codigo)
        enlace(COMPARADOR, codigo, "Comparar con otras")
    fuente(f"Fuente: SIES, bases de matrícula y personal académico {anio}. Pares calculados por perfil.")
else:
    st.markdown(
        "Cinco informes SIES (naranja) y los temas que nombran (azul). Mientras más grande el tema, en más "
        "informes aparece. Pasa el cursor para recorrer la red."
    )
    todos = st.toggle("Incluir temas que aparecen en un solo informe", value=False)
    temas = gd.temas_por_informe(datos, minimo=1 if todos else 2)
    nombre = st.selectbox("Tema", sorted(temas, key=lambda t: (-len(temas[t]), t)))
    st.iframe(
        red.html(
            red.informes(temas, gd.nombre_informe, nombre),
            "Red de temas unidos a los informes que los nombran; el detalle está en la tabla siguiente",
        ),
        height="content",
    )
    st.subheader(f"Dónde aparece «{nombre}»")
    _, menciones = gd.ficha_entidad(datos, nombre)
    filas = pd.DataFrame(menciones)
    filas["documento"] = filas["documento"].map(gd.nombre_informe)
    filas = filas.rename(columns={"documento": "Informe", "contexto": "De qué habla"})
    st.dataframe(
        filas[["Informe", "De qué habla"]].drop_duplicates().sort_values("Informe"),
        hide_index=True,
        width="stretch",
    )
    # The extracted facts stay out on purpose: most are empty and some are false (odd/tasks, L34).
    st.caption(
        "Un modelo automático detectó los temas y puede equivocarse. Las cifras que extrajo no se muestran "
        "porque muchas son erróneas."
    )
    fuente("Fuente: cinco informes SIES 2021–2025, procesados en sies-dashboard (llama3.2:3b).")
