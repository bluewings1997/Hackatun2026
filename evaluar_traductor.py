"""Mide qué tan bien el traductor entiende frases que no ha visto.

Usa validación cruzada: entrena con 80% de las frases, prueba con el 20%
restante y repite hasta probarlas todas. Es más exigente que frases_prueba.csv,
cuyas frases se parecen a las de entrenamiento.

Ejecutar: python evaluar_traductor.py
"""

import numpy as np
from sklearn.model_selection import StratifiedKFold, cross_val_predict

from primer_paso import carga, traductor

REPETICIONES = 5


def evaluar() -> dict:
    frases = carga.cargar_frases()
    textos = [f["texto"] for f in frases]
    reales = np.array([f["mision"] for f in frases])
    modelo = traductor.entrenar(frases)

    general, seguras, proporcion = [], [], []
    for semilla in range(REPETICIONES):
        pliegues = StratifiedKFold(5, shuffle=True, random_state=semilla)
        probabilidad = cross_val_predict(modelo, textos, reales, cv=pliegues, method="predict_proba")
        acierta = modelo.classes_[probabilidad.argmax(axis=1)] == reales
        segura = probabilidad.max(axis=1) >= traductor.CONFIANZA_MINIMA
        general.append(acierta.mean())
        seguras.append(acierta[segura].mean())
        proporcion.append(segura.mean())

    prueba = carga.cargar_frases("frases_prueba.csv")
    aciertos = sum(modelo.predict([f["texto"]])[0] == f["mision"] for f in prueba)
    return {
        "frases": len(frases),
        "general": float(np.mean(general)),
        "cuando_responde": float(np.mean(seguras)),
        "responde": float(np.mean(proporcion)),
        "prueba_facil": f"{aciertos} de {len(prueba)}",
    }


if __name__ == "__main__":
    r = evaluar()
    print(f"Frases de entrenamiento (ficticias):        {r['frases']}")
    print(f"Acierto en validación cruzada:              {r['general']:.0%}")
    print(f"Veces en que responde sin pedir ayuda:      {r['responde']:.0%}")
    print(f"Acierto cuando responde sin pedir ayuda:    {r['cuando_responde']:.0%}")
    print(f"Frases de prueba parecidas (más fácil):     {r['prueba_facil']}")
