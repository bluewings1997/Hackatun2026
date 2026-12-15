"""CV en formato Harvard que crece con cada trabajo aprobado.

El formato Harvard usa una página, texto negro, secciones claras y frases que
parten con un verbo de acción. No lleva foto, edad, RUT ni estado civil.

Hay tres tipos de versión:
- "Así llegó": el CV informal con que entró la persona.
- "Primera versión": la misma experiencia, mejor contada. No se inventa nada.
- "Después de N trabajos": suma solo lo que una guía revisó y aprobó.
"""

from html import escape

from primer_paso import word

CONTACTO = "correo@ejemplo.cl · +56 9 0000 0000"  # ficticio


def crear(joven: dict, trabajos: list[dict], habilidades: dict, rubro: str, guias: dict, validadores: dict) -> dict:
    """CV con la experiencia inicial más los trabajos indicados. El último queda marcado como nuevo."""
    experiencia = []
    if trabajos or joven["misiones"]:
        logros = []
        for i, t in enumerate(trabajos):
            pedido = t["pedido"]
            texto = pedido["cv_lidera"] if t["rol"] == "Lidera" else pedido["cv_apoya"]
            logros.append({"texto": f"{texto} (comprobante {t['codigo']}).", "nuevo": i == len(trabajos) - 1})
        if trabajos:
            areas = list(dict.fromkeys(t["pedido"]["area"] for t in trabajos))
            revisores = list(dict.fromkeys(f"{guias[a]['nombre']} (guía)" for a in areas))
            firmas = list(dict.fromkeys(
                validadores[t["pedido"]["area"]]["profesion"].lower() for t in trabajos if t["pedido"]["firma"]))
            frase = f"Recibí la aprobación de {', '.join(revisores)}"
            frase += f" y la firma de un {' y un '.join(firmas)}." if firmas else "."
            logros.append({"texto": frase, "nuevo": False})
            recomendaciones = [t["recomendacion"] for t in trabajos if t["recomendacion"]]
            if recomendaciones:  # solo la última, para que el CV siga en una página
                logros.append({"texto": f"La pyme recomendó el trabajo: «{recomendaciones[-1].rstrip('.')}».", "nuevo": False})
        if joven["misiones"]:
            cantidad = joven["misiones"]
            logros.append({"texto": f"Completé {cantidad} {'proyecto' if cantidad == 1 else 'proyectos'} "
                                    "para pymes en etapas anteriores.", "nuevo": False})
        experiencia.append({
            "organizacion": "Primer Paso, proyectos para pymes", "lugar": "Santiago, Chile",
            "cargo": f"Integrante de equipo, {joven['especialidad']}" + (f" · Pyme del rubro {rubro.lower()}" if trabajos else ""),
            "periodo": "2026", "logros": logros,
        })
    previa = joven["ahora"]
    experiencia.append({
        "organizacion": previa["lugar"], "lugar": f"{joven['comuna']}, Chile", "cargo": previa["cargo"],
        "periodo": previa["periodo"], "logros": [{"texto": f"{previa['detalle']}.", "nuevo": False}],
    })

    logradas = {h for t in trabajos for h in t["habilidades"]}
    ultimas = (trabajos[-1]["habilidades"] if trabajos else set())
    anteriores = joven["demostradas"] | {h for t in trabajos[:-1] for h in t["habilidades"]}
    nombre = lambda h: habilidades[h]["nombre"]
    return {
        "nombre": f"{joven['nombre']} {joven['apellido']}",
        "contacto": f"{joven['comuna']}, Chile · {CONTACTO}",
        "educacion": [{"organizacion": joven["lugar"], "lugar": "Santiago, Chile", "cargo": joven["estudios"],
                       "periodo": joven["periodo"], "logros": []}],
        "experiencia": experiencia,
        "demostradas": [{"texto": nombre(h), "nuevo": h in ultimas - anteriores}
                        for h in sorted(joven["demostradas"] | logradas, key=nombre)],
        "en_desarrollo": [nombre(h) for h in sorted(joven["conocidas"] - joven["demostradas"] - logradas, key=nombre)],
        "intereses": joven["intereses"],
    }


def indicadores(cv: dict) -> dict[str, int]:
    """Lo que una persona que selecciona busca en pocos segundos."""
    logros = [l["texto"].split(" (comprobante ") for e in cv["experiencia"] for l in e["logros"]]
    return {
        "Trabajos comprobables": sum(len(partes) > 1 for partes in logros),
        "Habilidades demostradas": len(cv["demostradas"]),
        "Logros con cifras": sum(any(c.isdigit() for c in partes[0]) for partes in logros
                                 if not partes[0].startswith("Completé")),
    }


# ---------------------------------------------------------------- Vista en pantalla
SIN_TILDES = str.maketrans("áéíóúÁÉÍÓÚ", "aeiouAEIOU")
PROBLEMAS_INICIALES = [
    ("Datos que no corresponden", "foto, RUT, edad, estado civil y dirección."),
    ("Faltas de ortografía", "y un correo poco serio."),
    ("Un objetivo para cualquier trabajo", "no dice qué sabe hacer."),
    ("Solo tareas", "ningún resultado que se pueda comprobar."),
]


def html_inicial(joven: dict) -> str:
    """El CV con que suele llegar alguien sin orientación: plantilla antigua, errores y datos de más."""
    antes = joven["antes"]
    e = lambda texto: escape(texto.translate(SIN_TILDES))  # escrito sin tildes, como pasa tantas veces
    correo = f"{joven['nombre'].translate(SIN_TILDES).lower()}_xd@ejemplo.cl"
    datos = [("Nombre", f"{joven['nombre']} {joven['apellido']}"), ("Rut", "00.000.000-0"), ("Edad", f"{joven['edad']} años"),
             ("Estado Civil", "Soltero (a)"), ("Direccion", f"Pasaje Uno 000, {joven['comuna']}"),
             ("Fono", "9 0000 0000"), ("Mail", correo)]
    filas = "".join(f"<tr><td>{e(n)}</td><td>: {e(v)}</td></tr>" for n, v in datos)
    return f"""<div class="cv cv-antes"><div class="cv-foto">Foto</div>
<p class="cv-titulo">CURRICULUM VITAE</p>
<p class="cv-seccion">ANTECEDENTES PERSONALES</p><table>{filas}</table>
<p class="cv-seccion">Objetivo</p>
<p>Busco trabajo en lo que sea, para ganar experiensia y crecer como persona.</p>
<p class="cv-seccion">ANTECEDENTES ACADEMICOS:</p>
<p>Enseñanza Basica y Media &nbsp;&nbsp;completa<br>{e(joven['periodo'])} &nbsp;{e(joven['estudios'])}</p>
<p class="cv-seccion">ANTECEDENTES LABORALES</p>
<p>- {e(antes['cargo'])}.<br>- {e(antes['detalle'].lower())}<br>- otros trabajos esporadicos</p>
<p class="cv-seccion">Otros</p>
<p>* Office nivel usuario<br>* Responsable, puntual, con buena disposision<br>* {e(joven['intereses'])}</p>
<p>Disponibilidad inmediata. Renta a convenir</p></div>"""


def _marca(nuevo: bool) -> str:
    return ' <span class="cv-nuevo">Nuevo</span>' if nuevo else ""


def _logro(texto: str) -> str:
    """Evita que el código del comprobante se corte en dos líneas."""
    frase, separador, codigo = escape(texto).partition(" (comprobante ")
    return f'{frase} <span class="cv-codigo">(comprobante {codigo}</span>' if separador else frase


def a_html(cv: dict) -> str:
    def entradas(lista):
        partes = []
        for x in lista:
            logros = "".join(f"<li>{_logro(l['texto'])}{_marca(l['nuevo'])}</li>" for l in x["logros"])
            partes.append(
                f'<div class="cv-fila"><b>{escape(x["organizacion"])}</b><span>{escape(x["lugar"])}</span></div>'
                f'<div class="cv-fila"><i>{escape(x["cargo"])}</i><span>{escape(x["periodo"])}</span></div>'
                + (f"<ul>{logros}</ul>" if logros else ""))
        return "".join(partes)

    demostradas = ", ".join(escape(h["texto"]) + _marca(h["nuevo"]) for h in cv["demostradas"])
    lineas = [f"<b>Demostradas:</b> {demostradas}"] if demostradas else []
    if cv["en_desarrollo"]:
        lineas.append(f"<b>En desarrollo:</b> {escape(', '.join(cv['en_desarrollo']))}")
    lineas.append(f"<b>Intereses:</b> {escape(cv['intereses'])}")
    return f"""<div class="cv"><p class="cv-nombre">{escape(cv['nombre'])}</p>
<p class="cv-contacto">{escape(cv['contacto'])}</p>
<h4>Educación</h4>{entradas(cv['educacion'])}
<h4>Experiencia</h4>{entradas(cv['experiencia'])}
<h4>Habilidades e intereses</h4><p>{'<br>'.join(lineas)}</p></div>"""


# ---------------------------------------------------------------- Archivo de Word
def a_word(cv: dict) -> bytes:
    centrado = '<w:spacing w:after="{}"/><w:jc w:val="center"/>'
    seccion = ('<w:keepNext/><w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" w:color="000000"/></w:pBdr>'
               '<w:spacing w:before="200" w:after="60"/>')
    vineta = (f'<w:tabs><w:tab w:val="left" w:pos="360"/></w:tabs><w:spacing w:after="20"/>'
              '<w:ind w:left="360" w:hanging="260"/>')
    cuerpo = [word.parrafo(word.texto(cv["nombre"], negrita=True, tamano=18), centrado.format(20)),
              word.parrafo(word.texto(cv["contacto"], tamano=10), centrado.format(60))]
    for titulo, entradas in (("Educación", cv["educacion"]), ("Experiencia", cv["experiencia"])):
        cuerpo.append(word.parrafo(word.texto(titulo, negrita=True, tamano=12), seccion))
        for n, x in enumerate(entradas):
            cuerpo.append(word.fila(x["organizacion"], x["lugar"], negrita=True, antes=100 if n else 0))
            cuerpo.append(word.fila(x["cargo"], x["periodo"], cursiva=True))
            cuerpo += [word.parrafo(word.texto("•") + "<w:r><w:tab/></w:r>" + word.texto(l["texto"]), vineta) for l in x["logros"]]
    cuerpo.append(word.parrafo(word.texto("Habilidades e intereses", negrita=True, tamano=12), seccion))
    for titulo, valor in (("Demostradas", ", ".join(h["texto"] for h in cv["demostradas"])),
                          ("En desarrollo", ", ".join(cv["en_desarrollo"])), ("Intereses", cv["intereses"])):
        if valor:
            cuerpo.append(word.parrafo(word.texto(f"{titulo}: ", negrita=True) + word.texto(valor), '<w:spacing w:after="20"/>'))

    return word.archivo("".join(cuerpo))
