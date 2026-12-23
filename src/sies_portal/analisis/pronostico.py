"""Forecast of undergraduate first-year enrolment by group and modality, with a rolling-origin backtest.

Every model gets only the years up to its origin. The published forecast uses the model with the lowest
backtest error, and its intervals come from the errors that same model made in the past.
"""

from itertools import product

import numpy as np
import pandas as pd

CRUCH = "Universidades CRUCH, presencial"
NO_CRUCH = "Universidades fuera del CRUCH, presencial"
U_DISTANCIA = "Universidades, a distancia"
TP = "Técnico-profesional, presencial"
TP_DISTANCIA = "Técnico-profesional, a distancia"
SERIES = (CRUCH, NO_CRUCH, U_DISTANCIA, TP, TP_DISTANCIA)
TOTAL = "Total"

PREGRADO = "Pregrado"
DESDE = 2011  # first year with modality
HORIZONTE = 3
PRIMER_ORIGEN = 2016  # six years of history for the first test
COBERTURA = 0.8
# In 2026 the first-year students of CFT INACAP (26,602 in 2025) moved to IP INACAP (+25,912).
CONTINUADORAS = {430: 100}
VENTANA_DERIVA = 5
MINIMO_IES = 20  # smaller institution-modality units keep their level: their growth rates are noise


def panel_objetivo(matricula: pd.DataFrame, grupos: pd.DataFrame) -> pd.DataFrame:
    """First-year undergraduates per institution, series and year, with zeros where it had none."""
    m = matricula[(matricula["nivel_global"] == PREGRADO) & (matricula["anio"] >= DESDE)]
    codigo = m["codigo_de_institucion"].astype("int64")
    cruch = set(grupos.loc[(grupos["dimension"] == "cruch") & (grupos["grupo"] == "CRUCH"), "codigo_ies"])
    es_tipo = grupos["dimension"] == "tipo"
    universidades = set(grupos.loc[es_tipo & (grupos["grupo"] == "Universidad"), "codigo_ies"])
    presencial, universidad = m["modalidad"] == "Presencial", codigo.isin(universidades)
    serie = np.select(
        [universidad & presencial & codigo.isin(cruch), universidad & presencial, universidad, presencial],
        [CRUCH, NO_CRUCH, U_DISTANCIA, TP],
        default=TP_DISTANCIA,
    )
    largo = pd.DataFrame(
        {
            "codigo": codigo.replace(CONTINUADORAS).to_numpy(),
            "serie": serie,
            "anio": m["anio"].astype("int64").to_numpy(),
            "valor": m["total_matricula_primer_ano"].astype("float64").to_numpy(),
        }
    )
    ancho = largo.pivot_table(
        index=["codigo", "serie"], columns="anio", values="valor", aggfunc="sum", fill_value=0.0
    )
    return ancho.stack().rename("valor").reset_index()


def series(panel: pd.DataFrame) -> pd.DataFrame:
    """Year by series table."""
    return (
        panel.pivot_table(index="anio", columns="serie", values="valor", aggfunc="sum", fill_value=0.0)
        .reindex(columns=list(SERIES), fill_value=0.0)
        .rename_axis(columns=None)
    )


# --- models of one series: history -> next `h` years -------------------------------------------------


def ingenuo(y: np.ndarray, h: int) -> np.ndarray:
    """Next years equal the last one: the bar every other model has to clear."""
    return np.repeat(y[-1], h).astype(float)


def deriva(y: np.ndarray, h: int) -> np.ndarray:
    """Average yearly growth of the last years, carried on."""
    z = np.log(np.maximum(y[-(VENTANA_DERIVA + 1) :], 1.0))
    return y[-1] * np.exp((z[-1] - z[0]) / (len(z) - 1) * np.arange(1, h + 1))


def tendencia_amortiguada(y: np.ndarray, h: int) -> np.ndarray:
    """Holt's damped trend on logs; parameters minimise the one-step error inside the history."""
    z = np.log(np.maximum(y, 1.0))
    mejor = (np.inf, z[-1], 0.0, 0.8)
    for alfa, beta, phi in product((0.3, 0.5, 0.7, 0.9, 1.0), (0.05, 0.1, 0.2, 0.4, 0.6), (0.8, 0.9, 0.98)):
        nivel, tendencia, error = z[0], z[1] - z[0], 0.0
        for valor in z[1:]:
            previsto = nivel + phi * tendencia
            error += (valor - previsto) ** 2
            nuevo = previsto + alfa * (valor - previsto)
            tendencia = beta * (nuevo - nivel) + (1 - beta) * phi * tendencia
            nivel = nuevo
        if error < mejor[0]:
            mejor = (error, nivel, tendencia, phi)
    _, nivel, tendencia, phi = mejor
    return np.exp(nivel + tendencia * np.cumsum(phi ** np.arange(1, h + 1)))


# --- model across institutions -----------------------------------------------------------------------


def _rasgos(ancho: pd.DataFrame, t: int) -> pd.DataFrame:
    """What was known in year `t` about each institution-series unit."""
    log = np.log(ancho.clip(lower=1.0))
    por_serie = np.log(ancho.groupby(level="serie").sum().clip(lower=1.0))
    serie = ancho.index.get_level_values("serie")
    return pd.DataFrame(
        {
            "tamano": log[t],
            "cambio_1": log[t] - log[t - 1],
            "cambio_2": log[t - 1] - log[t - 2] if t - 2 in log else np.nan,
            "cambio_serie_1": (por_serie[t] - por_serie[t - 1]).reindex(serie).to_numpy(),
            "peso_en_serie": log[t] - por_serie[t].reindex(serie).to_numpy(),
            "a_distancia": serie.isin([U_DISTANCIA, TP_DISTANCIA]).astype(int),
            "tecnico_profesional": serie.isin([TP, TP_DISTANCIA]).astype(int),
        },
        index=ancho.index,
    )


def boosting(panel: pd.DataFrame, origen: int, h: int = HORIZONTE) -> pd.DataFrame:
    """Gradient boosting on the growth of every institution, added up to the series."""
    from sklearn.ensemble import HistGradientBoostingRegressor

    ancho = panel[panel["anio"] <= origen].pivot(index=["codigo", "serie"], columns="anio", values="valor")
    primero = int(ancho.columns.min())
    filas, objetivos, pesos = [], [], []
    for t in range(primero + 1, origen):
        activos = ancho[t] >= MINIMO_IES
        rasgos = _rasgos(ancho, t)[activos]
        for paso in range(1, min(h, origen - t) + 1):
            cambio = np.log(ancho.loc[activos, t + paso].clip(lower=1.0)) - rasgos["tamano"]
            filas.append(rasgos.assign(paso=paso))
            objetivos.append(cambio.clip(-1.5, 1.5))
            pesos.append(np.sqrt(ancho.loc[activos, t]))
    modelo = HistGradientBoostingRegressor(
        max_iter=120, learning_rate=0.05, max_leaf_nodes=8, min_samples_leaf=20, random_state=0
    ).fit(pd.concat(filas), pd.concat(objetivos), sample_weight=pd.concat(pesos))

    actuales = _rasgos(ancho, origen)
    grandes = ancho[origen] >= MINIMO_IES
    salida = {}
    for paso in range(1, h + 1):
        futuro = ancho[origen].copy()
        futuro[grandes] *= np.exp(modelo.predict(actuales[grandes].assign(paso=paso)))
        salida[origen + paso] = futuro.groupby(level="serie").sum()
    return pd.DataFrame(salida).T.reindex(columns=list(SERIES), fill_value=0.0)


DE_SERIE = {"ingenuo": ingenuo, "deriva": deriva, "tendencia_amortiguada": tendencia_amortiguada}
MODELOS = {
    "ingenuo": "Ingenuo (repite el último año)",
    "deriva": "Crecimiento medio de 5 años",
    "tendencia_amortiguada": "Tendencia amortiguada",
    "boosting": "Gradient boosting por institución",
    "promedio": "Promedio de tres métodos",
}


def pronosticar(panel: pd.DataFrame, origen: int, modelo: str, h: int = HORIZONTE) -> pd.DataFrame:
    """Year by series forecast made with the data up to `origen`."""
    if modelo == "promedio":
        partes = [pronosticar(panel, origen, m, h) for m in ("deriva", "tendencia_amortiguada", "boosting")]
        return sum(partes) / len(partes)
    if modelo == "boosting":
        tabla = boosting(panel, origen, h)
    else:
        historia = series(panel[panel["anio"] <= origen])
        tabla = pd.DataFrame({s: DE_SERIE[modelo](historia[s].to_numpy(), h) for s in SERIES})
        tabla.index = range(origen + 1, origen + h + 1)
    return tabla.rename_axis(index="anio", columns=None)


# --- evaluation ----------------------------------------------------------------------------------------


def backtest(panel: pd.DataFrame, desde: int = PRIMER_ORIGEN, h: int = HORIZONTE) -> pd.DataFrame:
    """Forecast from every past origin and compare with what happened."""
    reales = series(panel)
    ultimo = int(reales.index.max())
    reales[TOTAL] = reales.sum(axis=1)
    partes = []
    for origen, modelo in product(range(desde, ultimo), MODELOS):
        tabla = pronosticar(panel, origen, modelo, h)
        tabla[TOTAL] = tabla.sum(axis=1)
        largo = tabla.loc[tabla.index <= ultimo].melt(
            ignore_index=False, var_name="serie", value_name="pronostico"
        )
        largo = largo.reset_index().assign(modelo=modelo, origen=origen)
        largo["real"] = [reales.loc[a, s] for a, s in zip(largo["anio"], largo["serie"], strict=True)]
        partes.append(largo)
    todo = pd.concat(partes, ignore_index=True)
    todo["horizonte"] = todo["anio"] - todo["origen"]
    return todo[["modelo", "serie", "origen", "horizonte", "anio", "real", "pronostico"]]


def metricas(bt: pd.DataFrame, por: list[str]) -> pd.DataFrame:
    """MAE (students), MAPE (%) and WAPE (total error over total enrolment, %)."""
    error = (bt["pronostico"] - bt["real"]).abs()
    d = bt[por].assign(error=error, real=bt["real"], relativo=error / bt["real"].where(bt["real"] > 0) * 100)
    r = d.groupby(por, sort=False).agg(
        mae=("error", "mean"),
        mape=("relativo", "mean"),
        suma_error=("error", "sum"),
        suma_real=("real", "sum"),
        casos=("error", "size"),
    )
    r["wape"] = r["suma_error"] / r["suma_real"] * 100
    return r.drop(columns=["suma_error", "suma_real"]).reset_index()


def elegir(bt: pd.DataFrame) -> str:
    """Model with the lowest WAPE over all series and horizons."""
    por_modelo = metricas(bt[bt["serie"] != TOTAL], ["modelo"]).set_index("modelo")["wape"]
    return str(por_modelo.idxmin())


def lectura_ventaja(elegido: float, ingenuo: float) -> str:
    """Plain reading of the improvement over repeating the last value."""
    mejora = 1 - elegido / ingenuo
    if mejora <= 0:
        return "Ningún método superó a repetir el último dato."
    return "La ventaja es pequeña." if mejora < 0.15 else "La ventaja es clara."


def eleccion_en_vivo(bt: pd.DataFrame, minimo_origenes: int = 3) -> pd.DataFrame:
    """Honest check of the choice: at each origin pick with the errors known by then, then see how it did."""
    partes = []
    primero = int(bt["origen"].min())
    for origen in sorted(bt["origen"].unique()):
        if origen < primero + minimo_origenes:
            continue
        conocido = bt[bt["anio"] <= origen]
        elegido = elegir(conocido)
        caso = bt[(bt["origen"] == origen) & (bt["modelo"] == elegido)]
        partes.append(caso.assign(ultimo_error_usado=int(conocido["anio"].max())))
    return pd.concat(partes, ignore_index=True)


def _clase(serie: pd.Series) -> pd.Series:
    """Series that share their error distribution: ten cases each are too few on their own."""
    return serie.map({U_DISTANCIA: "distancia", TP_DISTANCIA: "distancia", TOTAL: "total"}).fillna(
        "presencial"
    )


def _radio(bt: pd.DataFrame, cobertura: float) -> pd.Series:
    """Half-width of the interval on logs per class and horizon (conformal quantile of past errors)."""
    error = np.log(bt["real"].clip(lower=1.0) / bt["pronostico"].clip(lower=1.0)).abs()
    tabla = error.groupby([_clase(bt["serie"]), bt["horizonte"]]).apply(
        lambda e: np.sort(e)[min(int(np.ceil((len(e) + 1) * cobertura)), len(e)) - 1]
    )
    return tabla.groupby(level=0).cummax()  # further ahead is never more certain


def _con_intervalo(d: pd.DataFrame, radio: pd.Series) -> pd.DataFrame:
    claves = pd.MultiIndex.from_arrays([_clase(d["serie"]), d["horizonte"]])
    factor = np.exp(radio.reindex(claves).to_numpy())
    return d.assign(inferior=d["pronostico"] / factor, superior=d["pronostico"] * factor)


def cobertura_observada(bt: pd.DataFrame, modelo: str, cobertura: float = COBERTURA) -> float:
    """Share of past values inside intervals built without the errors of their own origin."""
    propio = bt[bt["modelo"] == modelo]
    dentro = []
    for origen in propio["origen"].unique():
        radio = _radio(propio[propio["origen"] != origen], cobertura)
        d = _con_intervalo(propio[propio["origen"] == origen], radio).dropna(subset=["inferior"])
        dentro.append(d["real"].between(d["inferior"], d["superior"]))
    return float(pd.concat(dentro).mean() * 100)


def futuro(panel: pd.DataFrame, bt: pd.DataFrame, modelo: str, cobertura: float = COBERTURA) -> pd.DataFrame:
    """Forecast after the last published year, with its interval."""
    origen = int(panel["anio"].max())
    tabla = pronosticar(panel, origen, modelo)
    tabla[TOTAL] = tabla.sum(axis=1)
    largo = tabla.melt(ignore_index=False, var_name="serie", value_name="pronostico").reset_index()
    largo["horizonte"] = largo["anio"] - origen
    return _con_intervalo(largo, _radio(bt[bt["modelo"] == modelo], cobertura)).assign(modelo=modelo)


def tablas_pronostico(panel: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Published tables: history plus forecast, and every backtest case."""
    bt = backtest(panel)
    adelante = futuro(panel, bt, elegir(bt)).rename(columns={"pronostico": "valor"}).assign(tipo="pronostico")
    historia = series(panel)
    historia[TOTAL] = historia.sum(axis=1)
    observado = historia.melt(ignore_index=False, var_name="serie", value_name="valor").reset_index()
    todo = pd.concat([observado.assign(tipo="observado"), adelante], ignore_index=True)
    columnas = ["serie", "anio", "tipo", "valor", "inferior", "superior", "modelo"]
    return {"pronostico": todo[columnas], "pronostico_backtest": bt}
