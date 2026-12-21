from pathlib import Path

import pandas as pd
import pytest

from sies_portal.tablero import comparador_datos as cd

SEXO = ["total_matricula", "total_matricula_mujeres", "total_matricula_hombres"]


def _mat(filas):
    """filas: (anio, codigo, region, modalidad, total, mujeres, hombres, primer_anio)."""
    d = pd.DataFrame(
        filas,
        columns=["anio", "codigo_de_institucion", "region", "modalidad", *SEXO, "total_matricula_primer_ano"],
    )
    d["total_matricula_no_binarios_o_indefinidos"] = 0
    d["nivel_global"] = "Pregrado"
    return d


MAT = _mat(
    [
        (2020, 1, "Biobío", "Presencial", 100, 60, 40, 30),
        (2020, 2, "Biobío", "Presencial", 50, 10, 40, 20),
        (2021, 1, "Biobío", "Presencial", 120, 72, 48, 35),
        (2021, 2, "Maule", "Presencial", 60, 20, 40, 25),
        (2021, 2, "Maule", "No Presencial", 40, 20, 20, 10),
    ]
)
GRUPOS = pd.DataFrame(
    {"codigo_ies": [1, 2, 1], "dimension": ["red", "red", "red"], "grupo": ["G9", "G9", "Católicas"]}
)


def test_unidades_grupo_suma_de_sus_miembros():
    unidades = cd.pertenencia_grupos(GRUPOS, "red")
    serie = cd.serie_matricula(MAT, unidades)
    g9 = serie[(serie.unidad == "G9") & (serie.anio == 2020)].iloc[0]
    assert g9.matricula == 150 and g9.primer_anio == 50
    # an institution in two groups of one dimension counts fully in each
    cat = serie[(serie.unidad == "Católicas") & (serie.anio == 2020)].iloc[0]
    assert cat.matricula == 100


def test_pct_mujeres_y_brecha():
    serie = cd.serie_matricula(MAT, pd.DataFrame({"codigo_ies": [1], "unidad": ["A"]}))
    fila = serie[serie.anio == 2020].iloc[0]
    assert fila.pct_mujeres == pytest.approx(60.0)
    assert fila.brecha_pp == pytest.approx(20.0)


def test_indice_base_100_parte_en_100():
    serie = cd.serie_matricula(MAT, cd.pertenencia_grupos(GRUPOS, "red"))
    for _, g in serie.groupby("unidad"):
        assert g.sort_values("anio").indice.iloc[0] == pytest.approx(100.0)
    g9 = serie[serie.unidad == "G9"].set_index("anio")
    assert g9.loc[2021, "indice"] == pytest.approx(g9.loc[2021, "matricula"] / 150 * 100)


def test_regiones_usa_la_region_de_la_sede():
    serie = cd.serie_matricula_regiones(MAT)
    assert serie[(serie.unidad == "Maule") & (serie.anio == 2021)].matricula.iloc[0] == 100
    assert set(serie.unidad) == {"Biobío", "Maule"}


def test_titulados_y_retencion_por_unidad():
    unidades = cd.pertenencia_grupos(GRUPOS, "red")
    tit = pd.DataFrame(
        {
            "anio": [2020, 2020],
            "codigo_de_institucion": [1, 2],
            "nivel_global": ["Pregrado", "Pregrado"],
            "total": [10, 5],
        }
    )
    t = cd.serie_titulados(tit, unidades, nivel="Pregrado")
    assert t[t.unidad == "G9"].titulados.iloc[0] == 15
    ret = pd.DataFrame(
        {
            "codigo_de_institucion": [1, 2, 2],
            "alcance": ["total", "total", "carreras técnicas"],
            "cohorte": [2020, 2020, 2020],
            "tasa_retencion": [0.8, 0.6, 0.1],
        }
    )
    r = cd.serie_retencion(ret, unidades)
    assert r[r.unidad == "G9"].retencion.iloc[0] == pytest.approx(70.0)  # unweighted mean, in %


def test_tabla_ultimo_anio_une_indicadores():
    unidades = cd.pertenencia_grupos(GRUPOS, "red")
    serie = cd.serie_matricula(MAT, unidades)
    tit = pd.DataFrame(
        {"anio": [2021], "codigo_de_institucion": [1], "nivel_global": ["Pregrado"], "total": [7]}
    )
    todo = cd.unir_indicadores(serie, cd.serie_titulados(tit, unidades, nivel="Pregrado"), None)
    ultimo = cd.ultimo_anio(todo)
    assert set(ultimo.anio) == {2021}
    assert "titulados" in ultimo.columns


_APP = Path(__file__).resolve().parents[1] / "src/sies_portal/tablero/paginas/comparador.py"


def _faltan_datos():
    from sies_portal.tablero.datos import faltantes

    return bool(faltantes())


@pytest.mark.skipif(_faltan_datos(), reason="outputs/ not published")
@pytest.mark.parametrize("modo", ["Instituciones", "Grupos", "Regiones"])
def test_pagina_modo_sin_excepciones(modo):
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(_APP), default_timeout=60).run()
    assert not at.exception
    at.session_state["modo"] = modo
    at.run()
    assert not at.exception
    assert len(at.dataframe) >= 1


def test_tabla_ultimo_usa_el_ultimo_anio_de_cada_indicador():
    todo = pd.DataFrame(
        {
            "unidad": ["A", "A", "B", "B"],
            "anio": [2020, 2021, 2020, 2021],
            "matricula": [1, 2, 3, 4],
            "retencion": [50.0, None, 60.0, None],
        }
    )
    t, anios = cd.tabla_ultimo(todo)
    assert anios == {"matricula": 2021, "retencion": 2020}
    assert t.set_index("unidad").loc["B", "matricula"] == 4
    assert t.set_index("unidad").loc["B", "retencion"] == 60.0
