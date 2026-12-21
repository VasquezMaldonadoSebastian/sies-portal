"""Curated per-institution tables published to `outputs/` for the dashboard (the only layer contract)."""

import pandas as pd

SIN_INFORMACION = "Sin información"

CLAVES_MATRICULA = [
    "anio",
    "codigo_de_institucion",
    "region",
    "modalidad",
    "nivel_global",
    "area_del_conocimiento",
]
SUMAS_MATRICULA = [
    "total_matricula",
    "total_matricula_mujeres",
    "total_matricula_hombres",
    "total_matricula_no_binarios_o_indefinidos",
    "total_matricula_primer_ano",
    "total_matricula_mujeres_primer_ano",
    "total_matricula_hombres_primer_ano",
    "total_matricula_no_binarios_o_indefinidos_primer_ano",
]
SUMAS_TITULADOS = {
    "total_titulaciones": "total",
    "titulaciones_mujeres_por_programa": "mujeres",
    "titulaciones_hombres_por_programa": "hombres",
    "titulaciones_nb_e_indefinido_por_programa": "no_binarios",
}
PERSONAL_NUMERO = {
    "n_de_academicos_por_insitucion_total_general": "academicos",
    "n_de_academicos_por_insitucion_total_mujeres": "academicas",
    "n_de_academicos_por_insitucion_total_hombres": "academicos_hombres",
    "n_de_academicos_por_nivel_de_formacion_doctor": "doctores",
}
PERSONAL_JCE = {
    "n_de_jce_por_institucion_total_general": "jce",
    "n_de_jce_por_nivel_de_formacion_doctor": "jce_doctores",
}


def _sumar(df: pd.DataFrame, claves: list[str], columnas: list[str]) -> pd.DataFrame:
    # Missing counts in a breakdown mean zero once summed; the source sums still match the totals.
    return df.groupby(claves, dropna=False)[columnas].sum(min_count=0).astype("int64").reset_index()


def matricula_ies(matricula: pd.DataFrame) -> pd.DataFrame:
    """Enrollment by institution, year, campus region, modality, level and area.

    Keeps the interim column names so `analisis.agregados` works on it unchanged. Modality is
    missing for every row of 2007–2010 and is published as `SIN_INFORMACION`.
    """
    base = matricula.assign(modalidad=matricula["modalidad"].fillna(SIN_INFORMACION))
    return _sumar(base, CLAVES_MATRICULA, SUMAS_MATRICULA)


def titulados_ies(titulados: pd.DataFrame) -> pd.DataFrame:
    """Degrees awarded by institution, year, level and area."""
    claves = ["anio", "codigo_de_institucion", "nivel_global", "area_del_conocimiento"]
    return _sumar(titulados, claves, list(SUMAS_TITULADOS)).rename(columns=SUMAS_TITULADOS)


def personal_ies(numero: pd.DataFrame, jce: pd.DataFrame) -> pd.DataFrame:
    """Academic staff headcount and full-time equivalents by institution and year.

    Headcount counts a person once per institution, so the national sum exceeds SIES's count of
    unique people; use it to compare institutions, not as a national total.
    """
    claves = ["anio", "codigo_de_institucion"]
    n = numero[claves + list(PERSONAL_NUMERO)].rename(columns=PERSONAL_NUMERO)
    j = jce[claves + list(PERSONAL_JCE)].rename(columns=PERSONAL_JCE)
    return n.merge(j, on=claves, how="outer").sort_values(claves, ignore_index=True)


def retencion_ies(retencion: pd.DataFrame) -> pd.DataFrame:
    """First-year retention by institution, scope and cohort (unweighted per-institution rates)."""
    return retencion[
        ["codigo_de_institucion", "tipo_institucion", "alcance", "cohorte", "tasa_retencion"]
    ].copy()
