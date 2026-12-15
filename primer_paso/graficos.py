"""Gráficos de la demo. Colores elegidos para distinguirse también con daltonismo."""

import altair as alt
import pandas as pd

from primer_paso.finanzas import nombre_mes

AZUL, NARANJO, ROJO = "#257de0", "#f47230", "#ec4647"
TINTA, GRIS, LINEA, BASE = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
ALTO = 260

# 1500000 -> $1,5 M (formato chileno)
EJE_PESOS = "replace(format(datum.value / 1e6, '$.1f'), '.', ',') + ' M'"


def _pesos(valor: float) -> str:
    signo = "-" if valor < 0 else ""
    return f"{signo}${abs(valor):,.0f}".replace(",", ".")


def _estilo(grafico):
    return (grafico.properties(height=ALTO, background="#ffffff")
            .configure_view(stroke=None)
            .configure_axis(labelColor=GRIS, titleColor=GRIS, gridColor=LINEA,
                            domainColor=BASE, tickColor=BASE, labelFontSize=12)
            .configure_legend(labelColor=TINTA, title=None, orient="top", labelFontSize=12))


def neto_mensual(flujo: pd.DataFrame):
    datos = pd.DataFrame({
        "mes": [nombre_mes(m) for m in flujo.index],
        "neto": flujo["neto"].astype(float).to_list(),
    })
    datos["texto"] = datos["neto"].map(_pesos)
    barras = alt.Chart(datos).mark_bar(size=16, cornerRadiusEnd=4).encode(
        x=alt.X("mes:N", sort=None, title=None, axis=alt.Axis(labelAngle=-45, grid=False, ticks=False)),
        y=alt.Y("neto:Q", title=None, axis=alt.Axis(labelExpr=EJE_PESOS, tickCount=5, domain=False, ticks=False)),
        color=alt.condition("datum.neto >= 0", alt.value(AZUL), alt.value(ROJO)),
        tooltip=[alt.Tooltip("mes:N", title="Mes"), alt.Tooltip("texto:N", title="Quedó")],
    )
    cero = alt.Chart(pd.DataFrame({"y": [0]})).mark_rule(color=BASE).encode(y="y:Q")
    return _estilo(barras + cero)


def _lineas(datos: pd.DataFrame, x, y, escala, tooltip):
    """Líneas con puntos que aparecen al pasar el mouse."""
    cerca = alt.selection_point(nearest=True, on="pointerover", fields=[x.shorthand.split(":")[0]], empty=False)
    color = alt.Color("serie:N", scale=escala, sort=None)
    linea = alt.Chart(datos).mark_line(strokeWidth=2, strokeJoin="round", strokeCap="round").encode(x=x, y=y, color=color)
    puntos = alt.Chart(datos).mark_circle(size=90, stroke="#ffffff", strokeWidth=2).encode(
        x=x, y=y, color=color, tooltip=tooltip,
        opacity=alt.condition(cerca, alt.value(1), alt.value(0)),
    ).add_params(cerca)
    return linea + puntos


def caja_proyectada(proyeccion: pd.DataFrame):
    datos = pd.DataFrame({
        "mes": [nombre_mes(m) for m in proyeccion["mes"]],
        "serie": proyeccion["escenario"],
        "caja": proyeccion["caja"].astype(float),
    })
    datos["texto"] = datos["caja"].map(_pesos)
    x = alt.X("mes:N", sort=None, title=None, axis=alt.Axis(labelAngle=-45, grid=False, ticks=False))
    y = alt.Y("caja:Q", title=None, axis=alt.Axis(labelExpr=EJE_PESOS, tickCount=5, domain=False, ticks=False))
    escala = alt.Scale(domain=["Esperado", "Prudente"], range=[AZUL, NARANJO])
    lineas = _lineas(datos, x, y, escala, [
        alt.Tooltip("serie:N", title="Escenario"), alt.Tooltip("mes:N", title="Mes"), alt.Tooltip("texto:N", title="Caja")])
    cero = alt.Chart(pd.DataFrame({"y": [0]})).mark_rule(color=GRIS, strokeDash=[6, 4], strokeWidth=1.5).encode(y="y:Q")
    nota = alt.Chart(pd.DataFrame({"y": [0], "t": ["Sin caja ($0)"]})).mark_text(
        align="left", baseline="top", dx=4, dy=5, color=GRIS, fontSize=12).encode(x=alt.value(0), y="y:Q", text="t:N")
    return _estilo(cero + nota + lineas)


def guias(resultado: pd.DataFrame):
    nombres = {"necesarios": "Guías necesarios", "formados": "Guías formados aquí"}
    datos = resultado.melt("mes", list(nombres), var_name="serie", value_name="cantidad")
    datos["serie"] = datos["serie"].map(nombres)
    datos["texto"] = datos["cantidad"].map(lambda v: f"{v:.1f}".replace(".", ","))
    x = alt.X("mes:Q", title="Mes", scale=alt.Scale(domain=[1, int(resultado["mes"].max())], nice=False),
              axis=alt.Axis(grid=False, tickCount=12, format="d"))
    y = alt.Y("cantidad:Q", title=None, axis=alt.Axis(tickCount=5, domain=False, ticks=False))
    escala = alt.Scale(domain=list(nombres.values()), range=[NARANJO, AZUL])
    return _estilo(_lineas(datos, x, y, escala, [
        alt.Tooltip("serie:N", title="Serie"), alt.Tooltip("mes:Q", title="Mes"), alt.Tooltip("texto:N", title="Cantidad")]))
