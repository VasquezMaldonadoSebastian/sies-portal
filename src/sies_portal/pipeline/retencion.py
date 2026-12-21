"""Retención de 1er año por institución, desde el informe anual SIES (hoja «Retención 1er año x IES»)."""

from __future__ import annotations

import re
from pathlib import Path

import openpyxl
import pandas as pd

# Título de cada bloque: «Evolución de Retención de 1er año [de carreras técnicas|profesionales] - <tipo>».
PATRON_BLOQUE = re.compile(
    r"^Evoluci[oó]n de Retenci[oó]n de 1er a[nñ]o"
    r"(?: de (carreras t[eé]cnicas|carreras profesionales))? - (.+)$"
)
SIN_DATO = "n/a"  # SIES suprime la tasa cuando la cohorte tiene menos de 10 casos.
TIPOS = {"CFT": "CFT", "IP": "IP", "Universidad": "Universidad", "Universidades": "Universidad"}
ALCANCES = {None: "total", "carreras técnicas": "carreras técnicas", "carreras tecnicas": "carreras técnicas"}


def _hoja(libro: openpyxl.Workbook):
    for nombre in libro.sheetnames:
        if "x IES" in nombre:
            return libro[nombre]
    raise ValueError(f"no hay hoja «Retención 1er año x IES» (hojas: {libro.sheetnames})")


def _tasa(valor, contexto: str) -> float:
    # «n/a» = cohorte con menos de 10 casos; celda vacía = sin dato (una en el informe 2026).
    if valor is None or (isinstance(valor, str) and valor.strip().lower() == SIN_DATO):
        return float("nan")
    if isinstance(valor, bool) or not isinstance(valor, int | float):
        raise ValueError(f"tasa no numérica {valor!r} en {contexto}")
    if not 0 <= valor <= 1:
        raise ValueError(f"tasa fuera de rango [0, 1]: {valor} en {contexto}")
    return float(valor)


def leer_retencion(ruta: Path) -> pd.DataFrame:
    """Una fila por tipo de institución × alcance × institución × cohorte, con la tasa como proporción 0–1."""
    libro = openpyxl.load_workbook(ruta, read_only=True, data_only=True)
    try:
        filas = [list(f) for f in _hoja(libro).iter_rows(values_only=True)]
    finally:
        libro.close()

    registros = []
    bloque = None
    cohortes: list[int] = []
    for fila in filas:
        primera = fila[0] if fila else None
        if isinstance(primera, str) and (m := PATRON_BLOQUE.match(primera.strip())):
            alcance = m.group(1).lower() if m.group(1) else None
            bloque = (TIPOS[m.group(2).strip()], ALCANCES.get(alcance, alcance))
            cohortes = []
        elif bloque and isinstance(primera, str) and primera.strip().startswith("Cod."):
            cohortes = [int(c) for c in fila[2:] if c is not None]
        elif bloque and cohortes and isinstance(primera, int) and not isinstance(primera, bool):
            for cohorte, valor in zip(cohortes, fila[2 : 2 + len(cohortes)], strict=True):
                contexto = f"{bloque[0]}/{bloque[1]}, código {primera}, cohorte {cohorte}"
                registros.append((*bloque, primera, str(fila[1]).strip(), cohorte, _tasa(valor, contexto)))
        elif bloque and cohortes:
            bloque, cohortes = None, []  # nota al pie: termina el bloque

    if not registros:
        raise ValueError(f"{Path(ruta).name}: no se encontraron bloques de retención por institución")
    df = pd.DataFrame(
        registros,
        columns=[
            "tipo_institucion",
            "alcance",
            "codigo_de_institucion",
            "nombre_institucion",
            "cohorte",
            "tasa_retencion",
        ],
    )
    df["codigo_de_institucion"] = df["codigo_de_institucion"].astype("Int64")
    df["cohorte"] = df["cohorte"].astype("int64")
    return df
