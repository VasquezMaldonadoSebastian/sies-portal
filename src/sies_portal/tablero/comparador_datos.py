"""Pure computations behind the Comparador page (no Streamlit): one row per unit and year.

A "unit" is an institution, a group of one dimension or a campus region. Institutions and groups are
described by a membership frame `codigo_ies, unidad`; an institution may belong to several units.
"""

import pandas as pd

from sies_portal.analisis.agregados import matricula_por

INDICADORES = {
    "matricula": "Matrícula total",
    "primer_anio": "Matrícula de primer año",
    "pct_mujeres": "% de mujeres",
    "brecha_pp": "Brecha de género (pp, mujeres − hombres)",
    "indice": "Índice de matrícula (primer año del rango = 100)",
    "titulados": "Titulados",
    "retencion": "Retención de 1er año (%)",
}
SOLO_IES = ["titulados", "retencion"]  # not available by campus region


def pertenencia_instituciones(codigos: list[int], etiquetas: dict[int, str]) -> pd.DataFrame:
    return pd.DataFrame({"codigo_ies": codigos, "unidad": [etiquetas.get(c, str(c)) for c in codigos]})


def pertenencia_grupos(grupos: pd.DataFrame, dimension: str) -> pd.DataFrame:
    sel = grupos.loc[grupos["dimension"] == dimension, ["codigo_ies", "grupo"]]
    return sel.rename(columns={"grupo": "unidad"}).reset_index(drop=True)


def _con_indice(serie: pd.DataFrame) -> pd.DataFrame:
    """Index base 100 = first year in the range with enrollment, per unit."""
    serie = serie.sort_values(["unidad", "anio"]).reset_index(drop=True)
    base = serie[serie["matricula"] > 0].groupby("unidad")["matricula"].transform("first")
    serie["indice"] = serie["matricula"] / base.reindex(serie.index) * 100
    return serie


def _serie(matricula: pd.DataFrame) -> pd.DataFrame:
    """`matricula` carries a `unidad` column; sums enrollment, first year and gender by unit and year."""
    base = matricula_por(matricula, ["unidad", "anio"])
    primer = matricula.groupby(["unidad", "anio"], as_index=False)["total_matricula_primer_ano"].sum()
    serie = base.merge(primer, on=["unidad", "anio"]).rename(
        columns={"total": "matricula", "total_matricula_primer_ano": "primer_anio"}
    )
    cols = ["unidad", "anio", "matricula", "primer_anio", "mujeres", "hombres", "pct_mujeres", "brecha_pp"]
    return _con_indice(serie[cols])


def serie_matricula(matricula: pd.DataFrame, pertenencia: pd.DataFrame) -> pd.DataFrame:
    """Enrollment indicators by unit and year; `matricula` must already be filtered."""
    unida = matricula.merge(pertenencia, left_on="codigo_de_institucion", right_on="codigo_ies").drop(
        columns="codigo_ies"
    )
    return _serie(unida)


def serie_matricula_regiones(matricula: pd.DataFrame) -> pd.DataFrame:
    """Same indicators by region of the campus."""
    return _serie(matricula.assign(unidad=matricula["region"]))


def serie_titulados(titulados: pd.DataFrame, pertenencia: pd.DataFrame, nivel: str | None) -> pd.DataFrame:
    base = titulados if nivel is None else titulados[titulados["nivel_global"] == nivel]
    unida = base.merge(pertenencia, left_on="codigo_de_institucion", right_on="codigo_ies")
    return (
        unida.groupby(["unidad", "anio"], as_index=False)["total"]
        .sum()
        .rename(columns={"total": "titulados"})
    )


def serie_retencion(retencion: pd.DataFrame, pertenencia: pd.DataFrame) -> pd.DataFrame:
    """Unweighted mean (in %) of the members' first-year retention, indexed by entry cohort."""
    base = retencion[retencion["alcance"] == "total"].dropna(subset=["tasa_retencion"])
    unida = base.merge(pertenencia, left_on="codigo_de_institucion", right_on="codigo_ies")
    out = unida.groupby(["unidad", "cohorte"], as_index=False)["tasa_retencion"].mean()
    out["retencion"] = out.pop("tasa_retencion") * 100
    return out.rename(columns={"cohorte": "anio"})


def unir_indicadores(
    serie: pd.DataFrame, titulados: pd.DataFrame | None, retencion: pd.DataFrame | None
) -> pd.DataFrame:
    for extra in (titulados, retencion):
        if extra is not None:
            serie = serie.merge(extra, on=["unidad", "anio"], how="left")
    return serie


def matricula_sin_repetir(matricula: pd.DataFrame, pertenencia: pd.DataFrame, anio: int) -> int:
    """Enrollment of all the units together, counting once an institution that is in several."""
    miembros = matricula["codigo_de_institucion"].isin(pertenencia["codigo_ies"])
    return int(matricula.loc[miembros & (matricula["anio"] == anio), "total_matricula"].sum())


def ultimo_anio(todo: pd.DataFrame) -> pd.DataFrame:
    """Rows of the latest year in the (already range-filtered) frame."""
    return todo[todo["anio"] == todo["anio"].max()].reset_index(drop=True)


def tabla_ultimo(todo: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """One row per unit with each indicator at its own latest year (titulados and retention lag by a year).

    Returns the table and the year used for each indicator column.
    """
    columnas = [c for c in INDICADORES if c in todo.columns]
    anios = {c: int(todo.loc[todo[c].notna(), "anio"].max()) for c in columnas if todo[c].notna().any()}
    unidades = sorted(todo["unidad"].unique())
    out = pd.DataFrame({"unidad": unidades})
    for c, anio in anios.items():
        valores = todo[todo["anio"] == anio].set_index("unidad")[c]
        out[c] = out["unidad"].map(valores)
    return out, anios
