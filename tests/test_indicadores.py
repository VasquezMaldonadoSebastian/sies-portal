import pandas as pd
import pytest

from sies_portal.analisis.indicadores import indicadores_ies
from sies_portal.pipeline import cli
from sies_portal.tablero.ficha_datos import pct_mujeres_esperado


def matricula(filas):
    """Rows: (year, code, modality, level, area, women, men)."""
    cols = ["anio", "codigo_de_institucion", "modalidad", "nivel_global", "area_del_conocimiento"]
    df = pd.DataFrame(filas, columns=[*cols, "total_matricula_mujeres", "total_matricula_hombres"])
    df["total_matricula"] = df.total_matricula_mujeres + df.total_matricula_hombres
    df["total_matricula_no_binarios_o_indefinidos"] = 0
    return df


MATRICULA = matricula(
    [
        (2010, 1, "Sin información", "Pregrado", "Salud", 60, 40),
        (2012, 1, "Presencial", "Pregrado", "Salud", 60, 40),
        (2025, 1, "Presencial", "Pregrado", "Salud", 100, 50),
        (2025, 1, "No Presencial", "Pregrado", "Tecnología", 10, 40),
        (2025, 1, "Semipresencial", "Posgrado", "Salud", 30, 20),
        (2025, 2, "Presencial", "Pregrado", "Tecnología", 0, 100),
    ]
)
TITULADOS = pd.DataFrame(
    {
        "anio": [2025, 2025],
        "codigo_de_institucion": [1, 1],
        "nivel_global": ["Pregrado", "Posgrado"],
        "area_del_conocimiento": ["Salud", "Salud"],
        "total": [30, 99],
    }
)
PERSONAL = pd.DataFrame(
    {
        "anio": [2012, 2025, 2025],
        "codigo_de_institucion": [1, 1, 2],
        "jce": [10.0, 12.5, 0.0],
        "jce_doctores": [5.0, 5.0, 0.0],
    }
)
RETENCION = pd.DataFrame(
    {
        "codigo_de_institucion": [1, 1],
        "alcance": ["total", "carreras técnicas"],
        "cohorte": [2025, 2025],
        "tasa_retencion": [0.8, 0.1],
    }
)


@pytest.fixture
def tabla():
    return indicadores_ies(MATRICULA, TITULADOS, PERSONAL, RETENCION).set_index(["codigo_ies", "anio"])


def test_one_row_per_institution_and_year(tabla):
    assert tabla.index.is_unique and len(tabla) == 4
    assert tabla.loc[(1, 2025), "matricula"] == 250


def test_retention_uses_total_scope_as_percentage(tabla):
    assert tabla.loc[(1, 2025), "retencion"] == pytest.approx(80)
    assert pd.isna(tabla.loc[(2, 2025), "retencion"])


def test_degrees_ratio_uses_pregrado_on_both_sides(tabla):
    assert tabla.loc[(1, 2025), "titulados_por_100"] == pytest.approx(30 / 200 * 100)
    assert pd.isna(tabla.loc[(2, 2025), "titulados_por_100"])


def test_jce_indicators_start_in_2013_and_ignore_zero_jce(tabla):
    assert tabla.loc[(1, 2025), "estudiantes_por_jce"] == pytest.approx(20)
    assert tabla.loc[(1, 2025), "pct_jce_doctores"] == pytest.approx(40)
    for fila in [(1, 2012), (2, 2025)]:
        assert tabla.loc[fila, ["estudiantes_por_jce", "pct_jce_doctores"]].isna().all()


def test_profile_shares_and_unknown_modality(tabla):
    assert tabla.loc[(1, 2025), "pct_no_presencial"] == pytest.approx(100 / 250 * 100)
    assert tabla.loc[(1, 2025), "pct_posgrado"] == pytest.approx(20)
    assert tabla.loc[(1, 2012), "pct_no_presencial"] == 0
    assert pd.isna(tabla.loc[(1, 2010), "pct_no_presencial"])


def test_gender_gap_against_area_mix_matches_the_profile_page(tabla):
    ficha = pct_mujeres_esperado(MATRICULA, 1, 2025)
    assert tabla.loc[(1, 2025), "pct_mujeres"] == pytest.approx(ficha["actual"])
    assert tabla.loc[(1, 2025), "mujeres_vs_esperado_pp"] == pytest.approx(
        ficha["actual"] - ficha["esperado"]
    )


def test_cli_rejects_datos_because_it_reads_outputs(tmp_path, capsys):
    with pytest.raises(SystemExit) as e:
        cli.main(["procesar", "indicadores", "--datos", str(tmp_path)])
    assert e.value.code == 2
    assert "--datos no aplica a indicadores" in capsys.readouterr().err
