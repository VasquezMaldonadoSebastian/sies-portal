"""Network drawings: a seeded force layout (pure) and a self-contained SVG page, with no external library."""

import json
from collections.abc import Callable
from pathlib import Path

import numpy as np
import pandas as pd

ANCHO, ALTO = 1200, 720
PLANTILLA = Path(__file__).with_name("red.html")
# Checked on the dark panel: 3:1 contrast and distinct under colour blindness.
NARANJA, AZUL = "#E07A3F", "#3F93D0"
SEPARACION = 5  # free pixels between circles
Caja = tuple[float, float, float, float]


def _fuerzas(n: int, pares: np.ndarray, semilla: int, pasos: int = 500) -> np.ndarray:
    """Fruchterman-Reingold: every node repels, links attract."""
    pos = np.random.default_rng(semilla).uniform(-1, 1, (n, 2))
    k = 1.6 / np.sqrt(n)
    for paso in range(pasos):
        dif = pos[:, None] - pos[None]
        dist = np.maximum(np.linalg.norm(dif, axis=2), 1e-3)
        mover = (dif * (k**2 / dist**2)[..., None]).sum(axis=1) - pos * 0.6 * k
        if len(pares):
            a, b = pares.T
            tiron = dif[a, b] * (dist[a, b] / k)[:, None] * 0.35
            np.add.at(mover, a, -tiron)
            np.add.at(mover, b, tiron)
        largo = np.maximum(np.linalg.norm(mover, axis=1, keepdims=True), 1e-9)
        pos += mover / largo * np.minimum(largo, 0.12 * (1 - paso / pasos))
    return pos


def _separar(pos: np.ndarray, radios: np.ndarray, caja: Caja) -> np.ndarray:
    """Push overlapping circles apart, keeping them inside the box."""
    x0, y0, x1, y1 = caja
    minimo = radios[:, None] + radios[None] + SEPARACION
    np.fill_diagonal(minimo, 0)
    for _ in range(600):
        dif = pos[:, None] - pos[None]
        dist = np.maximum(np.linalg.norm(dif, axis=2), 1e-6)
        falta = np.maximum(minimo - dist, 0)
        if falta.max() < 0.5:
            break
        pos = pos + (dif / dist[..., None] * falta[..., None] * 0.35).sum(axis=1)
        pos[:, 0] = pos[:, 0].clip(x0 + radios, x1 - radios)
        pos[:, 1] = pos[:, 1].clip(y0 + radios, y1 - radios)
    return pos


def disponer(nodos: list[dict], vinculos: list[tuple], cajas: dict[str, Caja]) -> dict:
    """Position of every node, each group laid out in its own box. Same input, same map."""
    posiciones = {}
    for grupo, caja in cajas.items():
        propios = [n for n in nodos if n["grupo"] == grupo]
        if not propios:
            continue
        indice = {n["id"]: i for i, n in enumerate(propios)}
        pares = np.array([(indice[a], indice[b]) for a, b in vinculos if a in indice and b in indice])
        radios = np.array([n["r"] for n in propios], dtype=float)
        pos = _fuerzas(len(propios), pares.reshape(-1, 2).astype(int), semilla=7)
        x0, y0, x1, y1 = caja
        margen = radios.max()
        rango = np.maximum(np.ptp(pos, axis=0), 1e-9)
        pos = (pos - pos.min(axis=0)) / rango
        pos = pos * [x1 - x0 - 2 * margen, y1 - y0 - 2 * margen] + [x0 + margen, y0 + margen]
        pos = _separar(pos, radios, caja)
        for n, (x, y) in zip(propios, pos, strict=True):
            posiciones[n["id"]] = (round(float(x), 1), round(float(y), 1))
    return posiciones


def _ubicar(nodos: list[dict], vinculos: list[tuple], cajas: dict[str, Caja]) -> None:
    posiciones = disponer(nodos, vinculos, cajas)
    for n in nodos:
        n["x"], n["y"] = posiciones[n["id"]]


def instituciones(
    pares: pd.DataFrame,
    familias: pd.DataFrame,
    nombres: dict[int, str],
    matricula: pd.Series,
    foco: int,
) -> dict:
    """Every institution linked to its peers; size is enrolment, colour is the family."""
    familia = familias.set_index("codigo_ies")["familia"]
    mayor = max(float(matricula.max()), 1.0)
    nodos = [
        {
            "id": str(c),
            "nombre": nombres[c],
            "grupo": familia[c],
            "color": AZUL if familia[c] == "Universidades" else NARANJA,
            "r": round(5 + 27 * (float(matricula.get(c, 0)) / mayor) ** 0.5, 1),
            "detalle": f"{matricula.get(c, 0):,.0f} estudiantes".replace(",", "."),
            "enlace": f"/ficha?ies={c}",
        }
        for c in sorted(familia.index)
    ]
    vecinos = {
        str(c): [str(p) for p in g.sort_values("orden")["codigo_par"]] for c, g in pares.groupby("codigo_ies")
    }
    vinculos = sorted({tuple(sorted((a, b))) for a, lista in vecinos.items() for b in lista})
    izquierda, derecha = 30, 670
    cajas = {
        "Universidades": (izquierda, 60, 640, ALTO - 25),
        "Técnico-profesional": (derecha, 60, ANCHO - 30, ALTO - 25),
    }
    _ubicar(nodos, vinculos, cajas)
    return {
        "nodos": nodos,
        "vinculos": vinculos,
        "vecinos": vecinos,
        "foco": str(foco) if foco in familia.index else None,
        "rotulos": [
            {"texto": "Universidades", "x": izquierda, "color": AZUL},
            {"texto": "Institutos profesionales y CFT", "x": derecha, "color": NARANJA},
        ],
        "unidad_vecinos": "pares",
    }


def informes(temas: dict[str, list[str]], nombre_informe: Callable[[str], str], foco: str) -> dict:
    """Reports as hubs with their topics around; the size of a topic is its number of reports."""
    documentos = sorted({d for lista in temas.values() for d in lista})
    nodos = [
        {
            "id": f"informe:{d}",
            "nombre": nombre_informe(d),
            "grupo": "",
            "color": NARANJA,
            "r": 34,
            "detalle": f"informe · {sum(d in lista for lista in temas.values())} temas",
            "fijo": True,
        }
        for d in documentos
    ] + [
        {
            "id": t,
            "nombre": t,
            "grupo": "",
            "color": AZUL,
            "r": 5 + 3 * len(lista),
            "detalle": f"aparece en {len(lista)} informe{'s' if len(lista) > 1 else ''}",
            "fijo": len(temas) <= 40,
        }
        for t, lista in temas.items()
    ]
    vinculos = [(f"informe:{d}", t) for t, lista in temas.items() for d in lista]
    _ubicar(nodos, vinculos, {"": (90, 45, ANCHO - 90, ALTO - 45)})
    vecinos: dict[str, list[str]] = {}
    for a, b in vinculos:
        vecinos.setdefault(a, []).append(b)
        vecinos.setdefault(b, []).append(a)
    return {
        "nodos": nodos,
        "vinculos": vinculos,
        "vecinos": vecinos,
        "foco": foco,
        "rotulos": [],
        "unidad_vecinos": "",
    }


def html(datos: dict, descripcion: str) -> str:
    # "</script>" inside a name would close the script block; escape the slash.
    contenido = json.dumps(datos, ensure_ascii=False).replace("</", "<\\/")
    return (
        PLANTILLA.read_text(encoding="utf-8")
        .replace("__ANCHO__", str(ANCHO))
        .replace("__ALTO__", str(ALTO))
        .replace("__DESCRIPCION__", descripcion)
        .replace("__DATOS__", contenido)
    )
