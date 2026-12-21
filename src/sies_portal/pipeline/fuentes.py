"""Catálogo de fuentes oficiales SIES, leído desde `config/fuentes.toml`."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path

CAMPOS_OBLIGATORIOS = ("nombre", "url", "formato", "anios")


class FuenteInvalida(ValueError):
    """El catálogo de fuentes tiene una entrada incompleta o inconsistente."""


@dataclass(frozen=True)
class Fuente:
    clave: str
    nombre: str
    url: str
    formato: str
    anio_desde: int
    anio_hasta: int
    pagina: str | None = None
    publicada: str | None = None


def _construir(clave: str, datos: dict) -> Fuente:
    faltantes = [c for c in CAMPOS_OBLIGATORIOS if c not in datos]
    if faltantes:
        raise FuenteInvalida(f"fuente '{clave}': faltan campos {', '.join(faltantes)}")
    anios = datos["anios"]
    if len(anios) != 2 or anios[0] > anios[1]:
        raise FuenteInvalida(f"fuente '{clave}': anios debe ser [desde, hasta] con desde <= hasta")
    return Fuente(
        clave=clave,
        nombre=datos["nombre"],
        url=datos["url"],
        formato=datos["formato"],
        anio_desde=int(anios[0]),
        anio_hasta=int(anios[1]),
        pagina=datos.get("pagina"),
        publicada=datos.get("publicada"),
    )


def cargar_fuentes(ruta: Path) -> dict[str, Fuente]:
    """Lee y valida el catálogo; devuelve las fuentes indexadas por clave."""
    with open(ruta, "rb") as f:
        crudo = tomllib.load(f)
    return {clave: _construir(clave, datos) for clave, datos in crudo.items()}
