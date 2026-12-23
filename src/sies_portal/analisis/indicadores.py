"""Derived indicators by institution and year, built only from the published `outputs/` tables."""

import pandas as pd

from sies_portal.analisis.agregados import matricula_por

ANIO_INICIO_JCE = 2013  # JCE definition breaks in 2013; earlier values are not comparable
PREGRADO = "Pregrado"
PRESENCIAL = "Presencial"
SIN_MODALIDAD = "Sin información"  # every 2007-2010 row
CLAVES = ["codigo_de_institucion", "anio"]


def _suma(tabla: pd.DataFrame, columna: str) -> pd.Series:
    return tabla.groupby(CLAVES)[columna].sum().astype("float64")


def _genero(pregrado: pd.DataFrame) -> pd.DataFrame:
    """% women in pregrado and its distance to the % expected from the mix of knowledge areas.

    Same definition as the profile page: national % women of each area weighted by the
    institution's enrollment in it.
    """
    area = "area_del_conocimiento"
    nacional = matricula_por(pregrado, ["anio", area])[["anio", area, "pct_mujeres"]]
    propia = matricula_por(pregrado, [*CLAVES, area])[[*CLAVES, area, "total"]]
    propia = propia.merge(nacional, on=["anio", area]).dropna(subset=["pct_mujeres"])
    propia["ponderado"] = propia["total"] * propia["pct_mujeres"]
    esperado = _suma(propia, "ponderado") / _suma(propia, "total").where(lambda s: s > 0)
    actual = matricula_por(pregrado, CLAVES).set_index(CLAVES)["pct_mujeres"]
    return pd.DataFrame({"pct_mujeres": actual, "mujeres_vs_esperado_pp": actual - esperado})


def indicadores_ies(
    matricula: pd.DataFrame, titulados: pd.DataFrame, personal: pd.DataFrame, retencion: pd.DataFrame
) -> pd.DataFrame:
    """One row per institution and year with enrollment; an indicator without its source is NaN.

    - `retencion`: first-year retention (%) of the cohort that entered that year.
    - `titulados_por_100`: pregrado degrees per 100 pregrado students of the same year. It is a
      flow ratio, not a graduation rate: fast growth lowers it and closing institutions inflate it.
    - `estudiantes_por_jce`, `pct_jce_doctores`: from 2013 on.
    - `pct_no_presencial`: online plus blended; unknown for 2007-2010.
    """
    total = _suma(matricula, "total_matricula")
    base = total.where(total > 0)
    pregrado = matricula[matricula["nivel_global"] == PREGRADO]
    conocida = matricula[matricula["modalidad"] != SIN_MODALIDAD]
    conocido = _suma(conocida, "total_matricula").where(lambda s: s > 0)
    presencial = _suma(conocida[conocida["modalidad"] == PRESENCIAL], "total_matricula")
    staff = personal[(personal["anio"] >= ANIO_INICIO_JCE) & (personal["jce"] > 0)].set_index(CLAVES)
    cohorte = retencion[retencion["alcance"] == "total"].rename(columns={"cohorte": "anio"})
    grados = _suma(titulados[titulados["nivel_global"] == PREGRADO], "total")
    alumnos = _suma(pregrado, "total_matricula").where(lambda s: s > 0)

    tabla = pd.DataFrame({"matricula": total.astype("int64")})
    tabla["pct_no_presencial"] = (1 - presencial.reindex(conocido.index, fill_value=0) / conocido) * 100
    en_pregrado = _suma(pregrado, "total_matricula").reindex(base.index, fill_value=0)
    tabla["pct_posgrado"] = (1 - en_pregrado / base) * 100
    tabla["pct_jce_doctores"] = staff["jce_doctores"] / staff["jce"] * 100
    tabla["retencion"] = cohorte.set_index(CLAVES)["tasa_retencion"] * 100
    tabla["titulados_por_100"] = grados / alumnos * 100
    tabla["estudiantes_por_jce"] = base / staff["jce"]
    tabla = tabla.join(_genero(pregrado))
    return tabla.reset_index().rename(columns={"codigo_de_institucion": "codigo_ies"})
