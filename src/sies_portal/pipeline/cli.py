"""Punto de entrada del pipeline: `uv run sies-pipeline <comando>`."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from sies_portal.analisis.indicadores import indicadores_ies
from sies_portal.analisis.pares import anio_perfil, conglomerados, matriz_perfil, pares_cercanos
from sies_portal.analisis.pronostico import panel_objetivo, tablas_pronostico
from sies_portal.pipeline.descarga import descargar
from sies_portal.pipeline.fuentes import cargar_fuentes
from sies_portal.pipeline.grupos import cargar_grupos_curados, tabla_grupos
from sies_portal.pipeline.instituciones import tabla_instituciones
from sies_portal.pipeline.matricula import extraer_csv, leer_matricula
from sies_portal.pipeline.oferta import leer_oferta
from sies_portal.pipeline.personal_academico import leer_personal_academico
from sies_portal.pipeline.publicacion import matricula_ies, personal_ies, retencion_ies, titulados_ies
from sies_portal.pipeline.retencion import leer_retencion
from sies_portal.pipeline.titulados import leer_titulados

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


def _procesar_tablero(args: argparse.Namespace) -> int:
    interim = Path(args.datos) / "interim"
    salidas = Path(args.salidas or SALIDAS)
    leer = {n: pd.read_parquet(interim / f"{n}.parquet") for n in BASES_TABLERO}
    tablas = {
        "matricula_ies": matricula_ies(leer["matricula"]),
        "titulados_ies": titulados_ies(leer["titulados"]),
        "personal_ies": personal_ies(leer["personal_academico_numero"], leer["personal_academico_jce"]),
        "retencion_ies": retencion_ies(leer["retencion"]),
    }
    salidas.mkdir(parents=True, exist_ok=True)
    for nombre, tabla in tablas.items():
        destino = salidas / f"{nombre}.parquet"
        tabla.to_parquet(destino, index=False)
        print(f"{nombre}: {len(tabla):,} filas -> {destino}")
    return 0


def _procesar_indicadores(args: argparse.Namespace) -> int:
    salidas = Path(args.salidas or SALIDAS)
    leer = {n: pd.read_parquet(salidas / f"{n}.parquet") for n in TABLAS_INDICADORES}
    indicadores = indicadores_ies(
        matricula=leer["matricula_ies"],
        titulados=leer["titulados_ies"],
        personal=leer["personal_ies"],
        retencion=leer["retencion_ies"],
    )
    instituciones = pd.read_parquet(salidas / "instituciones.parquet")
    perfil = matriz_perfil(indicadores, leer["matricula_ies"], instituciones)
    tablas = {
        "indicadores_ies": indicadores,
        "conglomerados_ies": conglomerados(perfil).assign(anio=anio_perfil(indicadores)),
        "pares_ies": pares_cercanos(perfil),
    }
    for nombre, tabla in tablas.items():
        destino = salidas / f"{nombre}.parquet"
        tabla.to_parquet(destino, index=False)
        print(f"{nombre}: {len(tabla):,} filas -> {destino}")
    return 0


def _procesar_pronostico(args: argparse.Namespace) -> int:
    salidas = Path(args.salidas or SALIDAS)
    panel = panel_objetivo(
        pd.read_parquet(salidas / "matricula_ies.parquet"), pd.read_parquet(salidas / "grupos.parquet")
    )
    for nombre, tabla in tablas_pronostico(panel).items():
        destino = salidas / f"{nombre}.parquet"
        tabla.to_parquet(destino, index=False)
        print(f"{nombre}: {len(tabla):,} filas -> {destino}")
    return 0


TABLAS_INDICADORES = ["matricula_ies", "titulados_ies", "personal_ies", "retencion_ies"]
BASES_TABLERO = ["matricula", "titulados", "personal_academico_numero", "personal_academico_jce", "retencion"]

# Lectores de XLSX de SIES; los grandes tardan minutos (medido 2026-12-21: oferta ~7 min, titulados ~2,5 min).
LECTORES_XLSX = {
    "oferta": leer_oferta,
    "personal_academico": leer_personal_academico,
    "titulados": leer_titulados,
    "retencion": leer_retencion,
}
LENTOS = {"oferta": "~7 min", "titulados": "~2,5 min"}


def _procesar_xlsx(args: argparse.Namespace) -> int:
    datos = Path(args.datos)
    interim = datos / "interim"
    interim.mkdir(parents=True, exist_ok=True)
    if args.fuente in LENTOS:
        print(f"{args.fuente}: leyendo el XLSX, tarda {LENTOS[args.fuente]}...", flush=True)
    resultado = LECTORES_XLSX[args.fuente](datos / "raw" / f"{args.fuente}.xlsx")
    tablas = resultado if isinstance(resultado, dict) else {None: resultado}
    for sufijo, df in tablas.items():
        nombre = args.fuente if sufijo is None else f"{args.fuente}_{sufijo}"
        destino = interim / f"{nombre}.parquet"
        df.to_parquet(destino, index=False)
        col = "anio" if "anio" in df.columns else "cohorte"  # retención se mide por cohorte
        print(f"{nombre}: {len(df):,} filas, {col} {df[col].min()}-{df[col].max()} -> {destino}")
    return 0


PROCESOS = {
    "matricula": _procesar_matricula,
    **dict.fromkeys(LECTORES_XLSX, _procesar_xlsx),
    "instituciones": _procesar_instituciones,
    "grupos": _procesar_grupos,
    "tablero": _procesar_tablero,
    "indicadores": _procesar_indicadores,
    "pronostico": _procesar_pronostico,
}
DESDE_SALIDAS = ("indicadores", "pronostico")  # read and write outputs/, never data/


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
        help="matricula y XLSX: a data/interim; el resto: tablas en outputs/ "
        "(indicadores y pronostico parten de las tablas que publica tablero)",
    )
    p_proc.add_argument("fuente", choices=list(PROCESOS))
    p_proc.add_argument("--datos", default=str(DATOS), help="carpeta de datos (por defecto data/)")
    p_proc.add_argument(
        "--salidas", default=None,
        help="instituciones, grupos, tablero, indicadores y pronostico: carpeta de salidas "
        "(por defecto outputs/)",
    )
    p_proc.add_argument(
        "--grupos", default=None, help="solo para grupos: catálogo curado (por defecto config/grupos.toml)"
    )
    p_proc.set_defaults(func=_procesar)

    args = parser.parse_args(argv)
    if (
        args.comando == "procesar"
        and args.fuente not in ("instituciones", "grupos", "tablero", *DESDE_SALIDAS)
        and args.salidas is not None
    ):
        parser.error(
            "--salidas solo aplica a instituciones, grupos, tablero, indicadores y pronostico; "
            f"{args.fuente} escribe en <datos>/interim"
        )
    if args.comando == "procesar" and args.fuente in DESDE_SALIDAS and args.datos != str(DATOS):
        parser.error(f"--datos no aplica a {args.fuente}: lee y escribe en --salidas")
    if args.comando == "procesar" and args.fuente != "grupos" and args.grupos is not None:
        parser.error("--grupos solo aplica a 'procesar grupos'")
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
