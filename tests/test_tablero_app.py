"""Smoke tests: each dashboard page renders on the published outputs without exceptions."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from sies_portal.tablero.datos import TABLAS_PARES, faltantes

PAGINAS = Path(__file__).resolve().parents[1] / "src" / "sies_portal" / "tablero" / "paginas"
pytestmark = pytest.mark.skipif(bool(faltantes()), reason="outputs/ not published")


@pytest.mark.parametrize("pagina", ["inicio", "explorador"])
def test_pagina_se_dibuja_sin_errores(pagina):
    at = AppTest.from_file(str(PAGINAS / f"{pagina}.py"), default_timeout=60).run()
    assert not at.exception, at.exception


def test_explorador_sin_dimensiones_avisa():
    at = AppTest.from_file(str(PAGINAS / "explorador.py"), default_timeout=60).run()
    agrupar = next(m for m in at.multiselect if m.label == "Agrupar por")
    agrupar.set_value([]).run()
    assert any("al menos una dimensión" in w.value for w in at.warning)


@pytest.mark.skipif(bool(faltantes(TABLAS_PARES)), reason="peer tables not published")
def test_inicio_puts_the_institution_before_the_national_view():
    at = AppTest.from_file(str(PAGINAS / "inicio.py"), default_timeout=60).run()
    assert at.selectbox[0].value == 94
    assert [s.value for s in at.subheader][:2] == ["Tu institución", "Panorama nacional"]
    assert at.metric[0].label.startswith("Matrícula") and at.metric[0].value == "12.592"
    enlaces = " ".join(m.value for m in at.markdown)
    assert all(f"/{p}?ies=94" in enlaces for p in ["ficha", "pares", "comparador"])
    assert not any("docs/" in m.value for m in at.markdown)


def test_inicio_closes_with_the_dedication_to_dgob():
    app = AppTest.from_file(str(PAGINAS / "inicio.py"), default_timeout=60).run()
    assert not app.exception
    assert any("equipo DGOB" in m.value for m in app.markdown)
    assert (PAGINAS.parent / "dgob.jpg").is_file()
