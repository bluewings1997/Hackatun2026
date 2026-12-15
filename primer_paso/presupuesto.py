"""Presupuesto máximo de cada proyecto, a partir de las horas que estima el agente.

    valor sugerido = valor por hora del catálogo × horas estimadas
    valor mínimo   = lo que hace falta para que cada joven gane el mínimo por hora

El presupuesto es un tope: nunca se paga más que el valor sugerido. Si no alcanza para el
mínimo, el proyecto no avanza. Así, ajustar el precio no significa pagar mal.
"""

from math import ceil

from primer_paso import pago, reglas

PASO = 1_000  # los montos se redondean a miles


def estimar(tarea: dict, horas: int | None = None) -> dict:
    horas = horas or tarea["horas"]
    minimo = PASO
    while not pago.cumple_minimo(reglas.repartir_pago({**tarea, "pago": minimo})["por_persona"], horas / 2):
        minimo += PASO
    return {"horas": horas, "sugerido": round(tarea["pago"] * horas / tarea["horas"] / PASO) * PASO, "minimo": minimo}


def revisar(estimacion: dict, maximo: int) -> dict:
    """Dice si el tope alcanza, cuánto se pagaría y, si falta, para cuántas horas alcanza."""
    return {"alcanza": maximo >= estimacion["minimo"], "pago": min(maximo, estimacion["sugerido"]),
            "horas_posibles": int(estimacion["horas"] * maximo / estimacion["minimo"])}


def aplicar(pedido: dict, estimacion: dict, maximo: int) -> dict:
    """Deja en el pedido las horas, el plazo y el pago acordados."""
    pedido["dias"] = ceil(pedido["dias"] * estimacion["horas"] / pedido["horas"])
    pedido.update(horas=estimacion["horas"], pago=revisar(estimacion, maximo)["pago"], maximo=maximo)
    return pedido
