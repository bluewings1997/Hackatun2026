"""Cómo se paga: boleta, contrato, práctica o devolución de gastos.

- Trabajo por resultado, sin horario ni jefatura: boleta de honorarios.
- Con horario, órdenes o continuidad: es un empleo y corresponde contrato
  (Código del Trabajo, arts. 7 y 8). Aquí no se publica como trabajo puntual.
- El viático solo devuelve gastos. Nunca reemplaza el pago del trabajo.

Es una orientación para el prototipo. Debe revisarla una persona de derecho laboral.
"""

RESULTADO, HORARIO = "No, me importa el resultado", "Sí, en un horario fijo"

# Ingreso mínimo según 24horas (Ley 21.830). La fórmula es la que la ley exige a las
# plataformas digitales: mínimo / 174 horas + 20%. La usamos como piso aunque no sea
# seguro que esa ley se aplique a trabajos profesionales a distancia.
INGRESO_MINIMO = 553_553
MINIMO_HORA = round(INGRESO_MINIMO / 174 * 1.2)

TOPE_PASAJE = 3_000  # por persona y por trabajo; propuesta nuestra

SIGUIENTE = {
    "Otro trabajo": "Se paga con boleta, igual que este, si no tiene horario fijo.",
    "Una práctica": "Necesita un convenio con su institución. Debes darle colación y movilización, o un monto equivalente.",
    "Un contrato": "Incluye cotizaciones y puede ser por pocas horas a la semana. Es lo que corresponde si habrá horario.",
}


def cumple_minimo(por_persona: int, horas: float) -> bool:
    return por_persona / horas >= MINIMO_HORA


def pasajes(pedido: dict) -> int:
    """Tope que la pyme devuelve por los pasajes de las dos personas."""
    return 2 * TOPE_PASAJE if pedido.get("presencial") else 0


def costo(pedido: dict) -> int:
    """Lo máximo que paga la pyme: el trabajo y, aparte, los pasajes."""
    return pedido["pago"] + pasajes(pedido)
