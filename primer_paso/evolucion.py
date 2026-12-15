"""Evolución: qué cambió en cada joven y en la pyme gracias a los trabajos terminados.

Nada se escribe a mano: todo se calcula desde las oportunidades cerradas.
"""

from primer_paso import confianza, gamificacion, reglas


def trabajos_de(joven_id: str, oportunidades: dict) -> list[dict]:
    """Trabajos cerrados en que participó, en el orden en que se terminaron."""
    cerradas = [o for o in oportunidades.values()
                if o["estado"] == reglas.CERRADA and joven_id in (o["lidera"], o["apoya"])]
    return [{
        "pedido": o["pedido"],
        "rol": "Lidera" if o["lidera"] == joven_id else "Apoya",
        "companero": o["apoya"] if o["lidera"] == joven_id else o["lidera"],
        "habilidades": set(o["demostradas"].get(joven_id, [])),
        "corregido": o["corregido"],
        "codigo": confianza.codigo(o, joven_id),
        "siguiente": o["siguiente"],
        "mejora": o["mejora"],
        "recomendacion": confianza.recomendacion(o),
    } for o in sorted(cerradas, key=lambda o: o.get("orden", 0))]


def avance_joven(joven: dict, trabajos: list[dict]) -> dict:
    """Compara cómo llegó y cómo está ahora."""
    logradas = {h for t in trabajos for h in t["habilidades"]}
    total = joven["demostradas"] | logradas
    misiones = joven["misiones"] + len(trabajos)
    nuevas = logradas - joven["demostradas"]
    aportes = [{"rol": t["rol"], "titulo": t["pedido"]["titulo"], "corregido": t["corregido"]} for t in trabajos]
    return {
        "misiones": misiones,
        "nivel_antes": gamificacion.nivel_joven(joven["misiones"], len(joven["demostradas"])),
        "nivel_ahora": gamificacion.nivel_joven(misiones, len(total)),
        "siguiente": gamificacion.siguiente_nivel(misiones, len(total)),
        "demostradas": total,
        "sabia": nuevas & joven["conocidas"],      # lo sabía, pero no podía demostrarlo
        "aprendidas": nuevas - joven["conocidas"],  # no lo sabía antes
        "areas": sorted({t["pedido"]["area"] for t in trabajos}),
        "companeros": list(dict.fromkeys(t["companero"] for t in trabajos)),
        "puntos": gamificacion.calcular_puntos(aportes, nuevas) if trabajos else [],
        "insignias": gamificacion.insignias_joven(misiones, aportes, nuevas - joven["conocidas"]) if trabajos else [],
        "horas": sum(t["pedido"]["horas"] / 2 for t in trabajos),
        "ganado": sum(reglas.repartir_pago(t["pedido"])["por_persona"] for t in trabajos),
    }


def avance_pyme(pyme: dict, jovenes: dict, oportunidades: dict, trato: int | None = None) -> dict:
    """Compara el orden del negocio antes y después de los trabajos cerrados."""
    cerradas = [o for o in oportunidades.values() if o["estado"] == reglas.CERRADA]
    antes = set(pyme["cumple"])
    ahora = antes | {o["pedido"]["mejora"] for o in cerradas}
    equipo = list(dict.fromkeys(j for o in cerradas for j in (o["lidera"], o["apoya"])))
    primer_empleo = any(jovenes[j]["misiones"] == 0 for j in equipo)
    if primer_empleo:
        ahora.add("primer_empleo")

    salud_antes, salud_ahora = reglas.salud(pyme, antes), reglas.salud(pyme, ahora)
    mejoras = [{"area": area, "texto": texto}
               for area, info in pyme["areas"].items()
               for clave, texto in info["revisiones"].items() if clave in ahora - antes]
    return {
        "salud_antes": salud_antes, "salud_ahora": salud_ahora,
        "nivel_antes": gamificacion.nivel_pyme(salud_antes), "nivel_ahora": gamificacion.nivel_pyme(salud_ahora),
        "mejoras": mejoras, "equipo": equipo,
        "insignias": gamificacion.insignias_pyme(bool(cerradas), trato, primer_empleo) if cerradas else [],
        "invertido": sum(o["pedido"]["pago"] for o in cerradas),
    }
