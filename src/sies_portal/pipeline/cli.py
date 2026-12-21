"""Punto de entrada del pipeline: `uv run sies-pipeline <comando>`."""

from __future__ import annotations

import argparse
from pathlib import Path

from sies_portal.pipeline.fuentes import cargar_fuentes

RAIZ = Path(__file__).resolve().parents[3]
CATALOGO = RAIZ / "config" / "fuentes.toml"


def _listar_fuentes(_: argparse.Namespace) -> int:
    for f in cargar_fuentes(CATALOGO).values():
        print(f"{f.clave:<20} {f.anio_desde}-{f.anio_hasta}  {f.formato:<5} publicada {f.publicada or '-'}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="sies-pipeline", description="Pipeline de datos SIES-Portal")
    sub = parser.add_subparsers(dest="comando", required=True)
    sub.add_parser("fuentes", help="lista las fuentes configuradas").set_defaults(func=_listar_fuentes)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
