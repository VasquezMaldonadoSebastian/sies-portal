"""Forecast of first-year enrolment: series, models, backtest without leakage, intervals."""

import numpy as np
import pandas as pd
import pytest

from sies_portal.analisis import pronostico as pr
from sies_portal.pipeline import cli
from sies_portal.tablero.datos import TABLAS_PRONOSTICO, faltantes

GRUPOS = pd.DataFrame(
    [
        ("tipo", "Universidad", 1),
        ("tipo", "Universidad", 2),
        ("tipo", "IP", 100),
        ("tipo", "CFT", 430),
        ("cruch", "CRUCH", 1),
        ("cruch", "No CRUCH", 2),
    ],
    columns=["dimension", "grupo", "codigo_ies"],
)


def _fila(anio, codigo, modalidad, valor, nivel="Pregrado"):
    return {
        "anio": anio,
        "codigo_de_institucion": codigo,
        "modalidad": modalidad,
        "nivel_global": nivel,
        "total_matricula_primer_ano": valor,
    }


def _matricula(anios=range(2011, 2027)):
    filas = []
    for a in anios:
        t = a - 2011
        filas += [
            _fila(a, 1, "Presencial", 1000 + 20 * t),
            _fila(a, 2, "Presencial", 800 - 10 * t),
            _fila(a, 2, "No Presencial", 50 + 10 * t),
            _fila(a, 1, "Semipresencial", 5),
            _fila(a, 100, "Presencial", 2000 if a < 2026 else 3000),
            _fila(a, 100, "No Presencial", round(300 * 1.1**t)),
            _fila(a, 1, "Presencial", 9999, nivel="Posgrado"),
        ]
        if a < 2026:
            filas.append(_fila(a, 430, "Presencial", 1000))
    return pd.DataFrame(filas)


@pytest.fixture(scope="module")
def panel():
    return pr.panel_objetivo(_matricula(), GRUPOS)


@pytest.fixture(scope="module")
def bt(panel):
    return pr.backtest(panel, desde=2017)


def test_series_are_undergraduate_first_year_by_group_and_modality(panel):
    s = pr.series(panel)
    assert list(s.columns) == list(pr.SERIES)
    assert s.loc[2011, "Universidades CRUCH, presencial"] == 1000
    assert s.loc[2011, "Universidades, a distancia"] == 55  # both university groups, semipresencial included
    assert s.index.min() == 2011


def test_years_without_modality_are_left_out():
    m = pd.concat([_matricula(), pd.DataFrame([_fila(2010, 1, "Sin información", 900)])])
    assert pr.series(pr.panel_objetivo(m, GRUPOS)).index.min() == 2011


def test_a_transfer_between_institutions_is_not_a_change_in_demand(panel):
    # CFT INACAP (430) moves into IP INACAP (100) in 2026: same series, same continuing institution.
    s = pr.series(panel)["Técnico-profesional, presencial"]
    assert s[2025] == s[2026] == 3000
    assert 430 not in set(panel["codigo"])


def test_simple_models_know_their_shapes():
    recta = np.array([100.0 * 1.1**i for i in range(10)])
    assert pr.ingenuo(recta, 3) == pytest.approx([recta[-1]] * 3)
    assert pr.deriva(recta, 2) == pytest.approx([recta[-1] * 1.1, recta[-1] * 1.21])
    amortiguado = pr.tendencia_amortiguada(recta, 3)
    assert recta[-1] < amortiguado[0] < amortiguado[1] < amortiguado[2]


@pytest.mark.parametrize("modelo", list(pr.MODELOS))
def test_no_model_sees_beyond_its_origin(panel, modelo):
    """Changing the future must not change a forecast made before it."""
    alterado = panel.assign(valor=panel["valor"].where(panel["anio"] <= 2020, panel["valor"] * 7))
    antes, despues = (pr.pronosticar(p, 2020, modelo) for p in (panel, alterado))
    pd.testing.assert_frame_equal(antes, despues)
    assert list(antes.index) == [2021, 2022, 2023] and (antes >= 0).all().all()


def test_backtest_compares_every_model_on_the_same_cases(bt):
    casos = bt.groupby("modelo").apply(lambda d: frozenset(zip(d.origen, d.horizonte, d.serie, strict=True)))
    assert casos.nunique() == 1
    assert (bt["anio"] == bt["origen"] + bt["horizonte"]).all() and bt["anio"].max() == 2026
    una = bt[(bt.modelo == "ingenuo") & (bt.origen == 2020) & (bt.horizonte == 1)].set_index("serie")
    assert una.loc[pr.TOTAL, "real"] == una.drop(pr.TOTAL)["real"].sum()


def test_metrics_match_a_hand_calculation():
    bt = pd.DataFrame(
        {
            "modelo": "m",
            "horizonte": 1,
            "serie": ["a", "a", "b"],
            "origen": [1, 2, 1],
            "real": [100.0, 200.0, 50.0],
            "pronostico": [110.0, 180.0, 50.0],
        }
    )
    fila = pr.metricas(bt, ["modelo"]).iloc[0]
    assert fila["mae"] == pytest.approx(10) and fila["mape"] == pytest.approx(20 / 3)
    assert fila["wape"] == pytest.approx(30 / 350 * 100) and fila["casos"] == 3


def test_intervals_contain_the_point_and_never_narrow_with_the_horizon(panel, bt):
    futuro = pr.futuro(panel, bt, "deriva")
    assert sorted(futuro["anio"].unique()) == [2027, 2028, 2029]
    assert (futuro["inferior"] <= futuro["pronostico"]).all() and (
        futuro["pronostico"] <= futuro["superior"]
    ).all()
    ancho = (futuro["superior"] / futuro["inferior"]).groupby(futuro["serie"])
    assert ancho.apply(lambda s: s.is_monotonic_increasing).all()
    suma = futuro[futuro.serie != pr.TOTAL].groupby("anio")["pronostico"].sum()
    assert suma.to_numpy() == pytest.approx(futuro[futuro.serie == pr.TOTAL]["pronostico"].to_numpy())


def test_choice_follows_the_error_and_is_itself_tested_on_later_years(bt):
    elegido = pr.elegir(bt)
    por_modelo = pr.metricas(bt[bt.serie != pr.TOTAL], ["modelo"]).set_index("modelo")["wape"]
    assert elegido == por_modelo.idxmin()
    anidada = pr.eleccion_en_vivo(bt)
    # every pick uses only errors already known at its origin
    assert (anidada["ultimo_error_usado"] <= anidada["origen"]).all()


def test_cli_publishes_history_forecast_and_backtest(tmp_path, capsys):
    _matricula().to_parquet(tmp_path / "matricula_ies.parquet")
    GRUPOS.to_parquet(tmp_path / "grupos.parquet")
    assert cli.main(["procesar", "pronostico", "--salidas", str(tmp_path)]) == 0
    t = pd.read_parquet(tmp_path / "pronostico.parquet")
    assert len(t[t.tipo == "observado"]) == 6 * 16 and len(t[t.tipo == "pronostico"]) == 6 * 3
    assert set(pd.read_parquet(tmp_path / "pronostico_backtest.parquet")["modelo"]) == set(pr.MODELOS)
    assert "pronostico: 114 filas" in capsys.readouterr().out


def test_cli_rejects_datos_because_it_reads_outputs(tmp_path, capsys):
    with pytest.raises(SystemExit):
        cli.main(["procesar", "pronostico", "--datos", str(tmp_path)])
    assert "--datos no aplica a pronostico" in capsys.readouterr().err


@pytest.mark.skipif(bool(faltantes(TABLAS_PRONOSTICO)), reason="forecast tables not published")
def test_page_shows_range_and_admits_the_small_advantage():
    from pathlib import Path

    from streamlit.testing.v1 import AppTest

    pagina = Path(__file__).resolve().parents[1] / "src/sies_portal/tablero/paginas/pronostico.py"
    at = AppTest.from_file(str(pagina), default_timeout=60).run()
    assert not at.exception
    assert [m.label for m in at.metric] == [
        "Observado 2026",
        "Pronóstico 2027",
        "Pronóstico 2028",
        "Pronóstico 2029",
    ]
    assert all(m.delta.startswith("entre ") for m in at.metric[1:])
    assert at.metric[0].value == "371.067"
    assert any("La ventaja es pequeña" in m.value for m in at.markdown)
    at.selectbox[0].set_value(pr.TP_DISTANCIA).run()
    assert not at.exception and at.metric[0].value == "58.108"


def test_the_advantage_is_worded_from_the_numbers():
    assert pr.lectura_ventaja(7.1, 7.5) == "La ventaja es pequeña."
    assert pr.lectura_ventaja(4.0, 8.0) == "La ventaja es clara."
    assert pr.lectura_ventaja(8.0, 8.0).startswith("Ningún método")
