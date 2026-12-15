"""Cuánto cuesta implementar Primer Paso: un piloto de tres meses.

Cada precio tiene su fuente (consultadas el 15-12-2026). Lo que no la tiene dice «supuesto nuestro» y hay que cotizarlo.
"""

MESES, PERSONAS, SUELDO = 3, 2, 1_800_000
DOLAR = 950  # supuesto nuestro, para pasar los precios a pesos
SERVIDOR_USD = 7 + 75  # servicio web básico y base de datos de 4 GB
CONVERSACIONES_MES, CONVERSACION_USD = 1_000, 0.01  # unas 6.000 unidades de entrada y 1.500 de salida, redondeado hacia arriba
DOMINIO_USD = 11.5
COBRO = 0.0289 * 1.19  # comisión por cobrar con tarjeta, con IVA

FUENTES = {
    "IT Hunters, en Portal Innova": "https://portalinnova.cl/salarios-de-especialistas-en-desarrollo-llegan-hasta-48-millones-de-pesos/",
    "Render": "https://render.com/pricing", "Google": "https://ai.google.dev/gemini-api/docs/pricing",
    "NIC Chile": "https://nic.cl/dominios/fees-usd.html",
    "Flow": "https://web.flow.cl/Gu%C3%ADa%20de%20transferencias%20bancarias%20con%20Flow.pdf",
}


def piloto() -> list[dict]:
    equipo = PERSONAS * MESES * SUELDO
    return [
        {"que": "Equipo que la construye", "monto": equipo, "fuente": "IT Hunters, en Portal Innova",
         "detalle": f"{PERSONAS} personas por {MESES} meses, a $1.800.000 líquidos: el sueldo más bajo del rango publicado"},
        {"que": "Cotizaciones e imprevistos", "monto": round(equipo * 0.3), "fuente": "", "detalle": "30% de los sueldos"},
        {"que": "Revisión legal y de datos", "monto": 1_500_000, "fuente": "", "detalle": "Contratos, boletas y datos personales"},
        {"que": "Servidor y base de datos", "monto": round(SERVIDOR_USD * DOLAR * MESES), "fuente": "Render",
         "detalle": f"US$ {SERVIDOR_USD} al mes"},
        {"que": "IA que escucha y ordena", "monto": round(CONVERSACIONES_MES * CONVERSACION_USD * DOLAR * MESES), "fuente": "Google",
         "detalle": f"1.000 conversaciones al mes, a menos de US$ {CONVERSACION_USD} cada una".replace(".01", ",01")},
        {"que": "Dominio .cl", "monto": round(DOMINIO_USD * DOLAR), "fuente": "NIC Chile", "detalle": "US$ 11,5 por un año, tarifa publicada en 2023"},
    ]


def queda_por_proyecto(pago: int, comision: int) -> int:
    """Lo que queda de nuestra comisión después de pagar el cobro con tarjeta."""
    return round(comision - pago * COBRO)


def tecnologia_mes() -> int:
    return round((SERVIDOR_USD + CONVERSACIONES_MES * CONVERSACION_USD) * DOLAR)
