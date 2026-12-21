"""Reglas compartidas por los lectores de bases SIES: nombres de columna, año y números."""

from __future__ import annotations

import re
import unicodedata

import pandas as pd


def normalizar_columna(nombre: str) -> str:
    """`' % COBERTURA TES'` -> `pct_cobertura_tes`; `AÑO` -> `anio`."""
    texto = unicodedata.normalize("NFKD", str(nombre).strip()).encode("ascii", "ignore").decode()
    texto = re.sub(r"[^a-z0-9]+", "_", texto.lower().replace("%", "pct ")).strip("_")
    return "anio" if texto == "ano" else texto


def anio_con_prefijo(valores: pd.Series, prefijo: str) -> pd.Series:
    """`MAT_2026` -> 2026 para `prefijo="MAT"`; cualquier otro formato es un error con los valores malos."""
    patron = re.compile(rf"^{re.escape(prefijo)}_(\d{{4}})$")
    texto = valores.astype("string").str.strip()
    extraido = texto.str.extract(patron, expand=False)
    malos = texto[extraido.isna()].unique()
    if len(malos):
        raise ValueError(f"año con formato desconocido (se espera {prefijo}_<año>): {list(malos[:5])}")
    return extraido.astype("int64")


def numero(valores: pd.Series, entero: bool) -> pd.Series:
    """Texto SIES a número: sin espacios ni `%`, coma decimal, vacío = nulo; falla si no es número."""
    limpio = (
        valores.astype("string")
        .str.strip()
        .str.rstrip("%")
        .str.replace(",", ".", regex=False)
        .replace("", pd.NA)
    )
    numeros = pd.to_numeric(limpio, errors="raise")
    return numeros.astype("Int64") if entero else numeros.astype("float64")
