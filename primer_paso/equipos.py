"""Armador de equipos: elige la dupla que cumple la misión y más crece con ella.

Puntaje = 60% crecimiento joven + 40% cobertura de la misión.

No usa edad, nombre, comuna, puntos ni nivel: si los usara, volvería a ganar
quien ya tiene más oportunidades.
"""

from itertools import combinations

PESO_CRECIMIENTO = 0.6
PESO_COBERTURA = 0.4
COBERTURA_MINIMA = 0.7
APORTE_MINIMO = 2  # habilidades que cada integrante ya debe conocer
TAMANO_EQUIPO = 2


def avance(joven: dict, habilidad: str) -> float:
    """Cuánto avanza la persona en una habilidad al hacer la misión."""
    if habilidad in joven["demostradas"]:
        return 0.0  # ya tiene evidencia
    if habilidad in joven["conocidas"]:
        return 0.5  # la sabe, pero no puede demostrarla
    return 1.0  # es nueva


def crecimiento(joven: dict, mision: dict, habilidades: dict) -> float:
    """Avance promedio, dando más peso a las habilidades más demandadas."""
    total = sum(habilidades[h]["demanda"] for h in mision["habilidades"])
    ganado = sum(habilidades[h]["demanda"] * avance(joven, h) for h in mision["habilidades"])
    return ganado / total


def evaluar_equipo(integrantes, mision: dict, habilidades: dict) -> dict:
    """Calcula el puntaje y explica si el equipo cumple las reglas."""
    necesarias = set(mision["habilidades"])
    cubiertas = set().union(*(j["conocidas"] for j in integrantes)) & necesarias
    cobertura = len(cubiertas) / len(necesarias)
    crece = sum(crecimiento(j, mision, habilidades) for j in integrantes) / len(integrantes)

    motivos = []
    faltan_criticas = set(mision["criticas"]) - cubiertas
    if faltan_criticas:
        nombres = ", ".join(sorted(habilidades[h]["nombre"] for h in faltan_criticas))
        motivos.append(f"Falta una habilidad crítica: {nombres}")
    if cobertura < COBERTURA_MINIMA:
        motivos.append(f"Cubre {cobertura:.0%} y el mínimo es {COBERTURA_MINIMA:.0%}")
    if any(len(j["conocidas"] & necesarias) < APORTE_MINIMO for j in integrantes):
        motivos.append("Alguien no alcanza a aportar lo mínimo")

    return {
        "integrantes": list(integrantes),
        "cobertura": cobertura,
        "crecimiento": crece,
        "puntaje": PESO_CRECIMIENTO * crece + PESO_COBERTURA * cobertura,
        "valido": not motivos,
        "motivos": motivos,
    }


def armar_equipos(jovenes: list[dict], mision: dict, habilidades: dict) -> list[dict]:
    """Prueba todas las duplas de especialidades distintas, de mayor a menor puntaje."""
    candidatos = [j for j in jovenes if j["especialidad"] in mision["especialidades"]]
    equipos = [
        evaluar_equipo(dupla, mision, habilidades)
        for dupla in combinations(candidatos, TAMANO_EQUIPO)
        if dupla[0]["especialidad"] != dupla[1]["especialidad"]
    ]
    validos = [e for e in equipos if e["valido"]]
    return sorted(validos, key=lambda e: (-e["puntaje"], [j["id"] for j in e["integrantes"]]))


def asignar_entregables(equipo: dict, mision: dict) -> dict[str, dict]:
    """En cada entregable lidera quien más sabe; la otra persona apoya y aprende."""
    asignacion = {}
    for entregable in mision["entregables"]:
        pide = set(entregable["habilidades"])
        orden = sorted(equipo["integrantes"], key=lambda j: (-len(j["conocidas"] & pide), j["id"]))
        asignacion[entregable["id"]] = {"lidera": orden[0]["id"], "apoya": [j["id"] for j in orden[1:]]}
    return asignacion
