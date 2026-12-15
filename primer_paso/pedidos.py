"""Buen requerimiento: convierte un subproblema en un pedido que se puede cumplir.

Un pedido claro responde seis preguntas. Si falta una, no se publica: un pedido
confuso hace perder plata a la pyme y frustra a quien recién empieza.
"""

import copy
import re

from primer_paso.agente import normalizar

LISTO = "¿Cómo sabremos que está listo?"
DIAS_EXTRA_INSUMOS = 3  # si la pyme necesita ayuda para reunir lo que debe entregar
DIAS_SIN_APURO = 5

PALABRAS_VAGAS = {
    "mejor", "bonito", "bonita", "lindo", "linda", "rapido", "bueno", "buena", "bien", "harto", "harta",
    "pronto", "algo", "moderno", "moderna", "elegante", "facil", "perfecto", "perfecta", "lo antes posible",
}
NUMEROS = re.compile(r"\d|\b(un|una|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|todos|todas|cada)\b")


def redactar(subproblema: dict, motivo: str) -> dict:
    """Borrador del pedido a partir del catálogo y de lo que contó la persona."""
    pedido = copy.deepcopy(subproblema)
    pedido.update(motivo=motivo, tiene_insumos=None, sin_apuro=False, criterio_propio="")
    return pedido


def es_vago(texto: str) -> bool:
    """«Que quede bonito» es vago. «Que se lea en 3 tamaños de pantalla» se puede comprobar."""
    limpio = normalizar(texto)
    tiene_vaga = any(re.search(rf"\b{p}\b", limpio) for p in PALABRAS_VAGAS)
    return tiene_vaga and not NUMEROS.search(limpio)


def plazo(pedido: dict) -> int:
    extra = DIAS_EXTRA_INSUMOS if pedido["tiene_insumos"] is False else 0
    return pedido["dias"] + extra + (DIAS_SIN_APURO if pedido["sin_apuro"] else 0)


def criterios(pedido: dict) -> list[str]:
    """Condiciones que debe cumplir el trabajo para darse por terminado."""
    propio = pedido["criterio_propio"].strip()
    return pedido["listo_cuando"] + ([propio[0].upper() + propio[1:]] if propio else [])


def revisar(pedido: dict) -> list[dict]:
    """Las seis preguntas de un buen pedido, con su respuesta y lo que falta."""
    propio = pedido["criterio_propio"].strip()
    vago = bool(propio) and es_vago(propio)
    insumos = pedido["insumos"]
    if pedido["tiene_insumos"] is False:
        insumos += ". El equipo te ayudará a reunirlos"
    return [
        {"pregunta": "¿Qué necesitas?", "respuesta": pedido["recibiras"], "cumple": bool(pedido["recibiras"]),
         "consejo": "Describe qué quieres recibir."},
        {"pregunta": "¿Para qué?", "respuesta": f"Para {pedido['para']}", "cumple": bool(pedido["para"]),
         "consejo": "Explica en qué te ayudaría."},
        {"pregunta": LISTO, "respuesta": criterios(pedido),
         "cumple": bool(pedido["listo_cuando"]) and not vago,
         "consejo": f"«{propio}» se puede entender de muchas formas. Escribe algo que se pueda contar o ver, "
                    "por ejemplo: «Que se entienda en un celular»."},
        {"pregunta": "¿Qué debes entregar tú?", "respuesta": insumos, "cumple": pedido["tiene_insumos"] is not None,
         "consejo": "Cuéntanos si lo tienes a mano."},
        {"pregunta": "¿Qué no incluye?", "respuesta": pedido["no_incluye"], "cumple": bool(pedido["no_incluye"]),
         "consejo": "Define un límite para evitar malentendidos."},
        {"pregunta": "¿Cuándo y cuánto?", "respuesta": (plazo(pedido), pedido["pago"]),
         "cumple": pedido["pago"] > 0 and pedido["dias"] > 0, "consejo": "Falta definir el plazo o el pago."},
    ]


def esta_claro(pedido: dict) -> bool:
    return all(r["cumple"] for r in revisar(pedido))
