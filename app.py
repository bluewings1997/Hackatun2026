"""Primer Paso: pantallas del prototipo.

Ejecutar: streamlit run app.py
La lógica está en la carpeta primer_paso/; aquí solo se muestra.
"""

from math import ceil, floor

import streamlit as st

from primer_paso import carga, equipos, evolucion, finanzas, gamificacion, graficos, reglas, traductor

st.set_page_config(page_title="Primer Paso", page_icon=":material/trending_up:", layout="wide")

PASOS = {
    1: ("Problema", "La pyme cuenta qué le pasa"),
    2: ("Equipo", "Se arma la dupla"),
    3: ("Trabajo", "Se hace, se revisa y se firma"),
    4: ("Resultados", "Ambos avanzan"),
    5: ("Evolución", "De aprendiz a guía"),
}
EJEMPLOS = {
    "Crédito rechazado": "El banco me rechazó el crédito y tengo las facturas desordenadas",
    "Datos de clientes": "Guardo los RUT y teléfonos de mis clientes en un cuaderno que ve todo el mundo",
    "Pocas ventas": "Publico en Instagram pero no llegan clientes nuevos",
}
MISION_COMPLETA = "financiamiento"  # única misión que la demo recorre de principio a fin


@st.cache_data
def datos():
    return {
        "jovenes": carga.cargar_jovenes(),
        "habilidades": carga.cargar_habilidades(),
        "misiones": carga.cargar_misiones(),
        "guias": carga.cargar_guias(),
        "pyme": carga.cargar_pyme(),
    }


@st.cache_resource
def modelo():
    return traductor.entrenar(carga.cargar_frases())


D = datos()
S = st.session_state


def reiniciar():
    for clave in list(S.keys()):
        del S[clave]


def iniciar():
    S.setdefault("paso", 1)
    S.setdefault("avance", 1)
    S.setdefault("estado", "Borrador")
    S.setdefault("texto", "")
    S.setdefault("resultado", None)
    S.setdefault("trato", None)
    S.setdefault("cambios", 0)
    S.texto = S.texto  # Streamlit olvida los campos que no se muestran; así se conserva


def ir_a(paso: int):
    S.paso = paso
    S.cambios += 1  # hace que la pantalla nueva parta desde arriba
    if paso != 5:
        S.avance = max(S.avance, paso)


def pesos(monto: float) -> str:
    signo = "-" if monto < 0 else ""
    return f"{signo}\\${abs(monto):,.0f}".replace(",", ".")


def nombres(ids) -> str:
    return ", ".join(D["habilidades"][h]["nombre"] for h in ids) or "—"


def mostrar_insignias(lista):
    for insignia in lista:
        st.markdown(f"{insignia['icono']} **{insignia['nombre']}** · {insignia['motivo']}")


# ---------------------------------------------------------------- Paso 1
def elegir_ejemplo():
    if S.get("ejemplo"):
        S.texto = EJEMPLOS[S.ejemplo]
        S.resultado = None


def buscar_mision():
    S.resultado = traductor.traducir(modelo(), S.texto) if len(S.texto.split()) >= 2 else {"estado": "corto"}
    S.pop("mision_elegida", None)


def publicar(mision_id: str):
    mision = D["misiones"][mision_id]
    reglas.validar_publicacion(mision)
    S.mision_id = mision_id
    S.estado = reglas.cambiar_estado("Borrador", "Publicada")
    S.equipos = equipos.armar_equipos(D["jovenes"], mision, D["habilidades"])
    for clave in ("entregables", "asignacion"):
        S.pop(clave, None)
    S.avance = 1
    ir_a(2)


def pantalla_problema():
    st.title("¿Qué le pasa a tu negocio?")
    st.write("Cuéntalo con tus palabras. No necesitas saber qué profesional buscar.")

    st.pills("Prueba con un ejemplo", list(EJEMPLOS), key="ejemplo", on_change=elegir_ejemplo)
    st.text_area("Tu problema", key="texto", height=90,
                 placeholder="Por ejemplo: vendo harto, pero a fin de mes no me queda plata")
    st.button("Encontrar mi misión", type="primary", on_click=buscar_mision, icon=":material/search:")

    r = S.resultado
    if not r:
        return
    if r["estado"] == "corto":
        st.warning("Cuéntanos un poco más: escribe al menos dos palabras.")
        return
    if r["estado"] == "derivar":
        st.error("Esto parece un asunto judicial. No lo puede tomar un equipo en formación: "
                 "busca a una persona abogada o a la Corporación de Asistencia Judicial.")
        return

    opciones = list(D["misiones"])
    if r["estado"] == "clara":
        st.success(f"Encontramos una misión para ti (confianza {r['confianza']:.0%}). "
                   f"Nos guiamos por: **{', '.join(r['palabras']) or 'el sentido general'}**.")
        indice = opciones.index(r["mision"])
    elif r["estado"] == "sin_mision":
        st.warning("Todavía no tenemos una misión para ese problema. Si alguna de estas se acerca, elígela.")
        indice = None
    else:
        st.warning("No estamos seguros de haber entendido. Elige la misión que más se acerque.")
        indice = None

    elegida = st.selectbox("Misión", opciones, index=indice, key="mision_elegida",
                           format_func=lambda m: D["misiones"][m]["titulo"],
                           placeholder="Elige una misión", help="Puedes cambiarla si no es lo que necesitas.")
    if elegida:
        tarjeta_mision(elegida)


def tarjeta_mision(mision_id: str):
    mision = D["misiones"][mision_id]
    with st.container(border=True):
        st.subheader(mision["titulo"])
        st.write(mision["resumen"])
        izquierda, derecha = st.columns(2)
        with izquierda:
            st.markdown("**Qué recibirás**")
            for e in mision["entregables"]:
                st.markdown(f"- **{e['titulo']}:** {e['detalle']}")
        with derecha:
            st.markdown("**Límites claros**")
            for limite in mision["limites"]:
                st.markdown(f"- {limite}")
        a, b = st.columns(2)
        a.metric("Precio", pesos(mision["pago"]))
        b.metric("Plazo", f"{mision['plazo_dias']} días")
        st.button("Publicar misión", type="primary", on_click=publicar, args=(mision_id,),
                  icon=":material/arrow_forward:")


# ---------------------------------------------------------------- Paso 2
def aceptar_mision():
    equipo, mision = S.equipos[0], D["misiones"][S.mision_id]
    S.estado = reglas.cambiar_estado(S.estado, "Con equipo")
    S.estado = reglas.cambiar_estado(S.estado, "En curso")
    S.asignacion = equipos.asignar_entregables(equipo, mision)
    S.entregables = {
        e["id"]: {"estado": reglas.EN_REVISION, "comentario": "", "corregido": False, "demostradas": {}}
        for e in mision["entregables"]
    }
    S.estado = reglas.cambiar_estado(S.estado, "En revisión")
    ir_a(3)


def pantalla_equipo():
    mision = D["misiones"][S.mision_id]
    st.title("Tu equipo")
    st.caption(mision["titulo"])
    if not S.equipos:
        st.error("Nadie cubre las habilidades críticas, así que la misión no puede comenzar.")
        return

    equipo = S.equipos[0]
    pago = reglas.repartir_pago(mision["pago"], len(equipo["integrantes"]))
    columnas = st.columns(len(equipo["integrantes"]))
    for columna, joven in zip(columnas, equipo["integrantes"]):
        necesita = mision["habilidades"]
        with columna, st.container(border=True, height="stretch"):
            nivel = gamificacion.nivel_joven(joven["misiones"], len(joven["demostradas"]))
            st.subheader(joven["nombre"])
            st.caption(f"{joven['especialidad']} · {joven['estudios']} · {joven['edad']} años")
            st.badge(f"{nivel} · {joven['misiones']} misiones", icon=":material/trending_up:")
            st.markdown(f"**Aporta:** {nombres(h for h in necesita if h in joven['conocidas'])}")
            st.markdown(f"**Aprenderá:** {nombres(h for h in necesita if h not in joven['conocidas'])}")
            a, b = st.columns(2)
            a.metric("Crecimiento", f"{equipos.crecimiento(joven, mision, D['habilidades']):.0%}")
            b.metric("Recibirá", pesos(pago["por_persona"]))

    guia, validador = D["guias"][mision["guia"]], mision["validador"]
    a, b = st.columns(2)
    with a, st.container(border=True):
        st.markdown(f"**{guia['nombre']}, guía** · {pesos(pago['guia'])}")
        st.write(f"Partió aquí sin experiencia. Hoy suma {guia['misiones']} misiones "
                 f"y ha acompañado a {guia['acompanadas']} equipos.")
    with b, st.container(border=True):
        st.markdown(f"**{validador['nombre']}, validación profesional** · {pesos(pago['validador'])}")
        st.write(f"{validador['profesion']}. Firma antes de que el trabajo llegue a la pyme.")

    with st.expander(f"¿Por qué este equipo? Puntaje {equipo['puntaje']:.0%}"):
        st.write(f"El puntaje combina **60% crecimiento joven** ({equipo['crecimiento']:.0%}) y "
                 f"**40% cobertura de la misión** ({equipo['cobertura']:.0%}). "
                 "No considera edad, nombre, nivel ni puntos.")
        st.dataframe(
            [{"Equipo": " y ".join(j["nombre"] for j in e["integrantes"]),
              "Puntaje": f"{e['puntaje']:.0%}", "Crecimiento": f"{e['crecimiento']:.0%}",
              "Cobertura": f"{e['cobertura']:.0%}"} for e in S.equipos],
            hide_index=True,
        )

    if S.mision_id == MISION_COMPLETA:
        if S.estado == "Publicada":
            st.button("El equipo acepta la misión", type="primary", on_click=aceptar_mision,
                      icon=":material/arrow_forward:")
        else:
            st.button("Ir al trabajo", on_click=ir_a, args=(3,), icon=":material/arrow_forward:")
    else:
        st.info("En esta demo, esta misión llega hasta aquí. La de financiamiento recorre todo el proceso.")


# ---------------------------------------------------------------- Paso 3
def devolver(clave: str):
    texto = S.get(f"comentario_{clave}", "").strip()
    if texto:
        S.entregables[clave].update(estado=reglas.CON_COMENTARIOS, comentario=texto)
        if S.estado != "En curso":  # puede haber otro entregable ya devuelto
            S.estado = reglas.cambiar_estado(S.estado, "En curso")


def corregir(clave: str):
    S.entregables[clave].update(estado=reglas.EN_REVISION, corregido=True)
    if not any(e["estado"] == reglas.CON_COMENTARIOS for e in S.entregables.values()):
        S.estado = reglas.cambiar_estado(S.estado, "En revisión")


def aprobar_guia(clave: str, ids: list[str]):
    S.entregables[clave]["demostradas"] = {j: list(S.get(f"demo_{clave}_{j}") or []) for j in ids}
    S.entregables[clave]["estado"] = reglas.REVISADO


def firmar():
    reglas.firmar(S.entregables)
    S.estado = reglas.cambiar_estado(S.estado, "Aprobada", entregables=S.entregables)


def cerrar():
    S.trato = S.get("trato_elegido", 5)
    S.estado = reglas.cambiar_estado(S.estado, "Cerrada", pago_confirmado=True)
    ir_a(4)


def cargar_finanzas():
    """Usa el archivo subido; si no hay o tiene errores, usa el de ejemplo."""
    with st.expander("Usar otro archivo de movimientos"):
        st.caption(f"CSV con las columnas: {', '.join(finanzas.COLUMNAS)}. No subas datos reales en esta demo.")
        archivo = st.file_uploader("Archivo CSV", type="csv", label_visibility="collapsed")
    if archivo:
        try:
            return finanzas.preparar(carga.cargar_movimientos(archivo))
        except finanzas.ArchivoInvalido as error:
            st.error(f"{error}. Seguimos con el archivo de ejemplo.")
        except Exception:
            st.error("No pudimos leer el archivo. Revisa que sea un CSV. Seguimos con el de ejemplo.")
    return finanzas.preparar(carga.cargar_movimientos())


def contenido_entregable(clave: str, mov, flujo, proyeccion):
    if clave == "F1":
        sin = finanzas.respaldos(mov)
        a, b = st.columns(2)
        a.metric("Gastos sin boleta o factura", sin["cantidad"])
        b.metric("Monto sin respaldo", pesos(sin["monto"]), f"{sin['porcentaje']:.0%} del gasto",
                 delta_color="off", delta_arrow="off")
        tabla = sin["por_categoria"].reset_index()
        st.dataframe([{"Categoría": f["categoria"], "Gastos sin respaldo": f["count"],
                       "Monto": f"${f['sum']:,.0f}".replace(",", ".")} for _, f in tabla.iterrows()],
                     hide_index=True)
    elif clave == "F2":
        a, b = st.columns(2)
        a.markdown("**Lo que quedó cada mes**")
        a.altair_chart(graficos.neto_mensual(flujo), width="stretch")
        b.markdown("**Caja proyectada**")
        b.altair_chart(graficos.caja_proyectada(proyeccion), width="stretch")
        st.caption("Usa el promedio de los últimos 6 meses. El escenario prudente baja los ingresos 10% "
                   "y mantiene los gastos. Es una estimación, no un pronóstico.")
        with st.expander("Ver datos en tabla"):
            vista = flujo.rename(columns={"ingreso": "Ingresos", "gasto": "Gastos", "neto": "Quedó"})
            vista.index = [finanzas.nombre_mes(m) for m in vista.index]
            st.dataframe(vista.map(lambda v: f"${v:,.0f}".replace(",", ".")))
            caja = proyeccion.pivot(index="mes", columns="escenario", values="caja")
            caja.index = [finanzas.nombre_mes(m) for m in caja.index]
            st.dataframe(caja.map(lambda v: f"${v:,.0f}".replace(",", ".")))
    else:
        for brecha in finanzas.brechas(mov, flujo, proyeccion):
            st.markdown(f"- {brecha}")


def pantalla_trabajo():
    mision = D["misiones"][S.mision_id]
    guia, validador = D["guias"][mision["guia"]], mision["validador"]
    integrantes = {j["id"]: j for j in S.equipos[0]["integrantes"]}
    st.title("Trabajo y revisión")
    st.caption(f"{mision['titulo']} · Estado: {S.estado}")
    revisados = sum(e["estado"] in (reglas.REVISADO, reglas.APROBADO) for e in S.entregables.values())
    st.progress(revisados / len(S.entregables), f"{guia['nombre']} ha revisado {revisados} de {len(S.entregables)}")

    mov = cargar_finanzas()
    flujo = finanzas.flujo_mensual(mov)
    proyeccion = finanzas.proyectar(flujo, D["pyme"]["caja_actual"])

    for entregable in mision["entregables"]:
        clave, e = entregable["id"], S.entregables[entregable["id"]]
        lidera = integrantes[S.asignacion[clave]["lidera"]]
        apoya = [integrantes[j] for j in S.asignacion[clave]["apoya"]]
        with st.container(border=True):
            st.subheader(entregable["titulo"])
            st.caption(f"Lidera {lidera['nombre']} · Apoya {', '.join(j['nombre'] for j in apoya)} · {e['estado']}")
            contenido_entregable(clave, mov, flujo, proyeccion)

            if e["estado"] == reglas.CON_COMENTARIOS:
                st.warning(f"**{guia['nombre']}:** {e['comentario']}")
                st.button(f"{lidera['nombre']} corrige y vuelve a enviar", key=f"corrige_{clave}",
                          on_click=corregir, args=(clave,), icon=":material/build:")
            elif e["estado"] == reglas.EN_REVISION:
                st.markdown(f"**{guia['nombre']} confirma qué demostró cada persona**")
                for columna, joven in zip(st.columns(len(integrantes)), [lidera, *apoya]):
                    columna.pills(joven["nombre"], entregable["habilidades"], selection_mode="multi",
                                  default=entregable["habilidades"] if joven is lidera else [],
                                  format_func=lambda h: D["habilidades"][h]["nombre"],
                                  key=f"demo_{clave}_{joven['id']}")
                with st.container(horizontal=True):
                    st.button("Aprobar como guía", type="primary", key=f"aprueba_{clave}", on_click=aprobar_guia,
                              args=(clave, list(integrantes)), icon=":material/check:")
                    with st.popover("Devolver con comentario"):
                        st.text_area("Comentario", key=f"comentario_{clave}",
                                     value="Buen avance. Falta indicar qué proveedor emitió cada gasto.")
                        st.button("Enviar comentario", key=f"devuelve_{clave}", on_click=devolver, args=(clave,))

    with st.container(border=True):
        if S.estado in ("En curso", "En revisión"):
            listo = all(e["estado"] == reglas.REVISADO for e in S.entregables.values())
            st.markdown(f"**Validación profesional:** {validador['nombre']}, {validador['profesion'].lower()}")
            st.button(f"{validador['nombre']} firma y entrega", type="primary", disabled=not listo,
                      on_click=firmar, icon=":material/verified:",
                      help=None if listo else f"{guia['nombre']} debe revisar todo primero")
        elif S.estado == "Aprobada":
            st.success(f"{D['pyme']['persona']} recibió los {len(reglas.visibles_para_pyme(S.entregables))} entregables.")
            st.select_slider("¿Cómo trató la pyme al equipo? (lo responden los jóvenes)",
                             [1, 2, 3, 4, 5], value=5, key="trato_elegido")
            st.button(f"Confirmar pago de {pesos(mision['pago'])} y cerrar (simulado)", type="primary",
                      on_click=cerrar, icon=":material/payments:")
        else:
            st.button("Ver resultados", on_click=ir_a, args=(4,), icon=":material/arrow_forward:")


# ---------------------------------------------------------------- Paso 4
def aportes_de(joven_id: str) -> list[dict]:
    lista = []
    for entregable in D["misiones"][S.mision_id]["entregables"]:
        e = S.entregables[entregable["id"]]
        lista.append({
            "titulo": entregable["titulo"],
            "rol": "Lidera" if S.asignacion[entregable["id"]]["lidera"] == joven_id else "Apoya",
            "corregido": e["corregido"],
            "habilidades": e["demostradas"].get(joven_id, []),
        })
    return lista


def pantalla_resultados():
    mision, pyme = D["misiones"][S.mision_id], D["pyme"]
    guia = D["guias"][mision["guia"]]
    integrantes = S.equipos[0]["integrantes"]
    st.title("Ambos avanzaron")

    izquierda, derecha = st.columns([3, 2], gap="large")
    with izquierda:
        st.subheader("Pasaporte joven")
        nombre = st.segmented_control("Integrante", [j["nombre"] for j in integrantes],
                                      default=integrantes[0]["nombre"], required=True, label_visibility="collapsed")
        joven = next(j for j in integrantes if j["nombre"] == nombre)
        aportes = aportes_de(joven["id"])
        logradas = {h for a in aportes for h in a["habilidades"]}
        nuevas = logradas - joven["demostradas"]
        total = joven["demostradas"] | logradas
        misiones = joven["misiones"] + 1
        antes = gamificacion.nivel_joven(joven["misiones"], len(joven["demostradas"]))
        ahora = gamificacion.nivel_joven(misiones, len(total))
        puntos = gamificacion.calcular_puntos(aportes, nuevas)

        with st.container(border=True):
            a, b, c = st.columns(3)
            a.metric("Nivel", ahora, f"antes {antes}" if antes != ahora else None, delta_color="off", delta_arrow="off")
            b.metric("Habilidades demostradas", len(total), f"+{len(nuevas)}" if nuevas else None)
            c.metric("Puntos de esta misión", sum(p["puntos"] for p in puntos))
            st.markdown(f"**Ahora puede demostrar:** {nombres(sorted(total))}")
            st.caption(gamificacion.siguiente_nivel(misiones, len(total)))
            mostrar_insignias(gamificacion.insignias_joven(misiones, aportes, logradas - joven["conocidas"]))
            with st.expander("¿De dónde salen los puntos?"):
                st.dataframe([{"Motivo": p["motivo"], "Puntos": p["puntos"]} for p in puntos], hide_index=True)
                st.caption("Los puntos muestran progreso. No reemplazan el pago ni influyen en las próximas misiones.")
        st.download_button(
            "Descargar pasaporte", icon=":material/download:",
            data=reglas.crear_pasaporte(joven, mision, guia, pyme["rubro"], aportes, D["habilidades"], ahora),
            file_name=f"pasaporte_{joven['nombre'].lower()}.md", mime="text/markdown",
        )

    with derecha:
        st.subheader("Salud pyme")
        cumple_antes = set(pyme["cumple"])
        cumple_ahora = cumple_antes | {m for e in mision["entregables"] for m in e["mejoras"]}
        primer_empleo = any(j["misiones"] == 0 for j in integrantes)
        if primer_empleo:
            cumple_ahora.add("primer_empleo")
        salud_antes, salud_ahora = reglas.salud(pyme, cumple_antes), reglas.salud(pyme, cumple_ahora)
        with st.container(border=True):
            nivel_antes, nivel_ahora = gamificacion.nivel_pyme(salud_antes), gamificacion.nivel_pyme(salud_ahora)
            st.metric(pyme["nombre"], nivel_ahora, f"antes {nivel_antes}" if nivel_antes != nivel_ahora else None,
                      delta_color="off", delta_arrow="off")
            for area, info in pyme["areas"].items():
                cambio = salud_ahora[area] - salud_antes[area]
                texto = f"{info['nombre']}: {salud_antes[area]}% → **{salud_ahora[area]}%**" if cambio \
                    else f"{info['nombre']}: {salud_ahora[area]}%"
                st.progress(salud_ahora[area] / 100, texto)
            mostrar_insignias(gamificacion.insignias_pyme(True, S.trato, primer_empleo))
            st.caption("Mide qué tan ordenado está el negocio, no sus resultados económicos.")

        formadas = sum(
            len({h for a in aportes_de(j["id"]) for h in a["habilidades"]} - j["demostradas"]) for j in integrantes
        )
        with st.container(border=True):
            st.markdown(f"**{guia['nombre']}, guía:** +{gamificacion.puntos_guia(formadas)} puntos")
            st.write(f"Su equipo demostró {formadas} habilidades por primera vez.")
        st.button("Ver el camino de aprendiz a guía", type="primary", on_click=ir_a, args=(5,),
                  icon=":material/arrow_forward:")


# ---------------------------------------------------------------- Paso 5
def pantalla_evolucion():
    st.title("De aprendiz a guía")
    st.write("Quien hoy enseña partió sin experiencia. Se sube con trabajo aprobado, no con puntos.")

    for columna, nivel in zip(st.columns(len(gamificacion.NIVELES)), gamificacion.NIVELES):
        with columna, st.container(border=True, height="stretch"):
            st.subheader(nivel["nombre"])
            st.write(gamificacion.QUE_PUEDE_HACER[nivel["nombre"]] + ".")
            requisitos = [f"{nivel['misiones']} misiones" if nivel["misiones"] != 1 else "1 misión",
                          f"{nivel['habilidades']} habilidades"]
            if nivel["acompanadas"]:
                requisitos += [f"{nivel['acompanadas']} equipos acompañados",
                               f"evaluación de {gamificacion.EVALUACION_MINIMA:.0f} de 5"]
            st.caption("Requiere " + ", ".join(requisitos) if nivel["misiones"] else "Sin experiencia previa")

    guia = D["guias"][D["misiones"][S.get("mision_id", MISION_COMPLETA)]["guia"]]
    st.subheader(f"La historia de {guia['nombre']}")
    for etapa in guia["historia"]:
        st.markdown(f"**{etapa['nivel']}** · {etapa['hito']}")
    st.caption("Persona ficticia. Un guía enseña y revisa, pero la firma sigue siendo de un profesional titulado.")

    st.divider()
    st.subheader("¿Es viable formar a nuestros propios guías?")
    st.write("Simulación con supuestos: mueve los valores para ver qué cambia.")
    a, b = st.columns(2)
    misiones_mes = a.slider("Misiones el primer mes", 5, 50, 10, 5)
    aumento = a.slider("Aumento mensual de misiones", 0, 20, 5, 1, format="%d%%")
    continua = b.slider("Jóvenes que continúan cada mes", 50, 95, 80, 5, format="%d%%")
    acepta = b.slider("Jóvenes listos que aceptan ser guías", 10, 90, 50, 10, format="%d%%")

    resultado = evolucion.simular(misiones_mes, aumento / 100, continua / 100, acepta / 100)
    mes = evolucion.mes_autonomo(resultado)
    final = resultado.iloc[-1]
    c, d, e = st.columns(3)
    c.metric("Se sostiene con guías propios", f"Desde el mes {mes}" if mes else "No en 24 meses")
    d.metric("Guías externos para partir", ceil(resultado["externos"].max()))
    e.metric("Mes 24: formados / necesarios", f"{floor(final['formados'])} / {ceil(final['necesarios'])}")
    st.altair_chart(graficos.guias(resultado), width="stretch")
    with st.expander("Ver datos y supuestos"):
        st.write(f"Cada guía acompaña 4 misiones al mes, cada misión tiene {evolucion.JOVENES_POR_MISION} jóvenes, "
                 f"se llega a guía con {evolucion.MISIONES_PARA_GUIA} misiones y "
                 f"{evolucion.CUPO_PRIMERIZOS:.0%} de los cupos se reserva a quienes recién llegan. "
                 "Ninguno de estos valores está validado todavía.")
        st.dataframe(resultado.rename(columns={
            "mes": "Mes", "misiones": "Misiones", "necesarios": "Guías necesarios",
            "formados": "Guías formados", "externos": "Guías externos"}).round(1), hide_index=True)


# ---------------------------------------------------------------- Navegación
iniciar()
with st.sidebar:
    st.header("Primer Paso")
    st.caption("El problema de una pyme es la primera experiencia de un joven.")
    for numero, (nombre, descripcion) in PASOS.items():
        st.button(f"{numero}. {nombre}", key=f"nav_{numero}", on_click=ir_a, args=(numero,), width="stretch",
                  type="primary" if S.paso == numero else "secondary",
                  disabled=numero > S.avance and numero != 5, help=descripcion)
    st.divider()
    st.button("Reiniciar demo", on_click=reiniciar, icon=":material/restart_alt:", width="stretch")
    st.caption("Todas las personas, pymes y cifras son ficticias.")

{1: pantalla_problema, 2: pantalla_equipo, 3: pantalla_trabajo,
 4: pantalla_resultados, 5: pantalla_evolucion}[S.paso]()

st.html("<style>[data-testid='stMainBlockContainer']{padding-top:2.5rem;padding-bottom:3rem}</style>")
st.html(f"<script>/* {S.cambios} */document.querySelector('[data-testid=stMain]')?.scrollTo(0, 0)</script>",
        unsafe_allow_javascript=True)
