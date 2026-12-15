"""Pantallas de quien busca su primera experiencia: oportunidades, trabajo, CV y evolución."""

from datetime import date
from html import escape

import streamlit as st

from pantallas.comun import (S, area, cita, clausulas, completar_demo, constancia, conversacion, dato, datos, ejemplo, etiquetas, habilidad, ir, md, nombres,
                             persona, pesos, titulo, tomar)
from pantallas.negocio import html_pedido
from primer_paso import acuerdo, carga, cifras, confianza, cv, equipos, evolucion, finanzas, gamificacion, graficos, metas, pago, pedidos, reglas, word

PESTANAS = {
    "oportunidades": ("Trabajos", ":material/search:"), "trabajo": ("En curso", ":material/task_alt:"),
    "cv": ("Mi CV", ":material/description:"), "evolucion": ("Mi avance", ":material/trending_up:"),
}


PUERTA = {
    "Otro trabajo": "Se paga con boleta, igual que este.",
    "Una práctica": "Pide a tu institución el convenio antes de partir.",
    "Un contrato": "Revisa que incluya cotizaciones, horario y sueldo.",
}


def yo() -> dict:
    return datos()["jovenes"][S.joven_id]


def mis_trabajos() -> list[dict]:
    return evolucion.trabajos_de(S.joven_id, S.ops)


def pantalla() -> None:
    {"oportunidades": oportunidades, "trabajo": trabajo, "cv": mi_cv, "evolucion": mi_avance,
     "acuerdo": aceptar_acuerdo}[S.pestana_joven]()


def navegacion() -> None:
    with st.bottom, st.container(key="navegacion"):
        for columna, (clave, (nombre, icono)) in zip(st.columns(4, gap="small"), PESTANAS.items()):
            columna.button(nombre, icon=icono, key=f"nav_{clave}", width="stretch", on_click=ir, args=("joven",),
                           kwargs={"pestana_joven": clave}, type="primary" if S.pestana_joven == clave else "secondary")


def porcentaje(parte: float) -> str:
    return f"{parte * 100:g}%".replace(".", ",")


# ---------------------------------------------------------------- Oportunidades
def postular(clave: str, equipo: dict) -> None:
    S.por_tomar = (clave, equipo)
    ir("joven", pestana_joven="acuerdo")


def empezar() -> None:
    clave, equipo = S.por_tomar
    S.por_tomar = None
    S.verificacion[S.joven_id] = confianza.confirmar()
    acuerdo.aceptar(S.ops[clave], S.joven_id)
    tomar(clave, equipo)
    ir("joven", pestana_joven="trabajo")


def aceptar_acuerdo() -> None:
    """Antes de ver datos de la pyme: confirmar quién es (una vez) y aceptar el acuerdo (en cada trabajo)."""
    clave, equipo = S.por_tomar or (None, {})
    if S.joven_id not in (equipo.get("lidera"), equipo.get("apoya")):
        oportunidades()
        return
    titulo("Antes de empezar, lee esto", "Vas a ver información privada de un negocio. Este acuerdo los protege a los dos.")
    if not confianza.esta_verificada(S.verificacion.get(S.joven_id)):
        with st.container(key="tarjeta_identidad"):
            st.subheader("Primero, confirmamos quién eres")
            st.markdown("  \n".join(f"**{nombre}.** {detalle}" for nombre, detalle in confianza.REQUISITOS.values()))
            st.caption("Se hace una sola vez. En esta demo es simulado. Nunca te pediremos tu ClaveÚnica ni claves del banco o del SII.")
    with st.container(key="tarjeta_acuerdo"):
        etiquetas((S.ops[clave]["pedido"]["titulo"], ""))
        st.subheader("Tu acuerdo de reserva")
        clausulas(S.joven_id)
        acepta = st.checkbox("Leí el acuerdo y lo acepto", key=f"acepta_{S.joven_id}_{clave}")
        with st.container(horizontal=True):
            st.button("Aceptar y empezar", type="primary", disabled=not acepta, on_click=empezar, key="empezar",
                      icon=":material/verified_user:")
            st.button("Volver", on_click=ir, args=("joven",), kwargs={"pestana_joven": "oportunidades"}, key="volver_acuerdo")


def proyeccion(claves: list[str]) -> None:
    """Cuánto podría recibir si mantiene un ritmo de trabajo, con la boleta ya descontada."""
    lista = [S.ops[c]["pedido"] for c in claves]
    promedio = round(sum(reglas.repartir_pago(p)["por_persona"] for p in lista) / len(lista))
    horas = sum(p["horas"] / 2 for p in lista) / len(lista)
    with st.container(key="tarjeta_proyeccion"):
        st.subheader("¿Cuánto podrías recibir?")
        al_mes = st.segmented_control("Si haces al mes", [1, 2, 4], default=2, required=True, key="ritmo",
                                      format_func=lambda n: f"{n} {'trabajo' if n == 1 else 'trabajos'}")
        meses = cifras.proyectar(promedio, al_mes, date.today())
        primero = meses[0]
        for columna, (fila, texto) in zip(st.columns(3), ((0, "llegarían a tu cuenta al mes"), (2, "en 3 meses"), (5, "en 6 meses"))):
            with columna:
                dato(pesos(meses[fila]["acumulado"]), texto)
        filas = (("Tus boletas de honorarios", primero["bruto"]), (f"Descuento de la boleta ({porcentaje(primero['tasa'])})", -primero["retencion"]),
                 ("<b>Llega a tu cuenta cada mes</b>", primero["liquido"]))
        st.html('<table class="cuentas">' + "".join(f"<tr><td>{n}</td><td>{pesos(v)}</td></tr>" for n, v in filas) + "</table>")
        st.caption(f"Es una proyección con el promedio de los trabajos publicados, unas {round(horas * al_mes)} horas al mes. No es una "
                   "promesa: depende de que haya pedidos. El descuento es un adelanto que se revisa en tu declaración de renta.")
        if primero["tasa"] != cifras.liquido(promedio, 1, date.today().year)["tasa"]:
            st.caption(f"Desde enero de {primero['anio']} el descuento sube a {porcentaje(primero['tasa'])}, por eso aquí es mayor "
                       "que en los trabajos de este año.")


def oportunidades() -> None:
    d, joven = datos(), yo()
    publicadas = {c: o for c, o in S.ops.items() if o["estado"] == reglas.PUBLICADA}
    opciones = []
    for clave, op in publicadas.items():
        equipo = next(iter(equipos.armar_equipos(d["jovenes"], op["pedido"], d["habilidades"], con=joven["id"])), None)
        if equipo:
            opciones.append((bool(reglas.pasos_previos(op, S.ops)), -equipo["puntaje"], clave, equipo))
    opciones.sort(key=lambda o: o[:3])

    if not opciones:
        if publicadas:
            titulo(f"Hola, {joven['nombre']}", "Hay trabajos publicados, pero todavía no calzan con lo que sabes. "
                                               "Vuelve pronto: cada pyme publica pedidos distintos.")
        else:
            titulo(f"Hola, {joven['nombre']}", "Por ahora no hay trabajos nuevos. Aparecen cuando una pyme publica un pedido.")
            st.button("Ver cómo publica una pyme", on_click=ir, args=("negocio",), icon=":material/storefront:")
        return

    titulo(f"Hola, {joven['nombre']}", "No necesitas experiencia previa. Trabajas en equipo y una guía te acompaña.")
    proyeccion([o[2] for o in opciones])
    for bloqueada, _, clave, equipo in opciones:
        pedido = S.ops[clave]["pedido"]
        otra = equipo["apoya"] if equipo["lidera"] == joven["id"] else equipo["lidera"]
        lidera = equipo["lidera"] == joven["id"]
        sabe = [h for h in pedido["habilidades"] if h in joven["conocidas"]]
        aprende = [h for h in pedido["habilidades"] if h not in joven["conocidas"]]
        with st.container(key=f"tarjeta_oferta_{clave}"):
            etiquetas((area(pedido["area"]), ""), (f"Pyme de {d['pyme']['rubro'].lower()}", "gris"),
                      (d["pyme"]["verificada"], "verde"))
            st.subheader(pedido["titulo"])
            cuenta = cifras.liquido(reglas.repartir_pago(pedido)["por_persona"], pedido["horas"] / 2)
            a, b, c = st.columns(3)
            with a:
                dato(pesos(cuenta["liquido"]), "llegan a tu cuenta")
            with b:
                dato(f"{pedido['horas'] / 2:g}".replace(".", ",") + " horas", "de trabajo")
            with c:
                dato(f"{pedidos.plazo(pedido)} días", "de plazo")
            lineas = [f"**Las cuentas:** ganas {md(pesos(cuenta['bruto']))} y se descuentan {md(pesos(cuenta['retencion']))} "
                      f"({porcentaje(cuenta['tasa'])}) por tu boleta de honorarios. La pyme ya reservó el pago.",
                      f"**Dónde:** en el negocio. Te devuelven el pasaje aparte, hasta {md(pesos(pago.TOPE_PASAJE))}."
                      if pedido.get("presencial") else "**Dónde:** desde tu casa y a tu ritmo, sin horario fijo.",
                      f"**Ya sabes:** {nombres(sabe)}."]
            if pedido.get("pasos"):
                lineas.append("**Qué harán:** " + "; ".join(md(p[0].lower() + p[1:]) for p in pedido["pasos"]) + ".")
            if aprende:
                lineas.append(f"**Vas a aprender:** {nombres(aprende)}.")
            lineas.append(f"**Tu equipo:** {'lideras tú y apoya' if lidera else 'apoyas tú y lidera'} "
                          f"{persona(otra)}, de {d['jovenes'][otra]['especialidad']}. "
                          f"Los acompaña {d['guias'][pedido['area']]['nombre']}.")
            st.markdown("  \n".join(lineas))
            with st.expander("Ver el pedido completo"):
                st.html(html_pedido(pedido))
            if bloqueada:
                previos = ", ".join(S.ops[p]["pedido"]["titulo"].lower() for p in reglas.pasos_previos(S.ops[clave], S.ops))
                st.caption(f"Se abre cuando termine: {previos}.")
            else:
                st.button("Quiero participar", type="primary", key=f"postula_{clave}", on_click=postular,
                          args=(clave, equipo), icon=":material/check:")
    with st.expander("¿Por qué me muestran estos trabajos?"):
        st.write("Ordenamos los trabajos por cuánto puedes crecer (60%) y por cuánto cubre tu equipo lo que se necesita (40%). "
                 "No miramos tu edad, tu nombre, tu comuna ni tus puntos.")


# ---------------------------------------------------------------- Trabajo en curso
def enviar(clave: str) -> None:
    op = S.ops[clave]
    if op["comentario"]:
        op.update(corregido=True, comentario="")
    reglas.avanzar(op, reglas.EN_REVISION)
    S.cambios += 1


@st.cache_data
def analisis_financiero(caja: float):
    mov = finanzas.preparar(carga.cargar_movimientos())
    flujo = finanzas.flujo_mensual(mov)
    return mov, flujo, finanzas.proyectar(flujo, caja)


def contenido(clave: str) -> None:
    """Lo que preparó el equipo. Las tres tareas de finanzas usan datos ficticios y cálculos reales."""
    if clave not in ("respaldos", "flujo", "credito"):
        st.text_area("Cuenta qué hicieron", key=f"resultado_{clave}", height=90,
                     placeholder="Describe el trabajo en pocas frases")
        st.caption("En esta demo, el análisis automático funciona para facturas, caja y crédito.")
        return
    mov, flujo, proyeccion = analisis_financiero(datos()["pyme"]["caja_actual"])
    if clave == "respaldos":
        sin = finanzas.respaldos(mov)
        a, b = st.columns(2)
        with a:
            dato(sin["cantidad"], "gastos sin boleta o factura")
        with b:
            dato(pesos(sin["monto"]), f"sin respaldo, {sin['porcentaje']:.0%} del gasto")
        with st.expander("Ver por categoría"):
            st.dataframe([{"Categoría": f["categoria"], "Gastos sin respaldo": f["count"], "Monto": pesos(f["sum"])}
                          for _, f in sin["por_categoria"].reset_index().iterrows()], hide_index=True)
    elif clave == "flujo":
        a, b = st.columns(2)
        a.markdown("**Lo que quedó cada mes**")
        a.altair_chart(graficos.neto_mensual(flujo), width="stretch")
        b.markdown("**Caja de los próximos 6 meses**")
        b.altair_chart(graficos.caja_proyectada(proyeccion), width="stretch")
        st.caption("«Prudente» supone que las ventas bajan 10%. Es una estimación, no una recomendación.")
        with st.expander("Ver los datos en una tabla"):
            caja = proyeccion.pivot(index="mes", columns="escenario", values="caja")
            caja.index = [finanzas.nombre_mes(m) for m in caja.index]
            st.dataframe(caja.map(pesos))
    else:
        st.markdown("**Antes de volver a pedir el crédito, conviene:**")
        for brecha in finanzas.brechas(mov, flujo, proyeccion):
            st.markdown(f"- {md(brecha)}")


def trabajo() -> None:
    d = datos()
    mias = {c: o for c, o in S.ops.items() if S.joven_id in (o["lidera"], o["apoya"]) and o["estado"] != reglas.CERRADA}
    if not mias:
        titulo("No tienes trabajos en curso", "Elige uno y aparecerá aquí.")
        st.button("Ver trabajos", type="primary", on_click=ir, args=("joven",), kwargs={"pestana_joven": "oportunidades"})
        return
    titulo("Tu trabajo en curso", "Marca lo que ya está listo. Cuando esté todo, envíalo a tu guía.")
    for clave, op in mias.items():
        pedido, guia = op["pedido"], d["guias"][op["pedido"]["area"]]["nombre"]
        with st.container(key=f"tarjeta_trabajo_{clave}"):
            st.subheader(pedido["titulo"])
            st.caption(f"Lidera {persona(op['lidera'])} · Apoya {persona(op['apoya'])} · Acompaña {guia}")
            if op["comentario"]:
                st.warning(f"**{guia} te comentó:** {md(op['comentario'])} Corregir también es aprender.")
            contenido(clave)
            conversacion(clave, S.joven_id)
            constancia(clave)
            if op["estado"] == reglas.EN_CURSO:
                st.markdown("**Está listo cuando:**")
                listos = [st.checkbox(c, key=f"listo_{clave}_{n}") for n, c in enumerate(pedidos.criterios(pedido))]
                st.button(f"Enviar a {guia}", type="primary", key=f"enviar_{clave}", on_click=enviar, args=(clave,),
                          disabled=not all(listos), icon=":material/send:")
            else:
                etiquetas(({reglas.EN_REVISION: f"{guia} lo está revisando", reglas.REVISADA: "Falta la firma profesional",
                            reglas.APROBADA: "Aprobado: la pyme lo está recibiendo"}[op["estado"]], "verde"))


# ---------------------------------------------------------------- CV
def ver_ejemplo() -> None:
    """Para quien prueba la app: muestra el CV con trabajos terminados, sin recorrer cada paso."""
    d = datos()
    if not S.ops:
        sirven = [t for t, s in d["subproblemas"].items() if not s["necesita"]
                  and equipos.armar_equipos(d["jovenes"], s, d["habilidades"], con=S.joven_id)]
        for tema in sirven[:2]:
            pedido = pedidos.redactar(d["subproblemas"][tema], "")
            pedido.update(tiene_insumos=True, presencial=False)
            S.ops[tema] = reglas.publicar(pedido)
            S.ops[tema]["reservado"] = True
            acuerdo.aceptar(S.ops[tema], "pyme")
    completar_demo()
    S.cv_ejemplo = True
    ir("joven", pestana_joven="cv")


def que_cambio(nuevo: dict, inicial: dict) -> None:
    """Lo que se agregó al CV desde la primera versión, en una lista corta."""
    logros = lambda c: [l["texto"] for e in c["experiencia"] for l in e["logros"]]
    sumados = [t.split(" (comprobante ")[0] for t in logros(nuevo) if " (comprobante " in t]
    antes = {h["texto"] for h in inicial["demostradas"]}
    habilidades = [h["texto"] for h in nuevo["demostradas"] if h["texto"] not in antes]
    st.subheader("Qué cambió en tu CV")
    st.markdown("\n".join(f"- {md(t)}." for t in sumados))
    if habilidades:
        st.markdown("**Habilidades que ahora puedes demostrar**")
        etiquetas(*((h, "verde") for h in habilidades))


def mi_cv() -> None:
    d, joven, trabajos = datos(), yo(), mis_trabajos()
    crear = lambda n: cv.crear(joven, trabajos[:n], d["habilidades"], d["pyme"]["rubro"], d["guias"], d["validadores"])
    titulo("Tu CV crece contigo", "Cada trabajo aprobado se agrega solo. Nada se inventa: todo lo revisó una guía.")

    if not trabajos:
        with st.container(key="tarjeta-azul_ejemplo_cv"):
            st.subheader("Mira cómo cambiaría tu CV")
            st.write("Termina tu primer trabajo y cambiará solo. Si estás probando la app, puedes ver el resultado ahora.")
            st.button("Ver cómo quedaría", on_click=ver_ejemplo, icon=":material/auto_awesome:", key="ver_ejemplo_cv")

    versiones = list(range(len(trabajos) + 1))
    etiqueta = lambda n: "Primera versión" if n == 0 else f"Con {n} trabajo" + ("s" if n > 1 else "")
    elegida = versiones[-1]
    if trabajos:
        if S.get("cv_ejemplo"):
            st.caption("Es un ejemplo con trabajos ficticios.")
        elegida = st.segmented_control("Versiones", versiones, default=versiones[-1], required=True, format_func=etiqueta,
                                       key=f"version_{S.joven_id}_{len(trabajos)}", label_visibility="collapsed")
    actual, inicial = crear(elegida), crear(0)
    base = cv.indicadores(inicial)
    with st.container(key="tarjeta_indicadores"):
        for columna, (nombre, valor) in zip(st.columns(3), cv.indicadores(actual).items()):
            with columna:
                dato(f"{base[nombre]} → {valor}" if valor != base[nombre] else valor, nombre)
        if elegida:
            que_cambio(actual, inicial)
        with st.container(horizontal=True):
            st.download_button("Descargar mi CV en Word", data=cv.a_word(actual), icon=":material/download:", type="primary",
                               file_name=f"CV_{joven['nombre']}_{joven['apellido']}.docx", mime=word.TIPO, key="descargar_cv")
            if trabajos:
                st.button("Ver lo que ve quien contrata", on_click=ir, args=("comprobar",), icon=":material/visibility:",
                          kwargs={"codigo": trabajos[-1]["codigo"], "volver_a": "joven"}, key="ver_comprobar")

    with st.container(key="comparar_cv"):
        izquierda, derecha = st.columns([2, 3], gap="medium")
        with izquierda:
            st.subheader("Antes")
            st.html(cv.html_inicial(joven))
            st.markdown("**Qué le jugaba en contra**\n" + "\n".join(f"- **{q}:** {d}" for q, d in cv.PROBLEMAS_INICIALES))
        with derecha:
            st.subheader("Ahora, en formato Harvard")
            st.html(cv.a_html(actual))


# ---------------------------------------------------------------- Evolución
def ficha_puesto(joven: dict, trabajos: list[dict]) -> None:
    """Ficha de 0 a 99 para el puesto al que aspira: cómo llegó, cómo está y qué le falta."""
    d = datos()
    opciones = metas.puestos(d["equivalencias"], d["subproblemas"])
    nombres_puestos = list(opciones)
    with st.container(key="tarjeta_puesto"):
        st.subheader("Tu ficha para el puesto que quieres")
        meta = st.selectbox("¿A qué puesto aspiras?", nombres_puestos, key=f"puesto_{S.joven_id}",
                            index=nombres_puestos.index(metas.puesto_sugerido(joven, opciones)))
        antes, ahora = metas.ficha(joven, [], opciones[meta]), metas.ficha(joven, trabajos, opciones[meta])
        pares = [(habilidad(h), antes["tecnicas"][h], v) for h, v in ahora["tecnicas"].items()]
        pares += [(n, antes["otras"][n], v) for n, v in ahora["otras"].items()]
        subio = ahora["total"] - antes["total"]
        st.html(f'<div class="ficha"><div class="ficha-total"><b>{ahora["total"]}</b><span>de 99</span>'
                f'<strong>{escape(joven["nombre"])}</strong><span>{escape(meta)}</span>'
                + (f'<em>+{subio} desde que llegó</em>' if subio else "") + '</div><div class="ficha-datos">'
                + "".join(f'<div><span>{escape(n)}</span><b>{v}</b><i><u style="width:{v}%"></u></i>'
                          f'<small>{f"antes {a}" if a != v else "sin cambios"}</small></div>' for n, a, v in pares) + "</div></div>")
        if ahora["falta"]:
            falta = ahora["falta"][0]
            ayuda = next((s["titulo"] for t, s in d["subproblemas"].items() if falta in s["habilidades"]), "")
            st.markdown(f"**Tu próximo paso:** demostrar «{habilidad(falta).lower()}». Te sirve un trabajo como «{ayuda}».")
            st.button("Ver trabajos", on_click=ir, args=("joven",), kwargs={"pestana_joven": "oportunidades"}, key="ver_trabajos_meta")
        else:
            st.markdown("**Ya demostraste las habilidades de este puesto.** Descarga tu CV y sigue sumando experiencia y liderazgo.")
        with st.expander("¿Cómo se calcula?"):
            st.write("Solo suma lo que tiene respaldo: conocer una habilidad vale 40, demostrarla 70 y cada trabajo más, 15. "
                     "Las habilidades del puesto pesan 70%. Experiencia, liderazgo y recomendaciones pesan 30%.")
            st.caption("Mide evidencia, no a la persona. Solo la ves tú. Los pesos son una propuesta que falta validar.")


def mi_avance() -> None:
    d, joven, trabajos = datos(), yo(), mis_trabajos()
    r = evolucion.avance_joven(joven, trabajos)
    if trabajos:
        cantidad = len(r["sabia"]) + len(r["aprendidas"])
        titulo(f"Ahora puedes demostrar {cantidad} habilidades más" if cantidad != 1 else "Ahora puedes demostrar 1 habilidad más",
               "Esto cambió gracias a tus trabajos con pymes.")
    else:
        titulo("Aquí verás tu avance", "Termina tu primer trabajo y te mostraremos qué mejoraste.")

    orden = [n["nombre"] for n in gamificacion.NIVELES]
    actual = orden.index(r["nivel_ahora"])
    st.html('<div class="ruta">' + "".join(
        f'<div class="{"actual" if i == actual else "pasado" if i < actual else ""}">{n}'
        f'<small>{"Estás aquí" if i == actual else "Superado" if i < actual else "Más adelante"}</small></div>'
        for i, n in enumerate(orden)) + "</div>")
    st.caption(r["siguiente"].replace("misión", "trabajo").replace("misiones", "trabajos"))
    ficha_puesto(joven, trabajos)
    if not trabajos:
        return

    izquierda, derecha = st.columns(2, gap="medium")
    with izquierda, st.container(key="tarjeta_mejore"):
        st.subheader("Qué mejoraste")
        if r["sabia"]:
            st.markdown("**Lo sabías y ahora lo puedes demostrar**")
            etiquetas(*((habilidad(h), "") for h in sorted(r["sabia"])))
        if r["aprendidas"]:
            st.markdown("**Lo aprendiste trabajando**")
            etiquetas(*((habilidad(h), "verde") for h in sorted(r["aprendidas"])))
    with derecha, st.container(key="tarjeta_colabore"):
        st.subheader("Con quién colaboraste")
        for t in trabajos:
            otra = d["jovenes"][t["companero"]]
            rol = "Lideraste" if t["rol"] == "Lidera" else "Apoyaste"
            st.markdown(f"**{area(t['pedido']['area'])}** · {t['pedido']['titulo']}  \n"
                        f"{rol} junto a {otra['nombre']}, de {otra['especialidad']}.")

    pagos = [cifras.liquido(reglas.repartir_pago(t["pedido"])["por_persona"], t["pedido"]["horas"] / 2) for t in trabajos]
    recuperado = sum(cifras.perdida_mensual(ejemplo(t["pedido"]["id"])) * cifras.parte_que_mejoro(t["mejora"]) for t in trabajos)
    with st.container(key="tarjeta_mis_cuentas"):
        st.subheader("Tus cuentas")
        a, b, c = st.columns(3)
        with a:
            dato(pesos(sum(p["liquido"] for p in pagos)), "llegaron a tu cuenta")
        with b:
            dato(f"{r['horas']:g}".replace(".", ",") + " horas", f"en {len(trabajos)} {'trabajo' if len(trabajos) == 1 else 'trabajos'}")
        with c:
            dato(pesos(r["ganado"] / r["horas"]), "ganaste por hora, antes del descuento")
        st.write(f"Ganaste {md(pesos(r['ganado']))} y se descontaron {md(pesos(sum(p['retencion'] for p in pagos)))} "
                 f"({porcentaje(pagos[0]['tasa'])}) por tus boletas de honorarios.")
        st.write(f"Además, ayudaste a que una pyme deje de perder cerca de {md(pesos(recuperado))} al mes. Es una estimación.")

        with st.expander("¿Cómo hago mi boleta?"):
            st.markdown("- La emites en el sitio del SII, con tu propia clave. Nadie más debe usarla.\n"
                        "- Si todavía no inicias actividades, quien paga puede emitir una **boleta de terceros**.\n"
                        "- Si un negocio te exige horario y te da órdenes cada día, pide un contrato y avísale a tu guía.")

    recomendados = [t for t in trabajos if t["recomendacion"]]
    if recomendados:
        with st.container(key="tarjeta_recomendaciones"):
            st.subheader("Lo que dijeron de tu trabajo")
            for t in recomendados:
                cita(t["recomendacion"], f"Quien dirige la pyme, sobre «{t['pedido']['titulo']}»")

    ofertas = [t for t in trabajos if t["siguiente"]]
    if ofertas:
        with st.container(key="tarjeta-azul_ofertas"):
            st.subheader("Se te abrió una puerta")
            for t in ofertas:
                st.write(f"Por tu trabajo en «{t['pedido']['titulo']}», la pyme quiere ofrecerte {t['siguiente'].lower()}. "
                         f"{PUERTA[t['siguiente']]}")

    with st.container(key="tarjeta_logros"):
        st.subheader("Reconocimientos")
        for insignia in r["insignias"]:
            st.markdown(f"{insignia['icono']} **{insignia['nombre']}** · {insignia['motivo']}")
        with st.expander(f"Tus puntos: {sum(p['puntos'] for p in r['puntos'])}"):
            st.dataframe([{"Motivo": p["motivo"], "Puntos": p["puntos"]} for p in r["puntos"]], hide_index=True)
            st.caption("Los puntos muestran tu progreso. No reemplazan el pago ni cambian los trabajos que ves.")
