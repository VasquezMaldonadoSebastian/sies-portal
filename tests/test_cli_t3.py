import pandas as pd
import pytest

from sies_portal.pipeline import cli

PEQUENO = pd.DataFrame({"anio": [2025], "codigo_de_institucion": pd.array([70], dtype="Int64")})


@pytest.mark.parametrize(
    ("fuente", "archivos"),
    [
        ("oferta", ["oferta.parquet"]),
        ("titulados", ["titulados.parquet"]),
        ("retencion", ["retencion.parquet"]),
        (
            "personal_academico",
            ["personal_academico_numero.parquet", "personal_academico_jce.parquet"],
        ),
    ],
)
def test_procesar_fuentes_de_t3_escribe_en_interim(tmp_path, monkeypatch, capsys, fuente, archivos):
    leidas = []

    def falso(ruta):
        leidas.append(ruta)
        if fuente == "personal_academico":
            return {"numero": PEQUENO, "jce": PEQUENO}
        return PEQUENO

    monkeypatch.setitem(cli.LECTORES_XLSX, fuente, falso)
    (tmp_path / "raw").mkdir()

    assert cli.main(["procesar", fuente, "--datos", str(tmp_path)]) == 0

    assert leidas == [tmp_path / "raw" / f"{fuente}.xlsx"]
    for nombre in archivos:
        assert pd.read_parquet(tmp_path / "interim" / nombre).equals(PEQUENO)
    assert fuente in capsys.readouterr().out


def test_procesar_fuente_de_t3_rechaza_salidas(tmp_path, capsys):
    with pytest.raises(SystemExit) as salida:
        cli.main(["procesar", "oferta", "--datos", str(tmp_path), "--salidas", str(tmp_path / "x")])

    assert salida.value.code == 2
    assert "--salidas" in capsys.readouterr().err
