"""¿Cuánto gano y cuánto pierdo? Cuentas simples para la pyme y para cada joven.

Son ejemplos para decidir, no promesas. Los números de partida son ficticios y la persona
dueña los cambia por los suyos. Siempre se muestra también el caso en que nada mejora.

    pérdida al mes = cuántas veces pasa × cuánto cuesta cada vez × factor
    resultado      = pérdida al mes × meses que dura la mejora × parte que mejora − pago
"""

from datetime import date
from math import ceil

IVA = 0.19
# Retención de boletas de honorarios según el SII (Ley 21.133)
RETENCION = {2026: 0.1525, 2027: 0.16, 2028: 0.17}
SUPUESTO = 0.5  # mientras la persona dueña no diga cuánto mejoró, se estima la mitad
ESCENARIOS = {"Si nada mejora": 0.0, "Si mejora la mitad": 0.5, "Si mejora todo": 1.0}


def desde_movimientos(sin_respaldo: dict, meses: int) -> dict:
    """Reemplaza el ejemplo de facturas por lo que muestran los movimientos de la pyme."""
    return {"veces": round(sin_respaldo["cantidad"] / meses),
            "monto": round(sin_respaldo["monto"] / sin_respaldo["cantidad"], -3),
            "factor": IVA / (1 + IVA)}


def perdida_mensual(ejemplo: dict) -> int:
    monto = ejemplo["veces"] * ejemplo["monto"] * ejemplo["factor"]
    return int(round(monto, -3 if monto >= 10_000 else 0))  # en miles: es una estimación


def parte_que_mejoro(mejora: float | None) -> float:
    return SUPUESTO if mejora is None else mejora


def resultado(ejemplo: dict, pago: int, mejora: float) -> int:
    """Lo que queda después de pagar el trabajo. Negativo si no se recupera lo pagado."""
    return round(perdida_mensual(ejemplo) * ejemplo["meses"] * mejora) - pago


def meses_para_recuperar(ejemplos: list[dict], pago: int, mejora: float = 0.5) -> int | None:
    """Primer mes en que lo recuperado alcanza a cubrir el pago. None si no ocurre en 12 meses."""
    for mes in range(1, 13):
        if sum(perdida_mensual(e) * min(mes, e["meses"]) * mejora for e in ejemplos) >= pago:
            return mes
    return None


def liquido(bruto: int, horas: float, anio: int = 2026) -> dict:
    """Lo que llega a la cuenta de cada joven con boleta de honorarios."""
    tasa = RETENCION[min(max(anio, min(RETENCION)), max(RETENCION))]
    retencion = ceil(bruto * tasa)
    return {"bruto": bruto, "tasa": tasa, "retencion": retencion, "liquido": bruto - retencion,
            "por_hora": round(bruto / horas)}


def proyectar(bruto: int, al_mes: int, desde: date, meses: int = 6) -> list[dict]:
    """Lo que recibiría cada mes si mantiene el ritmo, desde el mes siguiente y con la retención de cada año."""
    filas, acumulado = [], 0
    for n in range(1, meses + 1):
        anio, mes = divmod(desde.year * 12 + desde.month - 1 + n, 12)
        cuenta = liquido(bruto, 1, anio)
        acumulado += cuenta["liquido"] * al_mes
        filas.append({"anio": anio, "mes": mes + 1, "tasa": cuenta["tasa"], "bruto": bruto * al_mes,
                      "retencion": cuenta["retencion"] * al_mes, "liquido": cuenta["liquido"] * al_mes, "acumulado": acumulado})
    return filas
