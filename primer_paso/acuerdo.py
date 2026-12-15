"""Acuerdo de reserva: qué promete cada parte, qué ley lo respalda y cómo queda constancia.

Es un BORRADOR para el prototipo. Los artículos se leyeron en Ley Chile (Biblioteca del
Congreso) el 15-12-2026, pero una persona abogada debe revisarlo antes de usarlo de verdad.

Aceptar con un clic, con la persona identificada, sirve como firma electrónica simple
(Ley 19.799, arts. 2 y 3). Vale como contrato, aunque prueba menos que una firma avanzada
(art. 5). Por eso se guarda quién aceptó, cuándo y qué texto exacto leyó.
"""

import hashlib
import json
from datetime import datetime

from primer_paso import word

VERSION = "Borrador 1"
LEY_CHILE = "https://www.bcn.cl/leychile/navegar?idNorma="

NORMAS = {
    "contrato": ("Código Civil, arts. 1545 y 1546", "Lo que se acuerda se cumple, y de buena fe.", "172986"),
    "dano": ("Código Civil, art. 1556", "Quien no cumple debe reparar el daño que causó.", "172986"),
    "secreto": ("Ley de Propiedad Industrial, arts. 86 y 87",
                "Protege la información valiosa de un negocio, si este toma medidas para cuidarla. Este acuerdo es una de ellas.",
                "1179684"),
    "penal": ("Código Penal, art. 284 bis",
              "Revelar un secreto comercial conocido por un contrato puede ser delito.", "1984"),
    "datos": ("Ley 19.628, arts. 4, 7, 9 y 11",
              "Los datos de personas se usan solo para su fin, con cuidado y en secreto, incluso después de terminar.", "141599"),
    "datos_nueva": ("Ley 21.719, arts. 14 bis y 15 bis (rige desde el 15-10-2027)",
                    "Quien trabaja con datos por encargo solo puede hacer lo encargado.", "1209272"),
    "firma": ("Ley 19.799, arts. 3 y 5", "Aceptar por internet vale como firmar en papel, aunque prueba menos que una "
                                         "firma electrónica avanzada.", "196640"),
}

CLAUSULAS = {
    "equipo": [
        ("No cuento lo que vea", "Ventas, gastos, clientes, contratos y recetas quedan entre nosotros.", ["contrato", "secreto"]),
        ("Uso la información solo para este trabajo", "No la ocupo en otro trabajo ni se la paso a nadie.", ["datos", "datos_nueva"]),
        ("Cuido los datos de los clientes", "No los publico, no los copio de más y no les escribo por mi cuenta.", ["datos"]),
        ("Borro las copias al terminar", "Devuelvo los documentos y no me quedo con archivos.", ["contrato"]),
        ("Aviso si algo sale mal", "Si pierdo un archivo o lo envío a otra persona, lo digo el mismo día.", ["contrato", "datos"]),
    ],
    "pyme": [
        ("Pago lo acordado", "Reservo el dinero antes de empezar y lo libero cuando el trabajo esté aprobado.", ["contrato"]),
        ("Entrego solo lo necesario", "Nunca pido ni comparto claves del banco, del SII ni ClaveÚnica.", ["contrato", "datos"]),
        ("Cuido los datos de mis clientes", "Los comparto solo si puedo hacerlo. Si no, borro los nombres.", ["datos"]),
        ("Respeto al equipo", "Cuido sus datos y no le pido nada fuera del pedido.", ["contrato", "datos"]),
        ("Pueden contarlo en su CV", "Dirán qué hicieron, sin mi nombre ni mis cifras.", ["contrato"]),
    ],
}

PERMITIDO = [
    "Decir en tu CV qué hiciste, sin el nombre del negocio ni sus cifras.",
    "Pedir ayuda a tu guía, que acepta este mismo acuerdo.",
    "Denunciar un delito o un abuso. Ningún acuerdo te lo puede prohibir.",
]
DURACION = ("La información del negocio se reserva hasta 2 años después de terminar. "
            "Los datos de sus clientes se cuidan siempre.")
SI_NO_CUMPLE = ("Quien no cumple debe reparar el daño. Revelar un secreto comercial también puede ser delito.")


def rol(parte: str) -> str:
    return "pyme" if parte == "pyme" else "equipo"


def partes(oportunidad: dict) -> list[str]:
    """Todas las personas que ven información de la pyme, y la propia pyme."""
    lista = ["pyme", oportunidad["lidera"], oportunidad["apoya"], "guia"]
    return lista + ["profesional"] if oportunidad["pedido"]["firma"] else lista


def huella(quien: str, pedido_id: str) -> str:
    """Resumen del texto exacto que se aceptó. Si el texto cambia, hay que volver a aceptar."""
    contenido = json.dumps([VERSION, CLAUSULAS[rol(quien)], PERMITIDO, DURACION, SI_NO_CUMPLE, pedido_id, quien],
                           ensure_ascii=False)
    return hashlib.sha256(contenido.encode()).hexdigest()[:10].upper()


def aceptar(oportunidad: dict, quien: str) -> None:
    oportunidad["acuerdos"][quien] = {
        "fecha": datetime.now().strftime("%d-%m-%Y %H:%M"), "version": VERSION,
        "huella": huella(quien, oportunidad["pedido"]["id"]),
    }


def faltan(oportunidad: dict) -> list[str]:
    """Partes que todavía no aceptan el texto vigente."""
    return [p for p in partes(oportunidad)
            if oportunidad["acuerdos"].get(p, {}).get("huella") != huella(p, oportunidad["pedido"]["id"])]


def leyes_de(quien: str) -> list[tuple[str, str, str]]:
    """Normas que respaldan las promesas de esa parte, sin repetir: (nombre, explicación, enlace)."""
    claves = dict.fromkeys(n for _, _, normas in CLAUSULAS[rol(quien)] for n in normas)
    if rol(quien) == "equipo":
        claves.update(dict.fromkeys(["dano", "penal"]))
    claves["firma"] = None
    return [(NORMAS[c][0], NORMAS[c][1], LEY_CHILE + NORMAS[c][2]) for c in claves]


def a_word(oportunidad: dict, nombres: dict[str, str]) -> bytes:
    """Copia del acuerdo para guardar, con las constancias de quienes ya aceptaron."""
    t, p = word.texto, word.parrafo
    espacio = '<w:spacing w:after="80"/>'
    titulo = lambda s: p(t(s, negrita=True, tamano=12), '<w:keepNext/><w:spacing w:before="200" w:after="60"/>')
    cuerpo = [p(t("Acuerdo de reserva", negrita=True, tamano=18), espacio),
              p(t(f"{VERSION} para demostración. Debe revisarlo una persona abogada antes de usarse.", cursiva=True), espacio),
              p(t("Trabajo: ", negrita=True) + t(oportunidad["pedido"]["titulo"]), espacio)]
    for clave, nombre in (("equipo", "El equipo promete"), ("pyme", "La pyme promete")):
        cuerpo.append(titulo(nombre))
        for n, (corto, detalle, _) in enumerate(CLAUSULAS[clave], 1):
            cuerpo.append(p(t(f"{n}. {corto}. ", negrita=True) + t(detalle), espacio))
    cuerpo.append(titulo("El equipo sí puede"))
    cuerpo += [p(t(f"• {x}"), espacio) for x in PERMITIDO]
    cuerpo += [titulo("Cuánto dura"), p(t(DURACION), espacio), titulo("Qué pasa si no se cumple"), p(t(SI_NO_CUMPLE), espacio)]
    cuerpo.append(titulo("Leyes que lo respaldan"))
    cuerpo += [p(t(f"{n}: ", negrita=True) + t(f"{e} {LEY_CHILE}{i}"), espacio) for n, e, i in NORMAS.values()]
    cuerpo.append(titulo("Constancias"))
    for quien in partes(oportunidad):
        c = oportunidad["acuerdos"].get(quien)
        estado = f"aceptó el {c['fecha']}. Constancia {c['huella']}." if c else "todavía no acepta."
        cuerpo.append(p(t(f"{nombres.get(quien, quien)}: ", negrita=True) + t(estado), espacio))
    return word.archivo("".join(cuerpo))
