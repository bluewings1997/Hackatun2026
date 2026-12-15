"""Análisis del entregable de financiamiento: orden de respaldos y flujo de caja.

Es una proyección simple para ordenar la conversación, no una recomendación
de endeudamiento. Siempre la revisa una persona contadora.
"""

import pandas as pd

COLUMNAS = ["fecha", "tipo", "categoria", "monto", "respaldo"]
MESES_BASE = 6
BAJA_PRUDENTE = 0.10  # escenario prudente: los ingresos bajan 10%


class ArchivoInvalido(ValueError):
    """El archivo no se puede analizar. El mensaje se muestra a la persona."""


def preparar(datos: pd.DataFrame) -> pd.DataFrame:
    """Revisa el archivo y avisa con claridad qué hay que corregir."""
    faltan = [c for c in COLUMNAS if c not in datos.columns]
    if faltan:
        raise ArchivoInvalido(f"Faltan estas columnas: {', '.join(faltan)}")
    if datos.empty:
        raise ArchivoInvalido("El archivo no tiene movimientos")

    limpio = datos[COLUMNAS].copy()
    limpio["fecha"] = pd.to_datetime(limpio["fecha"], errors="coerce")
    limpio["monto"] = pd.to_numeric(limpio["monto"], errors="coerce")
    for columna in ("tipo", "respaldo"):
        limpio[columna] = limpio[columna].astype(str).str.strip().str.lower().replace("sí", "si")

    problemas = {
        "fecha inválida": limpio["fecha"].isna(),
        "monto vacío, cero o negativo": ~(limpio["monto"] > 0),
        "tipo distinto de ingreso o gasto": ~limpio["tipo"].isin(["ingreso", "gasto"]),
    }
    for nombre, filas in problemas.items():
        if filas.any():
            numeros = ", ".join(str(i + 2) for i in limpio.index[filas][:5])
            raise ArchivoInvalido(f"Hay filas con {nombre}. Revisa la fila {numeros} del archivo")
    return limpio


def flujo_mensual(mov: pd.DataFrame) -> pd.DataFrame:
    """Una fila por mes con ingresos, gastos y lo que quedó."""
    mes = mov["fecha"].dt.to_period("M")
    tabla = mov.pivot_table(index=mes, columns="tipo", values="monto", aggfunc="sum", fill_value=0)
    tabla = tabla.reindex(columns=["ingreso", "gasto"], fill_value=0)
    completos = pd.period_range(tabla.index.min(), tabla.index.max(), freq="M")
    tabla = tabla.reindex(completos, fill_value=0)
    tabla["neto"] = tabla["ingreso"] - tabla["gasto"]
    tabla.index.name = "mes"
    return tabla


def respaldos(mov: pd.DataFrame) -> dict:
    """Cuántos gastos no tienen boleta o factura y en qué categorías."""
    gastos = mov[mov["tipo"] == "gasto"]
    sin_respaldo = gastos[gastos["respaldo"] != "si"]
    total = gastos["monto"].sum()
    return {
        "cantidad": len(sin_respaldo),
        "monto": float(sin_respaldo["monto"].sum()),
        "porcentaje": float(sin_respaldo["monto"].sum() / total) if total else 0.0,
        "por_categoria": sin_respaldo.groupby("categoria")["monto"].agg(["count", "sum"])
                                     .sort_values("sum", ascending=False),
    }


def proyectar(flujo: pd.DataFrame, caja_actual: float, meses: int = 6) -> pd.DataFrame:
    """Proyecta la caja con el promedio de los últimos 6 meses, en dos escenarios."""
    base = flujo.tail(MESES_BASE)
    ingreso, gasto = base["ingreso"].mean(), base["gasto"].mean()
    netos = {"Esperado": ingreso - gasto, "Prudente": ingreso * (1 - BAJA_PRUDENTE) - gasto}
    ultimo = flujo.index.max()
    filas = []
    for escenario, neto in netos.items():
        for n in range(meses + 1):  # n = 0 es la caja de hoy
            filas.append({"mes": ultimo + n, "escenario": escenario, "caja": caja_actual + neto * n})
    return pd.DataFrame(filas)


def mes_sin_caja(proyeccion: pd.DataFrame, escenario: str):
    """Primer mes en que la caja queda bajo cero, o None."""
    filas = proyeccion[(proyeccion["escenario"] == escenario) & (proyeccion["caja"] < 0)]
    return None if filas.empty else filas["mes"].min()


def brechas(mov: pd.DataFrame, flujo: pd.DataFrame, proyeccion: pd.DataFrame) -> list[str]:
    """Lo que conviene resolver antes de volver a pedir un crédito."""
    lista = []
    sin = respaldos(mov)
    if sin["cantidad"]:
        lista.append(
            f"Conseguir respaldo de {sin['cantidad']} gastos, "
            f"que suman {sin['porcentaje']:.0%} del gasto total."
        )
    negativos = int((flujo["neto"] < 0).sum())
    if negativos:
        lista.append(f"Explicar {negativos} de {len(flujo)} meses en que salió más dinero del que entró.")
    quiebre = mes_sin_caja(proyeccion, "Prudente")
    if quiebre is not None:
        lista.append(
            f"Preparar un plan por si las ventas bajan {BAJA_PRUDENTE:.0%}: "
            f"la caja quedaría bajo cero en {nombre_mes(quiebre)}."
        )
    return lista


NOMBRES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def nombre_mes(periodo: pd.Period) -> str:
    return f"{NOMBRES[periodo.month - 1]} {periodo.year}"
