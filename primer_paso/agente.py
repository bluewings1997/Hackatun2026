"""Agente que divide un problema grande en subproblemas que un equipo joven puede resolver.

Trabaja en ciclo: mira lo que ya sabe, elige la siguiente herramienta, la usa y
vuelve a mirar. Termina cuando no queda nada pendiente. Si una idea no se
entiende, la parte en trozos más chicos; si aún así duda, pregunta.

La última palabra siempre es de la persona dueña: el agente propone y ella valida.

Para entender cada idea usa un modelo entrenado con frases ficticias:
1. TF-IDF convierte el texto en números con trozos de 2 a 5 letras, así tolera
   faltas de ortografía y variantes ("factura", "facturas").
2. Una regresión logística calcula la probabilidad de cada subproblema.
3. Si la idea no comparte ninguna palabra importante con los ejemplos de ese
   subproblema, el agente no confía en la respuesta y pregunta.
Este modelo funciona sin internet y no envía el texto a nadie. Si hay una clave en .env, la
división la hace antes una IA externa (asistente_ia.py), con este mismo formato.
"""

import re
import unicodedata
from dataclasses import dataclass, field

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline, make_pipeline

CONFIANZA_MINIMA = 0.35  # con 15 respuestas posibles, el azar sería 0,07
CONFIANZA_PARTE = 0.45  # para dividir una idea en dos se exige más seguridad
SIN_MISION = "otra"
MAXIMO_CICLOS = 40

# Casos que no puede tomar un equipo en formación: se derivan a un profesional.
ALERTA_JUDICIAL = re.compile(
    r"\b(me demandaron|demanda (judicial|laboral|civil)|juicios?|tribunal(es)?|"
    r"embarg\w+|querella\w*|(citacion|orden|notificacion) judicial)\b"
)

CORTE_FUERTE = re.compile(r"[.;\n!?]+|,?\s*\b(?:además|ademas|también|tambien|aparte de eso)\b,?", re.IGNORECASE)
CORTE_DEBIL = re.compile(r",|\by\b|\be\b|\bpero\b|\bporque\b", re.IGNORECASE)

# Palabras tan comunes que no ayudan a distinguir un tema de otro.
PALABRAS_COMUNES = set(
    "ademas ahora algo alguien alguna alguno algunos alla ando antes aqui asi aun bien buena bueno cada casi "
    "como con cosa cosas cual cuando cuanta cuanto debo desde donde dos ella empezar ellos entre era eso esta estan este "
    "esto estoy fue gusta gustaria hace hacer hacen hago hasta hay local mal manera mas mejor mientras mis mucha "
    "mucho muchos muy nada nadie necesito negocio ningun nos nunca otra otro para parte pasa pasan pero poco poder "
    "poner porque puede puedo pues que quien quiere quiero saber sabe sea ser sera siempre sin sobre solo son soy "
    "sus supe tambien tan tanto tener tengo tiene tienen toda todas todo todos una uno unos usar usan uso varias "
    "varios vez".split()
)


@dataclass
class Modelo:
    clasificador: Pipeline
    palabras: dict[str, set[str]]  # subproblema -> raíces de sus palabras importantes


def normalizar(texto: str) -> str:
    """Pasa a minúsculas y quita las tildes."""
    sin_tildes = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in sin_tildes if not unicodedata.combining(c))


def raices(texto: str) -> set[str]:
    """Primeras 5 letras de cada palabra importante: «factura» y «facturas» son lo mismo."""
    palabras = re.findall(r"[a-zñ]{3,}", normalizar(texto))
    return {p[:5] for p in palabras if p not in PALABRAS_COMUNES}


def entrenar(frases: list[dict]) -> Modelo:
    clasificador = make_pipeline(
        TfidfVectorizer(preprocessor=normalizar, analyzer="char_wb",
                        ngram_range=(2, 5), sublinear_tf=True),
        LogisticRegression(C=50, class_weight="balanced", max_iter=1000),
    )
    clasificador.fit([f["texto"] for f in frases], [f["subproblema"] for f in frases])
    palabras: dict[str, set[str]] = {}
    for f in frases:
        palabras.setdefault(f["subproblema"], set()).update(raices(f["texto"]))
    return Modelo(clasificador, palabras)


def entender(modelo: Modelo, idea: str) -> list[tuple[str, float]]:
    """Subproblemas posibles para una idea, del más al menos probable."""
    probabilidades = modelo.clasificador.predict_proba([idea])[0]
    opciones = sorted(((str(c), float(p)) for c, p in zip(modelo.clasificador.classes_, probabilidades)),
                      key=lambda x: -x[1])
    mejor = opciones[0][0]
    if mejor != SIN_MISION and not raices(idea) & modelo.palabras[mejor]:
        opciones[0] = (mejor, 0.0)  # sin evidencia: no hay que confiar en esta respuesta
    return opciones


@dataclass
class Estado:
    """Memoria del agente: lo que sabe y lo que le falta por resolver."""
    texto: str
    limites_revisados: bool = False
    derivar: bool = False
    pendientes: list[str] | None = None            # ideas por entender
    temas: dict[str, dict] = field(default_factory=dict)  # subproblema -> origen, motivo
    preguntas: list[dict] = field(default_factory=list)
    fuera: list[str] = field(default_factory=list)  # ideas que no son para un equipo joven
    ordenado: bool = False
    traza: list[str] = field(default_factory=list)  # qué hizo y por qué, en palabras simples
    origen: str = "propio"                          # o "externa", si dividió la IA de asistente_ia.py


def _partes(texto: str, corte: re.Pattern) -> list[str]:
    """Corta el texto y descarta trozos de una sola palabra."""
    trozos = [t.strip(" ,:") for t in corte.split(texto)]
    return [t for t in trozos if len(t.split()) >= 2]


def es_judicial(texto: str) -> bool:
    return bool(ALERTA_JUDICIAL.search(normalizar(texto)))


# ---------------------------------------------------------------- Herramientas
def revisar_limites(estado: Estado, modelo, catalogo) -> None:
    estado.limites_revisados = True
    estado.derivar = es_judicial(estado.texto)
    estado.traza.append("Es un asunto judicial: se deriva a un profesional." if estado.derivar
                        else "Revisé que no fuera un asunto judicial.")


def separar_ideas(estado: Estado, modelo, catalogo) -> None:
    # dict.fromkeys quita las frases repetidas sin cambiar el orden
    estado.pendientes = list(dict.fromkeys(_partes(estado.texto, CORTE_FUERTE))) or [estado.texto.strip()]
    cantidad = len(estado.pendientes)
    estado.traza.append(f"Separé lo que contaste en {cantidad} {'idea' if cantidad == 1 else 'ideas'}.")


def entender_idea(estado: Estado, modelo, catalogo) -> None:
    """Entiende una idea completa o, si contiene varias, la divide."""
    idea = estado.pendientes.pop(0)
    claras = [(p, entender(modelo, p)[0]) for p in _partes(idea, CORTE_DEBIL)]
    claras = [(p, tema) for p, (tema, confianza) in claras if confianza >= CONFIANZA_PARTE]

    if len({tema for _, tema in claras}) >= 2:
        for parte, tema in claras:
            _guardar(estado, catalogo, parte, tema, entender(modelo, parte))
        estado.traza.append(f"«{idea}» tenía más de un tema, así que la dividí.")
        return

    opciones = entender(modelo, idea)
    tema, confianza = opciones[0]
    if confianza < CONFIANZA_MINIMA and claras:
        idea, tema = claras[0]
        confianza = CONFIANZA_MINIMA
    if confianza >= CONFIANZA_MINIMA:
        _guardar(estado, catalogo, idea, tema, entender(modelo, idea))
        return

    posibles = [t for t, _ in opciones if t != SIN_MISION][:3]
    estado.preguntas.append({"idea": idea, "opciones": posibles})
    estado.traza.append(f"No estoy seguro de «{idea}», así que te pregunto.")


def _guardar(estado: Estado, catalogo, idea: str, tema: str, opciones=()) -> None:
    """Anota el tema y otras opciones parecidas, por si la persona dice que no es ese."""
    if tema == SIN_MISION:
        estado.fuera.append(idea)
        estado.traza.append(f"«{idea}» no es un trabajo para un equipo joven.")
    elif tema not in estado.temas:
        parecidas = [t for t, _ in opciones if t not in (tema, SIN_MISION)][:3]
        estado.temas[tema] = {"origen": "dicho", "motivo": idea, "parecidas": parecidas}
        estado.traza.append(f"«{idea}» → {catalogo[tema]['titulo']}.")


def _previo_faltante(estado: Estado, catalogo) -> tuple[str, str] | None:
    for tema in estado.temas:
        for previo in catalogo[tema]["necesita"]:
            if previo not in estado.temas:
                return previo, tema
    return None


def agregar_previo(estado: Estado, modelo, catalogo) -> None:
    """Propone un paso que no se mencionó, pero que hace falta para otro."""
    previo, tema = _previo_faltante(estado, catalogo)
    estado.temas[previo] = {"origen": "sugerido", "motivo": catalogo[tema]["titulo"], "parecidas": []}
    estado.traza.append(f"Para «{catalogo[tema]['titulo']}» primero conviene «{catalogo[previo]['titulo']}».")


def ordenar(estado: Estado, modelo, catalogo) -> None:
    """Primero lo que otros pasos necesitan."""
    listos: dict[str, dict] = {}
    while len(listos) < len(estado.temas):
        for tema, info in estado.temas.items():
            if tema not in listos and all(p in listos or p not in estado.temas for p in catalogo[tema]["necesita"]):
                listos[tema] = info
                break
    estado.temas = listos
    estado.ordenado = True
    if len(listos) > 1:
        estado.traza.append("Ordené los temas: primero lo que otros necesitan.")


# ---------------------------------------------------------------- Ciclo
def elegir_herramienta(estado: Estado, catalogo):
    """Decide el siguiente paso según lo que falta. None significa que terminó."""
    if not estado.limites_revisados:
        return revisar_limites
    if estado.derivar:
        return None
    if estado.pendientes is None:
        return separar_ideas
    if estado.pendientes:
        return entender_idea
    if _previo_faltante(estado, catalogo):
        return agregar_previo
    if not estado.ordenado:
        return ordenar
    return None


def analizar(texto: str, modelo: Modelo, catalogo: dict) -> Estado:
    estado = Estado(texto)
    for _ in range(MAXIMO_CICLOS):
        herramienta = elegir_herramienta(estado, catalogo)
        if herramienta is None:
            break
        herramienta(estado, modelo, catalogo)
    return estado


def responder(estado: Estado, idea: str, tema: str | None, modelo: Modelo, catalogo: dict) -> Estado:
    """La persona respondió una pregunta: el agente retoma el ciclo con esa respuesta."""
    estado.preguntas = [p for p in estado.preguntas if p["idea"] != idea]
    if tema is None:
        estado.fuera.append(idea)
        estado.traza.append(f"Me dijiste que «{idea}» era otra cosa.")
    else:
        _guardar(estado, catalogo, idea, tema)
    return _retomar(estado, modelo, catalogo)


def corregir(estado: Estado, anterior: str, nuevo: str, modelo: Modelo, catalogo: dict) -> Estado:
    """La persona dijo «no era eso, era esto otro»."""
    motivo = estado.temas.pop(anterior)["motivo"]
    estado.traza.append(f"Me corregiste: no era «{catalogo[anterior]['titulo']}».")
    _guardar(estado, catalogo, motivo, nuevo)
    return _retomar(estado, modelo, catalogo)


def _retomar(estado: Estado, modelo, catalogo) -> Estado:
    estado.ordenado = False
    while herramienta := elegir_herramienta(estado, catalogo):
        herramienta(estado, modelo, catalogo)
    return estado
