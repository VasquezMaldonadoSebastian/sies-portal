"""Comparador: institutions, groups or campus regions side by side on enrollment, gender and more."""

import streamlit as st

from sies_portal.tablero import comparador_datos as cd
from sies_portal.tablero.consultas import PREGRADO, PRESENCIAL, etiquetas_ies, filtrar
from sies_portal.tablero.datos import TABLAS_PARES, faltantes, tabla
from sies_portal.tablero.institucion import activa, aviso_desconocida
from sies_portal.tablero.pares_datos import codigos_pares
from sies_portal.tablero.ui import csv_local, fuente, glosario, kpis, linea, nombre_corto, numero, tabla_local

DIMENSIONES = {"Tipo de institución": "tipo", "Propiedad": "propiedad", "CRUCH": "cruch", "Red": "red"}
DECIMALES = {c: 0 if c in ("matricula", "primer_anio", "titulados") else 1 for c in cd.INDICADORES}
ABSOLUTOS = ["matricula", "primer_anio", "titulados"]  # the ones where size hides the small units

matricula = tabla("matricula_ies")
instituciones = tabla("instituciones")
etiquetas = etiquetas_ies(instituciones)

MAX_INSTITUCIONES = 8


def con_sus_pares(codigo: int, cuantos: int) -> list[int]:
    """The institution plus its nearest peers, or the largest ones when it has no peers."""
    cercanas = [] if faltantes(TABLAS_PARES) else codigos_pares(tabla("pares_ies"), codigo)
    if not cercanas:
        vigentes = instituciones[instituciones["vigente"] & (instituciones["codigo_ies"] != codigo)]
        cercanas = [int(c) for c in vigentes.nlargest(cuantos, "matricula_ultimo_anio")["codigo_ies"]]
    return [codigo, *cercanas[:cuantos]]


def guardar_seleccion() -> None:
    st.session_state["comparadas"] = {"base": propia, "codigos": st.session_state["sel_comparador"]}


def cargar_pares() -> None:
    st.session_state["comparadas"] = {"base": propia, "codigos": con_sus_pares(propia, MAX_INSTITUCIONES - 1)}


st.title("Comparador")
modo = st.radio("Comparar", ["Instituciones", "Grupos", "Regiones"], horizontal=True, key="modo")

with st.sidebar:
    st.header("Filtros")
    anio_max = int(matricula.anio.max())
    desde, hasta = st.slider("Años", int(matricula.anio.min()), anio_max, (2016, anio_max))
    modalidades = st.multiselect(
        "Modalidad",
        sorted(matricula.modalidad.unique()),
        default=[PRESENCIAL] if modo == "Regiones" else [],
        key=f"modalidad_{modo}",
        placeholder="Todas",
    )
    niveles = st.multiselect(
        "Nivel", sorted(matricula.nivel_global.unique()), default=[PREGRADO], placeholder="Todos"
    )

pertenencia = None
resaltada = None
if modo == "Instituciones":
    propia, rechazada = activa()
    if rechazada is not None:
        aviso_desconocida(rechazada)
    # The widget forgets its value when the page changes; the session keeps it per base institution.
    guardadas = st.session_state.get("comparadas")
    if guardadas is None or guardadas["base"] != propia:
        inicial = [] if propia is None else con_sus_pares(propia, 2)
        guardadas = {"base": propia, "codigos": inicial}
        st.session_state["comparadas"] = guardadas
    st.session_state["sel_comparador"] = guardadas["codigos"]
    elegidas = st.multiselect(
        f"Instituciones (2 a {MAX_INSTITUCIONES})",
        list(etiquetas),
        format_func=etiquetas.get,
        max_selections=MAX_INSTITUCIONES,
        key="sel_comparador",
        placeholder="Escribe un nombre o código",
        on_change=guardar_seleccion,
    )
    if propia is not None:
        st.button(
            f"Cargar los pares de {etiquetas[propia]}",
            key="cargar_pares",
            icon=":material/group_work:",
            on_click=cargar_pares,
        )
    if len(elegidas) < 2:
        st.warning("Elige al menos 2 instituciones.")
        st.stop()
    nombres = instituciones.set_index("codigo_ies")["nombre"].map(nombre_corto)
    repetidos = nombres.loc[elegidas].duplicated(keep=False)
    cortas = {c: f"{nombres[c]} ({c})" if repetidos[c] else nombres[c] for c in elegidas}
    pertenencia = cd.pertenencia_instituciones(elegidas, cortas)
    resaltada = cortas.get(propia)
elif modo == "Grupos":
    nombre = st.selectbox("Agrupar por", list(DIMENSIONES))
    pertenencia = cd.pertenencia_grupos(tabla("grupos"), DIMENSIONES[nombre])
    if nombre == "Red":
        st.caption("Compara el G9 con las universidades católicas; algunas pertenecen a ambos.")
else:
    regiones = sorted(matricula.region.unique())
    elegidas_reg = st.multiselect(
        "Regiones de la sede", regiones, default=regiones, placeholder="Elige una o más"
    )
    if not elegidas_reg:
        st.warning("Elige al menos una región.")
        st.stop()
    st.info(
        "La modalidad parte en «Presencial»: casi toda la matrícula no presencial se asigna a sedes de la "
        "Metropolitana y la modalidad no viene informada en 2007–2010, lo que distorsiona la comparación "
        "regional. Puedes cambiarla en el panel lateral."
    )

indicadores = {k: v for k, v in cd.INDICADORES.items() if modo != "Regiones" or k not in cd.SOLO_IES}
indicador = st.selectbox("Indicador", list(indicadores), format_func=indicadores.get)

anios = range(desde, hasta + 1)
datos = filtrar(matricula, anios=anios, modalidades=modalidades, niveles=niveles)
if modo == "Regiones":
    datos = filtrar(datos, regiones=elegidas_reg)
    serie = cd.serie_matricula_regiones(datos)
    todo = serie
else:
    serie = cd.serie_matricula(datos, pertenencia)
    titulados = tabla("titulados_ies")
    titulados = titulados[titulados.anio.between(desde, hasta)]
    ret = tabla("retencion_ies")
    ret = ret[ret.cohorte.between(desde, hasta)]
    todo = cd.unir_indicadores(
        serie,
        cd.serie_titulados(titulados, pertenencia, niveles[0] if len(niveles) == 1 else None),
        cd.serie_retencion(ret, pertenencia),
    )

if serie.empty:
    st.warning("No hay matrícula con estos filtros.")
    st.stop()

ultimo, anios_ind = cd.tabla_ultimo(todo)
anio_final = anios_ind["matricula"]
mayor = ultimo.sort_values("matricula", ascending=False).iloc[0]
if pertenencia is None:
    total = int(ultimo["matricula"].sum())
else:
    total = cd.matricula_sin_repetir(datos, pertenencia, anio_final)
kpis(
    [
        (f"{modo} en la comparación", str(len(ultimo)), None),
        (f"Matrícula conjunta {anio_final}", numero(total), None),
    ]
)
st.caption(f"Mayor matrícula {anio_final}: {mayor['unidad']} ({numero(mayor['matricula'])}).")

serie_ind = todo.dropna(subset=[indicador])
if serie_ind.empty:
    st.info("No hay datos de este indicador con los años y filtros elegidos.")
    st.stop()
figura = linea(
    serie_ind,
    "anio",
    indicador,
    "unidad",
    indicadores[indicador],
    decimales=DECIMALES[indicador],
    resaltar=resaltada,
)
if indicador in ABSOLUTOS and st.toggle("Escala logarítmica (separa mejor tamaños muy distintos)"):
    figura.update_yaxes(type="log", dtick="D2")
st.plotly_chart(figura, width="stretch")

st.subheader("Último año disponible")
orden = [indicador, *[c for c in indicadores if c in anios_ind and c != indicador]]
columnas = {"unidad": modo} | {c: f"{indicadores[c].split(' (')[0]} ({anios_ind[c]})" for c in orden}
resultado = ultimo.sort_values(indicador, ascending=False).rename(columns=columnas)[list(columnas.values())]
decimales = {columnas[c]: DECIMALES[c] for c in orden}
st.dataframe(
    tabla_local(resultado, decimales),
    hide_index=True,
    width="stretch",
    column_config={modo: st.column_config.TextColumn(width="medium", pinned=True)},
)
st.download_button(
    "Descargar CSV",
    csv_local(resultado, decimales),
    file_name=f"sies_comparador_{modo.lower()}.csv",
    mime="text/csv",
    icon=":material/download:",
)
glosario("retencion", "brecha", "pp", "CRUCH", "red")
notas = [
    "La brecha es (mujeres − hombres) / (mujeres + hombres), en puntos porcentuales; "
    "el índice toma como 100 el primer año del rango con matrícula."
]
if modo != "Regiones":
    notas.append(
        "Titulados y retención llegan un año antes que la matrícula; los titulados respetan el nivel pero no "
        "la modalidad. La retención es la de cada institución; en grupos es el promedio simple de sus "
        "miembros, sin ponderar por tamaño de cohorte, y se ubica en el año de ingreso."
    )
if modo == "Grupos":
    notas.append("Una institución puede estar en dos grupos de la misma dimensión (G9 y católicas).")
if modo == "Regiones":
    notas.append("La región es la de la sede, no la de la casa central.")
fuente(" ".join(notas) + " Fuente: SIES, bases abiertas.")
