"""Topics named by the SIES reports (pure, no Streamlit): links to reports and topic card."""

import json
from pathlib import Path

RUTA = Path(__file__).resolve().parents[3] / "outputs" / "grafo" / "grafo_sies.json"

RESTOS_DE_PLANTILLA = {"(ENTIDAD)", "ENTIDAD"}  # prompt placeholders the extraction kept as topics
TILDES = {"genero": "género", "matricula": "matrícula", "retencion": "retención", "titulacion": "titulación"}


def cargar(ruta: Path = RUTA) -> dict | None:
    """Load the graph JSON; None when the file is missing or unreadable."""
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def temas_por_informe(datos: dict, minimo: int = 1) -> dict[str, list[str]]:
    """Reports that mention each topic, for topics present in at least `minimo` reports."""
    temas = {}
    for nombre in datos.get("entidades", {}):
        menciones = datos.get("menciones", {}).get(nombre, [])
        informes = {m["_documento"] for m in menciones if m.get("_documento")}
        if nombre not in RESTOS_DE_PLANTILLA and len(informes) >= max(minimo, 1):
            temas[nombre] = sorted(informes)
    return temas


def nombre_informe(documento: str) -> str:
    """`Informe_Retencion_2025_SIES.md` -> `Retención 2025`."""
    palabras = documento.removesuffix(".md").replace("_", " ").split()
    nombre = " ".join(TILDES.get(p.lower(), p) for p in palabras if p not in {"Informe", "SIES"})
    return nombre[:1].upper() + nombre[1:]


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
