"""Lo que comparten todas las pantallas: datos, memoria de la sesión y piezas visuales."""

import json
from datetime import date
from html import escape

import streamlit as st

from primer_paso import acuerdo, agente, asistente_ia, carga, cifras, confianza, equipos, finanzas, pedidos, reglas, word

S = st.session_state


@st.cache_data
def datos() -> dict:
    ejemplos = carga.cargar_cifras()
    mov = finanzas.preparar(carga.cargar_movimientos())
    ejemplos["respaldos"].update(cifras.desde_movimientos(finanzas.respaldos(mov), len(finanzas.flujo_mensual(mov))))
    return {
        "cifras": ejemplos,
        "jovenes": carga.cargar_jovenes(),
        "habilidades": carga.cargar_habilidades(),
        "subproblemas": carga.cargar_subproblemas(),
        "guias": carga.cargar_guias(),
        "validadores": carga.cargar_validadores(),
        "pyme": carga.cargar_pyme(),
        "evidencia": carga.cargar_evidencia(),
        "equivalencias": carga.cargar_equivalencias(),
    }


@st.cache_resource
def modelo():
    return agente.entrenar(carga.cargar_frases())


@st.cache_data(show_spinner=False, max_entries=200)
def respuesta_externa(texto: str) -> dict:
    """Guarda la respuesta: repetir el mismo caso no vuelve a gastar saldo."""
    return asistente_ia.pedir(texto, datos()["subproblemas"])


def dividir(texto: str) -> agente.Estado:
    """Divide el caso con la IA externa si hay una clave; si no, o si falla, con el modelo propio."""
    d, aviso = datos(), ""
    if asistente_ia.activa() and not agente.es_judicial(texto):
        limpio = asistente_ia.limpiar(texto, (d["pyme"]["nombre"],))
        try:
            with st.spinner("Estamos dividiendo tu problema…"):
                return asistente_ia.a_estado(limpio, respuesta_externa(limpio), modelo(), d["subproblemas"])
        except asistente_ia.NoDisponible as error:
            aviso = f"{error} Usé el modelo propio."
    estado = agente.analizar(texto, modelo(), d["subproblemas"])
    if aviso:
        estado.traza.insert(0, aviso)
    return estado


INICIALES = {
    "vista": "inicio", "paso_negocio": "contar", "pestana_joven": "oportunidades", "joven_id": "J01",
    "texto": "", "analisis": None, "pedidos": [], "pedido_n": 0, "ops": {}, "cerradas": 0,
    "trato": 5, "verificacion": {}, "por_tomar": None, "cifras": {}, "topes": {}, "acepta_pyme": False,
    "modalidad": None, "charla": [], "linea": "", "con_ejemplos": "", "turno_voz": 0, "presenciales": [], "volver_a": "inicio", "letra_grande": False, "cambios": 0, "leer": "", "aviso": "",
}


def iniciar() -> None:
    for clave, valor in INICIALES.items():
        if clave not in S:
            S[clave] = valor.copy() if isinstance(valor, (dict, list)) else valor
    S.texto, S.modalidad = S.texto, S.modalidad  # Streamlit olvida los campos que no se muestran; así se conserva


def reiniciar() -> None:
    letra = S.letra_grande
    for clave in list(S.keys()):
        del S[clave]
    iniciar()
    S.letra_grande = letra


def ir(vista: str, **cambios) -> None:
    S.vista = vista
    for clave, valor in cambios.items():
        S[clave] = valor
    S.cambios += 1  # hace que la pantalla nueva parta desde arriba
    S.menu_demo = False  # cierra el menú de la presentación


# ---------------------------------------------------------------- Textos
def pesos(monto: float) -> str:
    signo = "-" if monto < 0 else ""
    return f"{signo}${abs(monto):,.0f}".replace(",", ".")


def con_signo(monto: float) -> str:
    return f"+{pesos(monto)}" if monto > 0 else pesos(monto)


def ejemplo(clave: str) -> dict:
    """Cuentas de un pedido: los números de la persona dueña, o el ejemplo si no los cambió."""
    return {**datos()["cifras"][clave], **S.cifras.get(clave, {})}


def md(texto: str) -> str:
    """Evita que un signo $ o un * escrito por la persona cambie el formato."""
    for simbolo in "\\*_$[]`":
        texto = texto.replace(simbolo, f"\\{simbolo}")
    return texto


def habilidad(clave: str) -> str:
    return datos()["habilidades"][clave]["nombre"]


def nombres(claves) -> str:
    return ", ".join(habilidad(h) for h in claves)


def persona(joven_id: str) -> str:
    return datos()["jovenes"][joven_id]["nombre"]


def area(clave: str) -> str:
    return datos()["pyme"]["areas"][clave]["nombre"]


# ---------------------------------------------------------------- Piezas visuales
def titulo(texto: str, bajada: str = "") -> None:
    st.title(texto)
    if bajada:
        st.write(bajada)
    S.leer_pantalla = f"{texto}. {bajada}"  # lo que dirá el botón Escuchar


def etiquetas(*pares) -> None:
    """Pares (texto, estilo). Estilos: '', 'gris', 'verde'."""
    st.html("".join(f'<span class="etiqueta {estilo}">{escape(texto)}</span>' for texto, estilo in pares))


def pasos(actual: int, total: int) -> None:
    barras = "".join(f'<i class="{"listo" if n < actual else ""}"></i>' for n in range(total))
    st.html(f'<div class="pasos" role="img" aria-label="Paso {actual} de {total}">{barras}</div>')


def dato(valor, texto: str) -> None:
    st.html(f'<div class="dato">{escape(str(valor))}<small>{escape(texto)}</small></div>')


def clausulas(quien: str) -> None:
    """Lo que promete cada parte, en palabras simples, con la ley al alcance de un toque."""
    propias, otras = ("pyme", "equipo") if quien == "pyme" else ("equipo", "pyme")
    st.html('<ol class="promesas">' + "".join(
        f"<li><b>{escape(corto)}</b><span>{escape(detalle)}</span></li>" for corto, detalle, _ in acuerdo.CLAUSULAS[propias]) + "</ol>")
    with st.expander("Qué te prometen a ti" if quien != "pyme" else "Qué promete el equipo"):
        for corto, detalle, _ in acuerdo.CLAUSULAS[otras]:
            st.markdown(f"- **{corto}.** {detalle}")
        if quien == "pyme":
            st.markdown("**El equipo sí puede:**\n" + "\n".join(f"- {p}" for p in acuerdo.PERMITIDO))
    if quien != "pyme":
        with st.expander("Qué sí puedes hacer"):
            st.markdown("\n".join(f"- {p}" for p in acuerdo.PERMITIDO))
    with st.expander("Qué leyes lo respaldan"):
        for norma, explica, enlace in acuerdo.leyes_de(quien):
            st.markdown(f"- [{norma}]({enlace}): {explica}")
    st.markdown(f"**Cuánto dura.** {acuerdo.DURACION}  \n**Si no se cumple.** {acuerdo.SI_NO_CUMPLE}")
    st.caption("Es un borrador para esta demo. Debe revisarlo una persona abogada antes de usarse de verdad.")


def cita(texto: str, quien: str) -> None:
    st.html(f'<div class="cita">«{escape(texto)}»<br><small>{escape(quien)}</small></div>')


def constancia(clave: str) -> None:
    """Quién aceptó el acuerdo y cuándo, con una copia para guardar."""
    op, d = S.ops[clave], datos()
    nombres_partes = {"pyme": d["pyme"]["nombre"], "guia": f"{d['guias'][op['pedido']['area']]['nombre']} (guía)",
                      "profesional": "Profesional que firma"}
    nombres_partes |= {j: f"{d['jovenes'][j]['nombre']} {d['jovenes'][j]['apellido']}" for j in (op["lidera"], op["apoya"])}
    with st.expander("Acuerdo de reserva", icon=":material/verified_user:"):
        for quien in acuerdo.partes(op):
            c = op["acuerdos"][quien]
            st.markdown(f"- **{nombres_partes[quien]}** aceptó el {c['fecha']}. Constancia {c['huella']}.")
        st.download_button("Descargar copia", data=acuerdo.a_word(op, nombres_partes), file_name="Acuerdo_de_reserva.docx",
                           mime=word.TIPO, key=f"copia_{S.vista}_{clave}", icon=":material/download:")


def leer_en_voz_alta() -> None:
    S.leer = S.get("leer_pantalla", "")


def ejecutar_scripts() -> None:
    """Sube al inicio al cambiar de pantalla y lee en voz alta si se pidió."""
    st.html(f"""<script>/* {S.cambios} */
        for (const espera of [0, 150, 400])
            setTimeout(() => document.querySelector('[data-testid=stMain]')?.scrollTo(0, 0), espera);</script>""",
            unsafe_allow_javascript=True)
    if S.leer:
        texto = json.dumps(S.leer).replace("<", "\\u003c")
        S.leer, S.lecturas = "", S.get("lecturas", 0) + 1
        st.html(f"""<script>/* {S.lecturas} */ {{
            const frase = new SpeechSynthesisUtterance({texto});
            frase.lang = 'es-MX'; frase.rate = 0.95;
            frase.voice = speechSynthesis.getVoices().find(v => v.lang.startsWith('es')) || null;
            speechSynthesis.cancel(); speechSynthesis.speak(frase); }}</script>""", unsafe_allow_javascript=True)


# ---------------------------------------------------------------- Acciones sobre oportunidades
def tomar(clave: str, equipo: dict) -> None:
    op = S.ops[clave]
    op.update(lidera=equipo["lidera"], apoya=equipo["apoya"])
    for j in (equipo["lidera"], equipo["apoya"]):
        if j != S.joven_id:  # en la demo, la otra persona ya confirmó quién es
            S.verificacion.setdefault(j, confianza.confirmar())
        if confianza.esta_verificada(S.verificacion.get(j)):
            op["verificadas"].add(j)
    for quien in acuerdo.partes(op):
        if quien not in ("pyme", S.joven_id):  # y ya aceptó el acuerdo, igual que la guía
            acuerdo.aceptar(op, quien)
    reglas.avanzar(op, reglas.EN_CURSO)


def aprobar(clave: str, demostradas: dict[str, list[str]]) -> None:
    """La guía confirma qué demostró cada persona. Si no se requiere firma, queda aprobada."""
    op = S.ops[clave]
    op["demostradas"] = demostradas
    reglas.avanzar(op, reglas.REVISADA)
    if not op["pedido"]["firma"]:
        reglas.avanzar(op, reglas.APROBADA)


def firmar(clave: str) -> None:
    S.ops[clave]["firmado"] = True
    reglas.avanzar(S.ops[clave], reglas.APROBADA)


def pagar(clave: str) -> None:
    reglas.avanzar(S.ops[clave], reglas.CERRADA, pagado=True)
    S.cerradas += 1
    S.ops[clave]["orden"] = S.cerradas
    S.ops[clave]["fecha"] = date.today().isoformat()


def demostradas_sugeridas(op: dict) -> dict[str, list[str]]:
    """Punto de partida para la guía: quien lidera mostró todo; quien apoya, lo que ya sabía."""
    pide = op["pedido"]["habilidades"]
    conoce = datos()["jovenes"][op["apoya"]]["conocidas"]
    return {op["lidera"]: list(pide), op["apoya"]: [h for h in pide if h in conoce]}


def completar_demo() -> None:
    """Solo para la demostración: termina todos los trabajos siguiendo las mismas reglas."""
    d = datos()
    S.verificacion.setdefault(S.joven_id, confianza.confirmar())
    for _ in range(len(S.ops) * 2):
        for clave, op in S.ops.items():
            if op["estado"] == reglas.PUBLICADA and not reglas.pasos_previos(op, S.ops):
                lista = equipos.armar_equipos(d["jovenes"], op["pedido"], d["habilidades"], con=S.joven_id) \
                    or equipos.armar_equipos(d["jovenes"], op["pedido"], d["habilidades"])
                acuerdo.aceptar(op, S.joven_id)
                tomar(clave, lista[0])
            if op["estado"] == reglas.EN_CURSO:
                reglas.avanzar(op, reglas.EN_REVISION)
            if op["estado"] == reglas.EN_REVISION:
                aprobar(clave, demostradas_sugeridas(op))
            if op["estado"] == reglas.REVISADA:
                firmar(clave)
            if op["estado"] == reglas.APROBADA:
                pagar(clave)
                confianza.recomendar(op, confianza.FRASES[:2], "", d["pyme"])
    S.cambios += 1
    S.menu_demo = False


def cargar_ejemplos() -> None:
    """Para que nada se vea vacío: trabajos terminados, en curso, en revisión y publicados. Se borran al publicar uno propio."""
    d, yo = datos(), S.joven_id
    S.ops, S.con_ejemplos = {}, yo
    S.verificacion.setdefault(yo, confianza.confirmar())
    libres = [t for t, s in d["subproblemas"].items() if not s["necesita"]]
    armar = lambda t, **con: equipos.armar_equipos(d["jovenes"], d["subproblemas"][t], d["habilidades"], **con)
    mios = [t for t in libres if armar(t, con=yo)]
    listos, en_curso = mios[:max(1, min(2, len(mios) - 1))], mios[2:3] if len(mios) > 2 else mios[1:2]
    otros = [t for t in libres if t not in listos + en_curso]
    for n, tema in enumerate([*listos, *en_curso, *otros[:4]]):
        pedido = pedidos.redactar(d["subproblemas"][tema], "")
        pedido.update(tiene_insumos=True, presencial=False)
        op = S.ops[tema] = reglas.publicar(pedido)
        op["reservado"] = True
        acuerdo.aceptar(op, "pyme")
        if tema in otros[1:]:
            continue  # queda publicado, para postular
        propio = tema not in otros
        if propio:
            acuerdo.aceptar(op, yo)
        equipo = armar(tema, con=yo) if propio else [e for e in armar(tema) if yo not in (e["lidera"], e["apoya"])]
        if not equipo:
            continue
        tomar(tema, equipo[0])
        op["mensajes"] = [
            {"quien": op["lidera"], "texto": "Hola, ya partimos con tu pedido. ¿Nos mandas lo que tengas hasta ahora?"},
            {"quien": "pyme", "texto": "Claro, les dejo las fotos. Perdonen el desorden."},
            {"quien": "guia", "texto": "Partan por lo más reciente. Reviso el primer avance el jueves."}]
        if tema in en_curso:
            continue
        reglas.avanzar(op, reglas.EN_REVISION)
        if tema in listos:
            aprobar(tema, demostradas_sugeridas(op))
            if op["estado"] == reglas.REVISADA:
                firmar(tema)
            pagar(tema)
            confianza.recomendar(op, confianza.FRASES[:2], "", d["pyme"])


# ---------------------------------------------------------------- Conversación
def participantes(op: dict) -> dict[str, str]:
    d = datos()
    return {"pyme": f"{d['pyme']['persona']} (negocio)", op["lidera"]: f"{persona(op['lidera'])} (lidera)",
            op["apoya"]: f"{persona(op['apoya'])} (apoya)", "guia": f"{d['guias'][op['pedido']['area']]['nombre']} (guía)"}


def mandar(clave: str, quien: str, campo: str) -> None:
    """Guarda el mensaje sin correos, teléfonos ni RUT: todo el trato queda dentro de la app."""
    texto = asistente_ia.limpiar(S.get(campo) or "")
    if texto:
        S.ops[clave].setdefault("mensajes", []).append({"quien": quien, "texto": texto[:300]})
        S[campo] = ""


def conversacion(clave: str, quien: str) -> None:
    """Un solo chat por trabajo, que comparten el negocio, los dos jóvenes y la guía."""
    op = S.ops[clave]
    if not op["lidera"]:
        return
    gente, mensajes = participantes(op), op.get("mensajes", [])
    with st.expander(f"Conversar con el equipo ({len(mensajes)})", icon=":material/forum:", expanded=bool(mensajes) and quien != "guia"):
        st.caption("Participan " + ", ".join(gente.values()) + ".")
        st.html('<div class="chat">' + "".join(
            f'<p class="{"mio" if m["quien"] == quien else ""}"><small>{"Tú" if m["quien"] == quien else escape(gente[m["quien"]])}</small>'
            f'{escape(m["texto"])}</p>' for m in mensajes) + "</div>" if mensajes else "<p>Todavía no hay mensajes. Saluda al equipo.</p>")
        campo = f"mensaje_{quien}_{clave}"
        st.text_input("Escribe un mensaje", key=campo, max_chars=300, placeholder="Por ejemplo: ¿me puedes mandar las facturas de junio?")
        st.button("Enviar mensaje", key=f"manda_{quien}_{clave}", on_click=mandar, args=(clave, quien, campo), icon=":material/send:")
        st.caption("Nadie ve tu teléfono ni tu correo: los borramos si los escribes.")
