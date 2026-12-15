"""Primer Paso: el problema de una pyme es la primera experiencia de un joven.

Ejecutar: streamlit run app.py
Aquí solo se elige qué pantalla mostrar. Las pantallas están en pantallas/
y la lógica en primer_paso/.
"""

import streamlit as st

st.set_page_config(page_title="Primer Paso", page_icon=":material/trending_up:", layout="wide",
                   initial_sidebar_state="collapsed")

from pantallas import comun, estilo, guia, joven, negocio  # noqa: E402
from pantallas.comun import S, completar_demo, datos, etiquetas, ir, nombres, persona, reiniciar, titulo  # noqa: E402
from primer_paso import confianza  # noqa: E402


def inicio() -> None:
    with st.container(key="tarjeta-azul_inicio"):
        titulo("El problema de una pyme es la primera experiencia de un joven",
               "Dividimos problemas grandes en trabajos simples, pagados y con acompañamiento.")
    st.header("¿Cómo quieres entrar?")
    a, b = st.columns(2, gap="medium")
    with a, st.container(key="tarjeta_entrada_negocio", height="stretch"):
        st.markdown("## :material/storefront: Tengo un negocio")
        st.write("Cuenta qué te preocupa. Nosotros lo ordenamos y tú decides.")
        st.button("Entrar como negocio", type="primary", width="stretch", on_click=ir, args=("negocio",))
    with b, st.container(key="tarjeta_entrada_joven", height="stretch"):
        st.markdown("## :material/school: Busco experiencia")
        st.write("Encuentra trabajos pagados y haz crecer tu CV, aunque estés partiendo.")
        st.button("Entrar como joven", type="primary", width="stretch", on_click=ir, args=("joven",))
    with st.container(horizontal=True):
        st.button("Soy guía", on_click=ir, args=("guia",), icon=":material/rate_review:")
        st.button("Comprobar un CV", on_click=ir, args=("comprobar",), icon=":material/verified:", key="ir_comprobar")


def comprobar() -> None:
    """Para quien recibe un CV y quiere saber si el trabajo es real."""
    titulo("Comprueba un trabajo", "Escribe el código que aparece en el CV.")
    with st.container(key="tarjeta_comprobar"):
        codigo = st.text_input("Código", key="codigo", placeholder="PP-XXXX-XXXX")
        if codigo:
            encontrado = confianza.buscar(codigo, S.ops)
            if not encontrado:
                st.error("No encontramos ese código. Revisa que esté bien escrito.")
                return
            op, joven_id = encontrado
            pedido, d = op["pedido"], datos()
            etiquetas(("Trabajo comprobado", "verde"))
            st.subheader(pedido["titulo"])
            rol = "lideró" if op["lidera"] == joven_id else "apoyó"
            st.markdown(f"**{persona(joven_id)}** {rol} este trabajo para una pyme de {d['pyme']['rubro'].lower()}.  \n"
                        f"**Demostró:** {nombres(op['demostradas'][joven_id])}.  \n"
                        f"**Revisó:** {d['guias'][pedido['area']]['nombre']}, guía."
                        + (f"  \n**Firmó:** {d['validadores'][pedido['area']]['profesion'].lower()}." if pedido["firma"] else ""))
            st.caption("No mostramos el nombre de la pyme ni sus cifras.")


def barra() -> None:
    with st.container(key="barra", horizontal=True, vertical_alignment="center"):
        st.html('<div class="marca">Primer Paso</div>', width="stretch")
        st.button("Escuchar", on_click=comun.leer_en_voz_alta, icon=":material/volume_up:", key="escuchar")
        st.button("Letra normal" if S.letra_grande else "Letra grande", on_click=cambiar_letra,
                  icon=":material/format_size:", key="letra")
        with st.popover("Demo", icon=":material/tune:", key="menu_demo", on_change="rerun"):
            st.caption("Solo para la presentación. Todas las personas y cifras son ficticias.")
            st.button("Inicio", on_click=ir, args=("inicio",), width="stretch", key="demo_inicio")
            st.button("Ver como negocio: Rosa", on_click=ir, args=("negocio",), width="stretch", key="demo_negocio")
            st.button(f"Ver como joven: {datos()['jovenes'][S.joven_id]['nombre']}", on_click=ir, args=("joven",),
                      width="stretch", key="demo_joven")
            st.button("Ver como guía: Marta", on_click=ir, args=("guia",), width="stretch", key="demo_guia")
            st.button("Comprobar un CV", on_click=ir, args=("comprobar",), width="stretch", key="demo_comprobar")
            st.button("¿Se sostiene el modelo?", on_click=ir, args=("viabilidad",), width="stretch", key="demo_viabilidad")
            st.button("Terminar todos los trabajos", on_click=completar_demo, disabled=not S.ops, width="stretch",
                      key="demo_completar")
            st.selectbox("Joven de la demo", list(datos()["jovenes"]), key="joven_id",
                         format_func=lambda j: f"{datos()['jovenes'][j]['nombre']} · {datos()['jovenes'][j]['especialidad']}")
            st.button("Reiniciar", on_click=reiniciar, width="stretch", icon=":material/restart_alt:", key="demo_reiniciar")


def cambiar_letra() -> None:
    S.letra_grande = not S.letra_grande


comun.iniciar()
estilo.aplicar(S.letra_grande)
barra()
{"inicio": inicio, "negocio": negocio.pantalla, "joven": joven.pantalla, "guia": guia.pantalla,
 "viabilidad": guia.modelo_sostenible, "comprobar": comprobar}[S.vista]()
if S.vista == "joven":
    joven.navegacion()
comun.ejecutar_scripts()
