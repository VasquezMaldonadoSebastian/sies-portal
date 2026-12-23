"""Comparable institutions: clusters and nearest peers from the institutional profile.

The profile holds only what an institution *is* (size, delivery mode, postgraduate share, academics
with a doctorate, knowledge areas). Outcomes (retention, degrees, students per JCE) stay out on
purpose: peers chosen by an outcome would make comparing that outcome against them circular.
"""

import numpy as np
import pandas as pd

UNIVERSIDADES = "Universidades"
TECNICO_PROFESIONAL = "Técnico-profesional"
MIN_MATRICULA = 200  # below this most institutions are closing and their shares are noise
N_PARES = 8
# Chosen on 2026 data by silhouette, stability against 2025 and membership (docs/indicadores_pares.md).
N_GRUPOS = {UNIVERSIDADES: 5, TECNICO_PROFESIONAL: 3}
RASGOS = {
    UNIVERSIDADES: ["tamaño", "no presencial", "posgrado", "doctorado"],
    TECNICO_PROFESIONAL: ["tamaño", "no presencial"],  # the other two are almost constant at zero
}
AREA = "area: "
FAMILIA_DE_TIPO = {
    "Universidades": UNIVERSIDADES,
    "Institutos Profesionales": TECNICO_PROFESIONAL,
    "Centros de Formación Técnica": TECNICO_PROFESIONAL,
}


def _estandarizar(x: pd.DataFrame) -> pd.DataFrame:
    desviacion = x.std(ddof=0)
    return (x - x.mean()) / desviacion.where(desviacion > 0, 1)


def anio_perfil(indicadores: pd.DataFrame) -> int:
    """Latest year with academic staff, which SIES may publish after that year's enrollment."""
    return int(indicadores.dropna(subset=["pct_jce_doctores"])["anio"].max())


def matriz_perfil(
    indicadores: pd.DataFrame, matricula: pd.DataFrame, instituciones: pd.DataFrame
) -> dict[str, pd.DataFrame]:
    """Standardized profile per family at `anio_perfil`, indexed by `codigo_ies`.

    Institutions of unknown type are left out.

    Size enters as a logarithm. Knowledge areas enter as square-root shares (Hellinger), scaled so
    that all of them together weigh as much as one single feature.
    """
    anio = anio_perfil(indicadores)
    actual = indicadores[(indicadores["anio"] == anio) & (indicadores["matricula"] >= MIN_MATRICULA)]
    actual = actual.set_index("codigo_ies").sort_index()
    rasgos = pd.DataFrame(
        {
            "tamaño": np.log10(actual["matricula"].astype("float64")),
            "no presencial": actual["pct_no_presencial"],
            "posgrado": actual["pct_posgrado"],
            "doctorado": actual["pct_jce_doctores"],
        }
    )
    areas = matricula[matricula["anio"] == anio].pivot_table(
        index="codigo_de_institucion",
        columns="area_del_conocimiento",
        values="total_matricula",
        aggfunc="sum",
        fill_value=0,
    )
    areas = np.sqrt(areas.div(areas.sum(axis=1), axis=0)).add_prefix(AREA)
    familias = instituciones.set_index("codigo_ies")["tipo"].map(FAMILIA_DE_TIPO).reindex(rasgos.index)
    salida = {}
    for familia, columnas in RASGOS.items():
        miembros = rasgos.index[familias == familia]
        x = rasgos.loc[miembros, columnas]
        a = areas.loc[miembros]
        varianza = a.var(ddof=0).sum()
        a = (a - a.mean()) / (np.sqrt(varianza) if varianza > 0 else 1)
        salida[familia] = _estandarizar(x.fillna(x.median())).join(a)
        salida[familia].index.name = "codigo_ies"
    return salida


def describir(centro: pd.Series) -> str:
    """Name a cluster by its two most distinctive features (at least half a standard deviation)."""
    marcados = centro[centro.abs() >= 0.5]
    marcados = marcados.reindex(marcados.abs().sort_values(ascending=False).index)[:2]
    partes = []
    for rasgo, z in marcados.items():
        if rasgo == "tamaño":
            partes.append("mayor tamaño" if z > 0 else "menor tamaño")
        else:
            partes.append(f"{'más' if z > 0 else 'menos'} {rasgo}")
    return ", ".join(partes) or "perfil intermedio"


def conglomerados(matrices: dict[str, pd.DataFrame], n_grupos: dict[str, int] | None = None) -> pd.DataFrame:
    """K-means per family, numbered from the largest institutions to the smallest.

    `silueta` says how well each institution fits its cluster: near 0 it sits on a border, negative
    means another cluster is closer.
    """
    # Imported here so the dashboard, which only needs the constants, does not load scikit-learn.
    from sklearn.cluster import KMeans
    from sklearn.metrics import silhouette_samples

    partes = []
    for familia, x in matrices.items():
        k = (n_grupos or N_GRUPOS)[familia]
        crudas = pd.Series(KMeans(k, n_init=50, random_state=0).fit_predict(x), index=x.index)
        orden = x["tamaño"].groupby(crudas).mean().sort_values(ascending=False).index
        numero = crudas.map({c: i for i, c in enumerate(orden, start=1)})
        nombres = {n: describir(x.loc[numero == n, RASGOS[familia]].mean()) for n in numero.unique()}
        partes.append(
            pd.DataFrame(
                {
                    "codigo_ies": x.index,
                    "familia": familia,
                    "conglomerado": numero.to_numpy(),
                    "descripcion": numero.map(nombres).to_numpy(),
                    "silueta": silhouette_samples(x, crudas),
                }
            )
        )
    return pd.concat(partes, ignore_index=True)


def pares_cercanos(matrices: dict[str, pd.DataFrame], n: int = N_PARES) -> pd.DataFrame:
    """The `n` nearest institutions of the same family for each one (Euclidean, 1 = nearest)."""
    filas = []
    for x in matrices.values():
        valores = x.to_numpy()
        for codigo, propio in zip(x.index, valores, strict=True):
            distancia = pd.Series(np.linalg.norm(valores - propio, axis=1), index=x.index).drop(codigo)
            cercanos = distancia.sort_values(kind="stable").head(n)
            filas += [(codigo, par, i, d) for i, (par, d) in enumerate(cercanos.items(), start=1)]
    return pd.DataFrame(filas, columns=["codigo_ies", "codigo_par", "orden", "distancia"])
