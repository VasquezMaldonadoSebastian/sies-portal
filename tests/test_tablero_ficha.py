"""Ficha: pure computations on tiny synthetic frames, plus an AppTest smoke test."""

from pathlib import Path

import pandas as pd
import pytest

from sies_portal.tablero import ficha_datos as fd


def _mat(filas):
    columnas = [
        "anio",
        "codigo_de_institucion",
        "region",
        "modalidad",
        "nivel_global",
        "area_del_conocimiento",
    ]
    numeros = ["total_matricula", "total_matricula_mujeres", "total_matricula_hombres"]
    df = pd.DataFrame(filas, columns=columnas + numeros)
    df["total_matricula_no_binarios_o_indefinidos"] = 0
    df["total_matricula_primer_ano"] = df["total_matricula"] // 2
    df["total_matricula_mujeres_primer_ano"] = 0
    df["total_matricula_hombres_primer_ano"] = 0
    df["total_matricula_no_binarios_o_indefinidos_primer_ano"] = 0
    return df


MAT = _mat(
    [
        # institution 1 (all women in Salud, all men in Tecnologia); institution 2 balances the nation
        (2025, 1, "A", "Presencial", "Pregrado", "Salud", 100, 100, 0),
        (2025, 1, "B", "Presencial", "Pregrado", "Tecnologia", 100, 0, 100),
        (2025, 2, "A", "Presencial", "Pregrado", "Salud", 100, 50, 50),
        (2025, 2, "A", "Presencial", "Pregrado", "Tecnologia", 300, 50, 250),
        (2025, 1, "A", "Presencial", "Posgrado", "Salud", 999, 999, 0),
    ]
)


def test_pct_mujeres_esperado_uses_national_share_of_each_area():
    resultado = fd.pct_mujeres_esperado(MAT, codigo=1, anio=2025)
    # national pregrado: Salud 150/200 = 75 %, Tecnologia 50/400 = 12.5 %
    assert resultado["actual"] == pytest.approx(50.0)
    assert resultado["esperado"] == pytest.approx((100 * 75 + 100 * 12.5) / 200)
    por_area = resultado["por_area"].set_index("area_del_conocimiento")
    assert por_area.loc["Salud", "pct_mujeres"] == pytest.approx(100.0)
    assert por_area.loc["Salud", "pct_mujeres_nacional"] == pytest.approx(75.0)
    assert por_area.loc["Tecnologia", "matricula"] == 100


def test_pct_mujeres_esperado_without_pregrado_returns_none():
    assert fd.pct_mujeres_esperado(MAT, codigo=99, anio=2025) is None


def test_serie_matricula_por_modalidad_sums_regions():
    serie = fd.matricula_por_modalidad(MAT, codigo=1)
    fila = serie[(serie.anio == 2025) & (serie.modalidad == "Presencial")]
    assert fila["total"].iloc[0] == 100 + 100 + 999


def test_matricula_por_region_latest_year_sorted_desc():
    reg = fd.matricula_por_region(MAT, codigo=1, anio=2025)
    assert list(reg["region"]) == ["A", "B"]
    assert list(reg["total"]) == [1099, 100]


PERSONAL = pd.DataFrame(
    {
        "anio": [2012, 2013, 2014],
        "codigo_de_institucion": [1, 1, 1],
        "academicos": [10, 10, 20],
        "academicas": [5, 5, 10],
        "academicos_hombres": [5, 5, 10],
        "doctores": [1, 2, 4],
        "jce": [5.0, 5.0, 10.0],
        "jce_doctores": [1.0, 1.0, 2.0],
    }
)


def test_estudiantes_por_jce_starts_in_2013():
    mat = _mat([(a, 1, "A", "Presencial", "Pregrado", "Salud", 100, 50, 50) for a in (2012, 2013, 2014)])
    serie = fd.estudiantes_por_jce(mat, PERSONAL, codigo=1)
    assert list(serie["anio"]) == [2013, 2014]
    assert list(serie["estudiantes_por_jce"]) == [20.0, 10.0]


def test_estudiantes_por_jce_empty_without_staff():
    assert fd.estudiantes_por_jce(MAT, PERSONAL.iloc[0:0], codigo=1).empty


RET = pd.DataFrame(
    {
        "codigo_de_institucion": [1, 2, 3, 1, 2, 3, 1],
        "tipo_institucion": ["CFT", "CFT", "IP", "CFT", "CFT", "IP", "CFT"],
        "alcance": ["total"] * 6 + ["carreras técnicas"],
        "cohorte": [2024, 2024, 2024, 2025, 2025, 2025, 2025],
        "tasa_retencion": [0.8, 0.6, 0.9, 0.7, float("nan"), 0.9, 0.1],
    }
)


def test_retencion_vs_tipo_unweighted_mean_ignoring_nan_and_other_alcances():
    r = fd.retencion_vs_tipo(RET, codigo=1)
    assert list(r["cohorte"]) == [2024, 2025]
    assert list(r["institucion"]) == [0.8, 0.7]
    assert list(r["promedio_tipo"]) == pytest.approx([0.7, 0.7])
    assert fd.retencion_vs_tipo(RET, codigo=77).empty


def test_pertenencias_groups_by_dimension():
    grupos = pd.DataFrame(
        {
            "codigo_ies": [1, 1, 1, 2],
            "dimension": ["cruch", "red", "red", "cruch"],
            "grupo": ["CRUCH", "G9", "Católicas", "X"],
        }
    )
    assert fd.pertenencias(grupos, 1) == {"cruch": ["CRUCH"], "red": ["G9", "Católicas"]}
    assert fd.pertenencias(grupos, 5) == {}


def test_resumen_kpis_latest_year_and_deltas():
    mat = _mat(
        [
            (2024, 1, "A", "Presencial", "Pregrado", "Salud", 100, 40, 60),
            (2025, 1, "A", "Presencial", "Pregrado", "Salud", 110, 55, 55),
        ]
    )
    tit = pd.DataFrame(
        {
            "anio": [2025, 2025],
            "codigo_de_institucion": [1, 1],
            "nivel_global": ["Pregrado", "Posgrado"],
            "area_del_conocimiento": ["Salud"] * 2,
            "total": [7, 3],
            "mujeres": [4, 1],
            "hombres": [3, 2],
            "no_binarios": [0, 0],
        }
    )
    r = fd.resumen(mat, tit, PERSONAL, RET, codigo=1)
    assert r["anio"] == 2025
    assert r["matricula"] == 110
    assert r["matricula_var_pct"] == pytest.approx(10.0)
    assert r["primer_anio"] == 55
    assert r["pct_mujeres"] == pytest.approx(50.0)
    assert r["pct_mujeres_delta_pp"] == pytest.approx(10.0)
    assert r["titulados"] == 10
    assert r["retencion"] == pytest.approx(0.7)
    # staff has no 2025 row: latest available staff year is reported, not invented
    assert r["personal"]["anio"] == 2014
    assert r["personal"]["pct_doctores"] == pytest.approx(20.0)


def test_resumen_handles_missing_bases():
    r = fd.resumen(
        MAT,
        pd.DataFrame(columns=["anio", "codigo_de_institucion", "nivel_global", "total"]),
        PERSONAL.iloc[0:0],
        RET.iloc[0:0],
        codigo=1,
    )
    assert r["titulados"] is None and r["personal"] is None and r["retencion"] is None


@pytest.mark.parametrize("codigo", [None, "cft"])
def test_app_smoke(codigo):
    from streamlit.testing.v1 import AppTest

    from sies_portal.tablero import datos

    if datos.faltantes():
        pytest.skip("outputs/ tables not published")
    ruta = Path(__file__).resolve().parents[1] / "src/sies_portal/tablero/paginas/ficha.py"
    at = AppTest.from_file(str(ruta), default_timeout=60)
    if codigo == "cft":
        inst = datos.tabla("instituciones")
        cft = inst[(inst["tipo"].str.startswith("Centros")) & inst["vigente"]]
        at.query_params["ies"] = str(int(cft["codigo_ies"].iloc[0]))
    at.run()
    assert not at.exception
