"""Simula si la comunidad alcanza a formar a sus propios guías.

Pregunta: si cada guía partió como aprendiz, ¿en qué mes los guías formados
dentro de la plataforma bastan para todas las misiones?

Todos los valores son SUPUESTOS. Sirve para saber qué variable importa más,
no para predecir lo que pasará.
"""

import pandas as pd

MISIONES_PARA_GUIA = 6
JOVENES_POR_MISION = 2
CUPO_PRIMERIZOS = 0.4        # parte de los cupos reservada a quienes recién llegan
PERMANENCIA_GUIA = 0.95      # guías que continúan de un mes al siguiente


def simular(misiones_mes: int = 10, aumento: float = 0.05, continua: float = 0.80,
            acepta: float = 0.50, misiones_por_guia: int = 4, meses: int = 24) -> pd.DataFrame:
    """Avanza mes a mes. Cada joven activo hace como máximo una misión al mes.

    continua: jóvenes que siguen de un mes al otro (el resto encontró empleo o se fue)
    acepta:   jóvenes que, al cumplir los requisitos, deciden ser guías
    """
    # avance[k] = jóvenes activos que ya completaron k misiones
    avance = [0.0] * (MISIONES_PARA_GUIA + 1)
    guias = 0.0
    filas = []

    for mes in range(1, meses + 1):
        misiones = misiones_mes * (1 + aumento) ** (mes - 1)
        cupos = misiones * JOVENES_POR_MISION

        # Primero se sabe cuántos guías hay disponibles al comenzar el mes
        necesarios = misiones / misiones_por_guia
        filas.append({
            "mes": mes,
            "misiones": misiones,
            "necesarios": necesarios,
            "formados": guias,
            "externos": max(0.0, necesarios - guias),
        })

        siguen = [jovenes * continua for jovenes in avance]
        total = sum(siguen)
        factor = min(1.0, cupos * (1 - CUPO_PRIMERIZOS) / total) if total else 0.0
        avanzan = [jovenes * factor for jovenes in siguen]
        primerizos = cupos - sum(avanzan)

        nuevo = [jovenes - a for jovenes, a in zip(siguen, avanzan)]  # quienes esperan cupo
        nuevo[1] += primerizos
        for k in range(1, MISIONES_PARA_GUIA):
            nuevo[k + 1] += avanzan[k]

        listos, nuevo[MISIONES_PARA_GUIA] = nuevo[MISIONES_PARA_GUIA], 0.0
        guias = guias * PERMANENCIA_GUIA + listos * acepta
        avance = nuevo

    return pd.DataFrame(filas)


def mes_autonomo(resultado: pd.DataFrame) -> int | None:
    """Primer mes desde el cual ya no se necesitan guías externos."""
    con_externos = resultado.loc[resultado["externos"] > 0, "mes"]
    if con_externos.empty:
        return 1
    ultimo = int(con_externos.max())
    return None if ultimo == int(resultado["mes"].max()) else ultimo + 1
