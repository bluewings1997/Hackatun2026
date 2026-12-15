"""Reglas del producto: cómo avanza una oportunidad desde que se publica hasta que se paga."""

from primer_paso import acuerdo, pago, pedidos

# La guía partió como aprendiz en la plataforma: enseña y revisa.
# El validador es un profesional titulado: firma lo tributario y lo legal.
# Si el pedido no necesita firma, ese 10% va al equipo joven.
REPARTO = {"equipo": 0.65, "guia": 0.10, "validador": 0.10, "plataforma": 0.15}

PUBLICADA, EN_CURSO, EN_REVISION = "Publicada", "En curso", "En revisión"
REVISADA, APROBADA, CERRADA = "Revisada", "Aprobada", "Cerrada"

TRANSICIONES = {
    PUBLICADA: {EN_CURSO},
    EN_CURSO: {EN_REVISION},
    EN_REVISION: {EN_CURSO, REVISADA},  # la guía devuelve con comentarios o da su visto bueno
    REVISADA: {APROBADA},
    APROBADA: {CERRADA},
    CERRADA: set(),
}


class ReglaIncumplida(ValueError):
    """Se intentó hacer algo que las reglas no permiten."""


def publicar(pedido: dict) -> dict:
    """Un pedido claro se transforma en una oportunidad para un equipo joven."""
    if not pedidos.esta_claro(pedido):
        raise ReglaIncumplida("El pedido todavía no está claro")
    if not pago.cumple_minimo(repartir_pago(pedido)["por_persona"], pedido["horas"] / 2):
        raise ReglaIncumplida("El pago por hora es menor que el mínimo")
    return {"pedido": pedido, "estado": PUBLICADA, "lidera": None, "apoya": None,
            "demostradas": {}, "comentario": "", "corregido": False, "firmado": False,
            "verificadas": set(), "acuerdos": {}, "fecha": "", "siguiente": None, "mejora": None,
            "reservado": False, "recomendacion": {"frases": [], "texto": ""}}


def avanzar(oportunidad: dict, nuevo: str, *, pagado: bool = False) -> None:
    """Cambia el estado solo si el paso está permitido."""
    actual = oportunidad["estado"]
    if nuevo not in TRANSICIONES[actual]:
        raise ReglaIncumplida(f"No se puede pasar de {actual} a {nuevo}")
    if nuevo == EN_CURSO and not oportunidad["lidera"]:
        raise ReglaIncumplida("Falta el equipo")
    if nuevo == EN_CURSO and not {oportunidad["lidera"], oportunidad["apoya"]} <= oportunidad["verificadas"]:
        raise ReglaIncumplida("Falta confirmar la identidad de una persona del equipo")
    if nuevo == EN_CURSO and not oportunidad["reservado"]:
        raise ReglaIncumplida("Falta que la pyme reserve el pago")
    if nuevo == EN_CURSO and acuerdo.faltan(oportunidad):
        raise ReglaIncumplida("Falta aceptar el acuerdo de reserva")
    if nuevo == APROBADA and oportunidad["pedido"]["firma"] and not oportunidad["firmado"]:
        raise ReglaIncumplida("Falta la firma de un profesional titulado")
    if nuevo == CERRADA and not pagado:
        raise ReglaIncumplida("No se cierra hasta confirmar el pago")
    oportunidad["estado"] = nuevo


def pasos_previos(oportunidad: dict, oportunidades: dict) -> list[str]:
    """Pedidos de la misma pyme que deben aprobarse antes de comenzar este."""
    return [p for p in oportunidad["pedido"]["necesita"]
            if p in oportunidades and oportunidades[p]["estado"] not in (APROBADA, CERRADA)]


def repartir_pago(pedido: dict) -> dict:
    """Divide el pago en pesos enteros; la suma siempre calza con el total."""
    total = pedido["pago"]
    guia = round(total * REPARTO["guia"])
    validador = round(total * REPARTO["validador"]) if pedido["firma"] else 0
    parte_equipo = REPARTO["equipo"] + (0 if pedido["firma"] else REPARTO["validador"])
    por_persona = round(total * parte_equipo) // 2
    return {"por_persona": por_persona, "guia": guia, "validador": validador,
            "plataforma": total - guia - validador - por_persona * 2}


def salud(pyme: dict, cumple: set[str]) -> dict[str, int]:
    """Porcentaje de revisiones cumplidas en cada área. Mide orden, no resultados económicos."""
    return {
        area: round(100 * len(cumple & set(info["revisiones"])) / len(info["revisiones"]))
        for area, info in pyme["areas"].items()
    }
