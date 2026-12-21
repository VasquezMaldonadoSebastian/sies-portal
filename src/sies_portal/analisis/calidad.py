"""Data-quality audit over the processed SIES bases in ``data/interim``.

``auditar`` returns a tidy table (``base, chequeo, anio, filas_afectadas, detalle``) with one row per
check and year where the check fires. Each check is a small function over DataFrames.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

COLUMNAS = ["base", "chequeo", "anio", "filas_afectadas", "detalle"]
UMBRAL_QUIEBRE = 0.15
UMBRAL_SALTO = 0.50
MATRICULA_MINIMA_SALTO = 500
MAX_CODIGOS = 10

# base -> (file stem, total column, women, men, non-binary)
SEXO = {
    "matricula": (
        "total_matricula",
        "total_matricula_mujeres",
        "total_matricula_hombres",
        "total_matricula_no_binarios_o_indefinidos",
    ),
    "titulados": (
        "total_titulaciones",
        "titulaciones_mujeres_por_programa",
        "titulaciones_hombres_por_programa",
        "titulaciones_nb_e_indefinido_por_programa",
    ),
}
CLAVES = {
    "matricula": [
        "codigo_de_institucion",
        "region",
        "total_matricula",
        "total_matricula_mujeres",
        "total_matricula_hombres",
        "total_matricula_no_binarios_o_indefinidos",
    ],
    "titulados": [
        "codigo_de_institucion",
        "region",
        "total_titulaciones",
        "titulaciones_mujeres_por_programa",
        "titulaciones_hombres_por_programa",
        "titulaciones_nb_e_indefinido_por_programa",
    ],
    "oferta": ["codigo_de_institucion", "region_sede", "vacantes_semestre_uno", "matricula_anual"],
    "personal_academico_numero": ["codigo_de_institucion", "n_de_academicos_por_insitucion_total_general"],
    "personal_academico_jce": ["codigo_de_institucion", "n_de_jce_por_institucion_total_general"],
    "retencion": ["codigo_de_institucion", "tasa_retencion"],
}
# base -> (total column, tolerance); JCE are decimals with rounding noise below 0.01
PERSONAL_TOTAL = {
    "personal_academico_numero": ("n_de_academicos_por_insitucion_total_general", 0.0),
    "personal_academico_jce": ("n_de_jce_por_institucion_total_general", 0.01),
}
SERIE = {
    "matricula": "total_matricula",
    "titulados": "total_titulaciones",
    "personal_academico_numero": "n_de_academicos_por_insitucion_total_general",
    "personal_academico_jce": "n_de_jce_por_institucion_total_general",
    "oferta": None,  # row count: oferta has no reliable national total column
}


def _fila(base: str, chequeo: str, anio, filas: int, detalle: str) -> dict:
    return {"base": base, "chequeo": chequeo, "anio": anio, "filas_afectadas": filas, "detalle": detalle}


def _tabla(filas: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(filas, columns=COLUMNAS)
    df["base"] = df["base"].astype("object")
    df["anio"] = df["anio"].astype("Int64")
    df["filas_afectadas"] = df["filas_afectadas"].astype("Int64")
    return df


def _lista(codigos) -> str:
    ordenados = sorted(int(c) for c in codigos)
    texto = ", ".join(str(c) for c in ordenados[:MAX_CODIGOS])
    return texto + (f" y {len(ordenados) - MAX_CODIGOS} más" if len(ordenados) > MAX_CODIGOS else "")


def chequear_faltantes(df: pd.DataFrame, base: str, columnas: list[str]) -> pd.DataFrame:
    """Key columns with a missing share strictly between 0 and 100% in a year."""
    filas = []
    for anio, grupo in df.groupby("anio"):
        for col in (c for c in columnas if c in df.columns):
            share = float(grupo[col].isna().mean())
            if 0 < share < 1:
                n = int(grupo[col].isna().sum())
                filas.append(
                    _fila(base, "faltantes", anio, n, f"{col}: {share:.1%} faltante ({n} de {len(grupo)})")
                )
    return _tabla(filas)


def chequear_suma_sexo(
    df: pd.DataFrame, base: str, total: str, mujeres: str, hombres: str, nb: str
) -> pd.DataFrame:
    """Rows where women + men + non-binary (NA as 0) differ from the total, and rows with no breakdown."""
    partes = df[[mujeres, hombres, nb]]
    suma = partes.fillna(0).sum(axis=1)
    sin_desglose = partes.isna().all(axis=1) & (df[total].fillna(0) > 0)
    distinta = (suma != df[total].fillna(0)) & ~sin_desglose
    filas = []
    for anio, idx in df.groupby("anio").groups.items():
        n = int(distinta.loc[idx].sum())
        if n:
            dif = int((suma.loc[idx] - df.loc[idx, total].fillna(0))[distinta.loc[idx]].abs().sum())
            filas.append(
                _fila(
                    base,
                    "suma_sexo",
                    anio,
                    n,
                    f"{n} filas con mujeres + hombres + no binarios != total (diferencia absoluta {dif})",
                )
            )
        m = int(sin_desglose.loc[idx].sum())
        if m:
            filas.append(
                _fila(
                    base,
                    "sexo_sin_desglose",
                    anio,
                    m,
                    f"{m} filas con total > 0 y desglose por sexo vacío (no se cuenta como 0)",
                )
            )
    return _tabla(filas)


def chequear_suma_desglose(
    df: pd.DataFrame, base: str, chequeo: str, total: str, partes: list[str], tolerancia: float
) -> pd.DataFrame:
    """Rows where the sum of ``partes`` (NA as 0) differs from ``total`` by more than ``tolerancia``."""
    if not partes:
        return _tabla([])
    dif = (df[partes].fillna(0).sum(axis=1) - df[total].fillna(0)).abs()
    malas = dif > tolerancia
    filas = []
    for anio, idx in df.groupby("anio").groups.items():
        n = int(malas.loc[idx].sum())
        if n:
            filas.append(
                _fila(
                    base,
                    chequeo,
                    anio,
                    n,
                    f"{n} filas con suma != total (tol. {tolerancia}; dif. máx. {dif.loc[idx].max():g})",
                )
            )
    return _tabla(filas)


def _serie_nacional(df: pd.DataFrame, total: str | None) -> pd.Series:
    if total is None:
        return df.groupby("anio").size().astype(float)
    return df.groupby("anio")[total].sum().astype(float)


def chequear_quiebre_serie(df: pd.DataFrame, base: str, total: str | None) -> pd.DataFrame:
    """National year-over-year change beyond ±15%, and institutions appearing or disappearing."""
    filas = []
    serie = _serie_nacional(df, total)
    for anio, valor in serie.items():
        previo = serie.get(anio - 1)
        if previo and previo > 0 and abs(valor / previo - 1) > UMBRAL_QUIEBRE:
            filas.append(
                _fila(
                    base,
                    "quiebre_serie",
                    anio,
                    1,
                    f"total nacional {previo:,.0f} -> {valor:,.0f} ({valor / previo - 1:+.1%})",
                )
            )
    if "codigo_de_institucion" in df.columns:
        por_anio = {a: set(g["codigo_de_institucion"].dropna().astype(int)) for a, g in df.groupby("anio")}
        for anio, actuales in por_anio.items():
            if anio - 1 not in por_anio:
                continue
            previos = por_anio[anio - 1]
            for nombre, codigos in (("aparecen", actuales - previos), ("desaparecen", previos - actuales)):
                if codigos:
                    filas.append(
                        _fila(
                            base,
                            "quiebre_instituciones",
                            anio,
                            len(codigos),
                            f"{len(codigos)} instituciones {nombre} vs. año anterior: {_lista(codigos)}",
                        )
                    )
    return _tabla(filas)


def chequear_salto_ies(df: pd.DataFrame, total: str = "total_matricula") -> pd.DataFrame:
    """Institution-level |yoy change| > 50% with previous-year total >= 500 (matrícula)."""
    ies = df.groupby(["codigo_de_institucion", "anio"])[total].sum().astype(float).unstack("anio")
    filas = []
    for anio in ies.columns:
        if anio - 1 not in ies.columns:
            continue
        previo, actual = ies[anio - 1], ies[anio]
        salto = (previo >= MATRICULA_MINIMA_SALTO) & ((actual / previo - 1).abs() > UMBRAL_SALTO)
        if salto.any():
            detalle = "; ".join(
                f"{int(c)}: {previo[c]:,.0f} -> {actual[c]:,.0f}"
                for c in list(previo[salto].index)[:MAX_CODIGOS]
            )
            filas.append(
                _fila(
                    "matricula",
                    "salto_ies",
                    anio,
                    int(salto.sum()),
                    f"{int(salto.sum())} instituciones con cambio > 50%: {detalle}",
                )
            )
    return _tabla(filas)


def chequear_retencion_cobertura(df: pd.DataFrame) -> pd.DataFrame:
    """Institutions with a missing retention rate, per cohort and institution type."""
    nulos = df[df["tasa_retencion"].isna()]
    filas = []
    for (cohorte, tipo), g in nulos.groupby(["cohorte", "tipo_institucion"]):
        n = int(g["codigo_de_institucion"].nunique())
        filas.append(
            _fila("retencion", "retencion_cobertura", cohorte, n, f"{n} instituciones sin tasa en {tipo}")
        )
    return _tabla(filas)


def _columnas_personal(df: pd.DataFrame) -> tuple[list[str], list[str]]:
    marca_edad = "rango_de_edad"
    marca_region = "por_region_en_que_se_desempena"
    edad = [c for c in df.columns if c.startswith(marca_edad) and "n_" in c]
    region = [c for c in df.columns if marca_region in c and c.startswith("n_de")]
    return edad, region


def auditar(interim: Path) -> pd.DataFrame:
    """Run every check over the bases found in ``interim``; missing bases are skipped."""
    interim = Path(interim)
    partes: list[pd.DataFrame] = []
    for base in CLAVES:
        archivo = interim / f"{base}.parquet"
        if not archivo.is_file():
            continue
        df = pd.read_parquet(archivo)
        if base == "retencion":
            partes.append(chequear_retencion_cobertura(df))
            partes.append(chequear_faltantes(df.rename(columns={"cohorte": "anio"}), base, CLAVES[base]))
            continue
        partes.append(chequear_faltantes(df, base, CLAVES[base]))
        if base in SEXO:
            partes.append(chequear_suma_sexo(df, base, *SEXO[base]))
        if base in PERSONAL_TOTAL:
            total, tol = PERSONAL_TOTAL[base]
            edad, region = _columnas_personal(df)
            partes.append(chequear_suma_desglose(df, base, "suma_edad", total, edad, tol))
            partes.append(chequear_suma_desglose(df, base, "suma_region", total, region, tol))
        partes.append(chequear_quiebre_serie(df, base, SERIE[base]))
        if base == "matricula":
            partes.append(chequear_salto_ies(df))
    partes = [p for p in partes if not p.empty]
    return pd.concat(partes, ignore_index=True) if partes else _tabla([])
