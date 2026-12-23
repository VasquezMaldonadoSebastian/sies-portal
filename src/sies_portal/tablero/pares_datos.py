"""Pure computations behind the Pares page (no Streamlit, unit-tested)."""

import pandas as pd

# Outcomes only: the profile features that select the peers would match by construction.
RESULTADOS = {
    "retencion": "Retención de 1er año (%)",
    "titulados_por_100": "Titulados por 100 estudiantes",
    "estudiantes_por_jce": "Estudiantes por JCE",
    "mujeres_vs_esperado_pp": "Mujeres vs. esperado por áreas (pp)",
}


def codigos_pares(pares: pd.DataFrame, codigo: int) -> list[int]:
    """Peer codes of one institution, nearest first."""
    return [int(c) for c in pares[pares["codigo_ies"] == codigo].sort_values("orden")["codigo_par"]]


def comparar(indicadores: pd.DataFrame, pares: pd.DataFrame, codigo: int) -> pd.DataFrame:
    """Institution vs the median and range of its peers, each outcome at its latest published year."""
    propios = codigos_pares(pares, codigo)
    filas = []
    for indicador in RESULTADOS:
        con_dato = indicadores.dropna(subset=[indicador])
        if con_dato.empty:
            continue
        anio = int(con_dato["anio"].max())
        valores = con_dato[con_dato["anio"] == anio].set_index("codigo_ies")[indicador]
        de_pares = valores[valores.index.isin(propios)]
        propio = valores.get(codigo, float("nan"))
        filas.append(
            {
                "indicador": indicador,
                "anio": anio,
                "institucion": propio,
                "mediana_pares": de_pares.median(),
                "diferencia": propio - de_pares.median(),
                "minimo": de_pares.min(),
                "maximo": de_pares.max(),
                "n_pares": len(de_pares),
            }
        )
    return pd.DataFrame(filas)


def serie_vs_pares(
    indicadores: pd.DataFrame, pares: pd.DataFrame, codigo: int, indicador: str
) -> pd.DataFrame:
    """Yearly series of the institution and of the median of its current peers."""
    datos = indicadores.dropna(subset=[indicador])
    propia = datos[datos["codigo_ies"] == codigo][["anio", indicador]].assign(serie="Institución")
    de_pares = datos[datos["codigo_ies"].isin(codigos_pares(pares, codigo))]
    mediana = de_pares.groupby("anio", as_index=False)[indicador].median()
    mediana["serie"] = "Mediana de sus pares"
    return pd.concat([propia, mediana], ignore_index=True).rename(columns={indicador: "valor"})
