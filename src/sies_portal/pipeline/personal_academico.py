"""Lectura de la base histórica de personal académico SIES (una fila por institución y año)."""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

from sies_portal.pipeline.comun import anio_con_prefijo, normalizar_columna, numero

# Hoja (nombre normalizado) -> (clave del resultado, ¿los conteos son enteros?). Número = personas
# (enteros); JCE = jornadas completas equivalentes (decimales).
HOJAS = {
    "bd_academicos_numero": ("numero", True),
    "bd_academicos_jce": ("jce", False),
}
TEXTO = ("nombre_", "tipo_")  # el resto de las columnas son conteos, JCE o promedios
RENOMBRAR = {"periodo": "anio", "codigo_institucion": "codigo_de_institucion"}
PATRON_ANIO = re.compile(r"^PAC_\d{4}$")


def _encabezado_plano(filas: pd.DataFrame) -> list[str]:
    """Une los niveles del encabezado (celdas combinadas: solo la primera trae texto) en un nombre.

    Un nivel vacío hereda el de la columna de la izquierda, salvo que arranque un grupo más alto.
    """
    niveles = filas.astype("string").apply(lambda f: f.str.strip()).replace("", pd.NA)
    heredados = niveles.copy()
    for col in range(1, niveles.shape[1]):
        for nivel in range(niveles.shape[0] - 1):  # la hoja (último nivel) nunca se hereda
            empieza_grupo = niveles.iloc[:nivel, col].notna().any()
            if pd.isna(niveles.iloc[nivel, col]) and not empieza_grupo:
                heredados.iloc[nivel, col] = heredados.iloc[nivel, col - 1]
    nombres = [
        normalizar_columna(" ".join(heredados.iloc[:, c].dropna().drop_duplicates()))
        for c in range(niveles.shape[1])
    ]
    nombres = [RENOMBRAR.get(n, n) for n in nombres]
    repetidos = sorted({n for n in nombres if nombres.count(n) > 1})
    if repetidos:
        raise ValueError(f"encabezado con columnas repetidas tras unir niveles: {repetidos}")
    return nombres


def _leer_hoja(crudo: pd.DataFrame, entero: bool) -> pd.DataFrame:
    primera_col = crudo.iloc[:, 0].astype("string").str.strip()
    inicio_enc = primera_col[primera_col == "Periodo"].index
    inicio_datos = primera_col[primera_col.str.match(PATRON_ANIO, na=False)].index
    if inicio_enc.empty or inicio_datos.empty:
        raise ValueError("no se encontró el encabezado (`Periodo`) o las filas de datos (`PAC_<año>`)")
    fila_enc, fila_datos = inicio_enc[0], inicio_datos[0]
    df = crudo.iloc[fila_datos:].reset_index(drop=True)
    df.columns = _encabezado_plano(crudo.iloc[fila_enc:fila_datos])
    df = df.dropna(how="all")
    for col in df.columns:
        if col == "anio":
            df[col] = anio_con_prefijo(df[col], "PAC")
        elif col == "codigo_de_institucion":
            df[col] = numero(df[col], entero=True)
        elif col.startswith(TEXTO):
            df[col] = df[col].astype("string").str.strip().replace("", pd.NA)
        elif col.startswith("promedio_"):
            df[col] = numero(df[col], entero=False)
        else:
            # Celda vacía en un conteo = 0 (verificado: así suman el total general).
            df[col] = numero(df[col], entero=entero).fillna(0)
    return df.reset_index(drop=True)


def leer_personal_academico(ruta: Path) -> dict[str, pd.DataFrame]:
    """Lee las hojas `numero` y `jce` del XLSX oficial: columnas planas en snake_case y tipos numéricos."""
    resultado: dict[str, pd.DataFrame] = {}
    with pd.ExcelFile(ruta) as libro:
        por_nombre = {normalizar_columna(n): n for n in libro.sheet_names}
        for normal, (clave, entero) in HOJAS.items():
            if normal not in por_nombre:
                raise ValueError(f"{Path(ruta).name}: falta la hoja `{normal}` (hojas: {libro.sheet_names})")
            crudo = pd.read_excel(libro, sheet_name=por_nombre[normal], header=None, dtype=object)
            resultado[clave] = _leer_hoja(crudo, entero)
    return resultado
