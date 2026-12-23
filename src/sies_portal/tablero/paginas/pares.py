"""Pares: an institution against the ones most similar to it in profile."""

import plotly.graph_objects as go
import streamlit as st

from sies_portal.analisis.pares import MIN_MATRICULA, N_PARES, UNIVERSIDADES
from sies_portal.tablero import pares_datos as pdt
from sies_portal.tablero.datos import TABLAS_PARES, faltantes, tabla
from sies_portal.tablero.institucion import COMPARADOR, FICHA, enlace, selector
from sies_portal.tablero.ui import (
    GRIS,
    PALETA,
    estilo_figura,
    fuente,
    glosario,
    linea,
    nombre_corto,
    numero,
    tabla_local,
)

st.title("Pares")
st.write(
    f"Compara una institución con las {N_PARES} más parecidas en **perfil**: tamaño, modalidad, posgrado, "
    "académicos con doctorado y áreas. Los resultados no intervienen en la elección de los pares."
)

if pendientes := faltantes(TABLAS_PARES):
    st.info(
        "Faltan las tablas de pares: "
        + ", ".join(pendientes)
        + ". Corre `uv run sies-pipeline procesar indicadores` para generarlas."
    )
    st.stop()

indicadores = tabla("indicadores_ies")
conglomerados = tabla("conglomerados_ies").set_index("codigo_ies")
pares = tabla("pares_ies")
nombres = tabla("instituciones").set_index("codigo_ies")["nombre"]
anio_perfil = int(conglomerados["anio"].max())

codigo = selector("sel_pares")
with st.container(horizontal=True):
    enlace(FICHA, codigo)
    enlace(COMPARADOR, codigo, "Comparar con sus pares")
if codigo not in conglomerados.index:
    st.warning(
        f"{nombres[codigo]} no tiene pares: en {anio_perfil} tenía menos de {MIN_MATRICULA} estudiantes "
        "o no registraba matrícula."
    )
    st.stop()
propios = pdt.codigos_pares(pares, codigo)
grupo = conglomerados.loc[codigo]
mismo = conglomerados[
    (conglomerados["familia"] == grupo["familia"]) & (conglomerados["conglomerado"] == grupo["conglomerado"])
]

# 1. Outcomes against the peers
st.subheader("Resultados frente a sus pares")
comparacion = pdt.comparar(indicadores, pares, codigo)
comparacion["indicador"] = comparacion["indicador"].map(pdt.RESULTADOS)
comparacion = comparacion.rename(
    columns={
        "indicador": "Indicador",
        "anio": "Año",
        "institucion": "Institución",
        "mediana_pares": "Mediana pares",
        "diferencia": "Diferencia",
        "minimo": "Mín. pares",
        "maximo": "Máx. pares",
        "n_pares": "Pares con dato",
    }
)
st.dataframe(
    tabla_local(
        comparacion,
        dict.fromkeys(["Institución", "Mediana pares", "Diferencia", "Mín. pares", "Máx. pares"], 1),
    ),
    hide_index=True,
    width="stretch",
)
st.caption(
    "Retención: más alta, más estudiantes siguen al segundo año. Estudiantes por JCE: más bajo, "
    "menos estudiantes por académico. Una diferencia no es buena ni mala por sí sola."
)
glosario("retencion", "titulados", "JCE", "esperado", "pp", "mediana", "conglomerado")

indicador = st.selectbox("Evolución de", list(pdt.RESULTADOS), format_func=pdt.RESULTADOS.get)
serie = pdt.serie_vs_pares(indicadores, pares, codigo, indicador)
st.plotly_chart(
    linea(
        serie, "anio", "valor", "serie", eje_y=pdt.RESULTADOS[indicador], decimales=1, resaltar="Institución"
    ),
    width="stretch",
)
st.caption(f"Los pares son los de {anio_perfil}, aplicados a toda la serie.")

# 2. Who the peers are
st.subheader(f"Sus {N_PARES} pares")
perfil = indicadores[indicadores["anio"] == anio_perfil].set_index("codigo_ies")
columnas = {
    "matricula": "Matrícula",
    "pct_no_presencial": "% no presencial",
    "pct_posgrado": "% posgrado",
    "pct_jce_doctores": "% JCE con doctorado",
}
filas = perfil.loc[[codigo, *propios], list(columnas)].rename(columns=columnas)
filas.insert(0, "Institución", nombres.reindex(filas.index))
filas.insert(0, "N.º", ["—", *(str(n) for n in range(1, len(propios) + 1))])
st.dataframe(
    tabla_local(filas, {c: 0 if c == "Matrícula" else 1 for c in columnas.values()}),
    hide_index=True,
    width="stretch",
)
st.caption("La primera fila es la institución elegida; las demás van de la más a la menos parecida.")
st.markdown("**Abrir la ficha de un par**")
columnas_enlace = st.columns(2)
for i, par in enumerate(propios):
    with columnas_enlace[i % 2]:
        enlace(FICHA, par, f"{i + 1}. {nombres[par]}")

# 3. Map of the family
eje_y = "pct_jce_doctores" if grupo["familia"] == UNIVERSIDADES else "pct_no_presencial"
st.subheader(f"Mapa: {grupo['familia'].lower()}")
familia = perfil.loc[conglomerados.index[conglomerados["familia"] == grupo["familia"]]]
resto = familia.drop(index=[codigo, *propios])
fig = go.Figure()
for etiqueta, datos, color, tamano in [
    ("Otras", resto, GRIS, 8),
    ("Pares", familia.loc[propios], PALETA[1], 20),
    ("Institución elegida", familia.loc[[codigo]], PALETA[0], 15),
]:
    fig.add_scatter(
        x=datos["matricula"],
        y=datos[eje_y],
        mode="markers+text" if etiqueta == "Pares" else "markers",
        textfont={"size": 11, "color": "white"},
        name=etiqueta,
        marker={
            "color": color,
            "size": tamano,
            "opacity": 0.45 if etiqueta == "Otras" else 1,
            "line": {"width": 2, "color": "#FCFAFA"},
        },
        text=[str(n) for n in range(1, len(datos) + 1)] if etiqueta == "Pares" else None,
        customdata=[
            (nombre_corto(nombres[c]), numero(v))
            for c, v in zip(datos.index, datos["matricula"], strict=True)
        ],
        cliponaxis=False,
        hovertemplate="%{customdata[0]}<br>Matrícula: %{customdata[1]}<br>"
        + columnas[eje_y]
        + ": %{y:,.1f}<extra></extra>",
    )
estilo_figura(fig)
fig.update_layout(legend_y=-0.2)  # leaves room for the axis title
fig.update_xaxes(
    type="log",
    title="Matrícula total (escala logarítmica)",
    tickvals=[200, 500, 1000, 2000, 5000, 10000, 20000, 50000, 100000],
    ticktext=["200", "500", "1.000", "2.000", "5.000", "10.000", "20.000", "50.000", "100.000"],
)
fig.update_yaxes(title=columnas[eje_y])
st.plotly_chart(fig, width="stretch")
st.caption(
    "Los números son los de la tabla de pares. "
    "El mapa muestra dos rasgos; los pares se calculan con todos. "
    "Por eso no siempre son los más próximos."
)

# 4. Cluster
st.subheader("Su conglomerado")
st.write(
    f"**{grupo['familia']} {grupo['conglomerado']}**: {grupo['descripcion']} "
    f"({len(mismo)} instituciones, respecto del promedio de su familia)."
)
if grupo["silueta"] < 0.1:
    st.info("Está en el borde de su conglomerado: también se parece a instituciones de otro.")
with st.expander("Ver instituciones del conglomerado"):
    st.write(" · ".join(sorted(nombres.reindex(mismo.index))))

fuente(
    "Fuente: SIES, bases de matrícula, titulados, personal académico y retención. Los conglomerados tienen "
    "bordes difusos."
)
