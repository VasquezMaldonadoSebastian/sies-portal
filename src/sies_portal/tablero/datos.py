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
]
TABLAS_PARES = ["indicadores_ies", "conglomerados_ies", "pares_ies"]  # only peers need them


def faltantes(tablas: list[str] | None = None) -> list[str]:
    """Published tables that are not on disk; by default the ones every page needs."""
    return [t for t in (TABLAS if tablas is None else tablas) if not (OUTPUTS / f"{t}.parquet").exists()]


@st.cache_data(show_spinner=False)
def tabla(nombre: str) -> pd.DataFrame:
    if nombre not in TABLAS + TABLAS_PARES:
        raise ValueError(f"unknown table {nombre!r}; available: {TABLAS + TABLAS_PARES}")
    return pd.read_parquet(OUTPUTS / f"{nombre}.parquet")
