"""Cached readers of the published `outputs/` tables. The dashboard never reads data/ or downloads."""

from pathlib import Path

import pandas as pd
import streamlit as st

OUTPUTS = Path(__file__).resolve().parents[3] / "outputs"
TABLAS = [
    "instituciones",
    "grupos",
    "matricula_ies",
    "titulados_ies",
    "personal_ies",
    "retencion_ies",
    "indicadores_ies",
    "conglomerados_ies",
    "pares_ies",
]


def faltantes() -> list[str]:
    """Published tables the dashboard needs that are not on disk."""
    return [t for t in TABLAS if not (OUTPUTS / f"{t}.parquet").exists()]


@st.cache_data(show_spinner=False)
def tabla(nombre: str) -> pd.DataFrame:
    if nombre not in TABLAS:
        raise ValueError(f"unknown table {nombre!r}; available: {TABLAS}")
    return pd.read_parquet(OUTPUTS / f"{nombre}.parquet")
