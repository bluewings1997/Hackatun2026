"""Armador de equipos: elige la dupla que cumple el pedido y más crece con él.

Puntaje = 60% crecimiento joven + 40% cobertura del pedido.

Cada dupla junta dos especialidades distintas: una persona lidera porque conoce
la habilidad principal y la otra apoya y aprende de un área nueva.

No usa edad, nombre, comuna, puntos ni nivel: si los usara, volvería a ganar
quien ya tiene más oportunidades.
"""

from itertools import combinations

PESO_CRECIMIENTO = 0.6
PESO_COBERTURA = 0.4
COBERTURA_MINIMA = 0.6  # parte de las habilidades del pedido que el equipo ya conoce


def avance(joven: dict, habilidad: str) -> float:
    """Cuánto avanza la persona en una habilidad al hacer el trabajo."""
    if habilidad in joven["demostradas"]:
        return 0.0  # ya tiene evidencia
    if habilidad in joven["conocidas"]:
        return 0.5  # la sabe, pero no puede demostrarla
    return 1.0  # es nueva


def crecimiento(joven: dict, pedido: dict, habilidades: dict) -> float:
    """Avance promedio, dando más peso a las habilidades más demandadas."""
    total = sum(habilidades[h]["demanda"] for h in pedido["habilidades"])
    ganado = sum(habilidades[h]["demanda"] * avance(joven, h) for h in pedido["habilidades"])
    return ganado / total


def puede_liderar(joven: dict, pedido: dict) -> bool:
    return joven["especialidad"] in pedido["especialidades"] and pedido["critica"] in joven["conocidas"]


def evaluar_dupla(a: dict, b: dict, pedido: dict, habilidades: dict) -> dict | None:
    """Puntaje de la dupla, o None si no cumple las reglas."""
    necesarias = set(pedido["habilidades"])
    lideres = [j for j in (a, b) if puede_liderar(j, pedido)]
    if not lideres or a["especialidad"] == b["especialidad"]:
        return None
    if any(not j["conocidas"] & necesarias for j in (a, b)):
        return None  # cada integrante debe poder aportar algo desde el primer día
    cobertura = len((a["conocidas"] | b["conocidas"]) & necesarias) / len(necesarias)
    if cobertura < COBERTURA_MINIMA:
        return None

    lidera = min(lideres, key=lambda j: (-len(j["conocidas"] & necesarias), j["id"]))
    apoya = b if lidera is a else a
    crece = (crecimiento(a, pedido, habilidades) + crecimiento(b, pedido, habilidades)) / 2
    return {
        "lidera": lidera["id"], "apoya": apoya["id"], "cobertura": cobertura, "crecimiento": crece,
        "puntaje": PESO_CRECIMIENTO * crece + PESO_COBERTURA * cobertura,
    }


def armar_equipos(jovenes: dict, pedido: dict, habilidades: dict, con: str | None = None) -> list[dict]:
    """Prueba todas las duplas, de mayor a menor puntaje. Con `con`, solo las que incluyen a esa persona."""
    duplas = (evaluar_dupla(a, b, pedido, habilidades) for a, b in combinations(jovenes.values(), 2)
              if con is None or con in (a["id"], b["id"]))
    return sorted((d for d in duplas if d), key=lambda d: (-d["puntaje"], d["lidera"], d["apoya"]))
