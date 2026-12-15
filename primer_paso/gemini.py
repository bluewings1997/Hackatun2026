"""Conexión con Gemini, de Google. Es la única parte del proyecto que habla con esa API."""

import base64
import json
import os

import requests

from primer_paso import config
from primer_paso.config import NoDisponible

DIRECCION = "https://generativelanguage.googleapis.com/v1beta/interactions"
# Entienden audio y responden con un formato fijo. Si el primero no contesta, se prueba el siguiente.
MODELOS = ("gemini-3.5-flash-lite", "gemini-3.1-flash-lite")
ESPERA = 15  # segundos por intento


def activa() -> bool:
    return config.hay("GEMINI_API_KEY")


def _texto(respuesta: dict) -> str:
    """Junta el texto que escribió el modelo y deja fuera sus pasos intermedios."""
    return "".join(parte.get("text", "") for paso in respuesta.get("steps", []) if paso.get("type") == "model_output"
                   for parte in paso.get("content", []) if parte.get("type") == "text")


def consultar(instrucciones: str, formato: dict, audio: bytes | None = None) -> dict:
    """Envía el texto y, si hay, el audio. Devuelve la respuesta en el formato pedido."""
    entrada = [{"type": "text", "text": instrucciones}]
    if audio:
        entrada.append({"type": "audio", "data": base64.b64encode(audio).decode(), "mime_type": "audio/wav"})
    r = None
    for modelo in MODELOS:
        try:
            r = requests.post(DIRECCION, timeout=ESPERA, headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"].strip()}, json={
                "model": modelo, "input": entrada,
                "response_format": {"type": "text", "mime_type": "application/json", "schema": formato}})
        except requests.RequestException:
            continue
        if r.ok or r.status_code in (400, 401, 403):
            break  # respondió, o el error sería el mismo con otro modelo
    if r is None:
        raise NoDisponible("No hubo conexión con Gemini.")
    if r.status_code in (401, 403):
        raise NoDisponible("La clave de Gemini no es válida.")
    if r.status_code == 429:
        raise NoDisponible("La cuenta de Gemini llegó a su límite.")
    if not r.ok:
        raise NoDisponible(f"Gemini respondió con un error ({r.status_code}).")
    try:
        return json.loads(_texto(r.json()))
    except (ValueError, AttributeError, TypeError):
        raise NoDisponible("No se entendió la respuesta de Gemini.") from None
