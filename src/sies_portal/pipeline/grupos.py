"""Grupos para comparar instituciones: tipo, CRUCH y propiedad (de SIES) más redes curadas (G9, católicas)."""

from __future__ import annotations

import tomllib
from pathlib import Path

import pandas as pd

TIPOS = {
    "Universidades": "Universidad",
    "Institutos Profesionales": "IP",
    "Centros de Formación Técnica": "CFT",
}


def cargar_grupos_curados(ruta: Path) -> dict[str, tuple[str, list[int]]]:
    """Lee `config/grupos.toml`: clave -> (nombre visible, códigos IES)."""
    with open(ruta, "rb") as f:
        crudo = tomllib.load(f)
    return {clave: (datos["nombre"], [int(c) for c in datos["codigos"]]) for clave, datos in crudo.items()}


def tabla_grupos(instituciones: pd.DataFrame, curados: dict[str, tuple[str, list[int]]]) -> pd.DataFrame:
    """Formato largo: institución × dimensión × grupo; una institución puede estar en varias redes."""
    inst = instituciones.set_index("codigo_ies")
    desconocidos = set(inst["tipo"]) - set(TIPOS)
    if desconocidos:
        raise ValueError(f"tipo de institución sin mapear: {sorted(desconocidos)}")
    tipo = inst["tipo"].map(TIPOS)

    filas = [(c, "tipo", t) for c, t in tipo.items()]
    filas += [
        (c, "propiedad", "Estatal" if "Estatales" in str(n3) else "Privada")
        for c, n3 in inst["clasificacion_3"].items()
    ]
    universidades = inst[tipo == "Universidad"]
    filas += [
        (c, "cruch", "CRUCH" if n2 == "Universidades CRUCH" else "No CRUCH")
        for c, n2 in universidades["clasificacion_2"].items()
    ]
    for clave, (nombre, codigos) in curados.items():
        faltan = [c for c in codigos if c not in inst.index]
        if faltan:
            raise ValueError(f"grupo '{clave}': códigos que no están en la tabla de instituciones: {faltan}")
        no_u = [c for c in codigos if c not in universidades.index]
        if no_u:
            raise ValueError(f"grupo '{clave}': códigos que no son universidades: {no_u}")
        filas += [(c, "red", nombre) for c in codigos]

    t = pd.DataFrame(filas, columns=["codigo_ies", "dimension", "grupo"]).drop_duplicates()
    t["codigo_ies"] = t["codigo_ies"].astype("int64")
    return t.sort_values(["codigo_ies", "dimension", "grupo"], ignore_index=True)
