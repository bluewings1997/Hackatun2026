"""Reglas del producto: qué se puede publicar, entregar y cerrar."""

# El guía partió como aprendiz en la plataforma: enseña y revisa.
# El validador es un profesional titulado: firma antes de entregar a la pyme.
REPARTO = {"equipo": 0.65, "guia": 0.10, "validador": 0.10, "plataforma": 0.15}

# Estados por los que pasa una misión y a cuáles puede avanzar.
TRANSICIONES = {
    "Borrador": {"Publicada"},
    "Publicada": {"Con equipo"},
    "Con equipo": {"En curso"},
    "En curso": {"En revisión"},
    "En revisión": {"En curso", "Aprobada"},
    "Aprobada": {"Cerrada"},
    "Cerrada": set(),
}

# Un entregable pasa por dos revisiones: primero el guía y luego el validador.
EN_REVISION, CON_COMENTARIOS = "En revisión", "Con comentarios"
REVISADO, APROBADO = "Revisado por guía", "Aprobado"


class ReglaIncumplida(ValueError):
    """Se intentó hacer algo que las reglas no permiten."""


def validar_publicacion(mision: dict) -> None:
    """Sin pago, plazo, alcance y aprendizaje no hay misión."""
    if not mision.get("pago", 0) > 0:
        raise ReglaIncumplida("Una misión no se publica sin pago")
    if not mision.get("plazo_dias", 0) > 0:
        raise ReglaIncumplida("Falta definir el plazo")
    if not mision.get("entregables"):
        raise ReglaIncumplida("Falta definir los entregables")
    if not mision.get("habilidades"):
        raise ReglaIncumplida("La misión debe desarrollar al menos una habilidad")


def repartir_pago(total: int, integrantes: int) -> dict:
    """Divide el pago en pesos enteros; la suma siempre calza con el total."""
    guia = round(total * REPARTO["guia"])
    validador = round(total * REPARTO["validador"])
    por_persona = round(total * REPARTO["equipo"]) // integrantes
    return {
        "por_persona": por_persona,
        "guia": guia,
        "validador": validador,
        "plataforma": total - guia - validador - por_persona * integrantes,
    }


def cambiar_estado(actual: str, nuevo: str, *, entregables=None, pago_confirmado=False) -> str:
    """Avanza la misión solo si el paso está permitido."""
    if nuevo not in TRANSICIONES[actual]:
        raise ReglaIncumplida(f"No se puede pasar de {actual} a {nuevo}")
    if nuevo == "Aprobada" and (not entregables or any(e["estado"] != APROBADO for e in entregables.values())):
        raise ReglaIncumplida("Quedan entregables sin aprobar")
    if nuevo == "Cerrada" and not pago_confirmado:
        raise ReglaIncumplida("La misión no se cierra hasta confirmar el pago")
    return nuevo


def firmar(entregables: dict) -> None:
    """El validador firma todo junto, solo si el guía ya revisó cada entregable."""
    if not entregables or any(e["estado"] != REVISADO for e in entregables.values()):
        raise ReglaIncumplida("El guía debe revisar todos los entregables antes de la firma")
    for entregable in entregables.values():
        entregable["estado"] = APROBADO


def visibles_para_pyme(entregables: dict) -> list[str]:
    """La pyme solo ve lo que ya fue aprobado."""
    return [clave for clave, e in entregables.items() if e["estado"] == APROBADO]


def salud(pyme: dict, cumple: set[str]) -> dict[str, int]:
    """Porcentaje de revisiones cumplidas en cada área.

    Mide orden interno, no resultados económicos.
    """
    return {
        area: round(100 * len(cumple & set(info["revisiones"])) / len(info["revisiones"]))
        for area, info in pyme["areas"].items()
    }


def crear_pasaporte(joven: dict, mision: dict, guia: dict, rubro: str, aportes: list[dict],
                    habilidades: dict, nivel: str) -> str:
    """Texto que el joven puede compartir.

    Solo indica el rubro: no incluye el nombre de la pyme ni sus cifras.
    """
    lineas = [
        f"# Pasaporte de experiencia: {joven['nombre']}",
        "",
        f"**{joven['especialidad']}** · {joven['estudios']} · Nivel {nivel}",
        "",
        f"## Misión: {mision['titulo']}",
        f"Pyme del rubro {rubro.lower()} · plazo de {mision['plazo_dias']} días",
        "",
        "### Qué hice",
    ]
    for aporte in aportes:
        nombres = ", ".join(habilidades[h]["nombre"] for h in aporte["habilidades"])
        detalle = f" Demostró: {nombres}." if nombres else ""
        lineas.append(f"- **{aporte['titulo']}** ({aporte['rol'].lower()}).{detalle}")
    validador = mision["validador"]
    lineas += [
        "",
        f"Acompañó y revisó: {guia['nombre']}, guía de {guia['especialidad']}.",
        f"Validó: {validador['nombre']}, {validador['profesion'].lower()}.",
        "",
        "_Documento de demostración con datos ficticios._",
    ]
    return "\n".join(lineas)
