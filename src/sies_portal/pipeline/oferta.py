"""Lectura de la base histórica de oferta académica SIES (una fila por programa, sede, jornada y año)."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from sies_portal.pipeline.comun import anio_con_prefijo, normalizar_columna, numero

HOJA = "in"

# Columnas (ya normalizadas) por tipo. El resto queda como texto; `plan_especial` y `nombre_titulo`
# mezclan texto con algún `0` entero en 2010-2016: se dejan como texto a propósito.
ENTEROS = {
    "codigo_ies",
    "codigo_sede",
    "codigo_carrera",
    "version",
    "duracion_estudios",
    "duracion_titulacion",
    "duracion_total",
    "regimen",
    "demre",
    "ano_inicio",
    "semestres_reconocidos",
    "vacantes_semestre_uno",
    "vacantes_semestre_dos",
}
PREFIJOS_ENTEROS = ("area_actual_o_area_origen", "area_destino_de_")
DECIMALES = {
    "duracion_formal_del_regimen",  # hay 2,5 semestres
    "matricula_anual",
    "costo_titulacion",
    "costo_certificado_diploma",
    "arancel_anual",
}
PREFIJOS_DECIMALES = ("ponderacion_",)

# Los montos traen el texto `No informado por Institución` (408 filas, todas de OFE_2022 y de una
# misma universidad): es un dato que la institución no entregó, no un error; se lee como nulo.
MONTOS = {"matricula_anual", "costo_titulacion", "costo_certificado_diploma", "arancel_anual"}
SENTINELA_NO_INFORMADO = "No informado por Institución"


def leer_oferta(ruta: Path) -> pd.DataFrame:
    """Lee el xlsx oficial (hoja `in`) con columnas en snake_case y tipos numéricos.

    La clave de institución se llama `codigo_de_institucion`, igual que en matrícula.
    """
    df = pd.read_excel(ruta, sheet_name=HOJA, dtype=str, keep_default_na=False, engine="openpyxl")
    df.columns = [normalizar_columna(c) for c in df.columns]
    if df.columns.duplicated().any():
        raise ValueError(f"columnas repetidas tras normalizar: {list(df.columns[df.columns.duplicated()])}")
    for col in df.columns:
        if col == "anio":
            df[col] = anio_con_prefijo(df[col], "OFE")
            continue
        if col in MONTOS:
            df[col] = df[col].str.strip().replace(SENTINELA_NO_INFORMADO, "")
        if col in ENTEROS or col.startswith(PREFIJOS_ENTEROS):
            df[col] = numero(df[col], entero=True)
        elif col in DECIMALES or col.startswith(PREFIJOS_DECIMALES):
            df[col] = numero(df[col], entero=False)
        else:
            df[col] = df[col].str.strip().replace("", pd.NA)
    return df.rename(columns={"codigo_ies": "codigo_de_institucion"})
