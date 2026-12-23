"""Tablero SIES-Portal. Solo lee `outputs/`; nunca descarga ni transforma datos."""

from pathlib import Path

import streamlit as st

from sies_portal.tablero.datos import faltantes
from sies_portal.tablero.ui import aplicar_estilo

PAGINAS = Path(__file__).resolve().parent / "paginas"

st.set_page_config(page_title="SIES-Portal", layout="wide")
aplicar_estilo()
st.logo(str(PAGINAS.parent / "marca.svg"), size="large")

if pendientes := faltantes():
    st.title("SIES-Portal")
    st.info(
        "Faltan tablas publicadas en `outputs/`: "
        + ", ".join(pendientes)
        + ". Corre el pipeline (`uv run sies-pipeline procesar ...`) para generarlas."
    )
    st.stop()

navegacion = st.navigation(
    [
        st.Page(PAGINAS / "inicio.py", title="Inicio", icon=":material/home:", default=True),
        st.Page(PAGINAS / "ficha.py", title="Ficha", icon=":material/account_balance:"),
        st.Page(PAGINAS / "comparador.py", title="Comparador", icon=":material/compare_arrows:"),
        st.Page(PAGINAS / "pares.py", title="Pares", icon=":material/group_work:"),
        st.Page(PAGINAS / "pronostico.py", title="Pronóstico", icon=":material/trending_up:"),
        st.Page(PAGINAS / "explorador.py", title="Explorador", icon=":material/table_view:"),
        st.Page(PAGINAS / "grafo.py", title="Grafo", icon=":material/hub:"),
    ]
)
st.set_page_config(page_title=f"{navegacion.title} · SIES-Portal")
navegacion.run()
