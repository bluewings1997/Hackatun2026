"""Lee los archivos de la carpeta datos/. Todo es ficticio, salvo evidencia.json, que cita fuentes públicas."""

import csv
import json
from pathlib import Path

import pandas as pd

DATOS = Path(__file__).resolve().parent.parent / "datos"


def _leer_csv(nombre: str) -> list[dict]:
    with open(DATOS / nombre, encoding="utf-8") as archivo:
        return list(csv.DictReader(archivo))


def _leer_json(nombre: str):
    return json.loads((DATOS / nombre).read_text(encoding="utf-8"))


def cargar_jovenes() -> dict[str, dict]:
    return {
        j["id"]: {**j, "conocidas": set(j["conocidas"]), "demostradas": set(j["demostradas"])}
        for j in _leer_json("jovenes.json")
    }


def cargar_habilidades() -> dict[str, dict]:
    return {
        f["id"]: {"nombre": f["nombre"], "demanda": int(f["demanda"])}
        for f in _leer_csv("habilidades.csv")
    }


def cargar_subproblemas() -> dict[str, dict]:
    return {clave: {"id": clave, **s} for clave, s in _leer_json("subproblemas.json").items()}


def cargar_cifras() -> dict[str, dict]:
    return _leer_json("cifras.json")


def cargar_evidencia() -> list[dict]:
    """Los cinco dolores de las pymes, cada uno con su fuente."""
    return _leer_json("evidencia.json")


def cargar_equivalencias() -> dict[str, dict]:
    """A qué se parece cada trabajo en una empresa más grande. Es una propuesta nuestra."""
    return _leer_json("equivalencias.json")


def cargar_frases() -> list[dict]:
    return _leer_csv("frases_subproblemas.csv")


def cargar_casos() -> list[dict]:
    return _leer_json("casos_prueba.json")


def cargar_guias() -> dict[str, dict]:
    """Una guía por área, para encontrarla rápido."""
    return {area: guia for guia in _leer_json("guias.json").values() for area in guia["areas"]}


def cargar_validadores() -> dict[str, dict]:
    return _leer_json("validadores.json")


def cargar_pyme() -> dict:
    return _leer_json("pyme.json")


def cargar_movimientos() -> pd.DataFrame:
    return pd.read_csv(DATOS / "movimientos.csv")
