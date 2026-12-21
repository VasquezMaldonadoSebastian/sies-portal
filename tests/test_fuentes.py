from pathlib import Path

import pytest

from sies_portal.pipeline.fuentes import Fuente, FuenteInvalida, cargar_fuentes

RAIZ = Path(__file__).resolve().parents[1]


def test_catalogo_del_repo_es_valido():
    fuentes = cargar_fuentes(RAIZ / "config" / "fuentes.toml")
    assert {"matricula", "oferta", "personal_academico"} <= set(fuentes)
    for clave, fuente in fuentes.items():
        assert isinstance(fuente, Fuente)
        assert fuente.clave == clave
        assert fuente.url.startswith("https://")
        assert fuente.anio_desde <= fuente.anio_hasta


def test_fuente_sin_url_se_rechaza(tmp_path):
    archivo = tmp_path / "fuentes.toml"
    archivo.write_text('[x]\nnombre = "X"\nformato = "zip"\nanios = [2010, 2020]\n', encoding="utf-8")
    with pytest.raises(FuenteInvalida, match="x.*url"):
        cargar_fuentes(archivo)


def test_rango_de_anios_invertido_se_rechaza(tmp_path):
    archivo = tmp_path / "fuentes.toml"
    archivo.write_text(
        '[x]\nnombre = "X"\nurl = "https://a/b.zip"\nformato = "zip"\nanios = [2020, 2010]\n',
        encoding="utf-8",
    )
    with pytest.raises(FuenteInvalida, match="anios"):
        cargar_fuentes(archivo)
