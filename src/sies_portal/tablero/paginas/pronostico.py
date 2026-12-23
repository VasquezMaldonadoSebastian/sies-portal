"""Pronóstico: first-year enrolment three years ahead, and how wrong the same method was before."""

import plotly.graph_objects as go
import streamlit as st

from sies_portal.analisis import pronostico as pr
from sies_portal.tablero.datos import TABLAS_PRONOSTICO, faltantes, tabla
from sies_portal.tablero.ui import (
    GRIS,
    PALETA,
    csv_local,
    estilo_figura,
    fuente,
    kpis,
    numero,
    porcentaje,
    tabla_local,
)

BANDA = "rgba(184, 85, 46, 0.16)"

st.title("Pronóstico")
if pendientes := faltantes(TABLAS_PRONOSTICO):
    st.info(
        "Faltan las tablas de pronóstico: "
        + ", ".join(pendientes)
        + ". Se generan con `uv run sies-pipeline procesar pronostico`."
    )
    st.stop()

todo = tabla("pronostico")
bt = tabla("pronostico_backtest")
futuro = todo[todo["tipo"] == "pronostico"]
modelo = futuro["modelo"].iloc[0]
primero, ultimo = int(futuro["anio"].min()), int(futuro["anio"].max())

st.write(
    f"Estudiantes de **primer año de pregrado** entre {primero} y {ultimo}, por grupo y modalidad. "
    "Supone que las tendencias siguen como hasta ahora: no anticipa cambios de política ni crisis."
)
serie = st.selectbox("Grupo y modalidad", [pr.TOTAL, *pr.SERIES])
propia = todo[todo["serie"] == serie].sort_values("anio")
historia = propia[propia["tipo"] == "observado"]
adelante = propia[propia["tipo"] == "pronostico"]
kpis(
    [(f"Observado {primero - 1}", numero(historia["valor"].iloc[-1]), None)]
    + [
        (f"Pronóstico {f.anio}", numero(f.valor), f"entre {numero(f.inferior)} y {numero(f.superior)}")
        for f in adelante.itertuples()
    ]
)
nivel = f"{pr.COBERTURA:.0%}".replace("%", " %")
st.caption(f"El rango es un intervalo de {nivel}: en 8 de cada 10 casos debería contener el valor real.")

previo = propia[propia["anio"] >= primero - 1]  # the band opens at the last observed value
inferior = previo["inferior"].fillna(previo["valor"])
superior = previo["superior"].fillna(previo["valor"])
fig = go.Figure(
    [
        go.Scatter(
            x=[*previo["anio"], *previo["anio"][::-1]],
            y=[*superior, *inferior[::-1]],
            mode="lines",
            fill="toself",
            fillcolor=BANDA,
            line={"width": 0},
            name=f"Intervalo de {nivel}",
            hoverinfo="skip",
        ),
        go.Scatter(
            x=historia["anio"],
            y=historia["valor"],
            name="Observado",
            mode="lines+markers",
            line={"color": PALETA[1], "width": 2.5},
            marker={"size": 6},
            hovertemplate="%{y:,.0f}",
        ),
        go.Scatter(
            x=previo["anio"],
            y=previo["valor"],
            name="Pronóstico",
            mode="lines+markers",
            line={"color": PALETA[0], "width": 2.5, "dash": "dash"},
            marker={"size": [0, *[8] * len(adelante)], "symbol": "diamond"},
            hovertemplate="%{y:,.0f}",
        ),
    ]
)
estilo_figura(fig, serie)
fig.update_layout(hovermode="x unified")
fig.update_xaxes(showgrid=False, tickformat="d")
fig.update_yaxes(
    title_text="Estudiantes de primer año", tickformat=",.0f", gridcolor="#EAE3DC", rangemode="tozero"
)
st.plotly_chart(fig, width="stretch")

st.subheader("Qué tan confiable es")
desde, hasta = int(bt["origen"].min()), int(bt["origen"].max())
series = bt[bt["serie"] != pr.TOTAL]
por_modelo = pr.metricas(series, ["modelo"]).set_index("modelo")["wape"]
en_vivo = pr.eleccion_en_vivo(bt)
en_vivo = en_vivo[en_vivo["serie"] != pr.TOTAL]
mismos = series[(series["origen"] >= en_vivo["origen"].min()) & (series["modelo"] == "ingenuo")]
wape_en_vivo, wape_ingenuo = (pr.metricas(d.assign(m=1), ["m"])["wape"].iloc[0] for d in (en_vivo, mismos))
st.write(
    f"Repetimos el ejercicio desde cada año entre {desde} y {hasta}, usando solo lo que se sabía entonces. "
    f"El método elegido, **{pr.MODELOS[modelo].lower()}**, se equivocó en {porcentaje(por_modelo[modelo])}; "
    f"repetir el último dato, en {porcentaje(por_modelo['ingenuo'])}. "
    f"**{pr.lectura_ventaja(por_modelo[modelo], por_modelo['ingenuo'])}**"
)
st.write(
    "Prueba más exigente: elegir el método cada año sin conocer el futuro. "
    f"Desde {int(en_vivo['origen'].min())}, el error habría sido {porcentaje(wape_en_vivo, 2)}, contra "
    f"{porcentaje(wape_ingenuo, 2)} de repetir el último dato."
)

izquierda, derecha = st.columns(2)
with izquierda:
    st.markdown("**Error por método y años de anticipación (%)**")
    errores = pr.metricas(series, ["modelo", "horizonte"]).pivot(
        index="modelo", columns="horizonte", values="wape"
    )
    errores = errores.loc[por_modelo.sort_values().index].rename(index=pr.MODELOS)
    errores.columns = [f"{h} año{'s' if h > 1 else ''}" for h in errores.columns]
    errores = errores.rename_axis("Método").reset_index()
    st.dataframe(tabla_local(errores, {c: 1 for c in errores.columns[1:]}), hide_index=True, width="stretch")
with derecha:
    st.markdown("**Error del método elegido y de repetir el último año (%)**")
    por_serie = pr.metricas(bt[bt["modelo"].isin([modelo, "ingenuo"])], ["serie", "modelo"]).pivot(
        index="serie", columns="modelo", values="mape"
    )
    por_serie = por_serie.loc[[*pr.SERIES, pr.TOTAL], [modelo, "ingenuo"]]
    por_serie.columns = ["Elegido", "Repetir"]
    por_serie = por_serie.rename_axis("Grupo y modalidad").reset_index()
    st.dataframe(
        tabla_local(por_serie, {"Elegido": 1, "Repetir": 1}),
        hide_index=True,
        width="stretch",
    )
st.caption(
    "Izquierda: suma de los errores sobre la suma de estudiantes. Derecha: promedio de los errores "
    "porcentuales de cada caso, por eso las series chicas se ven peor."
)

pasado = bt[(bt["modelo"] == modelo) & (bt["serie"] == serie)]
fig = go.Figure(
    [
        go.Scatter(
            x=pasado["anio"],
            y=pasado["pronostico"].where(pasado["horizonte"] == h),
            name=f"Pronosticado {h} año{'s' if h > 1 else ''} antes",
            mode="markers",
            marker={"size": 10, "color": color, "symbol": simbolo},
            hovertemplate="%{y:,.0f}",
        )
        for h, color, simbolo in [(3, GRIS, "circle-open"), (1, PALETA[0], "diamond")]
    ]
)
fig.add_scatter(
    x=historia["anio"],
    y=historia["valor"],
    name="Observado",
    mode="lines",
    line={"color": PALETA[1], "width": 2.5},
    hovertemplate="%{y:,.0f}",
)
estilo_figura(fig, "Lo que habría pronosticado en el pasado")
fig.update_xaxes(showgrid=False, tickformat="d")
fig.update_yaxes(title_text="Estudiantes de primer año", tickformat=",.0f", gridcolor="#EAE3DC")
st.plotly_chart(fig, width="stretch")

with st.expander("Cómo se hizo y qué límites tiene", icon=":material/help:"):
    st.markdown(
        f"""
- **Historia corta:** la modalidad se informa desde {pr.DESDE}, así que cada serie tiene unos 15 datos.
- **Técnico-profesional junta IP y CFT.** En 2026 el CFT INACAP pasó al IP INACAP (unos 26 mil estudiantes de
  primer año): por separado parecería una caída de los CFT y un salto de los IP que no existieron.
- **A distancia** incluye la modalidad semipresencial.
- **Intervalos:** salen de los errores pasados del mismo método. Al probarlos con años que no se usaron
  para calcularlos, contuvieron el {porcentaje(pr.cobertura_observada(bt, modelo), 0)} de los valores.
- **La pandemia está dentro de la prueba:** ningún método anticipó la caída de 2020
  ni la recuperación de 2023.
- **No es por institución:** el pronóstico es de grupos completos.
"""
    )
salida = propia[["serie", "anio", "tipo", "valor", "inferior", "superior"]].reset_index(drop=True)
st.download_button(
    "Descargar CSV",
    csv_local(salida, {"valor": 0, "inferior": 0, "superior": 0}),
    "pronostico.csv",
    "text/csv",
    icon=":material/download:",
)
fuente("Fuente: SIES, base de matrícula. Pronóstico propio de SIES-Portal; no es una cifra oficial.")
