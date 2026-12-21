"""Lectura de la base histórica de titulados SIES (una fila por programa, sede, jornada y año)."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from sies_portal.pipeline.comun import anio_con_prefijo, normalizar_columna, numero

# Prefijos de columnas (ya normalizadas) y su tipo. El resto queda como texto.
PREFIJOS_ENTEROS = ("total_", "titulaciones_", "rango_de_edad_", "duracion_", "codigo_de_institucion")
PREFIJOS_DECIMALES = ("promedio_",)

# SIES nombra la clave `CÓDIGO INSTITUCIÓN`; se unifica con matrícula y `instituciones.parquet`.
RENOMBRES = {"codigo_institucion": "codigo_de_institucion"}


def leer_titulados(ruta: Path) -> pd.DataFrame:
    """Lee la hoja `in` del XLSX oficial con columnas en snake_case y tipos numéricos."""
    df = pd.read_excel(ruta, sheet_name="in", dtype=str, na_filter=False, engine="openpyxl")
    df.columns = [RENOMBRES.get(c, c) for c in (normalizar_columna(c) for c in df.columns)]
    for col in df.columns:
        if col == "anio":
            df[col] = anio_con_prefijo(df[col], "TIT")
        elif col.startswith(PREFIJOS_ENTEROS):
            df[col] = numero(df[col], entero=True)
        elif col.startswith(PREFIJOS_DECIMALES):
            df[col] = numero(df[col], entero=False)
        else:
            df[col] = df[col].str.strip().replace("", pd.NA)
    return df
