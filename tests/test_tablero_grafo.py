"""Knowledge graph data layer and page smoke test."""

from pathlib import Path

import pytest

from sies_portal.tablero import grafo_datos as g

RAIZ = Path(__file__).resolve().parents[1]
JSON_REAL = RAIZ / "outputs/grafo/grafo_sies.json"


def _m(doc, sec="s"):
    return {"seccion": sec, "contexto": "c", "_documento": doc}


DATOS = {
    "entidades": {
        "A": {"tipo": "institucion", "metadata": {}},
        "B": {"tipo": "concepto", "metadata": {}},
        "C": {"tipo": "region", "metadata": {}},
    },
    "hechos": {
        "A": [
            {
                "id": 1,
                "entidad": "A",
                "afirmacion": "x",
                "categoria": "k",
                "seccion": "s",
                "_documento": "d1.md",
            }
        ]
    },
    "relaciones": [
        {"origen": "A", "tipo": "relacionado_con", "destino": "C", "valor": "5%", "_documento": "d1.md"}
    ],
    "documentos": {"d1.md": {"categoria": "k", "a\ufffdo": None, "resumen": "r", "modelo": "m"}},
    "menciones": {"A": [_m("d1.md"), _m("d2.md")], "B": [_m("d1.md"), _m("d2.md")], "C": [_m("d2.md")]},
}


def test_co_mention_weight_counts_shared_documents():
    nodos, aristas = g.construir(DATOS)
    ab = [a for a in aristas if {a["origen"], a["destino"]} == {"A", "B"}]
    assert len(ab) == 1 and ab[0]["peso"] == 2 and ab[0]["directa"] is False
    assert {n["id"]: n["n_menciones"] for n in nodos}["A"] == 2


def test_direct_relations_kept_and_flagged():
    _, aristas = g.construir(DATOS)
    directas = [a for a in aristas if a["directa"]]
    assert len(directas) == 1 and directas[0]["valor"] == "5%"
    # the pair already has a direct edge, so no duplicate co-mention edge
    assert len([a for a in aristas if {a["origen"], a["destino"]} == {"A", "C"}]) == 1


def test_nodes_carry_fact_counts_and_tolerate_glitched_key():
    nodos, _ = g.construir(DATOS)
    assert {n["id"]: n["n_hechos"] for n in nodos} == {"A": 1, "B": 0, "C": 0}


def test_filters_by_type_and_min_weight():
    nodos, aristas = g.construir(DATOS)
    n2, a2 = g.filtrar(nodos, aristas, tipos={"institucion", "concepto"}, peso_min=2)
    assert {n["id"] for n in n2} == {"A", "B"}
    assert [(a["origen"], a["destino"]) for a in a2] == [("A", "B")]
    _, a3 = g.filtrar(nodos, aristas, tipos={"institucion", "concepto", "region"}, peso_min=3)
    assert [a["directa"] for a in a3] == [True]  # direct relations ignore the weight threshold


def test_ficha_entidad_returns_facts_and_mentions_with_source():
    hechos, menciones = g.ficha_entidad(DATOS, "A")
    assert hechos[0]["documento"] == "d1.md" and hechos[0]["afirmacion"] == "x"
    assert [m["documento"] for m in menciones] == ["d1.md", "d2.md"]
    assert g.ficha_entidad(DATOS, "nope") == ([], [])


def test_cargar_missing_file_returns_none(tmp_path):
    assert g.cargar(tmp_path / "no.json") is None


@pytest.mark.skipif(not JSON_REAL.exists(), reason="graph JSON missing")
def test_page_smoke():
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(RAIZ / "src/sies_portal/tablero/paginas/grafo.py"), default_timeout=60).run()
    assert not at.exception
