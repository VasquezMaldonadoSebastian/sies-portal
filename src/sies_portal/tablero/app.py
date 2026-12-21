"""Tablero SIES-Portal. Solo lee `outputs/`; nunca descarga ni transforma datos."""

from pathlib import Path

import streamlit as st

OUTPUTS = Path(__file__).resolve().parents[3] / "outputs"

st.set_page_config(page_title="SIES-Portal", layout="wide")
st.title("SIES-Portal")
st.caption("Educación superior chilena en datos abiertos SIES / MiFuturo")

if not any(OUTPUTS.glob("*.parquet")):
    st.info("Aún no hay datos publicados en `outputs/`. Corre el pipeline (fase 1) para generarlos.")
