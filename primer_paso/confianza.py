"""Confianza: saber con quién se trabaja y poder comprobar lo que dice un CV.

Identidad
    Una empresa privada no puede usar ClaveÚnica sin una habilitación legal expresa
    (Resolución exenta 733 de 2025, Secretaría de Gobierno Digital). Por eso NO se
    pide ni se imita. La ruta posible es que un tercero autorizado confirme la
    identidad: un prestador de firma electrónica o una institución pública aliada.
    Primer Paso solo recibiría un sí o un no. En el prototipo está simulado.
    El compromiso de cuidar la información está en acuerdo.py y se acepta en cada trabajo.

Comprobantes
    Cada trabajo terminado genera un código. Quien recibe el CV lo escribe y ve si es
    real. El código depende del contenido: si algo cambia, deja de calzar.

Recomendaciones
    La pyme puede recomendar solo un trabajo terminado y pagado. Así cada recomendación
    tiene detrás algo que se puede comprobar. No muestra nombres ni cifras del negocio.
"""

import base64
import hashlib
import json
import re

from primer_paso import reglas

REQUISITOS = {
    "identidad": ("Tu identidad", "Un servicio autorizado confirma quién eres y que tienes 18 años o más. "
                                "Nosotros solo recibimos un sí o un no."),
    "estudios": ("Tus estudios", "Tu institución confirma que estudias o estudiaste ahí."),
}


FRASES = ["Cumplieron lo que pedí", "Explicaron todo con claridad", "Volvería a trabajar con este equipo"]
PRIVADO = re.compile(r"@|\$|\d[\d. ]{2,}\d|\b(mil|millones|pesos|lucas)\b", re.IGNORECASE)


def confirmar() -> dict[str, bool]:
    """Simula la respuesta de los servicios externos."""
    return dict.fromkeys(REQUISITOS, True)


def esta_verificada(estado: dict[str, bool] | None) -> bool:
    return bool(estado) and all(estado.get(r) for r in REQUISITOS)


def codigo(oportunidad: dict, joven_id: str) -> str:
    """Código corto y único para un trabajo terminado, por ejemplo PP-7F3K-91QX."""
    contenido = json.dumps([
        oportunidad["pedido"]["id"], oportunidad["lidera"], oportunidad["apoya"], joven_id,
        sorted(oportunidad["demostradas"].get(joven_id, [])), oportunidad.get("fecha", ""),
    ])
    letras = base64.b32encode(hashlib.sha256(contenido.encode()).digest()).decode()
    return f"PP-{letras[:4]}-{letras[4:8]}"


def buscar(texto: str, oportunidades: dict) -> tuple[dict, str] | None:
    """Encuentra el trabajo de un código, o None si no existe."""
    limpio = texto.strip().upper()
    for op in oportunidades.values():
        if op["estado"] == reglas.CERRADA:
            for joven_id in (op["lidera"], op["apoya"]):
                if codigo(op, joven_id) == limpio:
                    return op, joven_id
    return None


def es_privado(texto: str, pyme: dict) -> bool:
    """Busca montos, teléfonos, correos o los nombres del negocio y de quien lo dirige."""
    nombres = "|".join(re.escape(pyme[c]) for c in ("nombre", "persona"))
    return bool(PRIVADO.search(texto) or re.search(rf"\b({nombres})\b", texto, re.IGNORECASE))


def recomendar(oportunidad: dict, frases: list[str], texto: str, pyme: dict) -> None:
    if oportunidad["estado"] != reglas.CERRADA:
        raise reglas.ReglaIncumplida("Solo se puede recomendar un trabajo terminado y pagado")
    if es_privado(texto, pyme):
        raise reglas.ReglaIncumplida("La recomendación no puede mostrar nombres ni cifras del negocio")
    oportunidad["recomendacion"] = {"frases": list(frases), "texto": texto.strip()}


def recomendacion(oportunidad: dict) -> str:
    """La recomendación en una sola línea, o vacío si la pyme no dejó una."""
    r = oportunidad["recomendacion"]
    return " ".join(f"{parte.rstrip('.')}." for parte in (*r["frases"], r["texto"]) if parte)
