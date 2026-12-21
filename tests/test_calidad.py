from pathlib import Path

import pandas as pd
import pytest

from sies_portal.analisis import calidad as c

SEXO = ("total", "m", "h", "nb")


def _sexo(filas):
    return pd.DataFrame(filas, columns=["anio", *SEXO]).astype({k: "Int64" for k in SEXO})


def test_faltantes_reporta_solo_parciales():
    df = pd.DataFrame({"anio": [2020] * 4, "a": [1, None, 3, 4], "b": [None] * 4, "c": [1, 2, 3, 4]})
    out = c.chequear_faltantes(df, "x", ["a", "b", "c"])
    assert list(out["chequeo"]) == ["faltantes"] and out.loc[0, "filas_afectadas"] == 1
    assert "25.0%" in out.loc[0, "detalle"] and out.loc[0, "anio"] == 2020


def test_suma_sexo_y_sin_desglose_distintos():
    df = _sexo(
        [
            (2020, 10, 5, 5, None),
            (2020, 10, 5, 4, 0),
            (2020, 7, None, None, None),
            (2020, 0, None, None, None),
        ]
    )
    out = c.chequear_suma_sexo(df, "x", *SEXO)
    por = out.set_index("chequeo")["filas_afectadas"].to_dict()
    assert por == {"suma_sexo": 1, "sexo_sin_desglose": 1}


def test_suma_sexo_cuadrada_no_emite():
    assert c.chequear_suma_sexo(_sexo([(2020, 10, 5, 4, 1)]), "x", *SEXO).empty


def test_suma_desglose_con_tolerancia():
    df = pd.DataFrame({"anio": [2011, 2011], "tot": [10.0, 10.0], "p1": [4.0, 4.0], "p2": [5.6, 5.0]})
    assert (
        c.chequear_suma_desglose(df, "x", "suma_edad", "tot", ["p1", "p2"], 0.5).loc[0, "filas_afectadas"]
        == 1
    )
    assert (
        c.chequear_suma_desglose(df, "x", "suma_edad", "tot", ["p1", "p2"], 0.0).loc[0, "filas_afectadas"]
        == 2
    )


def test_quiebre_serie_total_e_instituciones():
    df = pd.DataFrame(
        {"anio": [1, 1, 2, 2, 2], "codigo_de_institucion": [1, 2, 1, 3, 4], "t": [100, 100, 10, 10, 10]}
    )
    out = c.chequear_quiebre_serie(df, "x", "t")
    q = out[out["chequeo"] == "quiebre_serie"].iloc[0]
    assert q["anio"] == 2 and "-85.0%" in q["detalle"]
    i = out[out["chequeo"] == "quiebre_instituciones"]
    assert sorted(i["filas_afectadas"]) == [1, 2]
    assert any("3, 4" in d for d in i["detalle"]) and any("2" in d for d in i["detalle"])


def test_quiebre_serie_estable_no_emite():
    df = pd.DataFrame({"anio": [1, 2], "codigo_de_institucion": [1, 1], "t": [100, 110]})
    assert c.chequear_quiebre_serie(df, "x", "t").empty


def test_salto_ies_umbral_y_minimo():
    df = pd.DataFrame(
        {
            "anio": [1, 2] * 3,
            "codigo_de_institucion": [1, 1, 2, 2, 3, 3],
            "total_matricula": [1000, 400, 1000, 1200, 100, 500],  # 1 falls 60%, 2 stable, 3 too small before
        }
    )
    out = c.chequear_salto_ies(df)
    assert len(out) == 1 and out.loc[0, "filas_afectadas"] == 1 and out.loc[0, "anio"] == 2
    assert out.loc[0, "detalle"].endswith("1: 1,000 -> 400")


def test_retencion_cobertura_cuenta_instituciones():
    df = pd.DataFrame(
        {
            "cohorte": [2020, 2020, 2020, 2021],
            "tipo_institucion": ["U", "U", "CFT", "U"],
            "codigo_de_institucion": [1, 2, 3, 1],
            "tasa_retencion": [None, None, 0.8, 0.7],
        }
    )
    out = c.chequear_retencion_cobertura(df)
    assert len(out) == 1 and out.loc[0, "filas_afectadas"] == 2 and out.loc[0, "anio"] == 2020


def test_auditar_omite_bases_ausentes_y_forma_de_tabla(tmp_path):
    vacio = c.auditar(tmp_path)
    assert list(vacio.columns) == c.COLUMNAS and vacio.empty
    pd.DataFrame(
        {"cohorte": [2020], "tipo_institucion": ["U"], "codigo_de_institucion": [1], "tasa_retencion": [None]}
    ).astype({"codigo_de_institucion": "Int64"}).to_parquet(tmp_path / "retencion.parquet")
    out = c.auditar(tmp_path)
    assert "retencion_cobertura" in set(out["chequeo"])
    assert str(out["anio"].dtype) == "Int64" and str(out["filas_afectadas"].dtype) == "Int64"


@pytest.mark.lento
def test_auditar_datos_reales_reproduce_conocidos():
    interim = Path("data/interim")
    if not (interim / "personal_academico_jce.parquet").is_file():
        pytest.skip("data/interim no existe")
    out = c.auditar(interim)
    jce = out[out["base"] == "personal_academico_jce"]
    reg = jce[jce["chequeo"] == "suma_region"]
    assert reg.set_index("anio")["filas_afectadas"].to_dict() == {2011: 5}
    assert jce[jce["chequeo"] == "suma_edad"]["filas_afectadas"].sum() == 181
