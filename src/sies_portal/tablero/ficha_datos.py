"""Pure computations behind the institution profile page (no Streamlit, unit-tested)."""

import pandas as pd

from sies_portal.analisis.agregados import matricula_por
from sies_portal.analisis.indicadores import ANIO_INICIO_JCE
from sies_portal.tablero.consultas import PREGRADO, filtrar


def pertenencias(grupos: pd.DataFrame, codigo: int) -> dict[str, list[str]]:
    """Groups the institution belongs to, keyed by dimension (propiedad, cruch, red...)."""
    propios = grupos[grupos["codigo_ies"] == codigo]
    return {d: list(g["grupo"]) for d, g in propios.groupby("dimension", sort=False)}


def matricula_por_modalidad(matricula: pd.DataFrame, codigo: int) -> pd.DataFrame:
    """Total enrollment per year and modality (all levels)."""
    return matricula_por(filtrar(matricula, codigos=[codigo]), ["anio", "modalidad"])


def matricula_por_region(matricula: pd.DataFrame, codigo: int, anio: int) -> pd.DataFrame:
    """Enrollment by campus region for one year, largest first."""
    datos = filtrar(matricula, codigos=[codigo], anios=[anio])
    return matricula_por(datos, ["region"]).sort_values("total", ascending=False, ignore_index=True)


def pct_mujeres_esperado(matricula: pd.DataFrame, codigo: int, anio: int) -> dict | None:
    """Actual % women vs the % expected from the institution's mix of knowledge areas.

    Expected = sum over areas of (institution enrollment x national % women of that area) divided by
    institution enrollment, pregrado only, same year. Returns None without pregrado data.
    """
    base = filtrar(matricula, anios=[anio], niveles=[PREGRADO])
    propia = matricula_por(base[base["codigo_de_institucion"] == codigo], ["area_del_conocimiento"])
    if propia.empty:
        return None
    nacional = matricula_por(base, ["area_del_conocimiento"])[["area_del_conocimiento", "pct_mujeres"]]
    tabla = propia.merge(nacional, on="area_del_conocimiento", suffixes=("", "_nacional"))
    tabla = tabla.rename(columns={"total": "matricula"})
    valido = tabla.dropna(subset=["pct_mujeres_nacional"])
    peso = valido["matricula"].sum()
    if peso == 0:
        return None
    esperado = (valido["matricula"] * valido["pct_mujeres_nacional"]).sum() / peso
    binario = propia["mujeres"].sum() + propia["hombres"].sum()
    actual = propia["mujeres"].sum() / binario * 100 if binario else float("nan")
    columnas = ["area_del_conocimiento", "matricula", "pct_mujeres", "pct_mujeres_nacional"]
    por_area = tabla[columnas].sort_values("matricula", ascending=False, ignore_index=True)
    return {"actual": float(actual), "esperado": float(esperado), "por_area": por_area}


def estudiantes_por_jce(matricula: pd.DataFrame, personal: pd.DataFrame, codigo: int) -> pd.DataFrame:
    """Total enrollment per full-time-equivalent academic, from 2013 on."""
    staff = personal[(personal["codigo_de_institucion"] == codigo) & (personal["anio"] >= ANIO_INICIO_JCE)]
    total = matricula_por(filtrar(matricula, codigos=[codigo]), ["anio"])[["anio", "total"]]
    unido = total.merge(staff[["anio", "jce"]], on="anio")
    unido = unido[unido["jce"] > 0].copy()
    unido["estudiantes_por_jce"] = unido["total"] / unido["jce"]
    return unido[["anio", "estudiantes_por_jce"]].reset_index(drop=True)


def retencion_vs_tipo(retencion: pd.DataFrame, codigo: int) -> pd.DataFrame:
    """First-year retention (alcance total) vs the unweighted mean of institutions of the same tipo."""
    total = retencion[retencion["alcance"] == "total"]
    propia = total[total["codigo_de_institucion"] == codigo].dropna(subset=["tasa_retencion"])
    if propia.empty:
        return pd.DataFrame(columns=["cohorte", "institucion", "promedio_tipo"])
    tipo = propia["tipo_institucion"].iloc[0]
    media = total[total["tipo_institucion"] == tipo].groupby("cohorte")["tasa_retencion"].mean()
    salida = propia.set_index("cohorte")["tasa_retencion"].rename("institucion").to_frame()
    salida["promedio_tipo"] = media.reindex(salida.index)
    return salida.reset_index().sort_values("cohorte", ignore_index=True)


def resumen(
    matricula: pd.DataFrame,
    titulados: pd.DataFrame,
    personal: pd.DataFrame,
    retencion: pd.DataFrame,
    codigo: int,
) -> dict:
    """Headline figures for the latest year with enrollment; absent bases yield None.

    Degrees and retention are published later, so each one carries its own latest year.
    """
    anuales = matricula_por(filtrar(matricula, codigos=[codigo]), ["anio"]).set_index("anio")
    if anuales.empty:
        return {"anio": None}
    anio = int(anuales.index.max())
    actual = anuales.loc[anio]
    previo = anuales.loc[anio - 1] if (anio - 1) in anuales.index else None
    propia = filtrar(matricula, codigos=[codigo], anios=[anio])
    out = {
        "anio": anio,
        "matricula": int(actual["total"]),
        "matricula_var_pct": None if previo is None else (actual["total"] / previo["total"] - 1) * 100,
        "primer_anio": int(propia["total_matricula_primer_ano"].sum()),
        "pct_mujeres": actual["pct_mujeres"],
        "pct_mujeres_delta_pp": None if previo is None else actual["pct_mujeres"] - previo["pct_mujeres"],
        "titulados": None,
        "titulados_anio": None,
        "personal": None,
        "retencion": None,
        "retencion_cohorte": None,
    }
    tit = titulados[(titulados["codigo_de_institucion"] == codigo) & (titulados["anio"] <= anio)]
    if not tit.empty:
        out["titulados_anio"] = int(tit["anio"].max())
        out["titulados"] = int(tit.loc[tit["anio"] == tit["anio"].max(), "total"].sum())
    staff = personal[personal["codigo_de_institucion"] == codigo].dropna(subset=["jce"])
    if not staff.empty:
        ultimo = staff.sort_values("anio").iloc[-1]
        acad = ultimo["academicos"]
        out["personal"] = {
            "anio": int(ultimo["anio"]),
            "academicos": int(acad),
            "jce": float(ultimo["jce"]),
            "pct_doctores": float(ultimo["doctores"] / acad * 100) if acad else None,
        }
    ret = retencion_vs_tipo(retencion, codigo)
    if not ret.empty:
        out["retencion"] = float(ret["institucion"].iloc[-1])
        out["retencion_cohorte"] = int(ret["cohorte"].iloc[-1])
    return out
