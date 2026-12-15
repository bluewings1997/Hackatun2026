"""Gamificación: una ruta donde quien parte sin experiencia llega a guiar a otros.

    Aprendiz  ->  Junior  ->  Referente  ->  Guía

Decisiones de diseño:
- Se sube de nivel con evidencia (trabajo aprobado), no con puntos.
- Los puntos nacen solo de trabajo aprobado, nunca de horas, velocidad o conexión.
- Corregir después de un comentario suma: equivocarse es parte de aprender.
- No hay ranking entre jóvenes.
- Los puntos NO influyen en qué misiones se recomiendan (ver equipos.py).
- Los puntos nunca reemplazan el pago.
- Un guía enseña y revisa, pero no reemplaza a un profesional titulado.
"""

PUNTOS = {
    "lidera": 50,
    "apoya": 25,
    "habilidad_nueva": 30,
    "corrige": 20,
    "mision_cerrada": 50,
    "guia_habilidad": 20,  # para el guía: alguien de su equipo demostró algo nuevo
}

EVALUACION_MINIMA = 4.0  # nota que los equipos ponen a quien los acompaña, de 1 a 5

NIVELES = [
    {"nombre": "Aprendiz", "misiones": 0, "habilidades": 0, "acompanadas": 0},
    {"nombre": "Junior", "misiones": 1, "habilidades": 2, "acompanadas": 0},
    {"nombre": "Referente", "misiones": 4, "habilidades": 5, "acompanadas": 0},
    {"nombre": "Guía", "misiones": 6, "habilidades": 6, "acompanadas": 2},
]

QUE_PUEDE_HACER = {
    "Aprendiz": "Hace misiones con apoyo en cada entregable",
    "Junior": "Lidera entregables dentro de su especialidad",
    "Referente": "Lidera misiones y acompaña junto a un guía",
    "Guía": "Forma equipos nuevos, revisa su trabajo y recibe pago por eso",
}

NIVELES_PYME = [(70, "Lista para crecer"), (40, "En marcha"), (0, "Ordenándose")]


def nivel_joven(misiones: int, habilidades: int, acompanadas: int = 0, evaluacion: float = 0) -> str:
    actual = NIVELES[0]["nombre"]
    for nivel in NIVELES:
        cumple = (misiones >= nivel["misiones"] and habilidades >= nivel["habilidades"]
                  and acompanadas >= nivel["acompanadas"])
        if nivel["nombre"] == "Guía" and evaluacion < EVALUACION_MINIMA:
            cumple = False
        if cumple:
            actual = nivel["nombre"]
    return actual


def siguiente_nivel(misiones: int, habilidades: int, acompanadas: int = 0, evaluacion: float = 0) -> str:
    """Explica con claridad qué falta para subir."""
    actual = nivel_joven(misiones, habilidades, acompanadas, evaluacion)
    posicion = [n["nombre"] for n in NIVELES].index(actual)
    if posicion == len(NIVELES) - 1:
        return "Llegó al último nivel: ya guía a otros jóvenes."
    meta = NIVELES[posicion + 1]
    faltan = []
    for cantidad, singular, plural in (
        (meta["misiones"] - misiones, "misión", "misiones"),
        (meta["habilidades"] - habilidades, "habilidad demostrada", "habilidades demostradas"),
        (meta["acompanadas"] - acompanadas, "equipo acompañado", "equipos acompañados"),
    ):
        if cantidad > 0:
            faltan.append(f"{cantidad} {singular if cantidad == 1 else plural}")
    if meta["nombre"] == "Guía" and evaluacion < EVALUACION_MINIMA:
        faltan.append(f"evaluación de {EVALUACION_MINIMA:.0f} o más")
    return f"Le falta para ser {meta['nombre']}: {', '.join(faltan)}."


def calcular_puntos(aportes: list[dict], nuevas: set[str]) -> list[dict]:
    """Detalle de puntos de una misión cerrada. Cada punto tiene un motivo visible."""
    detalle = []
    for aporte in aportes:
        detalle.append({"motivo": f"{aporte['rol']}: {aporte['titulo']}", "puntos": PUNTOS[aporte["rol"].lower()]})
        if aporte["corregido"]:
            detalle.append({"motivo": f"Mejoró tras comentarios: {aporte['titulo']}", "puntos": PUNTOS["corrige"]})
    if nuevas:
        detalle.append({"motivo": f"Habilidades demostradas por primera vez: {len(nuevas)}",
                        "puntos": PUNTOS["habilidad_nueva"] * len(nuevas)})
    detalle.append({"motivo": "Misión cerrada en equipo", "puntos": PUNTOS["mision_cerrada"]})
    return detalle


def puntos_guia(habilidades_formadas: int) -> int:
    """El guía suma cuando su equipo aprende, no cuando aprueba más rápido."""
    return PUNTOS["guia_habilidad"] * habilidades_formadas


def insignias_joven(misiones: int, aportes: list[dict], aprendidas: set[str]) -> list[dict]:
    """aprendidas = habilidades que no conocía antes de la misión y ahora demostró."""
    lista = []
    if misiones == 1:
        lista.append({"icono": ":material/flag:", "nombre": "Primera misión", "motivo": "Terminó su primer trabajo aprobado"})
    if aprendidas:
        lista.append({"icono": ":material/lightbulb:", "nombre": "Aprendió en terreno", "motivo": "Demostró algo que antes no sabía"})
    if any(a["corregido"] for a in aportes):
        lista.append({"icono": ":material/build:", "nombre": "Corrige y mejora", "motivo": "Usó los comentarios para mejorar"})
    lista.append({"icono": ":material/diversity_3:", "nombre": "Equipo mixto", "motivo": "Trabajó con otra especialidad"})
    return lista


def nivel_pyme(salud: dict[str, int]) -> str:
    promedio = sum(salud.values()) / len(salud)
    return next(nombre for minimo, nombre in NIVELES_PYME if promedio >= minimo)


def insignias_pyme(pago_confirmado: bool, trato: int | None, primer_empleo: bool) -> list[dict]:
    """El trato lo evalúan los jóvenes, de 1 a 5."""
    lista = []
    if pago_confirmado:
        lista.append({"icono": ":material/payments:", "nombre": "Pagó la misión", "motivo": "El pago quedó confirmado"})
    if trato is not None and trato >= 4:
        lista.append({"icono": ":material/handshake:", "nombre": "Buen lugar para aprender", "motivo": f"El equipo evaluó el trato con {trato} de 5"})
    if primer_empleo:
        lista.append({"icono": ":material/rocket_launch:", "nombre": "Abrió una puerta", "motivo": "Dio una primera experiencia"})
    return lista
