"""Punto de entrada del pipeline: `uv run sies-pipeline <comando>`."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from sies_portal.pipeline.descarga import descargar
from sies_portal.pipeline.fuentes import cargar_fuentes
from sies_portal.pipeline.grupos import cargar_grupos_curados, tabla_grupos
from sies_portal.pipeline.instituciones import tabla_instituciones
from sies_portal.pipeline.matricula import extraer_csv, leer_matricula

RAIZ = Path(__file__).resolve().parents[3]
CATALOGO = RAIZ / "config" / "fuentes.toml"
DATOS = RAIZ / "data"
SALIDAS = RAIZ / "outputs"
GRUPOS = RAIZ / "config" / "grupos.toml"


def _listar_fuentes(_: argparse.Namespace) -> int:
    for f in cargar_fuentes(CATALOGO).values():
        print(f"{f.clave:<20} {f.anio_desde}-{f.anio_hasta}  {f.formato:<5} publicada {f.publicada or '-'}")
    return 0


def _descargar(args: argparse.Namespace) -> int:
    fuente = cargar_fuentes(CATALOGO)[args.fuente]
    d = descargar(fuente, Path(args.datos) / "raw")
    estado = "descargado" if d.descargado else "ya estaba intacto"
    print(f"{fuente.clave}: {estado} — {d.ruta} ({d.bytes:,} bytes) sha256 {d.sha256}")
    return 0


def _procesar_matricula(args: argparse.Namespace) -> int:
    datos = Path(args.datos)
    interim = datos / "interim"
    csv = extraer_csv(datos / "raw" / "matricula.zip", interim / "matricula")
    df = leer_matricula(csv)
    salida = interim / "matricula.parquet"
    df.to_parquet(salida, index=False)
    print(f"matricula: {len(df):,} filas, años {df['anio'].min()}-{df['anio'].max()} -> {salida}")
    return 0


def _procesar_instituciones(args: argparse.Namespace) -> int:
    matricula = pd.read_parquet(Path(args.datos) / "interim" / "matricula.parquet")
    tabla = tabla_instituciones(matricula)
    salidas = Path(args.salidas or SALIDAS)
    salidas.mkdir(parents=True, exist_ok=True)
    destino = salidas / "instituciones.parquet"
    tabla.to_parquet(destino, index=False)
    print(f"instituciones: {len(tabla)} instituciones, {int(tabla['vigente'].sum())} vigentes -> {destino}")
    return 0


def _procesar_grupos(args: argparse.Namespace) -> int:
    salidas = Path(args.salidas or SALIDAS)
    instituciones = pd.read_parquet(salidas / "instituciones.parquet")
    tabla = tabla_grupos(instituciones, cargar_grupos_curados(Path(args.grupos or GRUPOS)))
    destino = salidas / "grupos.parquet"
    tabla.to_parquet(destino, index=False)
    print(f"grupos: {tabla['codigo_ies'].nunique()} instituciones, {len(tabla)} pertenencias -> {destino}")
    return 0


PROCESOS = {
    "matricula": _procesar_matricula,
    "instituciones": _procesar_instituciones,
    "grupos": _procesar_grupos,
}


def _procesar(args: argparse.Namespace) -> int:
    return PROCESOS[args.fuente](args)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="sies-pipeline", description="Pipeline de datos SIES-Portal")
    sub = parser.add_subparsers(dest="comando", required=True)
    sub.add_parser("fuentes", help="lista las fuentes configuradas").set_defaults(func=_listar_fuentes)

    p_desc = sub.add_parser("descargar", help="baja una fuente a data/raw y registra su sha256")
    p_desc.add_argument("fuente", choices=sorted(cargar_fuentes(CATALOGO)))
    p_desc.add_argument("--datos", default=str(DATOS), help="carpeta de datos (por defecto data/)")
    p_desc.set_defaults(func=_descargar)

    p_proc = sub.add_parser(
        "procesar",
        help="matricula: extrae la base a data/interim; instituciones: tabla maestra en outputs/",
    )
    p_proc.add_argument("fuente", choices=list(PROCESOS))
    p_proc.add_argument("--datos", default=str(DATOS), help="carpeta de datos (por defecto data/)")
    p_proc.add_argument(
        "--salidas", default=None, help="instituciones y grupos: carpeta de salidas (por defecto outputs/)"
    )
    p_proc.add_argument(
        "--grupos", default=None, help="solo para grupos: catálogo curado (por defecto config/grupos.toml)"
    )
    p_proc.set_defaults(func=_procesar)

    args = parser.parse_args(argv)
    if args.comando == "procesar" and args.fuente == "matricula" and args.salidas is not None:
        parser.error("--salidas solo aplica a instituciones y grupos; matricula escribe en <datos>/interim")
    if args.comando == "procesar" and args.fuente != "grupos" and args.grupos is not None:
        parser.error("--grupos solo aplica a 'procesar grupos'")
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
