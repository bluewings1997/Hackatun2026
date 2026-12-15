"""Metas: a qué puesto aspira la persona joven y qué quiere lograr el negocio.

La ficha del joven va de 0 a 99 y solo suma lo que tiene respaldo. Mide evidencia, no a la persona:
    cada habilidad del puesto:  no la ha visto 0 · la conoce 40 · la demostró 70 · +15 por cada trabajo más
    experiencia 6 trabajos, liderazgo 3 trabajos a cargo, recomendaciones 3: ahí llegan a 99
    puntaje total = 70% habilidades del puesto + 30% lo demás
Los pesos son una propuesta nuestra. Falta validarlos con personas que contratan.
"""

from math import ceil

CONOCE, DEMOSTRO, OTRO_TRABAJO, MAXIMO = 40, 70, 15, 99
METAS_PYME = {  # cuánto quiere vender respecto de hoy y qué áreas tiene que ordenar primero
    "Duplicar mis ventas": (2.0, ("ventas", "operacion", "finanzas")),
    "Vender 50% más": (1.5, ("ventas", "operacion", "finanzas")),
    "Conseguir un crédito": (None, ("finanzas", "legal")),
    "Contratar a alguien": (None, ("personas", "legal", "finanzas")),
}


def puestos(equivalencias: dict, subproblemas: dict) -> dict[str, list[str]]:
    """Puestos de entrada y las habilidades que piden, según los trabajos que se les parecen."""
    r = {}
    for tema, e in equivalencias.items():
        r.setdefault(e["cargo"], [])
        r[e["cargo"]] += [h for h in subproblemas[tema]["habilidades"] if h not in r[e["cargo"]]]
    return r


def puesto_sugerido(joven: dict, opciones: dict[str, list[str]]) -> str:
    return max(opciones, key=lambda p: len(set(opciones[p]) & joven["conocidas"]) / len(opciones[p]))


def ficha(joven: dict, trabajos: list[dict], pide: list[str]) -> dict:
    def habilidad(h: str) -> int:
        veces = sum(h in t["habilidades"] for t in trabajos) + (h in joven["demostradas"])
        return min(MAXIMO, DEMOSTRO + OTRO_TRABAJO * (veces - 1)) if veces else CONOCE if h in joven["conocidas"] else 0

    parte = lambda hechos, meta: round(MAXIMO * min(1, hechos / meta))
    tecnicas = {h: habilidad(h) for h in pide}
    otras = {"Experiencia": parte(joven["misiones"] + len(trabajos), 6),
             "Liderazgo": parte(sum(t["rol"] == "Lidera" for t in trabajos), 3),
             "Recomendaciones": parte(sum(bool(t["recomendacion"]) for t in trabajos), 3)}
    promedio = lambda valores: sum(valores) / len(valores)
    total = round(0.7 * promedio(tecnicas.values()) + 0.3 * promedio(otras.values()))
    return {"tecnicas": tecnicas, "otras": otras, "total": total, "falta": [h for h in pide if tecnicas[h] < DEMOSTRO]}


def crecer(ventas: int, compra: int, veces: float, meses: int) -> dict:
    """Qué significa la meta en ventas de cada día y cuánto hay que crecer cada mes."""
    extra = ventas * (veces - 1)
    return {"meta": round(ventas * veces), "compras_dia": ceil(extra / compra / 30),
            "por_mes": veces ** (1 / meses) - 1}
