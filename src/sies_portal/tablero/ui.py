"""Shared look: theme palette (from sies-dashboard), fonts, KPI row and chart defaults."""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

PALETA = ["#B8552E", "#2E6F8E", "#7A9E4B", "#C99A2E", "#6B4E8E", "#8E3B46", "#4B8E83", "#8A7F72"]
FONDO = "#FCFAFA"
TEXTO = "#2B2520"

_CSS = """
<style>
  @import url('https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,700&family=JetBrains+Mono:wght@400;500&display=swap');
  body, .stMarkdown, p, li, h1, h2, h3, h4, .stButton, .stSelectbox, .stMultiSelect, .stRadio {
    font-family: 'DM Sans', -apple-system, system-ui, sans-serif;
  }
  code, pre { font-family: 'JetBrains Mono', ui-monospace, monospace; }
  [data-testid="stMetricValue"] { font-weight: 700; }
  .fuente { color: #8A7F72; font-size: 0.8rem; }
</style>
"""


def aplicar_estilo() -> None:
    st.markdown(_CSS, unsafe_allow_html=True)


def kpis(items: list[tuple[str, str, str | None]]) -> None:
    """Row of metric cards: (label, value, delta or None)."""
    for columna, (etiqueta, valor, delta) in zip(st.columns(len(items)), items, strict=True):
        columna.metric(etiqueta, valor, delta)


def estilo_figura(fig: go.Figure, titulo: str | None = None) -> go.Figure:
    fig.update_layout(
        title=titulo,
        paper_bgcolor=FONDO,
        plot_bgcolor=FONDO,
        font={"family": "DM Sans, sans-serif", "color": TEXTO},
        colorway=PALETA,
        legend={"orientation": "h", "y": -0.2},
        margin={"l": 10, "r": 10, "t": 50 if titulo else 10, "b": 10},
    )
    return fig


def linea(df, x: str, y: str, color: str | None = None, titulo: str | None = None) -> go.Figure:
    # Explicit sequence: the Streamlit theme overrides the layout colorway.
    fig = px.line(df, x=x, y=y, color=color, markers=True, color_discrete_sequence=PALETA)
    return estilo_figura(fig, titulo)


def fuente(texto: str) -> None:
    st.markdown(f'<p class="fuente">{texto}</p>', unsafe_allow_html=True)


def numero(valor: float, decimales: int = 0) -> str:
    """Chilean number format: dot thousands, comma decimals."""
    texto = f"{valor:,.{decimales}f}"
    return texto.replace(",", "_").replace(".", ",").replace("_", ".")
