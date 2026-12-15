"""Lee los archivos de la carpeta datos/. Todos los datos son ficticios."""

import csv
import json
from pathlib import Path

import pandas as pd

DATOS = Path(__file__).resolve().parent.parent / "datos"


def _leer_csv(nombre: str) -> list[dict]:
    with open(DATOS / nombre, encoding="utf-8") as archivo:
        return list(csv.DictReader(archivo))


def _a_conjunto(texto: str) -> set[str]:
    """Convierte 'facturas|planillas' en {'facturas', 'planillas'}."""
    return {parte for parte in texto.split("|") if parte}


def cargar_jovenes() -> list[dict]:
    jovenes = []
    for fila in _leer_csv("jovenes.csv"):
        jovenes.append({
            **fila,
            "edad": int(fila["edad"]),
            "misiones": int(fila["misiones"]),
            "conocidas": _a_conjunto(fila["conocidas"]),
            "demostradas": _a_conjunto(fila["demostradas"]),
        })
    return jovenes


def cargar_habilidades() -> dict[str, dict]:
    return {
        f["id"]: {"nombre": f["nombre"], "demanda": int(f["demanda"])}
        for f in _leer_csv("habilidades.csv")
    }


def cargar_misiones() -> dict[str, dict]:
    return json.loads((DATOS / "misiones.json").read_text(encoding="utf-8"))


def cargar_guias() -> dict[str, dict]:
    return json.loads((DATOS / "guias.json").read_text(encoding="utf-8"))


def cargar_pyme() -> dict:
    return json.loads((DATOS / "pyme.json").read_text(encoding="utf-8"))


def cargar_frases(nombre: str = "frases_entrenamiento.csv") -> list[dict]:
    return _leer_csv(nombre)


def cargar_movimientos(origen=None) -> pd.DataFrame:
    return pd.read_csv(origen or DATOS / "movimientos.csv")
