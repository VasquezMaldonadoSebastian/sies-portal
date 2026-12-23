import numpy as np
import pandas as pd
import pytest

from sies_portal.analisis.pares import (
    MIN_MATRICULA,
    N_PARES,
    anio_perfil,
    conglomerados,
    describir,
    matriz_perfil,
    pares_cercanos,
)
from sies_portal.pipeline import cli

ANIO = 2026


@pytest.fixture
def datos():
    """12 universities (6 big with doctors, 6 small), 12 IP/CFT (6 online, 6 on campus), 1 tiny one."""
    rng = np.random.default_rng(0)
    ind, mat, inst = [], [], []

    def agregar(codigo, tipo, total, online, doctores, area):
        ind.append(
            dict(
                codigo_ies=codigo,
                anio=ANIO,
                matricula=total,
                pct_no_presencial=online,
                pct_posgrado=5.0 + codigo % 2,
                pct_jce_doctores=doctores,
                retencion=50.0,
            )
        )
        mat.append(
            dict(anio=ANIO, codigo_de_institucion=codigo, area_del_conocimiento=area, total_matricula=total)
        )
        inst.append(dict(codigo_ies=codigo, tipo=tipo))

    for i in range(6):
        ruido = int(rng.integers(0, 50))
        agregar(1 + i, "Universidades", 20000 + ruido, 1.0 + i % 2 / 10, 60.0 + i, "Tecnología")
        agregar(11 + i, "Universidades", 1000 + ruido, 1.0 + i % 2 / 10, 10.0 + i, "Salud")
        agregar(21 + i, "Institutos Profesionales", 3000 + ruido, 95.0 + i % 2 / 10, 0.0, "Tecnología")
        agregar(31 + i, "Centros de Formación Técnica", 3000 + ruido, 1.0 + i % 2 / 10, 0.0, "Salud")
    agregar(99, "Centros de Formación Técnica", MIN_MATRICULA - 1, 0.0, 0.0, "Salud")
    return pd.DataFrame(ind), pd.DataFrame(mat), pd.DataFrame(inst)


@pytest.fixture
def matrices(datos):
    return matriz_perfil(*datos)


def test_families_split_universities_and_drop_tiny_institutions(matrices):
    assert set(matrices) == {"Universidades", "Técnico-profesional"}
    assert set(matrices["Universidades"].index) == {*range(1, 7), *range(11, 17)}
    assert set(matrices["Técnico-profesional"].index) == {*range(21, 27), *range(31, 37)}


def test_outcomes_do_not_change_the_profile(datos, matrices):
    ind, mat, inst = datos
    otra = matriz_perfil(ind.assign(retencion=np.arange(len(ind)) * 4.0), mat, inst)
    for familia, x in matrices.items():
        pd.testing.assert_frame_equal(x, otra[familia])


def test_area_mix_weighs_as_much_as_one_feature(matrices):
    x = matrices["Universidades"]
    areas = [c for c in x if c.startswith("area: ")]
    assert x[areas].var(ddof=0).sum() == pytest.approx(1)
    assert x.drop(columns=areas).var(ddof=0).tolist() == pytest.approx([1] * 4)


def test_clusters_recover_the_planted_groups(matrices):
    n = {"Universidades": 2, "Técnico-profesional": 2}
    r = conglomerados(matrices, n).set_index("codigo_ies")
    for miembros in [range(1, 7), range(11, 17), range(21, 27), range(31, 37)]:
        assert r.loc[list(miembros), ["familia", "conglomerado"]].drop_duplicates().shape[0] == 1
    # numbered from the largest institutions to the smallest
    assert r.loc[1, "conglomerado"] == 1 and r.loc[11, "conglomerado"] == 2
    assert (r["silueta"].dropna() > 0.4).all()


def test_clusters_are_deterministic(matrices):
    n = {"Universidades": 2, "Técnico-profesional": 2}
    pd.testing.assert_frame_equal(conglomerados(matrices, n), conglomerados(matrices, n))


def test_peers_are_the_nearest_of_the_same_family_without_self(matrices):
    r = pares_cercanos(matrices)
    assert (r["codigo_ies"] != r["codigo_par"]).all()
    assert (r.groupby("codigo_ies").size() == N_PARES).all()
    uno = r[r.codigo_ies == 1].sort_values("orden")
    assert set(uno.codigo_par.head(5)) == {2, 3, 4, 5, 6}
    assert set(uno.codigo_par) <= {*range(1, 7), *range(11, 17)}
    assert uno.orden.tolist() == list(range(1, N_PARES + 1)) and uno.distancia.is_monotonic_increasing


def test_description_names_the_most_distinctive_features():
    centro = pd.Series({"tamaño": 1.4, "no presencial": -0.2, "posgrado": 0.1, "doctorado": -0.9})
    assert describir(centro) == "mayor tamaño, menos doctorado"
    assert describir(pd.Series({"tamaño": 0.1, "no presencial": 0.2})) == "perfil intermedio"


def test_procesar_indicadores_publishes_three_tables(datos, tmp_path, monkeypatch, capsys):
    ind, mat, inst = datos
    monkeypatch.setattr(cli, "indicadores_ies", lambda **k: ind)
    mat.to_parquet(tmp_path / "matricula_ies.parquet")
    inst.to_parquet(tmp_path / "instituciones.parquet")
    for n in ["titulados_ies", "personal_ies", "retencion_ies"]:
        pd.DataFrame({"x": [0]}).to_parquet(tmp_path / f"{n}.parquet")
    assert cli.main(["procesar", "indicadores", "--salidas", str(tmp_path)]) == 0
    assert len(pd.read_parquet(tmp_path / "indicadores_ies.parquet")) == 25
    grupos = pd.read_parquet(tmp_path / "conglomerados_ies.parquet")
    assert len(grupos) == 24 and set(grupos.anio) == {ANIO}
    assert len(pd.read_parquet(tmp_path / "pares_ies.parquet")) == 24 * N_PARES
    assert "pares_ies: 192 filas" in capsys.readouterr().out


def test_profile_uses_the_latest_year_with_academic_staff(datos, matrices):
    """Enrollment may be published before academic staff; the profile must not break or go NaN."""
    ind, mat, inst = datos
    nuevo = ind.assign(anio=ANIO + 1, pct_jce_doctores=float("nan"), matricula=ind.matricula * 9)
    ampliado = pd.concat([ind, nuevo], ignore_index=True)
    mat2 = pd.concat([mat, mat.assign(anio=ANIO + 1)], ignore_index=True)
    assert anio_perfil(ampliado) == ANIO
    for familia, x in matriz_perfil(ampliado, mat2, inst).items():
        pd.testing.assert_frame_equal(x, matrices[familia])


def test_institution_without_known_type_is_left_out(datos):
    ind, mat, inst = datos
    r = matriz_perfil(ind, mat, inst[inst.codigo_ies != 21])
    assert all(21 not in x.index for x in r.values())
