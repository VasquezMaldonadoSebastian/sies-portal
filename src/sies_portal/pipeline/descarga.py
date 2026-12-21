"""Descarga verificable de fuentes SIES: guarda el archivo y un manifiesto con su sha256."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import httpx

from sies_portal.pipeline.fuentes import Fuente

BLOQUE = 1 << 20
ES_HTML = "la URL devolvió una página HTML, no el archivo"


class DescargaInvalida(RuntimeError):
    """La fuente respondió algo que no es el archivo publicado."""


@dataclass(frozen=True)
class Descarga:
    ruta: Path
    sha256: str
    bytes: int
    descargado: bool


def _sha256(ruta: Path) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        while bloque := f.read(BLOQUE):
            h.update(bloque)
    return h.hexdigest()


def _vigente(ruta: Path, manifiesto: Path, url: str) -> Descarga | None:
    """Devuelve la descarga previa si el archivo sigue intacto y viene de la misma URL."""
    if not (ruta.exists() and manifiesto.exists()):
        return None
    try:
        datos = json.loads(manifiesto.read_text(encoding="utf-8"))
        if datos.get("url") != url or datos.get("sha256") != _sha256(ruta):
            return None
        return Descarga(ruta=ruta, sha256=datos["sha256"], bytes=int(datos["bytes"]), descargado=False)
    except (ValueError, KeyError, TypeError, AttributeError):
        # Manifiesto ilegible o incompleto: se trata como caché inválida y se vuelve a bajar.
        return None


def descargar(fuente: Fuente, destino: Path, cliente: httpx.Client | None = None) -> Descarga:
    """Baja `fuente` a `destino/<clave>.<formato>`; si ya está intacta, no vuelve a bajarla."""
    destino.mkdir(parents=True, exist_ok=True)
    ruta = destino / f"{fuente.clave}.{fuente.formato}"
    manifiesto = destino / f"{fuente.clave}.manifest.json"
    if previa := _vigente(ruta, manifiesto, fuente.url):
        return previa

    propio = cliente is None
    cliente = cliente or httpx.Client(follow_redirects=True, timeout=120)
    parcial = ruta.with_name(ruta.name + ".part")
    h = hashlib.sha256()
    total = 0
    try:
        with cliente.stream("GET", fuente.url) as r:
            if r.status_code != 200:
                raise DescargaInvalida(f"{fuente.clave}: HTTP {r.status_code} en {fuente.url}")
            if "text/html" in r.headers.get("content-type", ""):
                raise DescargaInvalida(f"{fuente.clave}: {ES_HTML}")
            with open(parcial, "wb") as f:
                for bloque in r.iter_bytes(BLOQUE):
                    if total == 0 and bloque.lstrip()[:1] == b"<":
                        raise DescargaInvalida(f"{fuente.clave}: {ES_HTML}")
                    h.update(bloque)
                    f.write(bloque)
                    total += len(bloque)
            esperado = r.headers.get("content-length")
            if total == 0:
                raise DescargaInvalida(f"{fuente.clave}: la respuesta llegó vacía")
            if esperado is not None and int(esperado) != total:
                raise DescargaInvalida(
                    f"{fuente.clave}: llegaron {total} de {esperado} bytes (descarga truncada)"
                )
        parcial.replace(ruta)
    finally:
        parcial.unlink(missing_ok=True)
        if propio:
            cliente.close()

    sha = h.hexdigest()
    temporal = manifiesto.with_name(manifiesto.name + ".part")
    temporal.write_text(
        json.dumps(
            {
                "clave": fuente.clave,
                "url": fuente.url,
                "sha256": sha,
                "bytes": total,
                "descargado_en": datetime.now(UTC).isoformat(timespec="seconds"),
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    temporal.replace(manifiesto)
    return Descarga(ruta=ruta, sha256=sha, bytes=total, descargado=True)
