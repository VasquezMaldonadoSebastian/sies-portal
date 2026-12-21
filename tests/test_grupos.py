from pathlib import Path

import pandas as pd
import pytest

from sies_portal.pipeline.cli import main
from sies_portal.pipeline.grupos import cargar_grupos_curados, tabla_grupos

RAIZ = Path(__file__).resolve().parents[1]


def _instituciones() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "codigo_ies": [70, 86, 13, 100, 260, 959],
            "tipo": ["Universidades"] * 3
            + ["Institutos Profesionales"]
            + ["Centros de Formación Técnica"] * 2,
            "clasificacion_2": [
                "Universidades CRUCH",
                "Universidades CRUCH",
                "Universidades Privadas",
                "Institutos Profesionales",
                "Centros de Formación Técnica",
                "Centros de Formación Técnica",
            ],
            "clasificacion_3": [
                "Universidades Estatales CRUCH",
                "Universidades Privadas CRUCH",
                "Universidades Privadas",
                "Institutos Profesionales",
                "Centros de Formación Técnica Estatales",
                "Centros de Formación Técnica Privados",
            ],
        }
    )


CURADOS = {"g9": ("G9", [86]), "catolicas": ("Católicas", [86])}


def _grupos_de(t: pd.DataFrame, codigo: int) -> dict[str, list[str]]:
    sub = t[t["codigo_ies"] == codigo]
    return {d: sorted(g["grupo"]) for d, g in sub.groupby("dimension")}


def test_grupos_desde_sies_y_curados():
    t = tabla_grupos(_instituciones(), CURADOS)

    assert list(t.columns) == ["codigo_ies", "dimension", "grupo"]
    assert _grupos_de(t, 70) == {"cruch": ["CRUCH"], "propiedad": ["Estatal"], "tipo": ["Universidad"]}
    assert _grupos_de(t, 86) == {
        "cruch": ["CRUCH"],
        "propiedad": ["Privada"],
        "red": ["Católicas", "G9"],
        "tipo": ["Universidad"],
    }
    assert _grupos_de(t, 13) == {"cruch": ["No CRUCH"], "propiedad": ["Privada"], "tipo": ["Universidad"]}
    assert _grupos_de(t, 100) == {"propiedad": ["Privada"], "tipo": ["IP"]}
    assert _grupos_de(t, 260) == {"propiedad": ["Estatal"], "tipo": ["CFT"]}
    assert _grupos_de(t, 959) == {"propiedad": ["Privada"], "tipo": ["CFT"]}
    assert not t.duplicated().any()


def test_codigo_curado_inexistente_se_rechaza():
    with pytest.raises(ValueError, match="999"):
        tabla_grupos(_instituciones(), {"g9": ("G9", [86, 999])})


def test_codigo_curado_que_no_es_universidad_se_rechaza():
    with pytest.raises(ValueError, match="100"):
        tabla_grupos(_instituciones(), {"g9": ("G9", [100])})


def test_catalogo_curado_del_repo():
    curados = cargar_grupos_curados(RAIZ / "config" / "grupos.toml")

    assert curados["g9"] == ("G9", [86, 87, 88, 89, 90, 91, 92, 93, 94])
    assert curados["catolicas"] == ("Católicas", [86, 89, 91, 92, 93, 94])


def test_cli_procesa_grupos(tmp_path, capsys):
    salidas = tmp_path / "outputs"
    salidas.mkdir()
    _instituciones().to_parquet(salidas / "instituciones.parquet", index=False)
    toml = tmp_path / "grupos.toml"
    toml.write_text('[g9]\nnombre = "G9"\ncodigos = [86]\n', encoding="utf-8")

    codigo = main(["procesar", "grupos", "--salidas", str(salidas), "--grupos", str(toml)])

    assert codigo == 0
    t = pd.read_parquet(salidas / "grupos.parquet")
    assert set(t.loc[t["dimension"] == "red", "grupo"]) == {"G9"}
    assert "6 instituciones" in capsys.readouterr().out


@pytest.mark.skipif(
    not (RAIZ / "outputs" / "instituciones.parquet").exists(), reason="sin tabla de instituciones"
)
def test_grupos_reales():
    inst = pd.read_parquet(RAIZ / "outputs" / "instituciones.parquet")
    t = tabla_grupos(inst, cargar_grupos_curados(RAIZ / "config" / "grupos.toml"))
    vig = t[t["codigo_ies"].isin(inst.loc[inst["vigente"], "codigo_ies"])]

    # Control 2026-12-21 (instituciones vigentes en 2026).
    tipos = vig[vig["dimension"] == "tipo"]["grupo"].value_counts().to_dict()
    assert tipos == {"Universidad": 53, "CFT": 36, "IP": 27}
    assert (vig[vig["dimension"] == "cruch"]["grupo"] == "CRUCH").sum() == 30
    assert (vig["grupo"] == "Estatal").sum() == 18 + 15
