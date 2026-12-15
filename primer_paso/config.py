"""Lee el archivo .env, donde va la clave de la API. Ese archivo no se sube a GitHub."""

import os
from pathlib import Path

ARCHIVO = Path(__file__).resolve().parent.parent / ".env"
_leidas: set[str] = set()  # las que puso este archivo; las demás vienen del sistema y no se tocan


class NoDisponible(Exception):
    """No se pudo usar la IA externa. El mensaje explica por qué, en palabras simples."""


def hay(clave: str) -> bool:
    cargar_env()
    return bool(os.environ.get(clave, "").strip())


def cargar_env(ruta: Path = ARCHIVO) -> None:
    if not ruta.exists():
        return
    for linea in ruta.read_text(encoding="utf-8-sig").splitlines():
        clave, signo, valor = linea.strip().partition("=")
        clave, valor = clave.strip(), valor.strip().strip("\"'")
        if not signo or clave.startswith("#") or not valor:
            continue
        if clave not in os.environ or clave in _leidas:
            os.environ[clave] = valor
            _leidas.add(clave)
