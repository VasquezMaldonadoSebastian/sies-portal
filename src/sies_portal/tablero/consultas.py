"""Pure query helpers over the published `outputs/` tables (no Streamlit, unit-tested)."""

from collections.abc import Iterable

import pandas as pd

PRESENCIAL = "Presencial"
PREGRADO = "Pregrado"


def filtrar(
    tabla: pd.DataFrame,
    *,
    anios: Iterable[int] | None = None,
    codigos: Iterable[int] | None = None,
    modalidades: Iterable[str] | None = None,
    niveles: Iterable[str] | None = None,
    regiones: Iterable[str] | None = None,
    areas: Iterable[str] | None = None,
) -> pd.DataFrame:
    """Keep rows matching every given filter; `None` or an empty selection means no filter."""
    columnas = {
        "anio": anios,
        "codigo_de_institucion": codigos,
        "modalidad": modalidades,
        "nivel_global": niveles,
        "region": regiones,
        "area_del_conocimiento": areas,
    }
    mascara = pd.Series(True, index=tabla.index)
    for columna, valores in columnas.items():
        valores = list(valores) if valores is not None else []
        if valores:
            if columna not in tabla.columns:
                raise KeyError(f"table has no column {columna!r} to filter on")
            mascara &= tabla[columna].isin(valores)
    return tabla[mascara]


def etiquetas_ies(instituciones: pd.DataFrame, solo_vigentes: bool = False) -> dict[int, str]:
    """Map institution code to a display label `NOMBRE (código)`, sorted by name."""
    base = instituciones[instituciones["vigente"]] if solo_vigentes else instituciones
    base = base.sort_values("nombre")
    return {int(c): f"{n} ({int(c)})" for c, n in zip(base["codigo_ies"], base["nombre"], strict=True)}
