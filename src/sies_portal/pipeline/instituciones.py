"""Tabla maestra de instituciones de educación superior: una fila por código IES, desde la matrícula."""

from __future__ import annotations

import re

import pandas as pd

# SIES marca las carreras en convenio con un sufijo en el nombre de la institución dueña del código.
SUFIJO_CONVENIO = re.compile(r"\s*\(\*\s*CARRERA EN CONVENIO.*\)\s*$")

COLUMNAS = [
    "codigo_ies",
    "nombre",
    "tipo",
    "clasificacion_2",
    "clasificacion_3",
    "acreditacion",
    "anio_desde",
    "anio_hasta",
    "vigente",
    "matricula_ultimo_anio",
    "nombres_historicos",
]


def _nombre_base(nombres: pd.Series) -> pd.Series:
    return nombres.str.replace(SUFIJO_CONVENIO, "", regex=True).str.strip()


def tabla_instituciones(matricula: pd.DataFrame) -> pd.DataFrame:
    """Resume la matrícula por código IES; nombre, clasificación y acreditación son los del último año."""
    if matricula["codigo_de_institucion"].isna().any():
        raise ValueError("hay filas de matrícula sin código de institución")

    df = matricula.assign(nombre_base=_nombre_base(matricula["nombre_institucion"]))
    anio_max_base = int(df["anio"].max())

    rango = df.groupby("codigo_de_institucion")["anio"].agg(anio_desde="min", anio_hasta="max")
    ultimo = df.merge(rango, left_on="codigo_de_institucion", right_index=True)
    ultimo = ultimo[ultimo["anio"] == ultimo["anio_hasta"]]

    # Dentro del último año todas las filas comparten nombre base, clasificación y acreditación;
    # se toma la de mayor matrícula para que el resultado no dependa del orden del archivo.
    representante = (
        ultimo.sort_values(["codigo_de_institucion", "total_matricula"], ascending=[True, False])
        .drop_duplicates("codigo_de_institucion")
        .set_index("codigo_de_institucion")
    )
    matricula_ultimo = ultimo.groupby("codigo_de_institucion")["total_matricula"].sum()
    historicos = (
        df.drop_duplicates(["codigo_de_institucion", "nombre_base"])
        .sort_values(["codigo_de_institucion", "anio", "nombre_base"])
        .groupby("codigo_de_institucion")["nombre_base"]
        .agg(" | ".join)
    )

    tabla = pd.DataFrame(
        {
            "nombre": representante["nombre_base"],
            "tipo": representante["clasificacion_institucion_nivel_1"],
            "clasificacion_2": representante["clasificacion_institucion_nivel_2"],
            "clasificacion_3": representante["clasificacion_institucion_nivel_3"],
            "acreditacion": representante["acreditacion_institucional"],
            "anio_desde": rango["anio_desde"].astype("int64"),
            "anio_hasta": rango["anio_hasta"].astype("int64"),
            "matricula_ultimo_anio": matricula_ultimo.astype("Int64"),
            "nombres_historicos": historicos,
        }
    )
    tabla["vigente"] = tabla["anio_hasta"] == anio_max_base
    tabla.index = tabla.index.astype("int64")
    tabla = tabla.rename_axis("codigo_ies").reset_index().sort_values("codigo_ies", ignore_index=True)
    return tabla[COLUMNAS]
