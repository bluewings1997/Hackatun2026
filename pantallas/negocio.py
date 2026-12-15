"""Pantallas de la persona dueña: cuenta, valida, aclara el pedido y ve cómo mejoró su negocio."""

from html import escape

import streamlit as st

from pantallas.comun import (S, area, clausulas, con_signo, constancia, conversacion, dato, datos, ejemplo, etiquetas, ir, md, modelo, pagar,
                             dividir, pasos, persona, pesos, titulo)
from primer_paso import (acuerdo, agente, asistente_ia, cifras, confianza, evolucion, metas, pago, pedidos, presupuesto,
                         reglas, voz)

EJEMPLOS = {
    "No me prestan plata": "El banco me rechazó el crédito y tengo las facturas desordenadas. "
                           "Además, casi no llegan clientes nuevos.",
    "Pierdo mercadería": "Se me vence la mercadería y no sé cuánto tengo en la bodega. "
                         "También quiero saber cuánto gano con cada producto.",
    "Necesito ayuda con mi equipo": "Necesito contratar un ayudante, pero no hay instrucciones de cómo se hacen las cosas.",
}
SI, NO = "Sí, lo necesito", "No es esto"


def pantalla() -> None:
    {"contar": contar, "validar": validar, "pedidos": aclarar, "resumen": resumen, "avance": avance}[S.paso_negocio]()


# ---------------------------------------------------------------- 1. Contar
def usar_ejemplo() -> None:
    if S.get("ejemplo"):
        S.texto = EJEMPLOS[S.ejemplo]


def analizar() -> None:
    if len(S.texto.split()) < 2:
        S.aviso = "Cuéntanos un poco más. Con una frase basta."
        return
    S.aviso = ""
    olvidar_respuestas()
    S.analisis = dividir(S.texto)
    ir("negocio", paso_negocio="validar")


def elegir_de_lista() -> None:
    elegidos = [t for clave in datos()["pyme"]["areas"] for t in (S.get(f"lista_{clave}") or [])]
    if not elegidos:
        return
    olvidar_respuestas()
    estado = agente.Estado(texto="", limites_revisados=True, pendientes=[])
    estado.traza.append("Elegiste los temas de una lista.")
    estado.temas = {t: {"origen": "elegido", "motivo": "", "parecidas": []} for t in elegidos}
    S.analisis = agente._retomar(estado, modelo(), datos()["subproblemas"])
    ir("negocio", paso_negocio="validar")


def olvidar_respuestas() -> None:
    S.topes = {}
    for clave in [k for k in S.keys() if str(k).startswith(("decide_", "pregunta_", "cambia_", "tope_"))]:
        del S[clave]


def hablar(escuchado) -> None:
    """Recibe el audio, lo entiende con Gemini y deja lista la respuesta para decirla en voz alta."""
    audio = S.get(f"voz_{S.turno_voz}")
    if not audio:
        return
    S.turno_voz += 1  # limpia el micrófono para el siguiente mensaje
    try:
        with st.container(key="procesando"), st.spinner("**Listo, ya te escuché.** Estoy preparando tu respuesta. Tarda unos 10 segundos."):
            escuchado(audio.getvalue())
    except asistente_ia.NoDisponible as error:
        S.leer = S.aviso = f"{error} También puedes escribir."


def anotar(dicho: str, respuesta: str) -> None:
    S.aviso, S.leer = "", respuesta
    S.charla = [*S.charla, {"quien": "Persona", "texto": dicho}, {"quien": "Primer Paso", "texto": respuesta}]


def contar_hablando(audio: bytes) -> None:
    areas = {c: i["nombre"] for c, i in datos()["pyme"]["areas"].items()}
    r = voz.escuchar(audio, S.charla, areas)
    S.linea = areas.get(r["linea"], "")
    dicho = asistente_ia.limpiar(r["transcripcion"], (datos()["pyme"]["nombre"],))
    anotar(dicho, r["respuesta"])
    if r["linea"] == "otra":
        return  # lo que está fuera de nuestras líneas no se suma al problema
    S.texto = f"{S.texto.strip()} {dicho}".strip()[-1000:]
    if r["listo"]:
        analizar()
        if S.paso_negocio == "validar" and S.analisis.temas:
            partes = ". ".join(f"{n}, {nombre(t)}" for n, t in enumerate(S.analisis.temas, 1))
            S.leer = f"{r['respuesta']} Esto es lo que podemos hacer. {partes}. ¿Te parece bien? Toca el micrófono y dime."


def decidir_hablando(audio: bytes) -> None:
    r = voz.decidir(audio, {t: nombre(t) for t in S.analisis.temas})
    for d in r["decisiones"]:
        S[f"decide_{d['id']}"] = SI if d["acepta"] else NO
        if d["acepta"] and d["maximo"] > 0:
            S.topes[d["id"]] = S[f"tope_{d['id']}"] = min(d["maximo"], 5_000_000)
    anotar(asistente_ia.limpiar(r["transcripcion"], (datos()["pyme"]["nombre"],)), r["respuesta"])


def microfono(etiqueta: str, escuchado) -> None:
    """Micrófono grande y lo último que se dijeron, también por escrito."""
    with st.container(key="tarjeta-azul_voz"):
        st.subheader(etiqueta)
        if S.paso_negocio == "contar":
            lineas = [i["nombre"] for i in datos()["pyme"]["areas"].values()]
            st.markdown(f"**Estamos viendo:** {S.linea}" if S.linea else f"**Podemos ayudarte en:** {', '.join(lineas[:-1])} y {lineas[-1]}.")
        else:
            falta = next((t for t in S.analisis.temas if S.get(f"decide_{t}") is None), None)
            st.markdown(f"**Estamos viendo:** {md(nombre(falta))}" if falta else "**Ya respondiste todo.** Revisa y toca Confirmar.")
        for turno in S.charla[-2:]:
            st.markdown(f"**{'Tú' if turno['quien'] == 'Persona' else 'Primer Paso'}:** {md(turno['texto'])}")
        st.audio_input("Toca el micrófono, habla y vuelve a tocar para terminar", key=f"voz_{S.turno_voz}",
                       on_change=hablar, args=(escuchado,))
        st.caption("Tu voz se envía a Gemini, de Google, para entenderte. La app no la guarda. No digas nombres, RUT ni claves.")


def contar() -> None:
    pasos(1, 3)
    titulo("¿Qué te preocupa de tu negocio?",
           "Cuéntalo como si hablaras con alguien de confianza." if voz.activa() else
           "Escribe como si hablaras con alguien de confianza. No importan las faltas de ortografía.")
    if voz.activa():
        microfono("Cuéntamelo con tu voz", contar_hablando)
        st.markdown("**O escríbelo aquí**")
    with st.container(key="tarjeta_contar"):
        st.text_area("Tu problema", key="texto", height=150, label_visibility="collapsed", max_chars=1000,
                     placeholder="Por ejemplo: vendo harto, pero a fin de mes no me queda plata")
        st.pills("¿No sabes cómo empezar? Toca un ejemplo", list(EJEMPLOS), key="ejemplo", on_change=usar_ejemplo)
        if S.aviso:
            st.warning(S.aviso)
        st.button("Continuar", type="primary", on_click=analizar, icon=":material/arrow_forward:", key="continuar_contar")
    if not voz.activa():
        st.caption("Si prefieres hablar, toca el micrófono de tu teclado en el celular. En Windows, presiona Windows y H.")
    st.caption("Esta es una demostración: no escribas nombres, RUT, teléfonos ni claves."
               + (f" Una IA externa ({asistente_ia.proveedor()}) leerá tu texto para dividirlo. Antes quitamos correos, teléfonos y RUT."
                  if asistente_ia.activa() else ""))

    with st.expander("Prefiero elegir de una lista"):
        sub = datos()["subproblemas"]
        for clave, info in datos()["pyme"]["areas"].items():
            st.pills(info["nombre"], [t for t, s in sub.items() if s["area"] == clave], selection_mode="multi",
                     format_func=lambda t: sub[t]["titulo"], key=f"lista_{clave}")
        st.button("Continuar con lo que elegí", on_click=elegir_de_lista)


# ---------------------------------------------------------------- 2. Validar
def responder_pregunta(idea: str, clave: str) -> None:
    eleccion = S.get(clave)
    if eleccion:
        agente.responder(S.analisis, idea, None if eleccion == "ninguna" else eleccion, modelo(), datos()["subproblemas"])


def cambiar_tema(tema: str) -> None:
    nuevo = S.get(f"cambia_{tema}")
    if nuevo:
        agente.corregir(S.analisis, tema, nuevo, modelo(), datos()["subproblemas"])
        S.pop(f"decide_{tema}", None)
        S[f"decide_{nuevo}"] = SI


def aceptar_todo() -> None:
    for tema in S.analisis.temas:
        S[f"decide_{tema}"] = SI


def nombre(tema: str) -> str:
    """Cómo se llama la tarea: como la escribió la IA para este caso o, si no, como está en el catálogo."""
    return S.analisis.temas.get(tema, {}).get("titulo") or datos()["subproblemas"][tema]["titulo"]


def estimacion(tema: str) -> dict:
    """Horas y valores del proyecto. Las horas las estima el agente; si no, son las del catálogo."""
    return presupuesto.estimar(datos()["subproblemas"][tema], S.analisis.temas[tema].get("horas"))


def tope(tema: str) -> int:
    return S.topes.get(tema, estimacion(tema)["sugerido"])


def guardar_tope(tema: str) -> None:
    S.topes[tema] = int(S[f"tope_{tema}"] or 0)


def redactar(tema: str) -> dict:
    """El pedido, con lo que adaptó el agente y el presupuesto que puso la persona dueña."""
    info = S.analisis.temas[tema]
    pedido = pedidos.redactar(datos()["subproblemas"][tema], info["motivo"] if info["origen"] == "dicho" else "")
    pedido.update(titulo=nombre(tema), recibiras=info.get("recibiras", pedido["recibiras"]), pasos=info.get("pasos", []))
    return presupuesto.aplicar(pedido, estimacion(tema), tope(tema))


def pedir_presupuesto(tema: str) -> None:
    """Cuánto está dispuesta a pagar, con las horas estimadas y lo que recibiría cada joven a la vista."""
    e, maximo = estimacion(tema), tope(tema)
    izquierda, derecha = st.columns([2, 3], gap="medium", vertical_alignment="center")
    S.setdefault(f"tope_{tema}", maximo)
    izquierda.number_input("Tu presupuesto máximo ($)", 0, 5_000_000, step=5_000, key=f"tope_{tema}",
                           on_change=guardar_tope, args=(tema,))
    r = presupuesto.revisar(e, maximo)
    derecha.markdown(f"**Estimamos {e['horas']} horas de trabajo.**  \nValor sugerido: {md(pesos(e['sugerido']))}.")
    if not r["alcanza"]:
        alcance = f" Con {pesos(maximo)} alcanza para unas {r['horas_posibles']} horas." if r["horas_posibles"] >= 2 else ""
        st.warning(md(f"Para {e['horas']} horas se necesitan al menos {pesos(e['minimo'])}, para pagar el mínimo a cada joven."
                      f"{alcance} Sube el monto o deja esta parte para después."))
        return
    pedido = {**datos()["subproblemas"][tema], "pago": r["pago"]}
    cuenta = cifras.liquido(reglas.repartir_pago(pedido)["por_persona"], e["horas"] / 2)
    st.caption(md(f"Pagarías {pesos(r['pago'])}" + (", porque es el valor sugerido" if maximo > e["sugerido"] else "")
                  + f". Cada joven recibiría {pesos(cuenta['liquido'])}, con la boleta ya descontada."))


def confirmar() -> None:
    if S.con_ejemplos:  # lo que publica la persona reemplaza a los ejemplos
        S.ops, S.con_ejemplos = {}, ""
    S.pedidos = [redactar(t) for t in S.analisis.temas if S.get(f"decide_{t}") == SI and t not in S.ops]
    S.pedido_n = 0
    ir("negocio", paso_negocio="pedidos" if S.pedidos else "avance")


def validar() -> None:
    estado, sub = S.analisis, datos()["subproblemas"]
    if estado.derivar:
        titulo("Esto lo debe ver un profesional",
               "Parece un asunto judicial, y un equipo joven no puede tomarlo. Busca a una persona abogada "
               "o acércate a la Corporación de Asistencia Judicial.")
        st.button("Contar otro problema", on_click=ir, args=("negocio",), kwargs={"paso_negocio": "contar"})
        return

    pasos(2, 3)
    cantidad = len(estado.temas)
    if cantidad:
        titulo(f"Tu problema se divide en {cantidad} partes más simples" if cantidad > 1 else "Esto fue lo que entendimos",
               "Dinos si está bien. Tú decides qué se hace y qué no.")
    else:
        titulo("Ayúdanos a entender mejor", "No queremos adivinar, así que te preguntamos.")
    if voz.activa() and cantidad:
        microfono("¿Qué te parece? Dímelo", decidir_hablando)
        if S.aviso:
            st.warning(S.aviso)

    for n, pregunta in enumerate(estado.preguntas):
        with st.container(key=f"tarjeta_pregunta_{n}"):
            etiquetas(("Necesitamos tu ayuda", ""))
            st.markdown(f"**Dijiste:** «{md(pregunta['idea'])}». ¿Qué se parece más?")
            clave = f"pregunta_{pregunta['idea']}"
            st.pills("Opciones", [*pregunta["opciones"], "ninguna"], key=clave, label_visibility="collapsed",
                     format_func=lambda t: "Ninguna de estas" if t == "ninguna" else sub[t]["titulo"],
                     on_change=responder_pregunta, args=(pregunta["idea"], clave))

    for tema, info in list(estado.temas.items()):
        s, decision = sub[tema], S.get(f"decide_{tema}")
        with st.container(key=f"tarjeta{'-hecha' if decision == SI else ''}_tema_{tema}"):
            izquierda, derecha = st.columns([3, 2], gap="medium", vertical_alignment="center")
            with izquierda:
                st.subheader(nombre(tema))
                if info["origen"] == "dicho":
                    st.write(f"Porque dijiste: «{md(info['motivo'])}»")
                elif info["origen"] == "sugerido":
                    st.write(f"No lo mencionaste, pero ayuda a «{md(info['motivo'])}».")
                recibiras = info.get("recibiras", s["recibiras"])
                st.caption(md(f"Recibirías: {recibiras[0].lower()}{recibiras[1:]}."))
                if info.get("pasos"):
                    st.markdown("**Qué hará el equipo**\n" + "\n".join(f"{n}. {md(p)}" for n, p in enumerate(info["pasos"], 1)))
            with derecha:
                st.segmented_control(nombre(tema), [SI, NO], key=f"decide_{tema}", label_visibility="collapsed",
                                     format_func=lambda o, sugerido=info["origen"] == "sugerido":
                                     "Por ahora no" if sugerido and o == NO else o)
            if decision == SI:
                pedir_presupuesto(tema)
            if decision == NO and info["parecidas"]:
                st.pills("¿Era alguna de estas?", info["parecidas"], key=f"cambia_{tema}",
                         format_func=lambda t: sub[t]["titulo"], on_change=cambiar_tema, args=(tema,))

    for n, idea in enumerate(estado.fuera):
        with st.container(key=f"tarjeta_fuera_{n}"):
            etiquetas(("No es para un equipo joven", "gris"))
            st.write(f"«{md(idea)}» necesita a alguien de ese oficio. Aquí no podemos ayudarte con eso.")

    faltan = sum(S.get(f"decide_{t}") is None for t in estado.temas) + len(estado.preguntas)
    si = [t for t in estado.temas if S.get(f"decide_{t}") == SI]
    aceptados, revisados = len(si), {t: presupuesto.revisar(estimacion(t), tope(t)) for t in si}
    sin_alcanzar = any(not r["alcanza"] for r in revisados.values())
    if si and not sin_alcanzar:
        st.markdown(md(f"Pagarías como máximo {pesos(sum(r['pago'] for r in revisados.values()))} por "
                       f"{aceptados} {'proyecto' if aceptados == 1 else 'proyectos'}."))
    with st.container(horizontal=True):
        st.button("Revisa tu presupuesto" if sin_alcanzar and not faltan else "Confirmar" if not faltan
                  else f"Te faltan {faltan} respuestas" if faltan > 1 else "Te falta 1 respuesta",
                  type="primary", disabled=bool(faltan) or not aceptados or sin_alcanzar, on_click=confirmar, key="confirmar_temas",
                  icon=":material/check:" if not faltan else None)
        if estado.temas and aceptados < cantidad:
            st.button("Sí a todo", on_click=aceptar_todo)
        st.button("Volver a escribir", on_click=ir, args=("negocio",), kwargs={"paso_negocio": "contar"})

    with st.expander("¿Cómo llegó a esto el asistente?"):
        for n, linea in enumerate(estado.traza, 1):
            st.markdown(f"{n}. {md(linea)}")
        st.caption("El asistente propone y tú decides. Nada se publica sin tu confirmación.")


# ---------------------------------------------------------------- 3. Aclarar el pedido
def guardar_respuestas(pedido: dict) -> None:
    clave = pedido["id"]
    insumos = S.get(f"insumos_{clave}")
    pedido["tiene_insumos"] = None if insumos is None else insumos == "Sí, lo tengo"
    pedido["sin_apuro"] = S.get(f"plazo_{clave}") == "Sin apuro"
    pedido["criterio_propio"] = S.get(f"criterio_{clave}") or ""


def siguiente_pedido() -> None:
    if S.pedido_n + 1 < len(S.pedidos):
        S.pedido_n += 1
        ir("negocio")
    else:
        ir("negocio", paso_negocio="resumen")


def volver_pedido() -> None:
    if S.pedido_n:
        S.pedido_n -= 1
        ir("negocio")
    else:
        ir("negocio", paso_negocio="validar")


def html_pedido(pedido: dict) -> str:
    """El pedido escrito como seis preguntas con su respuesta."""
    partes = []
    for r in pedidos.revisar(pedido):
        valor = r["respuesta"]
        if isinstance(valor, list):
            texto = "<ul>" + "".join(f"<li>{escape(v)}</li>" for v in valor) + "</ul>"
        elif isinstance(valor, tuple):
            texto = f"En {valor[0]} días · {pesos(valor[1])}"
        else:
            texto = escape(valor) + "."
        partes.append(f"<dt>{escape(r['pregunta'])}</dt><dd>{texto}</dd>")
    return f'<dl class="pedido">{"".join(partes)}</dl>'


def aclarar() -> None:
    pedido = S.pedidos[S.pedido_n]
    clave = pedido["id"]
    guardar_respuestas(pedido)
    pasos(3, 3)
    titulo(md(pedido["titulo"]), f"Pedido {S.pedido_n + 1} de {len(S.pedidos)}. Un pedido claro evita malentendidos.")

    izquierda, derecha = st.columns([1, 1], gap="medium")
    with izquierda, st.container(key="tarjeta_preguntas"):
        st.subheader("Dos preguntas para ti")
        st.markdown(f"**¿Tienes a mano esto?** {md(pedido['insumos'])}")
        st.segmented_control("¿Lo tienes a mano?", ["Sí, lo tengo", "Necesito ayuda"], key=f"insumos_{clave}",
                             label_visibility="collapsed")
        st.markdown("**¿Para cuándo lo necesitas?**")
        st.segmented_control("Plazo", ["Lo antes posible", "Sin apuro"], default="Lo antes posible", required=True,
                             key=f"plazo_{clave}", label_visibility="collapsed")
        st.text_input("¿Algo más debe cumplir? (opcional)", key=f"criterio_{clave}",
                      placeholder="Por ejemplo: que se entienda en un celular")
        if pedidos.es_vago(pedido["criterio_propio"]):
            st.warning(md(next(r["consejo"] for r in pedidos.revisar(pedido) if r["pregunta"] == pedidos.LISTO)))
    revision = pedidos.revisar(pedido)
    cumplidas = sum(r["cumple"] for r in revision)
    with derecha, st.container(key="tarjeta_pedido"):
        st.subheader("Así quedó tu pedido")
        if pedido["motivo"]:
            st.html(f'<div class="cita">Dijiste: «{escape(pedido["motivo"])}»</div>')
        st.html(html_pedido(pedido))
        etiquetas((f"{cumplidas} de 6 respuestas claras", "verde" if cumplidas == 6 else "gris"))

    with st.container(horizontal=True):
        st.button("Este pedido está bien", type="primary", on_click=siguiente_pedido, icon=":material/check:",
                  disabled=cumplidas < 6, key=f"pedido_listo_{clave}",
                  help=None if cumplidas == 6 else "Falta aclarar una respuesta")
        st.button("Volver", on_click=volver_pedido)


# ---------------------------------------------------------------- Resumen y publicación
def publicar() -> None:
    for pedido in S.pedidos:
        pedido["presencial"] = pedido["id"] in S.presenciales
        S.ops[pedido["id"]] = reglas.publicar(pedido)
        S.ops[pedido["id"]]["reservado"] = True  # en la demo, el pago se reserva al publicar
        acuerdo.aceptar(S.ops[pedido["id"]], "pyme")
    S.pedidos = []
    ir("negocio", paso_negocio="avance")


def guardar_cifra(clave: str) -> None:
    S.cifras[clave] = {"veces": S[f"veces_{clave}"], "monto": S[f"monto_{clave}"]}


def cuentas(claves: list[str], total: int) -> None:
    """Cuánto se pierde hoy, cuánto cuesta y qué queda en un año si mejora nada, la mitad o todo."""
    lista = {c: ejemplo(c) for c in claves}
    sub = datos()["subproblemas"]
    with st.container(key="tarjeta_cuentas"):
        st.subheader("¿Te conviene? Míralo en cifras")
        a, b = st.columns(2)
        with a:
            dato(pesos(sum(map(cifras.perdida_mensual, lista.values()))), "pierdes hoy cada mes, según este ejemplo")
        with b:
            dato(pesos(total), "pagas una sola vez")
        st.html('<table class="cuentas">' + "".join(
            f"<tr><td><b>{escape(e['pierdes'])}</b><br>{escape(sub[c]['titulo'])}</td><td>{pesos(cifras.perdida_mensual(e))} al mes</td></tr>"
            for c, e in lista.items()) + "</table>")
        st.markdown("**Después de pagar, en un año te quedaría:**")
        for columna, (nombre, mejora) in zip(st.columns(3), cifras.ESCENARIOS.items()):
            with columna:
                dato(con_signo(sum(cifras.resultado(e, 0, mejora) for e in lista.values()) - total), nombre.lower())
        mes = cifras.meses_para_recuperar(list(lista.values()), total)
        st.write("Si mejora la mitad, recuperas lo que pagaste en " + (f"{mes} {'mes' if mes == 1 else 'meses'}." if mes else "más de un año."))
        with st.expander("Cambiar estos números por los míos", icon=":material/edit:"):
            for c, e in lista.items():
                a, b = st.columns(2)
                a.number_input(e["que"], 0, 1000, int(e["veces"]), key=f"veces_{c}", on_change=guardar_cifra, args=(c,))
                b.number_input(f"{e['cada']} ($)", 0, 10_000_000, int(e["monto"]), step=1000, key=f"monto_{c}",
                               on_change=guardar_cifra, args=(c,))
        nota = "Es un ejemplo con números ficticios, no una promesa."
        if "respaldos" in lista:
            nota += " El IVA supone compras con 19% incluido; lo que ya pasó normalmente no se recupera."
        st.caption(nota)


def forma_de_pago() -> bool:
    """Una pregunta basta para saber si es un trabajo puntual o un empleo. Devuelve si se puede publicar."""
    with st.container(key="tarjeta_pago"):
        st.subheader("¿Cómo se paga?")
        st.segmented_control("¿Necesitas que trabajen en un horario?", [pago.RESULTADO, pago.HORARIO], key="modalidad")
        if S.modalidad == pago.HORARIO:
            st.warning("**Eso es un empleo y necesita un contrato.** Con horario fijo y tus órdenes, una boleta no basta. "
                       "Aquí solo publicamos trabajos por resultado.")
            if "contratar" not in S.ops and all(p["id"] != "contratar" for p in S.pedidos):
                st.button("Ayúdenme a preparar ese contrato", on_click=agregar_contratar, key="agregar_contratar",
                          icon=":material/add:")
        elif S.modalidad == pago.RESULTADO:
            st.markdown("- **Pagas antes de empezar** y el dinero queda reservado.\n"
                        "- **El equipo lo recibe** cuando la guía aprueba y tú recibes el trabajo.\n"
                        "- **Cada joven entrega su boleta de honorarios.**")
            st.pills("¿Deben ir a tu negocio en alguno? (opcional)", [p["id"] for p in S.pedidos], selection_mode="multi",
                     key="presenciales", format_func=lambda c: datos()["subproblemas"][c]["titulo"])
            st.caption(f"Si van, les devuelves el pasaje: hasta {md(pesos(pago.TOPE_PASAJE))} por persona, aparte de su pago.")
    return S.modalidad == pago.RESULTADO


def agregar_contratar() -> None:
    """Quien necesita horario puede pedir ayuda para hacer bien ese contrato."""
    S.pedidos.append(pedidos.redactar(datos()["subproblemas"]["contratar"], ""))
    S.pedido_n, S.modalidad = len(S.pedidos) - 1, None
    ir("negocio", paso_negocio="pedidos")


def resumen() -> None:
    cantidad = len(S.pedidos)
    pasajes = sum(2 * pago.TOPE_PASAJE for p in S.pedidos if p["id"] in S.presenciales)
    total = sum(p["pago"] for p in S.pedidos) + pasajes
    titulo("Revisa antes de publicar", "Cada pedido será una oportunidad para dos jóvenes, con una guía que revisa su trabajo.")
    with st.container(key="tarjeta_resumen"):
        for pedido in S.pedidos:
            a, b = st.columns([4, 1], vertical_alignment="center")
            a.markdown(f"**{pedido['titulo']}**  \n{pedidos.plazo(pedido)} días de trabajo"
                       + (" · con firma profesional" if pedido["firma"] else ""))
            b.markdown(f"**{md(pesos(pedido['pago']))}**")
        if pasajes:
            a, b = st.columns([4, 1], vertical_alignment="center")
            a.markdown("**Pasajes del equipo**  \nComo máximo, con comprobante")
            b.markdown(f"**{md(pesos(pasajes))}**")
        st.divider()
        a, b = st.columns([4, 1], vertical_alignment="center")
        a.markdown("**Total**")
        b.markdown(f"**{md(pesos(total))}**")
    cuentas([p["id"] for p in S.pedidos], total)
    por_resultado = forma_de_pago()
    with st.container(key="tarjeta_acuerdo"):
        st.subheader("Tu acuerdo de reserva")
        st.write("El equipo promete cuidar tu información. Tú también prometes algunas cosas:")
        clausulas("pyme")
        acepta = st.checkbox("Leí el acuerdo y lo acepto", key="acepta_pyme")
    with st.container(horizontal=True):
        st.button(f"Publicar {cantidad} pedidos" if cantidad > 1 else "Publicar mi pedido", type="primary",
                  on_click=publicar, icon=":material/check:", key="publicar", disabled=not (acepta and por_resultado),
                  help=None if acepta and por_resultado else "Primero di cómo se trabaja y acepta el acuerdo de reserva")
        st.button("Volver", on_click=ir, args=("negocio",), kwargs={"paso_negocio": "pedidos"})


# ---------------------------------------------------------------- Mi negocio: pedidos y evolución
ESTADO_SIMPLE = {
    reglas.PUBLICADA: ("Buscando equipo", "gris"), reglas.EN_CURSO: ("Trabajando", ""),
    reglas.EN_REVISION: ("En revisión", ""), reglas.REVISADA: ("Falta la firma", ""),
    reglas.APROBADA: ("Listo para recibir", "verde"), reglas.CERRADA: ("Terminado", "verde"),
}


def guardar_siguiente(clave: str) -> None:
    """El mejor resultado no es un trabajo puntual, sino que se transforme en empleo."""
    S.ops[clave]["siguiente"] = S.get(f"siguiente_{clave}")


MEJORAS = {"Nada todavía": 0.0, "Más o menos la mitad": 0.5, "Casi todo": 1.0}


def guardar_mejora(clave: str) -> None:
    """Cambia la estimación por lo que la persona dueña vio de verdad."""
    S.ops[clave]["mejora"] = MEJORAS.get(S.get(f"mejora_{clave}"))


def guardar_recomendacion(clave: str) -> None:
    """Si el texto muestra algo privado, se guardan solo las frases elegidas."""
    pyme, texto = datos()["pyme"], S.get(f"palabras_{clave}") or ""
    confianza.recomendar(S.ops[clave], S.get(f"frases_{clave}") or [], "" if confianza.es_privado(texto, pyme) else texto, pyme)


def pedir_recomendacion(clave: str) -> None:
    actual = S.ops[clave]["recomendacion"]
    st.pills("¿Qué dirías de su trabajo?", confianza.FRASES, selection_mode="multi", key=f"frases_{clave}",
             default=actual["frases"], on_change=guardar_recomendacion, args=(clave,))
    texto = st.text_input("¿Algo más, con tus palabras? (opcional)", value=actual["texto"], key=f"palabras_{clave}", max_chars=140,
                          on_change=guardar_recomendacion, args=(clave,), placeholder="Por ejemplo: me ayudaron a entender mis gastos")
    if confianza.es_privado(texto, datos()["pyme"]):
        st.warning("Eso parece información privada. Quita los nombres, montos o teléfonos para poder mostrarlo.")
    st.caption("Es voluntario. Aparecerá en el CV del equipo, sin tu nombre ni el de tu negocio.")


def cuentas_reales() -> None:
    cerradas = {c: o for c, o in S.ops.items() if o["estado"] == reglas.CERRADA}
    parte = lambda o: cifras.parte_que_mejoro(o["mejora"])
    sin_responder = sum(o["mejora"] is None for o in cerradas.values())
    with st.container(key="tarjeta_cuentas_reales"):
        st.subheader("Tus cuentas")
        a, b, c = st.columns(3)
        with a:
            dato(pesos(sum(pago.costo(o["pedido"]) for o in cerradas.values())), "pagaste")
        with b:
            dato(pesos(sum(cifras.perdida_mensual(ejemplo(k)) * parte(o) for k, o in cerradas.items())), "dejas de perder al mes")
        with c:
            dato(con_signo(sum(cifras.resultado(ejemplo(k), pago.costo(o["pedido"]), parte(o)) for k, o in cerradas.items())),
                 "te quedaría en un año")
        st.caption("Estimamos que mejoró la mitad. Más abajo puedes decirnos cuánto mejoró de verdad." if sin_responder == len(cerradas)
                   else "Calculado con lo que nos contaste" + (" y una estimación para el resto." if sin_responder else "."))


def barra_area(nombre: str, antes: int, ahora: int) -> str:
    texto = f"{antes}% → <b>{ahora}%</b>" if ahora != antes else f"{ahora}%"
    return (f'<div class="barra-area"><div class="texto"><span>{escape(nombre)}</span><span>{texto}</span></div>'
            f'<div class="riel" role="img" aria-label="{escape(nombre)}: de {antes}% a {ahora}%">'
            f'<b style="width:{ahora}%"></b>' + (f'<i style="width:{antes}%"></i>' if ahora != antes else "") + "</div></div>")


def meta_negocio(salud: dict[str, int]) -> None:
    """Qué quiere lograr el negocio, qué significa en el día a día y qué ordenar primero."""
    d = datos()
    with st.container(key="tarjeta_meta"):
        st.subheader("¿Cuál es tu meta?")
        meta = st.pills("Meta", list(metas.METAS_PYME), default="Duplicar mis ventas", required=True, key="meta_pyme",
                        label_visibility="collapsed")
        veces, claves = metas.METAS_PYME[meta]
        if veces:
            a, b, c = st.columns(3)
            ventas = a.number_input("Vendes al mes ($)", 100_000, 100_000_000, 1_500_000, 100_000, key="meta_ventas")
            compra = b.number_input("Compra promedio ($)", 500, 5_000_000, 8_000, 500, key="meta_compra")
            meses = c.number_input("Plazo en meses", 3, 36, 12, key="meta_meses")
            r = metas.crecer(ventas, compra, veces, meses)
            a, b, c = st.columns(3)
            with a:
                dato(pesos(r["meta"]), "al mes es tu meta")
            with b:
                dato(f"+{r['compras_dia']}", "ventas más cada día")
            with c:
                dato(f"{r['por_mes']:.1%}".replace(".", ","), "de crecimiento cada mes")
        st.markdown("**Qué conviene ordenar para llegar**")
        st.html("".join(barra_area(d["pyme"]["areas"][c]["nombre"], salud[c], salud[c]) for c in claves))
        peor = min(claves, key=salud.get)
        ayudan = [s["titulo"] for t, s in d["subproblemas"].items() if s["area"] == peor and t not in S.ops][:2]
        if ayudan:
            st.markdown(f"**Parte por {area(peor).lower()}:** {' o '.join(x.lower() for x in ayudan)}.")
        st.caption("Es una guía para decidir, no una promesa de ventas.")


def avance() -> None:
    d = datos()
    pyme = d["pyme"]
    if not S.ops:
        titulo("Todavía no tienes pedidos", "Cuéntanos qué te preocupa y lo dividimos en partes simples.")
        st.button("Contar mi problema", type="primary", on_click=ir, args=("negocio",), kwargs={"paso_negocio": "contar"})
        return
    r = evolucion.avance_pyme(pyme, d["jovenes"], S.ops, S.trato)
    listos = [c for c, o in S.ops.items() if o["estado"] == reglas.APROBADA]
    if r["mejoras"]:
        titulo(f"{pyme['nombre']} mejoró en {len(r['mejoras'])} aspectos" if len(r["mejoras"]) > 1
               else f"{pyme['nombre']} mejoró en 1 aspecto", "Esto cambió desde que empezaste.")
    elif listos:
        titulo("Tienes un trabajo listo", "Ya fue revisado. Recíbelo aquí.")
    else:
        titulo("Tus pedidos están publicados", "Ahora los jóvenes pueden postular. Aquí verás cuando algo esté listo.")

    if r["mejoras"]:
        izquierda, derecha = st.columns(2, gap="medium")
        with izquierda, st.container(key="tarjeta_mejoras"):
            st.subheader("Qué mejoró")
            for mejora in r["mejoras"]:
                st.markdown(f":material/check_circle: **{mejora['texto']}**  \n{area(mejora['area'])}")
            equipo = [f"{persona(j)} ({d['jovenes'][j]['especialidad']})" for j in r["equipo"]]
            st.markdown(f"**Trabajaste con:** {', '.join(equipo)}.")
        with derecha, st.container(key="tarjeta_areas"):
            st.subheader("Orden de tu negocio")
            st.html("".join(barra_area(info["nombre"], r["salud_antes"][c], r["salud_ahora"][c])
                            for c, info in pyme["areas"].items()))
            cambio = f" (antes: {r['nivel_antes']})" if r["nivel_antes"] != r["nivel_ahora"] else ""
            st.markdown(f"**Etapa:** {r['nivel_ahora']}{cambio}")
            st.caption("Mide qué tan ordenado está tu negocio, no cuánto vende.")
        cuentas_reales()

    meta_negocio(r["salud_ahora"])

    st.header("Tus pedidos")
    for clave, op in S.ops.items():
        pedido = op["pedido"]
        with st.container(key=f"tarjeta_op_{clave}"):
            a, b = st.columns([3, 2], vertical_alignment="center")
            with a:
                st.markdown(f"**{pedido['titulo']}**")
                equipo = f"{persona(op['lidera'])} y {persona(op['apoya'])}" if op["lidera"] else ""
                previos = reglas.pasos_previos(op, S.ops)
                if equipo:
                    st.caption(f"Equipo: {equipo}. Acompaña {d['guias'][pedido['area']]['nombre']}.")
                    etiquetas(("Identidad confirmada", "verde"), ("Acuerdo de reserva aceptado", "verde"))
                elif previos:
                    st.caption("Empieza cuando termine: " + ", ".join(S.ops[p]["pedido"]["titulo"].lower() for p in previos) + ".")
            with b:
                if op["estado"] == reglas.APROBADA:
                    st.button(f"Recibir y liberar {md(pesos(pedido['pago']))}", type="primary", key=f"pagar_{clave}",
                              on_click=pagar, args=(clave,), help="Pago simulado")
                else:
                    etiquetas(ESTADO_SIMPLE[op["estado"]])
            if op["lidera"]:
                if op["estado"] != reglas.CERRADA:
                    conversacion(clave, "pyme")
                constancia(clave)
            if op["estado"] == reglas.CERRADA:
                st.pills("¿Cuánto mejoró esto?", list(MEJORAS), key=f"mejora_{clave}", on_change=guardar_mejora, args=(clave,),
                         default=next((n for n, v in MEJORAS.items() if v == op["mejora"]), None))
                pedir_recomendacion(clave)
                st.pills("¿Quieres seguir con este equipo?", list(pago.SIGUIENTE), key=f"siguiente_{clave}", default=op["siguiente"],
                         on_change=guardar_siguiente, args=(clave,))
                if op["siguiente"]:
                    st.caption(pago.SIGUIENTE[op["siguiente"]])
    st.button("Contar otro problema", on_click=ir, args=("negocio",),
              kwargs={"paso_negocio": "contar", "texto": ""}, icon=":material/add:")
