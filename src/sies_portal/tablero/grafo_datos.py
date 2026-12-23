"""Knowledge graph data (pure, no Streamlit): nodes, co-mention and direct edges, filters, entity card."""

import json
from collections import defaultdict
from itertools import combinations
from pathlib import Path

RUTA = Path(__file__).resolve().parents[3] / "outputs" / "grafo" / "grafo_sies.json"

RESTOS_DE_PLANTILLA = {"(ENTIDAD)", "ENTIDAD"}  # prompt placeholders the extraction kept as topics


def cargar(ruta: Path = RUTA) -> dict | None:
    """Load the graph JSON; None when the file is missing or unreadable."""
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def construir(datos: dict) -> tuple[list[dict], list[dict]]:
    """Nodes and edges. Co-mention rule (as in sies-dashboard): two entities mentioned in the same
    document add 1 to the pair's weight. Direct relations are kept and flagged; a pair that already
    has a direct relation gets no extra co-mention edge."""
    entidades = {k: v for k, v in datos.get("entidades", {}).items() if k not in RESTOS_DE_PLANTILLA}
    hechos = datos.get("hechos", {})
    menciones = datos.get("menciones", {})

    por_documento: dict[str, set[str]] = defaultdict(set)
    for entidad, lista in menciones.items():
        for m in lista:
            if m.get("_documento"):
                por_documento[m["_documento"]].add(entidad)
    pesos: dict[tuple[str, str], int] = defaultdict(int)
    for entes in por_documento.values():
        for par in combinations(sorted(entes), 2):
            pesos[par] += 1

    nodos = [
        {
            "id": nombre,
            "label": nombre,
            "tipo": info.get("tipo", "concepto"),
            "n_hechos": len(hechos.get(nombre, [])),
            "n_menciones": len(menciones.get(nombre, [])),
            "n_documentos": len({m["_documento"] for m in menciones.get(nombre, []) if m.get("_documento")}),
        }
        for nombre, info in entidades.items()
    ]

    aristas, directas = [], set()
    for rel in datos.get("relaciones", []):
        o, d = rel.get("origen"), rel.get("destino")
        if o in entidades and d in entidades and o != d:
            directas.add(frozenset((o, d)))
            aristas.append(
                {
                    "origen": o,
                    "destino": d,
                    "peso": 1,
                    "directa": True,
                    "valor": rel.get("valor", ""),
                    "documento": rel.get("_documento", ""),
                }
            )
    for (a, b), peso in sorted(pesos.items(), key=lambda kv: -kv[1]):
        if a in entidades and b in entidades and frozenset((a, b)) not in directas:
            aristas.append(
                {"origen": a, "destino": b, "peso": peso, "directa": False, "valor": "", "documento": ""}
            )
    return nodos, aristas


def filtrar(nodos: list[dict], aristas: list[dict], tipos: set[str], peso_min: int = 1):
    """Keep nodes of the chosen types and edges between them; direct relations ignore the weight floor."""
    visibles = [n for n in nodos if n["tipo"] in tipos]
    ids = {n["id"] for n in visibles}
    return visibles, [
        a
        for a in aristas
        if a["origen"] in ids and a["destino"] in ids and (a["directa"] or a["peso"] >= peso_min)
    ]


def sin_aislados(nodos: list[dict], aristas: list[dict]) -> list[dict]:
    """Nodes with at least one visible edge."""
    conectados = {x for a in aristas for x in (a["origen"], a["destino"])}
    return [n for n in nodos if n["id"] in conectados]


def ficha_entidad(datos: dict, nombre: str) -> tuple[list[dict], list[dict]]:
    """(facts, mentions) of an entity, each with the source document."""
    hechos = [
        {
            "afirmacion": h.get("afirmacion", ""),
            "categoria": h.get("categoria", ""),
            "seccion": h.get("seccion", ""),
            "documento": h.get("_documento", ""),
        }
        for h in datos.get("hechos", {}).get(nombre, [])
    ]
    menciones = [
        {
            "contexto": m.get("contexto", ""),
            "seccion": m.get("seccion", ""),
            "documento": m.get("_documento", ""),
        }
        for m in datos.get("menciones", {}).get(nombre, [])
    ]
    return hechos, menciones
