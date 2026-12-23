from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from sies_portal.tablero.datos import TABLAS_PARES, faltantes, tabla
from sies_portal.tablero.pares_datos import comparar, serie_vs_pares

PAGINA = Path(__file__).resolve().parents[1] / "src" / "sies_portal" / "tablero" / "paginas" / "pares.py"
IND = pd.DataFrame(
    {
        "codigo_ies": [1, 2, 3, 4, 9, 1, 2, 3],
        "anio": [2025] * 5 + [2026] * 3,
        "retencion": [80.0, 70.0, 90.0, None, 1.0, None, None, None],
        "titulados_por_100": [10.0, 12.0, 14.0, 16.0, 1.0, None, None, None],
        "estudiantes_por_jce": [9.0, 9.0, 9.0, 9.0, 9.0, 20.0, 10.0, 14.0],
        "mujeres_vs_esperado_pp": [0.0] * 5 + [1.0, 2.0, 4.0],
    }
)
PARES = pd.DataFrame({"codigo_ies": [1, 1, 1], "codigo_par": [2, 3, 4], "orden": [1, 2, 3]})


def test_compare_uses_each_indicator_latest_year_and_only_peers():
    r = comparar(IND, PARES, 1).set_index("indicador")
    fila = r.loc["retencion"]
    assert (fila.anio, fila.institucion, fila.mediana_pares, fila.diferencia, fila.n_pares) == (
        2025,
        80,
        80,
        0,
        2,
    )
    fila = r.loc["estudiantes_por_jce"]
    assert (fila.anio, fila.institucion, fila.mediana_pares, fila.minimo, fila.maximo) == (
        2026,
        20,
        12,
        10,
        14,
    )
    assert r.loc["titulados_por_100", "diferencia"] == -4


def test_compare_keeps_missing_own_value():
    r = comparar(IND.assign(retencion=IND.retencion.where(IND.codigo_ies != 1)), PARES, 1)
    fila = r.set_index("indicador").loc["retencion"]
    assert pd.isna(fila.institucion) and pd.isna(fila.diferencia) and fila.mediana_pares == 80


def test_series_puts_institution_next_to_peer_median():
    r = serie_vs_pares(IND, PARES, 1, "estudiantes_por_jce")
    ultimo = r[r.anio == 2026].set_index("serie").valor
    assert ultimo.to_dict() == {"Institución": 20, "Mediana de sus pares": 12}


@pytest.mark.skipif(bool(faltantes(TABLAS_PARES)), reason="outputs/ not published")
@pytest.mark.parametrize("familia", ["Universidades", "Técnico-profesional"])
def test_page_renders_for_both_families(familia):
    c = tabla("conglomerados_ies")
    codigo = int(c[c.familia == familia].codigo_ies.iloc[0])
    at = AppTest.from_file(str(PAGINA), default_timeout=60)
    at.query_params["ies"] = str(codigo)
    at.run()
    assert not at.exception, at.exception
    assert at.selectbox[0].value == codigo


@pytest.mark.skipif(bool(faltantes(TABLAS_PARES)), reason="outputs/ not published")
def test_page_warns_when_the_linked_institution_has_no_peers():
    vigentes = tabla("instituciones").query("vigente").codigo_ies
    fuera = int(vigentes[~vigentes.isin(tabla("conglomerados_ies").codigo_ies)].iloc[0])
    at = AppTest.from_file(str(PAGINA), default_timeout=60)
    at.query_params["ies"] = str(fuera)
    at.run()
    assert not at.exception, at.exception
    assert any("no tiene pares" in w.value for w in at.warning)
