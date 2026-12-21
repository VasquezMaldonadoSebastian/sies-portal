"""Comparador: institutions, groups or campus regions side by side on enrollment, gender and more."""

import streamlit as st

from sies_portal.tablero import comparador_datos as cd
from sies_portal.tablero.consultas import PREGRADO, PRESENCIAL, etiquetas_ies, filtrar
from sies_portal.tablero.datos import tabla
from sies_portal.tablero.ui import fuente, kpis, linea, numero

DIMENSIONES = {"Tipo de institución": "tipo", "Propiedad": "propiedad", "CRUCH": "cruch", "Red": "red"}
FORMATOS = {"pct_mujeres": 1, "brecha_pp": 1, "indice": 1, "retencion": 1}

matricula = tabla("matricula_ies")
instituciones = tabla("instituciones")
etiquetas = etiquetas_ies(instituciones)

st.title("Comparador")
modo = st.segmented_control(
    "Comparar", ["Instituciones", "Grupos", "Regiones"], default="Instituciones", key="modo"
)
if modo is None:
    st.info("Elige qué comparar.")
    st.stop()

with st.sidebar:
    st.header("Filtros")
    anio_max = int(matricula.anio.max())
    desde, hasta = st.slider("Años", int(matricula.anio.min()), anio_max, (2016, anio_max))
    modalidades = st.multiselect(
        "Modalidad",
        sorted(matricula.modalidad.unique()),
        default=[PRESENCIAL] if modo == "Regiones" else [],
        key=f"modalidad_{modo}",
    )
    niveles = st.multiselect("Nivel", sorted(matricula.nivel_global.unique()), default=[PREGRADO])

pertenencia = None
if modo == "Instituciones":
    vigentes = instituciones[instituciones["vigente"]].sort_values("matricula_ultimo_anio", ascending=False)
    elegidas = st.multiselect(
        "Instituciones (2 a 8)",
        list(etiquetas),
        default=[int(c) for c in vigentes["codigo_ies"].head(3)],
        format_func=etiquetas.get,
        max_selections=8,
    )
    if len(elegidas) < 2:
        st.warning("Elige al menos 2 instituciones.")
        st.stop()
    pertenencia = cd.pertenencia_instituciones(elegidas, etiquetas)
elif modo == "Grupos":
    nombre = st.selectbox("Agrupar por", list(DIMENSIONES))
    pertenencia = cd.pertenencia_grupos(tabla("grupos"), DIMENSIONES[nombre])
else:
    regiones = sorted(matricula.region.unique())
    elegidas_reg = st.multiselect("Regiones de la sede", regiones, default=regiones)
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
kpis(
    [
        ("Unidades comparadas", str(len(ultimo)), None),
        (f"Matrícula {anio_final}", numero(ultimo["matricula"].sum()), None),
        (f"Mayor matrícula {anio_final}", str(mayor["unidad"]), numero(mayor["matricula"])),
    ]
)

serie_ind = todo.dropna(subset=[indicador])
st.plotly_chart(
    linea(serie_ind, "anio", indicador, "unidad", indicadores[indicador]).update_layout(
        xaxis_title=None, yaxis_title=None
    ),
    width="stretch",
)

st.subheader("Último año disponible")
columnas = {"unidad": "Unidad"} | {
    c: f"{indicadores[c].split(' (')[0]} ({anios_ind[c]})" for c in indicadores if c in anios_ind
}
resultado = ultimo.rename(columns=columnas)[list(columnas.values())]
st.dataframe(
    resultado,
    hide_index=True,
    width="stretch",
    column_config={
        columnas[c]: st.column_config.NumberColumn(format=f"%.{d}f")
        for c, d in FORMATOS.items()
        if c in columnas
    },
)
st.download_button(
    "Descargar CSV",
    resultado.to_csv(index=False).encode("utf-8-sig"),
    file_name=f"sies_comparador_{modo.lower()}.csv",
    mime="text/csv",
)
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
