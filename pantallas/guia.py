"""Pantallas de quien guía: revisa con el mismo pedido que validó la pyme. Incluye la viabilidad del modelo."""

from math import ceil, floor

import streamlit as st

from pantallas.comun import (S, aprobar, conversacion, datos, demostradas_sugeridas, etiquetas, firmar, habilidad, md, persona,
                             pesos, titulo)
from pantallas.joven import analisis_financiero
from primer_paso import finanzas, gamificacion, graficos, pedidos, reglas, viabilidad


def aprobar_trabajo(clave: str) -> None:
    op = S.ops[clave]
    aprobar(clave, {j: list(S.get(f"demo_{clave}_{j}") or []) for j in (op["lidera"], op["apoya"])})


def devolver(clave: str) -> None:
    texto = S.get(f"comentario_{clave}", "").strip()
    if texto:
        S.ops[clave]["comentario"] = texto
        reglas.avanzar(S.ops[clave], reglas.EN_CURSO)


def resumen_trabajo(clave: str) -> str:
    """Lo principal que entregó el equipo, en una frase."""
    if clave in ("respaldos", "flujo", "credito"):
        mov, flujo, proyeccion = analisis_financiero(datos()["pyme"]["caja_actual"])
        if clave == "respaldos":
            sin = finanzas.respaldos(mov)
            return f"Encontraron {sin['cantidad']} gastos sin respaldo, por {pesos(sin['monto'])}."
        if clave == "flujo":
            quiebre = finanzas.mes_sin_caja(proyeccion, "Prudente")
            return f"Con 10% menos de ventas, la caja quedaría bajo cero en {finanzas.nombre_mes(quiebre)}." if quiebre is not None \
                else "La caja se mantiene sobre cero en ambos escenarios."
        return f"Identificaron {len(finanzas.brechas(mov, flujo, proyeccion))} puntos por resolver antes de pedir el crédito."
    return S.get(f"resultado_{clave}") or "El equipo marcó todos los puntos como listos."


def pantalla() -> None:
    d = datos()
    por_revisar = {c: o for c, o in S.ops.items() if o["estado"] == reglas.EN_REVISION}
    por_firmar = {c: o for c, o in S.ops.items() if o["estado"] == reglas.REVISADA}
    if not por_revisar and not por_firmar:
        titulo("No hay trabajos por revisar", "Aparecerán aquí cuando un equipo los envíe.")
    else:
        titulo("Trabajos por revisar", "Compara el trabajo con lo que pidió la pyme.")

    for clave, op in por_revisar.items():
        pedido, guia = op["pedido"], d["guias"][op["pedido"]["area"]]
        sugeridas = demostradas_sugeridas(op)
        with st.container(key=f"tarjeta_revision_{clave}"):
            etiquetas((f"Revisa {guia['nombre']}, guía", ""))
            st.subheader(pedido["titulo"])
            st.markdown(f"**Entregaron:** {md(resumen_trabajo(clave))}")
            st.markdown("**La pyme pidió que:**\n" + "\n".join(f"- {md(c)}" for c in pedidos.criterios(pedido)))
            conversacion(clave, "guia")
            st.markdown("**¿Qué demostró cada persona?**")
            for columna, joven in zip(st.columns(2), (op["lidera"], op["apoya"])):
                rol = "lideró" if joven == op["lidera"] else "apoyó"
                columna.pills(f"{persona(joven)} ({rol})", pedido["habilidades"], selection_mode="multi",
                              default=sugeridas[joven], format_func=habilidad, key=f"demo_{clave}_{joven}")
            with st.container(horizontal=True):
                st.button("Aprobar", type="primary", key=f"aprueba_{clave}", on_click=aprobar_trabajo, args=(clave,),
                          icon=":material/check:")
                with st.popover("Pedir un cambio"):
                    st.text_area("¿Qué debe mejorar?", key=f"comentario_{clave}",
                                 value="Buen avance. Falta indicar el proveedor de cada gasto."
                                 if clave == "respaldos" else "Buen avance. Revisa el primer punto del pedido.")
                    st.button("Enviar comentario", key=f"devuelve_{clave}", on_click=devolver, args=(clave,))

    for clave, op in por_firmar.items():
        validador = d["validadores"][op["pedido"]["area"]]
        with st.container(key=f"tarjeta_firma_{clave}"):
            etiquetas((f"Firma {validador['nombre']}, {validador['profesion'].lower()}", ""))
            st.subheader(op["pedido"]["titulo"])
            st.write("La guía ya lo revisó. Por ser un tema tributario o legal, también lo firma un profesional.")
            st.button("Firmar y entregar a la pyme", type="primary", key=f"firma_{clave}", on_click=firmar, args=(clave,),
                      icon=":material/verified:")

    guia = d["guias"]["finanzas"]
    with st.expander(f"La historia de {guia['nombre']}: partió sin experiencia"):
        for etapa in guia["historia"]:
            st.markdown(f"**{etapa['nivel']}** · {etapa['hito']}")
        st.caption("Persona ficticia. Una guía enseña y revisa; la firma sigue siendo de un profesional titulado.")


# ---------------------------------------------------------------- Viabilidad (para el jurado)
def modelo_sostenible() -> None:
    titulo("¿Se sostiene este modelo?", "Quien hoy guía partió sin experiencia. Esta simulación muestra si alcanzan los guías propios.")
    with st.container(key="tarjeta_supuestos"):
        a, b = st.columns(2, gap="large")
        misiones_mes = a.slider("Trabajos el primer mes", 5, 50, 10, 5)
        aumento = a.slider("Aumento mensual de trabajos", 0, 20, 5, 1, format="%d%%")
        continua = b.slider("Jóvenes que continúan cada mes", 50, 95, 80, 5, format="%d%%")
        acepta = b.slider("Jóvenes listos que aceptan ser guías", 10, 90, 50, 10, format="%d%%")
    resultado = viabilidad.simular(misiones_mes, aumento / 100, continua / 100, acepta / 100)
    mes, final = viabilidad.mes_autonomo(resultado), resultado.iloc[-1]
    with st.container(key="tarjeta_simulacion"):
        c, d, e = st.columns(3)
        c.metric("Alcanzan los guías propios desde", f"Mes {mes}" if mes else "Más de 24")
        d.metric("Guías externos para partir", ceil(resultado["externos"].max()))
        e.metric("Mes 24: formados / necesarios", f"{floor(final['formados'])} / {ceil(final['necesarios'])}")
        st.altair_chart(graficos.guias(resultado), width="stretch")
        with st.expander("Ver datos y supuestos"):
            st.write(f"Cada guía acompaña 4 trabajos al mes, se llega a guía con {viabilidad.MISIONES_PARA_GUIA} trabajos y "
                     f"{viabilidad.CUPO_PRIMERIZOS:.0%} de los cupos se reserva a quienes recién llegan. "
                     "Ninguno de estos valores está validado todavía.")
            st.dataframe(resultado.rename(columns={
                "mes": "Mes", "misiones": "Trabajos", "necesarios": "Guías necesarios",
                "formados": "Guías formados", "externos": "Guías externos"}).round(1), hide_index=True)
    with st.container(key="tarjeta_niveles"):
        st.subheader("De aprendiz a guía")
        for nivel in gamificacion.NIVELES:
            st.markdown(f"**{nivel['nombre']}:** {gamificacion.QUE_PUEDE_HACER[nivel['nombre']].lower()}.")
