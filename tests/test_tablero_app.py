"""Smoke tests: each dashboard page renders on the published outputs without exceptions."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from sies_portal.tablero.datos import faltantes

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
