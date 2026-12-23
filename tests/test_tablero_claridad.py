"""Empty states, honest totals and labels observed in the UX audit."""

from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from sies_portal.tablero import comparador_datos as cd
from sies_portal.tablero.datos import TABLAS_PARES, faltantes

PAGINAS = Path(__file__).resolve().parents[1] / "src" / "sies_portal" / "tablero" / "paginas"
pytestmark = pytest.mark.skipif(bool(faltantes() + faltantes(TABLAS_PARES)), reason="outputs/ not published")


def abrir(pagina):
    at = AppTest.from_file(str(PAGINAS / f"{pagina}.py"), default_timeout=60).run()
    assert not at.exception, at.exception
    return at


def test_explorador_without_rows_explains_and_offers_no_download():
    at = abrir("explorador")
    assert len(at.get("download_button")) == 1
    next(m for m in at.multiselect if m.label == "Región de la sede").set_value(["Aysén"])
    next(m for m in at.multiselect if m.label == "Modalidad").set_value(["Semipresencial"])
    next(m for m in at.multiselect if m.label == "Área del conocimiento").set_value(["Derecho"]).run()
    assert not at.exception
    assert any("filtros" in i.value for i in at.info)
    assert not at.dataframe and not at.get("download_button")


def test_explorador_columns_are_readable():
    columnas = list(abrir("explorador").dataframe[0].value.columns)
    assert columnas == [
        "Año",
        "Tipo de institución",
        "Matrícula",
        "Mujeres",
        "Hombres",
        "No binario o indefinido",
        "% mujeres",
        "Brecha M−H (pp)",
    ]


def test_overlapping_groups_count_each_institution_once():
    pertenencia = pd.DataFrame({"codigo_ies": [1, 2, 2], "unidad": ["G9", "G9", "Católicas"]})
    mat = pd.DataFrame(
        {"anio": [2026] * 3, "codigo_de_institucion": [1, 2, 3], "total_matricula": [10, 5, 99]}
    )
    assert cd.matricula_sin_repetir(mat, pertenencia, 2026) == 15


def test_comparador_table_is_sorted_by_the_indicator():
    at = abrir("comparador")
    assert at.dataframe[0].value.iloc[:, 1].is_monotonic_decreasing


def test_ficha_shows_the_last_published_degrees_with_their_year():
    at = abrir("ficha")
    titulados = next(m for m in at.metric if m.label.startswith("Titulados"))
    assert titulados.label == "Titulados 2025" and titulados.value != "s/d"


@pytest.mark.parametrize("pagina", ["ficha", "pares", "comparador"])
def test_jargon_has_a_glossary(pagina):
    assert any("significan" in e.label for e in abrir(pagina).expander)
