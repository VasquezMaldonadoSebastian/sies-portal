"""Shared look and Chilean formatting: palette, fonts, KPI row, tables, CSV and chart defaults."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Terracotta first. Order and tones checked for colour blindness (adjacent dE >= 13) and 3:1 contrast.
PALETA = ["#B8552E", "#2478A8", "#4F8A3A", "#7A52B3", "#A67C00", "#C44C86", "#8F2F1E", "#00918A"]
GRIS = "#8A7F72"  # context marks
SIN_DATO = "s/d"
MAX_CELDAS_FORMATO = 200_000  # beyond this a styled table is slower than useful
GLOSARIO = {
    "JCE": (
        "**JCE** (jornada completa equivalente): horas contratadas de todos los académicos, "
        "expresadas en jornadas completas. Dos académicos de media jornada suman 1 JCE."
    ),
    "pp": ("**pp** (puntos porcentuales): resta entre dos porcentajes. De 50 % a 53 % hay +3 pp."),
    "CRUCH": (
        "**CRUCH**: Consejo de Rectoras y Rectores de las Universidades Chilenas; reúne 30 "
        "universidades estatales y privadas."
    ),
    "red": (
        "**Redes**: G9 son las nueve universidades públicas no estatales del CRUCH; Católicas son las"
        " seis que dependen de la Iglesia. Varias pertenecen a ambas."
    ),
    "retencion": (
        "**Retención de primer año**: porcentaje de quienes ingresaron en un año (su cohorte) y "
        "seguían en la institución al año siguiente."
    ),
    "brecha": (
        "**Brecha de género**: porcentaje de mujeres menos porcentaje de hombres. Positiva: hay más mujeres."
    ),
    "esperado": (
        "**Esperado por áreas**: porcentaje de mujeres que tendría la institución si en cada área "
        "tuviera el promedio nacional. Positivo: tiene más mujeres que lo habitual para lo que "
        "imparte."
    ),
    "titulados": (
        "**Titulados por 100 estudiantes** (pregrado): titulados del año por cada 100 matriculados. "
        "No es titulación oportuna: baja cuando la matrícula crece rápido."
    ),
    "mediana": (
        "**Mediana de sus pares**: el valor del medio al ordenar a los pares; la mitad está sobre él."
    ),
    "conglomerado": (
        "**Conglomerado**: grupo de instituciones de perfil parecido, formado por un algoritmo. Sus "
        "bordes son difusos."
    ),
}
FONDO = "#FCFAFA"
TEXTO = "#2B2520"

_CSS = """
<style>
  [data-testid="stMetric"] { background: #FCFAFA; }
  [data-testid="stMetricChart"] svg { background: transparent !important; }
  [data-testid="stPlotlyChart"] { background: #FCFAFA; border: 1px solid #E3DAD1; border-radius: 0.75rem;
    overflow: hidden; }
  .fuente { color: #6E6459; font-size: 0.8rem; }
  :focus-visible { outline: 2px solid #B8552E !important; outline-offset: 2px; }
</style>
"""


def aplicar_estilo() -> None:
    st.markdown(_CSS, unsafe_allow_html=True)


def kpis(items: list[tuple]) -> None:
    """Row of cards: (label, value, signed change or note or None[, yearly series to sketch])."""
    for columna, (etiqueta, valor, delta, *serie) in zip(st.columns(len(items)), items, strict=True):
        # Points of gender share are neither good nor bad: keep them out of green and red.
        neutro = delta is not None and " pp" in delta
        nota = delta is not None and delta[0] not in "+-"  # context, not a change: no arrow
        columna.metric(
            etiqueta,
            valor,
            delta,
            delta_color="off" if neutro or nota else "normal",
            delta_arrow="off" if nota else "auto",
            border=True,
            height="stretch",
            chart_data=serie[0] if serie else None,
            chart_type="area",
        )


def glosario(*terminos: str) -> None:
    with st.expander("¿Qué significan estos términos?", icon=":material/help:"):
        for termino in terminos:
            st.markdown(GLOSARIO[termino])


def estilo_figura(fig: go.Figure, titulo: str | None = None) -> go.Figure:
    fig.update_layout(
        title=titulo,
        separators=",.",
        paper_bgcolor=FONDO,
        plot_bgcolor=FONDO,
        font={"family": "DM Sans, sans-serif", "color": TEXTO, "size": 13},
        title_font={"family": "Bricolage Grotesque, DM Sans, sans-serif", "size": 17},
        title_pad={"l": 14},
        colorway=PALETA,
        legend={"orientation": "h", "y": -0.12, "yanchor": "top", "x": 0},
        margin={"l": 20, "r": 24, "t": 60 if titulo else 24, "b": 20},
    )
    return fig


def linea(
    df: pd.DataFrame,
    x: str,
    y: str,
    color: str | None = None,
    titulo: str | None = None,
    *,
    eje_y: str | None = None,
    decimales: int = 0,
    resaltar: str | None = None,
) -> go.Figure:
    """Line chart whose series differ by colour and marker (dash if crowded); `resaltar` thickens one."""
    orden = {}
    if color is not None and resaltar is not None:
        otras = [s for s in df[color].unique() if s != resaltar]
        orden = {color: [resaltar, *otras]}  # first slot: theme colour, solid line
    # Marker shape is enough to tell a few lines apart; dashes only help when there are many.
    apretado = color is not None and df[color].nunique() > 4
    # Explicit colours: the Streamlit theme overrides the layout colorway.
    fig = px.line(
        df,
        x=x,
        y=y,
        color=color,
        symbol=color,
        line_dash=color if apretado else None,
        markers=True,
        color_discrete_sequence=PALETA,
        category_orders=orden,
    )
    fig.update_traces(line_width=2.5, marker_size=6, hovertemplate="%{y}")
    if resaltar is not None:
        fig.update_traces(line_width=4, marker_size=9, selector={"name": resaltar})
    estilo_figura(fig, titulo)
    fig.update_layout(hovermode="x unified", legend_title_text=None)
    fig.update_xaxes(title_text=None, tickformat="d", showgrid=False)
    fig.update_yaxes(
        title_text=eje_y,
        gridcolor="#EAE3DC",
        tickformat=f",.{decimales}~f" if decimales else ",.0f",
        hoverformat=f",.{decimales}f",
    )
    return fig


def fuente(texto: str) -> None:
    st.markdown(f'<p class="fuente">{texto}</p>', unsafe_allow_html=True)


def numero(valor: float, decimales: int = 0) -> str:
    """Chilean number format: dot thousands, comma decimals."""
    texto = f"{valor:,.{decimales}f}"
    return texto.replace(",", "_").replace(".", ",").replace("_", ".")


def porcentaje(valor: float | None, decimales: int = 1) -> str:
    return SIN_DATO if valor is None or pd.isna(valor) else f"{numero(valor, decimales)} %"


def variacion(valor: float | None, unidad: str, anio: int) -> str | None:
    """Signed change against a year, e.g. `+6,7 % vs 2025`; None when there is nothing to compare."""
    if valor is None or pd.isna(valor):
        return None
    if round(valor, 1) == 0:
        return f"sin cambio vs {anio}"
    return f"{'+' if valor >= 0 else '-'}{numero(abs(valor), 1)} {unidad} vs {anio}"


def tabla_local(df: pd.DataFrame, decimales: dict[str, int]):
    """Table for `st.dataframe` shown as 1.234,5 while its columns stay numeric, so sorting works."""
    if df.size > MAX_CELDAS_FORMATO:
        return df
    formatos = {c: (lambda v, d=d: numero(v, d)) for c, d in decimales.items() if c in df.columns}
    return df.style.format(formatos, na_rep=SIN_DATO)


def csv_local(df: pd.DataFrame, decimales: dict[str, int]) -> bytes:
    """CSV that Excel opens correctly in Chile: `;` between columns, decimal comma, UTF-8 with BOM."""
    redondeado = df.round({c: d for c, d in decimales.items() if c in df.columns})
    return redondeado.to_csv(index=False, sep=";", decimal=",", lineterminator="\n").encode("utf-8-sig")


def nombre_corto(nombre: str) -> str:
    """Institution name for legends and labels: `U. CATOLICA DE TEMUCO`."""
    return nombre.replace("PONTIFICIA UNIVERSIDAD", "P. U.").replace("UNIVERSIDAD", "U.")
