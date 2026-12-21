"""Enrollment aggregates by year, group, region and sex, shared by notebooks and the dashboard."""

from collections.abc import Sequence

import pandas as pd

COLUMNAS_SEXO = {
    "total": "total_matricula",
    "mujeres": "total_matricula_mujeres",
    "hombres": "total_matricula_hombres",
    "no_binarios": "total_matricula_no_binarios_o_indefinidos",
}


def con_grupos(matricula: pd.DataFrame, grupos: pd.DataFrame, dimension: str) -> pd.DataFrame:
    """Attach a `grupo` column for one dimension of `grupos.parquet`.

    Institutions outside the dimension (e.g. IP/CFT for `cruch`) are dropped. An institution in
    several groups of the same dimension (G9 and católicas) appears once per group, so each group
    total stays complete on its own.
    """
    if dimension not in set(grupos["dimension"]):
        raise ValueError(f"unknown dimension {dimension!r}; available: {sorted(set(grupos['dimension']))}")
    pertenencia = grupos.loc[grupos["dimension"] == dimension, ["codigo_ies", "grupo"]]
    return matricula.merge(
        pertenencia, left_on="codigo_de_institucion", right_on="codigo_ies", how="inner"
    ).drop(columns="codigo_ies")


def matricula_por(matricula: pd.DataFrame, por: Sequence[str]) -> pd.DataFrame:
    """Sum enrollment by `por` and derive the gender gap.

    `pct_mujeres` and `brecha_pp` ((women - men) / (women + men), in percentage points) use only
    women and men; they are NaN when a group has no gender breakdown.
    """
    sumas = (
        matricula.groupby(list(por), dropna=False)[list(COLUMNAS_SEXO.values())]
        .sum(min_count=0)
        .rename(columns={v: k for k, v in COLUMNAS_SEXO.items()})
        .astype("int64")
        .reset_index()
    )
    binario = (sumas["mujeres"] + sumas["hombres"]).astype("float64").where(lambda s: s > 0)
    sumas["pct_mujeres"] = sumas["mujeres"] / binario * 100
    sumas["brecha_pp"] = (sumas["mujeres"] - sumas["hombres"]) / binario * 100
    return sumas
