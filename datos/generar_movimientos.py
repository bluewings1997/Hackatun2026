"""Crea movimientos.csv con ingresos y gastos FICTICIOS de una pastelería.

Se usa una semilla fija: siempre genera el mismo archivo.
Ejecutar: python datos/generar_movimientos.py
"""

import csv
import random
from pathlib import Path

MESES = ["2025-12"] + [f"2026-{m:02d}" for m in range(1, 12)]
VENTA_MENSUAL = [4_900_000, 3_300_000, 2_900_000, 3_600_000, 3_900_000, 4_100_000,
                 3_700_000, 3_500_000, 4_200_000, 4_400_000, 3_800_000, 3_700_000]


def generar() -> list[dict]:
    azar = random.Random(2026)
    filas = []

    def agregar(mes, dia, tipo, categoria, monto, prob_respaldo):
        filas.append({
            "fecha": f"{mes}-{dia:02d}",
            "tipo": tipo,
            "categoria": categoria,
            "monto": int(round(monto, -2)),
            "respaldo": "si" if azar.random() < prob_respaldo else "no",
        })

    for mes, venta in zip(MESES, VENTA_MENSUAL):
        # Ventas: 12 cierres de caja al mes
        for dia in range(2, 26, 2):
            agregar(mes, dia, "ingreso", "Ventas", venta / 12 * azar.uniform(0.75, 1.25), 0.93)
        # Insumos: 8 compras, cerca de 44% de la venta
        for dia in range(3, 27, 3):
            agregar(mes, dia, "gasto", "Insumos", venta * 0.44 / 8 * azar.uniform(0.8, 1.2), 0.65)
        agregar(mes, 5, "gasto", "Arriendo", 620_000, 1)
        agregar(mes, 28, "gasto", "Sueldos", 1_250_000, 1)
        agregar(mes, 15, "gasto", "Luz, agua y gas", azar.uniform(190_000, 260_000), 0.9)
        agregar(mes, 18, "gasto", "Reparto", azar.uniform(70_000, 120_000), 0.4)

    agregar("2026-08", 12, "gasto", "Reparación de horno", 480_000, 0)
    return sorted(filas, key=lambda f: f["fecha"])


if __name__ == "__main__":
    destino = Path(__file__).parent / "movimientos.csv"
    filas = generar()
    with open(destino, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=filas[0].keys())
        escritor.writeheader()
        escritor.writerows(filas)
    print(f"{len(filas)} movimientos guardados en {destino.name}")
