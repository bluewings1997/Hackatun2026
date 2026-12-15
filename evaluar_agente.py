"""Mide qué tan bien el agente entiende y divide problemas que no ha visto.

1. Validación cruzada: entrena con 80% de las frases y prueba con el 20%
   restante, hasta probarlas todas.
2. Casos completos: problemas escritos aparte, con uno o dos temas cada uno.

Ejecutar: python evaluar_agente.py
"""

from sklearn.model_selection import StratifiedKFold

from primer_paso import agente, carga

REPETICIONES = 5


def evaluar_frases() -> dict:
    """Usa la misma función que la app, para medir lo que de verdad ve la persona."""
    frases = carga.cargar_frases()
    reales = [f["subproblema"] for f in frases]
    primero = entre_tres = responde = acierta_segura = total = 0
    for semilla in range(REPETICIONES):
        pliegues = StratifiedKFold(5, shuffle=True, random_state=semilla)
        for entrenamiento, prueba in pliegues.split(frases, reales):
            modelo = agente.entrenar([frases[i] for i in entrenamiento])
            for i in prueba:
                opciones = agente.entender(modelo, frases[i]["texto"])
                tema, confianza = opciones[0]
                acierta = tema == reales[i]
                segura = confianza >= agente.CONFIANZA_MINIMA
                total += 1
                primero += acierta
                entre_tres += reales[i] in [t for t, _ in opciones[:3]]
                responde += segura
                acierta_segura += acierta and segura
    return {"frases": len(frases), "temas": len(set(reales)), "general": primero / total,
            "tres": entre_tres / total, "seguras": acierta_segura / responde, "responde": responde / total}


def evaluar_casos() -> dict:
    """Cuenta solo lo que el agente afirma; lo que pregunta o sugiere va aparte."""
    catalogo, modelo = carga.cargar_subproblemas(), agente.entrenar(carga.cargar_frases())
    correctos = afirmados = esperados = en_preguntas = 0
    detalle = []
    for caso in carga.cargar_casos():
        estado = agente.analizar(caso["texto"], modelo, catalogo)
        dichos = {t for t, info in estado.temas.items() if info["origen"] == "dicho"}
        opciones = {o for p in estado.preguntas for o in p["opciones"]}
        real = set(caso["esperado"])
        correctos += len(dichos & real)
        afirmados += len(dichos)
        esperados += len(real)
        en_preguntas += len((real - dichos) & opciones)
        detalle.append((caso["texto"], sorted(real), sorted(dichos), sorted(opciones)))
    return {"casos": len(detalle), "correctos": correctos, "afirmados": afirmados,
            "esperados": esperados, "en_preguntas": en_preguntas, "detalle": detalle}


if __name__ == "__main__":
    f = evaluar_frases()
    print(f"Frases ficticias de entrenamiento:       {f['frases']} en {f['temas']} temas (azar: {1 / f['temas']:.0%})")
    print(f"Acierta a la primera:                    {f['general']:.0%}")
    print(f"El tema correcto está entre sus 3:       {f['tres']:.0%}")
    print(f"Responde sin preguntar:                  {f['responde']:.0%} de las veces")
    print(f"Acierta cuando responde sin preguntar:   {f['seguras']:.0%}")
    c = evaluar_casos()
    print(f"\nCasos completos:                         {c['casos']}")
    print(f"Temas que afirma y son correctos:        {c['correctos']} de {c['afirmados']}")
    print(f"Temas esperados que encuentra:           {c['correctos']} de {c['esperados']}")
    print(f"Temas que ofrece al preguntar:           {c['en_preguntas']} más")
    for texto, real, dichos, opciones in c["detalle"]:
        print(f"  {'ok ' if real == dichos else '-- '}{texto[:70]} | esperado {real} | dijo {dichos} | pregunta {opciones}")
