"""Lectura de la base histórica de matrícula SIES (una fila por carrera, sede, jornada y año)."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import unicodedata
import zipfile
from pathlib import Path

import pandas as pd

# Prefijos de columnas (ya normalizadas) y su tipo. El resto queda como texto.
PREFIJOS_ENTEROS = ("total_", "rango_de_edad_", "tes_", "duracion_", "codigo_de_institucion")
PREFIJOS_DECIMALES = ("promedio_", "pct_")
PATRON_ANIO = re.compile(r"^MAT_(\d{4})$")


def normalizar_columna(nombre: str) -> str:
    """`' % COBERTURA TES'` -> `pct_cobertura_tes`; `AÑO` -> `anio`."""
    texto = unicodedata.normalize("NFKD", nombre.strip()).encode("ascii", "ignore").decode()
    texto = re.sub(r"[^a-z0-9]+", "_", texto.lower().replace("%", "pct ")).strip("_")
    return "anio" if texto == "ano" else texto


def _bsdtar() -> str:
    """bsdtar (libarchive) abre RAR5; en Windows viene de serie como `tar.exe`."""
    sistema = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "tar.exe"
    candidato = shutil.which("bsdtar") or (str(sistema) if sistema.exists() else None)
    if not candidato:
        raise RuntimeError("se necesita bsdtar (libarchive) para abrir el RAR publicado por SIES")
    return candidato


def extraer_csv(archivo: Path, destino: Path) -> Path:
    """Extrae el CSV de la base. SIES publica un ZIP que puede traer el CSV o un RAR con el CSV."""
    destino.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archivo) as z:
        miembros = [m for m in z.namelist() if not m.endswith("/")]
        csvs = [m for m in miembros if m.lower().endswith(".csv")]
        rars = [m for m in miembros if m.lower().endswith(".rar")]
        if csvs:
            return Path(z.extract(csvs[0], destino))
        if not rars:
            raise ValueError(f"{archivo.name}: no trae CSV ni RAR (contiene {miembros})")
        temporal = Path(tempfile.mkdtemp(prefix="_rar_", dir=destino))
        try:
            rar = Path(z.extract(rars[0], temporal))
            # Carpeta propia y vacía: solo cuenta lo que trae este RAR, nunca un CSV de una corrida anterior.
            salida = temporal / "contenido"
            salida.mkdir()
            subprocess.run([_bsdtar(), "-xf", str(rar), "-C", str(salida)], check=True)
            extraidos = sorted(salida.rglob("*.csv"))
            if not extraidos:
                raise ValueError(f"{rar.name}: el RAR no trae un CSV")
            if len(extraidos) > 1:
                raise ValueError(f"{rar.name}: el RAR trae {len(extraidos)} CSV, se esperaba uno")
            return extraidos[0].replace(destino / extraidos[0].name)
        finally:
            shutil.rmtree(temporal, ignore_errors=True)


def _anio(valores: pd.Series) -> pd.Series:
    extraido = valores.str.strip().str.extract(PATRON_ANIO, expand=False)
    malos = valores[extraido.isna()].unique()
    if len(malos):
        raise ValueError(f"año con formato desconocido (se espera MAT_<año>): {list(malos[:5])}")
    return extraido.astype("int64")


def _numero(valores: pd.Series, entero: bool) -> pd.Series:
    limpio = valores.str.strip().str.rstrip("%").str.replace(",", ".", regex=False).replace("", pd.NA)
    numeros = pd.to_numeric(limpio, errors="raise")
    return numeros.astype("Int64") if entero else numeros.astype("float64")


def leer_matricula(ruta: Path) -> pd.DataFrame:
    """Lee el CSV oficial (latin-1, `;`) con columnas en snake_case y tipos numéricos."""
    df = pd.read_csv(ruta, sep=";", encoding="latin-1", dtype=str, keep_default_na=False)
    df.columns = [normalizar_columna(c) for c in df.columns]
    for col in df.columns:
        if col == "anio":
            df[col] = _anio(df[col])
        elif col.startswith(PREFIJOS_ENTEROS):
            df[col] = _numero(df[col], entero=True)
        elif col.startswith(PREFIJOS_DECIMALES):
            df[col] = _numero(df[col], entero=False)
        else:
            df[col] = df[col].str.strip().replace("", pd.NA)
    return df
