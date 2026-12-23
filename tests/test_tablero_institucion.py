"""The chosen institution travels between pages through ?ies= and the session."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from sies_portal.tablero import datos
from sies_portal.tablero.institucion import UCT, resolver

PAGINAS = Path(__file__).resolve().parents[1] / "src" / "sies_portal" / "tablero" / "paginas"
publicado = pytest.mark.skipif(bool(datos.faltantes(datos.TABLAS_PARES)), reason="outputs/ not published")


def abrir(pagina, ies=None, sesion=None):
    at = AppTest.from_file(str(PAGINAS / f"{pagina}.py"), default_timeout=60)
    if ies is not None:
        at.query_params["ies"] = str(ies)
    if sesion is not None:
        at.session_state["ies_activa"] = sesion
    at.run()
    assert not at.exception, at.exception
    return at


@pytest.mark.parametrize(
    ("pedido", "guardada", "esperado"),
    [
        (None, None, (UCT, None)),
        (None, 7, (7, None)),
        ("8", 7, (8, None)),
        ("999", 7, (None, "999")),
        ("abc", None, (None, "abc")),
    ],
)
def test_url_wins_then_session_then_uct(pedido, guardada, esperado):
    assert resolver(pedido, guardada, {UCT, 7, 8}) == esperado


def test_resolver_without_uct_takes_the_first_available():
    assert resolver(None, None, {5, 3}) == (3, None)


@publicado
@pytest.mark.parametrize("pagina", ["ficha", "pares"])
def test_page_starts_at_uct_remembers_session_and_writes_url(pagina):
    at = abrir(pagina)
    assert at.selectbox[0].value == UCT
    at.selectbox[0].set_value(86).run()
    assert not at.exception
    assert at.query_params["ies"] == "86" and at.session_state["ies_activa"] == 86
    assert abrir(pagina, sesion=86).selectbox[0].value == 86


@publicado
@pytest.mark.parametrize("pagina", ["ficha", "pares"])
@pytest.mark.parametrize("malo", ["99999", "abc"])
def test_unknown_institution_shows_no_figures(pagina, malo):
    at = abrir(pagina, ies=malo)
    assert any(malo in w.value for w in at.warning)
    assert at.selectbox[0].value is None and not at.dataframe and not at.metric
    at.selectbox[0].set_value(UCT).run()
    assert at.query_params["ies"] == str(UCT) and at.dataframe


@publicado
def test_pares_without_peers_shows_no_other_institution():
    vigentes = datos.tabla("instituciones").query("vigente").codigo_ies
    fuera = int(vigentes[~vigentes.isin(datos.tabla("conglomerados_ies").codigo_ies)].iloc[0])
    at = abrir("pares", ies=fuera)
    assert at.selectbox[0].value == fuera and not at.dataframe


@publicado
def test_comparador_starts_with_the_institution_and_two_peers():
    at = abrir("comparador", ies=UCT)
    pares = datos.tabla("pares_ies").query("codigo_ies == @UCT").sort_values("orden").codigo_par.tolist()
    elegidas = next(m for m in at.multiselect if m.label.startswith("Instituciones"))
    assert elegidas.value == [UCT, *pares[:2]]
    elegidas.set_value([UCT, 86]).run()
    assert next(m for m in at.multiselect if m.label.startswith("Instituciones")).value == [UCT, 86]
    at.button(key="cargar_pares").click().run()
    assert next(m for m in at.multiselect if m.label.startswith("Instituciones")).value == [UCT, *pares[:7]]


def test_missing_peer_tables_do_not_block_the_dashboard(tmp_path, monkeypatch):
    monkeypatch.setattr(datos, "OUTPUTS", tmp_path)
    for t in datos.TABLAS:
        (tmp_path / f"{t}.parquet").touch()
    assert datos.faltantes() == []
    assert datos.faltantes(datos.TABLAS_PARES) == datos.TABLAS_PARES
