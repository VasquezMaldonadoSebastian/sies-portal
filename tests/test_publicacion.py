import pandas as pd
import pytest

from sies_portal.pipeline import cli
from sies_portal.pipeline.publicacion import (
    SIN_INFORMACION,
    matricula_ies,
    personal_ies,
    retencion_ies,
    titulados_ies,
)


def _i(valores):
    return pd.array(valores, dtype="Int64")


def _matricula():
    return pd.DataFrame(
        {
            "anio": [2010, 2026, 2026, 2026],
            "codigo_de_institucion": [1, 1, 1, 2],
            "region": ["Maule"] * 4,
            "modalidad": [None, "Presencial", "Presencial", "No Presencial"],
            "nivel_global": ["Pregrado"] * 4,
            "area_del_conocimiento": ["Salud"] * 4,
            "nombre_carrera": ["A", "A", "B", "C"],
            "total_matricula": _i([5, 10, 20, 7]),
            "total_matricula_mujeres": _i([3, 6, pd.NA, 7]),
            "total_matricula_hombres": _i([2, 4, 20, pd.NA]),
            "total_matricula_no_binarios_o_indefinidos": _i([pd.NA] * 4),
            "total_matricula_primer_ano": _i([1, 2, 3, 4]),
            "total_matricula_mujeres_primer_ano": _i([1, 1, pd.NA, 4]),
            "total_matricula_hombres_primer_ano": _i([0, 1, 3, pd.NA]),
            "total_matricula_no_binarios_o_indefinidos_primer_ano": _i([pd.NA] * 4),
        }
    )


def test_matricula_ies_sums_programs_and_labels_missing_modality():
    r = matricula_ies(_matricula())
    assert "nombre_carrera" not in r.columns
    fila = r[(r.anio == 2026) & (r.codigo_de_institucion == 1)].iloc[0]
    assert (fila.total_matricula, fila.total_matricula_mujeres, fila.total_matricula_hombres) == (30, 6, 24)
    assert (fila.total_matricula_primer_ano, fila.total_matricula_hombres_primer_ano) == (5, 4)
    assert r.loc[r.anio == 2010, "modalidad"].tolist() == [SIN_INFORMACION]
    assert len(r) == 3 and r.total_matricula.sum() == 42


def test_titulados_ies_sums_by_institution_level_and_area():
    t = pd.DataFrame(
        {
            "anio": [2025, 2025],
            "codigo_de_institucion": [9, 9],
            "nivel_global": ["Pregrado"] * 2,
            "area_del_conocimiento": ["Salud"] * 2,
            "total_titulaciones": _i([10, 4]),
            "titulaciones_mujeres_por_programa": _i([7, pd.NA]),
            "titulaciones_hombres_por_programa": _i([3, 4]),
            "titulaciones_nb_e_indefinido_por_programa": _i([pd.NA, pd.NA]),
        }
    )
    r = titulados_ies(t)
    assert r[["total", "mujeres", "hombres", "no_binarios"]].iloc[0].tolist() == [14, 7, 7, 0]


def test_personal_ies_joins_headcount_and_fte():
    numero = pd.DataFrame(
        {
            "anio": [2026],
            "codigo_de_institucion": [9],
            "nombre_institucion": ["X"],
            "n_de_academicos_por_insitucion_total_general": _i([100]),
            "n_de_academicos_por_insitucion_total_mujeres": _i([40]),
            "n_de_academicos_por_insitucion_total_hombres": _i([60]),
            "n_de_academicos_por_nivel_de_formacion_doctor": _i([30]),
        }
    )
    jce = pd.DataFrame(
        {
            "anio": [2026],
            "codigo_de_institucion": [9],
            "n_de_jce_por_institucion_total_general": [55.5],
            "n_de_jce_por_nivel_de_formacion_doctor": [20.25],
        }
    )
    r = personal_ies(numero, jce).iloc[0]
    assert (r.academicos, r.academicas, r.academicos_hombres, r.doctores) == (100, 40, 60, 30)
    assert (r.jce, r.jce_doctores) == (55.5, 20.25)


def test_retencion_ies_renames_code_and_keeps_rate():
    r = retencion_ies(
        pd.DataFrame(
            {
                "tipo_institucion": ["CFT"],
                "alcance": ["total"],
                "codigo_de_institucion": [5],
                "nombre_institucion": ["Y"],
                "cohorte": [2025],
                "tasa_retencion": [0.7],
            }
        )
    )
    assert list(r.columns) == [
        "codigo_de_institucion",
        "tipo_institucion",
        "alcance",
        "cohorte",
        "tasa_retencion",
    ]


def test_procesar_tablero_writes_curated_outputs(tmp_path, capsys, monkeypatch):
    interim = tmp_path / "datos" / "interim"
    interim.mkdir(parents=True)
    _matricula().to_parquet(interim / "matricula.parquet")
    monkeypatch.setattr(cli, "titulados_ies", lambda t: pd.DataFrame({"x": [1]}))
    monkeypatch.setattr(cli, "personal_ies", lambda n, j: pd.DataFrame({"x": [2]}))
    monkeypatch.setattr(cli, "retencion_ies", lambda r: pd.DataFrame({"x": [3]}))
    for f in ["titulados", "personal_academico_numero", "personal_academico_jce", "retencion"]:
        pd.DataFrame({"x": [0]}).to_parquet(interim / f"{f}.parquet")
    salidas = tmp_path / "salidas"
    assert (
        cli.main(["procesar", "tablero", "--datos", str(tmp_path / "datos"), "--salidas", str(salidas)]) == 0
    )
    escritos = sorted(p.name for p in salidas.glob("*.parquet"))
    assert escritos == [
        "matricula_ies.parquet",
        "personal_ies.parquet",
        "retencion_ies.parquet",
        "titulados_ies.parquet",
    ]
    assert pd.read_parquet(salidas / "matricula_ies.parquet").total_matricula.sum() == 42
    assert "matricula_ies: 3 filas" in capsys.readouterr().out


def test_procesar_tablero_requires_interim_bases(tmp_path):
    with pytest.raises(FileNotFoundError):
        cli.main(["procesar", "tablero", "--datos", str(tmp_path), "--salidas", str(tmp_path / "s")])
