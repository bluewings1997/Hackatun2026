"""Traductor de problemas: convierte lo que cuenta la pyme en una misión.

Cómo funciona:
1. TF-IDF transforma el texto en números, usando trozos de 3 a 5 letras.
   Así tolera faltas de ortografía y variantes ("factura", "facturas").
2. Una regresión logística calcula la probabilidad de cada misión.
3. Si la probabilidad es baja, no adivina: la pyme elige el área.

Se entrena en menos de un segundo con frases ficticias y funciona sin internet.
"""

import re
import unicodedata

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline, make_pipeline

CONFIANZA_MINIMA = 0.45
SIN_MISION = "otra"

# Casos que no puede tomar un equipo junior: se derivan a un profesional.
ALERTA_JUDICIAL = re.compile(
    r"\b(me demandaron|demanda (judicial|laboral|civil)|juicios?|tribunal(es)?|"
    r"embarg\w+|querella\w*|(citacion|orden|notificacion) judicial)\b"
)

PALABRAS_VACIAS = set(
    "a al algo como con cual de del desde donde el ella en entre es esta este esto "
    "ha hay la las le les lo los mas me mi mis muy no o para pero por porque que "
    "quiero se ser si sin sobre son su sus te tengo todo todos tu un una unos y ya yo".split()
)


def normalizar(texto: str) -> str:
    """Pasa a minúsculas y quita las tildes."""
    sin_tildes = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in sin_tildes if not unicodedata.combining(c))


def entrenar(frases: list[dict]) -> Pipeline:
    modelo = make_pipeline(
        TfidfVectorizer(preprocessor=normalizar, analyzer="char_wb",
                        ngram_range=(3, 5), sublinear_tf=True),
        LogisticRegression(alpha=0.05, class_weight="balanced", max_iter=1000),
    )
    modelo.fit([f["texto"] for f in frases], [f["mision"] for f in frases])
    return modelo


def _palabras_clave(modelo: Pipeline, texto: str, mision: str, cuantas: int = 4) -> list[str]:
    """Quita una palabra a la vez: si la probabilidad baja, esa palabra importaba."""
    posicion = list(modelo.classes_).index(mision)
    palabras = re.findall(r"\w+", texto)
    candidatas = [i for i, p in enumerate(palabras) if normalizar(p) not in PALABRAS_VACIAS]
    if len(palabras) < 2 or not candidatas:
        return []
    base = modelo.predict_proba([" ".join(palabras)])[0][posicion]
    variantes = [" ".join(palabras[:i] + palabras[i + 1:]) for i in candidatas]
    bajas = base - modelo.predict_proba(variantes)[:, posicion]
    orden = sorted(zip(bajas, candidatas), reverse=True)
    elegidas = []
    for baja, i in orden:
        if baja > 0.01 and palabras[i].lower() not in elegidas:
            elegidas.append(palabras[i].lower())
    return elegidas[:cuantas]


def traducir(modelo: Pipeline, texto: str) -> dict:
    """Devuelve la misión sugerida, la confianza y las palabras que más influyeron."""
    if ALERTA_JUDICIAL.search(normalizar(texto)):
        return {"estado": "derivar", "mision": None, "confianza": 0.0,
                "probabilidades": {}, "palabras": []}

    probabilidades = dict(zip(modelo.classes_, modelo.predict_proba([texto])[0]))
    mejor = max(probabilidades, key=probabilidades.get)
    confianza = float(probabilidades[mejor])

    if confianza < CONFIANZA_MINIMA:
        estado = "dudosa"
    elif mejor == SIN_MISION:
        estado = "sin_mision"
    else:
        estado = "clara"

    return {
        "estado": estado,
        "mision": None if mejor == SIN_MISION else str(mejor),
        "confianza": confianza,
        "probabilidades": {str(k): float(v) for k, v in probabilidades.items()},
        "palabras": _palabras_clave(modelo, texto, mejor) if estado == "clara" else [],
    }
