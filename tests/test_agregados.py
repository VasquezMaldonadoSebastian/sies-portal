import pandas as pd
import pytest

from sies_portal.analisis.agregados import con_grupos, matricula_por


def _matricula():
    return pd.DataFrame(
        {
            "anio": [2025, 2025, 2025, 2026],
            "codigo_de_institucion": [1, 2, 3, 1],
            "region": ["Maule", "Maule", "Biobío", "Maule"],
            "total_matricula": [10, 20, 5, 12],
            "total_matricula_mujeres": [6, 5, 5, pd.NA],
            "total_matricula_hombres": [4, 15, pd.NA, 12],
            "total_matricula_no_binarios_o_indefinidos": [pd.NA, pd.NA, pd.NA, pd.NA],
        }
    ).astype({c: "Int64" for c in ["total_matricula_mujeres", "total_matricula_hombres",
                                    "total_matricula_no_binarios_o_indefinidos"]})


def _grupos():
    return pd.DataFrame(
        {
            "codigo_ies": [1, 2, 3, 1, 2],
            "dimension": ["propiedad", "propiedad", "propiedad", "red", "red"],
            "grupo": ["Estatal", "Privada", "Privada", "G9", "Católicas"],
        }
    )


def test_matricula_por_sums_by_keys_and_derives_gender_gap():
    r = matricula_por(_matricula(), ["anio", "region"]).set_index(["anio", "region"])
    maule = r.loc[(2025, "Maule")]
    assert (maule.total, maule.mujeres, maule.hombres, maule.no_binarios) == (30, 11, 19, 0)
    assert maule.pct_mujeres == pytest.approx(11 / 30 * 100)
    assert maule.brecha_pp == pytest.approx((11 - 19) / 30 * 100)
    assert list(r.index) == [(2025, "Biobío"), (2025, "Maule"), (2026, "Maule")]


def test_matricula_por_leaves_gap_empty_without_gender_breakdown():
    m = _matricula()
    m.loc[:, ["total_matricula_mujeres", "total_matricula_hombres"]] = pd.NA
    r = matricula_por(m, ["anio"])
    assert r.pct_mujeres.isna().all() and r.brecha_pp.isna().all()
    assert r.total.tolist() == [35, 12]


def test_con_grupos_attaches_group_and_drops_institutions_outside_dimension():
    r = con_grupos(_matricula(), _grupos(), "red")
    pares = sorted(zip(r.codigo_de_institucion, r.grupo, strict=True))
    assert pares == [(1, "G9"), (1, "G9"), (2, "Católicas")]
    agg = matricula_por(con_grupos(_matricula(), _grupos(), "propiedad"), ["anio", "grupo"])
    assert agg.set_index(["anio", "grupo"]).total.to_dict() == {
        (2025, "Estatal"): 10, (2025, "Privada"): 25, (2026, "Estatal"): 12}


def test_con_grupos_rejects_unknown_dimension():
    with pytest.raises(ValueError, match="dimension"):
        con_grupos(_matricula(), _grupos(), "inexistente")
