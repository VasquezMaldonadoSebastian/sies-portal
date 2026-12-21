"""Punto de entrada del pipeline: `uv run sies-pipeline <comando>`."""

from __future__ import annotations

import argparse
from pathlib import Path

from sies_portal.pipeline.descarga import descargar
from sies_portal.pipeline.fuentes import cargar_fuentes
from sies_portal.pipeline.matricula import extraer_csv, leer_matricula

RAIZ = Path(__file__).resolve().parents[3]
CATALOGO = RAIZ / "config" / "fuentes.toml"
DATOS = RAIZ / "data"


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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="sies-pipeline", description="Pipeline de datos SIES-Portal")
    sub = parser.add_subparsers(dest="comando", required=True)
    sub.add_parser("fuentes", help="lista las fuentes configuradas").set_defaults(func=_listar_fuentes)

    p_desc = sub.add_parser("descargar", help="baja una fuente a data/raw y registra su sha256")
    p_desc.add_argument("fuente", choices=sorted(cargar_fuentes(CATALOGO)))
    p_desc.add_argument("--datos", default=str(DATOS), help="carpeta de datos (por defecto data/)")
    p_desc.set_defaults(func=_descargar)

    p_proc = sub.add_parser("procesar", help="extrae y lee una fuente descargada hacia data/interim")
    p_proc.add_argument("fuente", choices=["matricula"])
    p_proc.add_argument("--datos", default=str(DATOS), help="carpeta de datos (por defecto data/)")
    p_proc.set_defaults(func=_procesar_matricula)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
