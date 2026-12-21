import zipfile
from pathlib import Path

import pandas as pd
import pytest

from sies_portal.pipeline import matricula as modulo_matricula
from sies_portal.pipeline.cli import main
from sies_portal.pipeline.matricula import extraer_csv, leer_matricula

RAIZ = Path(__file__).resolve().parents[1]

# Extracto con el mismo formato que publica SIES: latin-1, `;`, encabezados con tildes y espacios,
# año como `MAT_<año>`, decimales con coma y porcentajes como texto.
ENCABEZADO = (
    "AÑO;TOTAL MATRÍCULA;TOTAL MATRÍCULA PRIMER AÑO;CÓDIGO DE INSTITUCIÓN;NOMBRE INSTITUCIÓN;"
    "NOMBRE CARRERA;DURACIÓN ESTUDIO CARRERA; PROMEDIO EDAD CARRERA      ;% COBERTURA TES;CÓDIGO CARRERA"
)
FILAS = [
    "MAT_2026;69;13;1;UNIVERSIDAD GABRIELA MISTRAL;LICENCIATURA EN HISTORIA;8; 25,5 ;30,4%;I1S1C1J1V1",
    "MAT_2007;430;;13;UNIVERSIDAD DE CHILE;DERECHO;;  ;100,0%;I13S1C2J1V1",
]


def _csv_sies(ruta: Path) -> Path:
    ruta.write_bytes(("\r\n".join([ENCABEZADO, *FILAS]) + "\r\n").encode("latin-1"))
    return ruta


def test_lectura_normaliza_columnas_y_tipos(tmp_path):
    df = leer_matricula(_csv_sies(tmp_path / "m.csv"))

    assert list(df.columns) == [
        "anio",
        "total_matricula",
        "total_matricula_primer_ano",
        "codigo_de_institucion",
        "nombre_institucion",
        "nombre_carrera",
        "duracion_estudio_carrera",
        "promedio_edad_carrera",
        "pct_cobertura_tes",
        "codigo_carrera",
    ]
    assert df["anio"].tolist() == [2026, 2007]
    assert df["total_matricula"].tolist() == [69, 430]
    assert df["total_matricula_primer_ano"].isna().tolist() == [False, True]
    assert df["codigo_de_institucion"].tolist() == [1, 13]
    assert df["nombre_institucion"].tolist() == ["UNIVERSIDAD GABRIELA MISTRAL", "UNIVERSIDAD DE CHILE"]
    assert df["promedio_edad_carrera"].iloc[0] == pytest.approx(25.5)
    assert pd.isna(df["promedio_edad_carrera"].iloc[1])
    assert df["pct_cobertura_tes"].tolist() == pytest.approx([30.4, 100.0])
    assert df["duracion_estudio_carrera"].isna().tolist() == [False, True]
    assert df["codigo_carrera"].tolist() == ["I1S1C1J1V1", "I13S1C2J1V1"]


def test_anio_con_formato_desconocido_se_rechaza(tmp_path):
    ruta = tmp_path / "m.csv"
    ruta.write_bytes((ENCABEZADO + "\r\n" + FILAS[0].replace("MAT_2026", "2026?")).encode("latin-1"))

    with pytest.raises(ValueError, match="2026\\?"):
        leer_matricula(ruta)


def test_extrae_csv_desde_zip(tmp_path):
    csv = _csv_sies(tmp_path / "Matricula.csv")
    archivo = tmp_path / "matricula.zip"
    with zipfile.ZipFile(archivo, "w") as z:
        z.write(csv, "Matricula.csv")

    extraido = extraer_csv(archivo, tmp_path / "interim")

    assert extraido.suffix == ".csv"
    assert extraido.read_bytes() == csv.read_bytes()


def _zip_con_rar(ruta: Path) -> Path:
    with zipfile.ZipFile(ruta, "w") as z:
        z.writestr("Matricula.rar", b"Rar!\x1a\x07\x01\x00")
    return ruta


def _bsdtar_falso(contenido: dict[str, bytes], llamadas: list):
    """Sustituye a bsdtar: escribe `contenido` en la carpeta `-C` como si viniera del RAR."""

    def correr(argumentos, check):
        llamadas.append(argumentos)
        carpeta = Path(argumentos[argumentos.index("-C") + 1])
        for nombre, datos in contenido.items():
            (carpeta / nombre).parent.mkdir(parents=True, exist_ok=True)
            (carpeta / nombre).write_bytes(datos)

    return correr


def test_extrae_csv_desde_rar_y_no_toma_un_csv_viejo(tmp_path, monkeypatch):
    destino = tmp_path / "interim"
    destino.mkdir()
    (destino / "Matricula_2007_2025_WEB_01_01_2025.csv").write_bytes(b"corte viejo")
    llamadas = []
    monkeypatch.setattr(modulo_matricula, "_bsdtar", lambda: "bsdtar")
    monkeypatch.setattr(
        modulo_matricula.subprocess,
        "run",
        _bsdtar_falso({"Matricula_2007_2026_WEB_10_07_2026.csv": b"nuevo"}, llamadas),
    )

    extraido = extraer_csv(_zip_con_rar(tmp_path / "m.zip"), destino)

    assert extraido.read_bytes() == b"nuevo"
    assert extraido.parent == destino
    assert llamadas[0][:2] == ["bsdtar", "-xf"]
    assert sorted(p.name for p in destino.iterdir()) == [
        "Matricula_2007_2025_WEB_01_01_2025.csv",
        "Matricula_2007_2026_WEB_10_07_2026.csv",
    ]


def test_rar_sin_csv_se_rechaza(tmp_path, monkeypatch):
    monkeypatch.setattr(modulo_matricula, "_bsdtar", lambda: "bsdtar")
    monkeypatch.setattr(modulo_matricula.subprocess, "run", _bsdtar_falso({"leeme.txt": b"x"}, []))

    with pytest.raises(ValueError, match="no trae un CSV"):
        extraer_csv(_zip_con_rar(tmp_path / "m.zip"), tmp_path / "interim")


def test_rar_con_varios_csv_se_rechaza(tmp_path, monkeypatch):
    monkeypatch.setattr(modulo_matricula, "_bsdtar", lambda: "bsdtar")
    monkeypatch.setattr(
        modulo_matricula.subprocess, "run", _bsdtar_falso({"a.csv": b"1", "sub/b.csv": b"2"}, [])
    )

    with pytest.raises(ValueError, match="2 CSV"):
        extraer_csv(_zip_con_rar(tmp_path / "m.zip"), tmp_path / "interim")


def test_cli_descargar_no_repite_un_archivo_intacto(tmp_path, capsys):
    import hashlib
    import json

    from sies_portal.pipeline.cli import CATALOGO
    from sies_portal.pipeline.fuentes import cargar_fuentes

    raw = tmp_path / "raw"
    raw.mkdir()
    (raw / "matricula.zip").write_bytes(b"PK-base")
    (raw / "matricula.manifest.json").write_text(
        json.dumps(
            {
                "url": cargar_fuentes(CATALOGO)["matricula"].url,
                "sha256": hashlib.sha256(b"PK-base").hexdigest(),
                "bytes": 7,
            }
        ),
        encoding="utf-8",
    )

    assert main(["descargar", "matricula", "--datos", str(tmp_path)]) == 0
    assert "ya estaba intacto" in capsys.readouterr().out


def test_cli_procesa_matricula_a_parquet(tmp_path, capsys):
    raw = tmp_path / "raw"
    raw.mkdir()
    csv = _csv_sies(tmp_path / "Matricula.csv")
    with zipfile.ZipFile(raw / "matricula.zip", "w") as z:
        z.write(csv, "Matricula.csv")

    codigo = main(["procesar", "matricula", "--datos", str(tmp_path)])

    assert codigo == 0
    df = pd.read_parquet(tmp_path / "interim" / "matricula.parquet")
    assert len(df) == 2
    salida = capsys.readouterr().out
    assert "2 filas" in salida
    assert "2007-2026" in salida


def test_cli_fuentes_sigue_listando_el_catalogo(capsys):
    assert main(["fuentes"]) == 0
    salida = capsys.readouterr().out
    assert "matricula" in salida
    assert "2007-2026" in salida


@pytest.mark.skipif(
    not (RAIZ / "data" / "raw" / "matricula.zip").exists(), reason="base real no descargada (data/raw)"
)
def test_base_real_de_sies_zip_con_rar(tmp_path):
    csv = extraer_csv(RAIZ / "data" / "raw" / "matricula.zip", tmp_path)
    df = leer_matricula(csv)

    assert df["anio"].min() == 2007
    assert df["anio"].max() == 2026
    # Cifra de control medida el 2026-12-20 sobre el corte publicado el 10-07-2026.
    assert int(df.loc[df["anio"] == 2026, "total_matricula"].sum()) == 1_497_548


def test_procesar_matricula_rechaza_salidas_en_vez_de_ignorarla(tmp_path, capsys):
    raw = tmp_path / "raw"
    raw.mkdir()
    csv = _csv_sies(tmp_path / "Matricula.csv")
    with zipfile.ZipFile(raw / "matricula.zip", "w") as z:
        z.write(csv, "Matricula.csv")

    with pytest.raises(SystemExit) as salida:
        main(["procesar", "matricula", "--datos", str(tmp_path), "--salidas", str(tmp_path / "otro")])

    assert salida.value.code == 2
    assert "--salidas" in capsys.readouterr().err
    assert not (tmp_path / "interim" / "matricula.parquet").exists()
    assert not (tmp_path / "otro").exists()
