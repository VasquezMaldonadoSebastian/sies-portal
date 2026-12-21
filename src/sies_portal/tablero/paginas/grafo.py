"""Knowledge graph extracted from five SIES reports (no chat, no diagnosis, no LLM calls)."""

import json

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from sies_portal.tablero import grafo_datos as gd
from sies_portal.tablero.datos import OUTPUTS
from sies_portal.tablero.ui import PALETA, fuente

st.title("Grafo de conocimiento")

datos = gd.cargar(OUTPUTS / "grafo" / "grafo_sies.json")
if datos is None:
    st.info("No se encontró el grafo (outputs/grafo/grafo_sies.json).")
    st.stop()

nodos, aristas = gd.construir(datos)
tipos_todos = sorted({n["tipo"] for n in nodos})
colores = {t: PALETA[i % len(PALETA)] for i, t in enumerate(tipos_todos)}

with st.sidebar:
    st.header("Filtros")
    tipos = st.multiselect("Tipo de nodo", tipos_todos, default=tipos_todos)
    peso_max = max([a["peso"] for a in aristas] + [1])
    peso_min = st.slider("Peso mínimo de co-mención", 1, max(peso_max, 2), min(2, peso_max))

st.warning(
    "Los hechos y relaciones se extrajeron automáticamente de informes SIES con un modelo local; "
    "contrástalos con el informe fuente antes de usarlos."
)

vis_nodos, vis_aristas = gd.filtrar(nodos, aristas, set(tipos), peso_min)
if not vis_nodos:
    st.info("Selecciona al menos un tipo de nodo.")
    st.stop()

_nodos_js = [
    {
        "id": n["id"],
        "label": n["label"][:25],
        "color": colores[n["tipo"]],
        "value": 1 + n["n_hechos"],
        "title": f"{n['id']} · {n['tipo']} · {n['n_hechos']} hechos · {n['n_menciones']} menciones",
    }
    for n in vis_nodos
]
_aristas_js = [
    {
        "from": a["origen"],
        "to": a["destino"],
        "width": 2 if a["directa"] else max(0.5, a["peso"] * 0.5),
        "color": {"color": PALETA[0] if a["directa"] else "#94A3B8", "opacity": 0.8 if a["directa"] else 0.5},
        "label": a["valor"] if a["directa"] else "",
        "title": f"Relación directa: {a['valor']}"
        if a["directa"]
        else f"{a['peso']} documento(s) compartido(s)",
    }
    for a in vis_aristas
]
_HTML = """<div id="red" style="height:600px;border:1px solid #D9D4CF;border-radius:12px;
background:#FCFAFA"></div>
<script src="https://unpkg.com/vis-network@9.1.9/standalone/umd/vis-network.min.js"></script>
<script>
new vis.Network(document.getElementById('red'),
  {nodes: new vis.DataSet(%s), edges: new vis.DataSet(%s)},
  {physics: {stabilization: {iterations: 150}, barnesHut: {gravitationalConstant: -3500, springLength: 200}},
   nodes: {shape: 'dot', font: {size: 12}}, edges: {smooth: {type: 'continuous'}},
   interaction: {hover: true, navigationButtons: true}});
</script>"""
# json.dumps may emit "</script>" inside labels; escape the slash to keep the HTML intact
_cargar = lambda x: json.dumps(x, ensure_ascii=False).replace("</", "<\\/")  # noqa: E731
components.html(_HTML % (_cargar(_nodos_js), _cargar(_aristas_js)), height=620)

leyenda = " · ".join(f'<span style="color:{colores[t]}">●</span> {t}' for t in tipos_todos)
st.markdown(
    f'{leyenda}<br><span style="color:{PALETA[0]}">━</span> Relación directa · '
    '<span style="color:#94A3B8">━</span> Co-ocurrencia (mismo documento; el grosor indica cuántos)',
    unsafe_allow_html=True,
)
st.caption(f"{len(vis_nodos)} nodos · {len(vis_aristas)} vínculos visibles.")

st.subheader("Ficha de entidad")
nombre = st.selectbox("Entidad", sorted(n["id"] for n in vis_nodos))
hechos, menciones = gd.ficha_entidad(datos, nombre)
st.markdown(f"**Hechos extraídos ({len(hechos)})**")
if hechos:
    st.dataframe(pd.DataFrame(hechos), hide_index=True, width="stretch")
else:
    st.caption("Sin hechos registrados.")
st.markdown(f"**Menciones ({len(menciones)})**")
if menciones:
    st.dataframe(pd.DataFrame(menciones), hide_index=True, width="stretch")
fuente("Fuente: informes SIES procesados en sies-dashboard (extracción automática, modelo llama3.2:3b).")
