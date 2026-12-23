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


def test_topics_link_to_the_reports_that_mention_them():
    assert g.temas_por_informe(DATOS) == {
        "A": ["d1.md", "d2.md"],
        "B": ["d1.md", "d2.md"],
        "C": ["d2.md"],
    }
    assert set(g.temas_por_informe(DATOS, minimo=2)) == {"A", "B"}


def test_report_names_are_readable():
    assert g.nombre_informe("Informe_Brechas_de_Genero_2024_SIES.md") == "Brechas de género 2024"
    assert g.nombre_informe("Informe_Retencion_SIES_2021.md") == "Retención 2021"
    assert g.nombre_informe("Informe_matricula_2024_SIES_.md") == "Matrícula 2024"


def test_template_leftovers_are_not_topics():
    datos = {"entidades": {"(ENTIDAD)": {}, "A": {}}, "menciones": {"(ENTIDAD)": [_m("d")], "A": [_m("d")]}}
    assert list(g.temas_por_informe(datos)) == ["A"]


def test_ficha_entidad_returns_facts_and_mentions_with_source():
    hechos, menciones = g.ficha_entidad(DATOS, "A")
    assert hechos[0]["documento"] == "d1.md" and hechos[0]["afirmacion"] == "x"
    assert [m["documento"] for m in menciones] == ["d1.md", "d2.md"]
    assert g.ficha_entidad(DATOS, "nope") == ([], [])


def test_cargar_missing_file_returns_none(tmp_path):
    assert g.cargar(tmp_path / "no.json") is None


PAGINA = str(RAIZ / "src/sies_portal/tablero/paginas/grafo.py")


@pytest.mark.skipif(not JSON_REAL.exists(), reason="graph JSON missing")
def test_page_opens_on_the_institution_network():
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(PAGINA, default_timeout=60).run()
    assert not at.exception
    assert at.radio[0].value == "Instituciones"
    assert next(s for s in at.selectbox if s.label == "Institución").value == 94


@pytest.mark.skipif(not JSON_REAL.exists(), reason="graph JSON missing")
def test_page_never_shows_the_figures_the_model_extracted():
    """Most extracted facts are empty or false (e.g. 184.563 students at UCT, which has about 12.000)."""
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(PAGINA, default_timeout=60).run()
    at.radio[0].set_value("Temas de los informes").run()
    next(s for s in at.selectbox if s.label == "Tema").set_value("Universidad Católica de Temuco").run()
    assert not at.exception
    assert list(at.dataframe[0].value.columns) == ["Informe", "De qué habla"]
    assert not any("184.563" in str(d.value.to_dict()) for d in at.dataframe)
    assert any("cifras" in c.value for c in at.caption)
