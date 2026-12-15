"""Primer Paso: el problema de una pyme es la primera experiencia de un joven.

Ejecutar: streamlit run app.py
Aquí solo se elige qué pantalla mostrar. Las pantallas están en pantallas/
y la lógica en primer_paso/.
"""

import os
import sys
from html import escape
from math import ceil
from pathlib import Path

import streamlit as st

st.set_page_config(page_title="Primer Paso", page_icon=":material/trending_up:", layout="wide",
                   initial_sidebar_state="collapsed")

# Al publicar una versión nueva, el servidor puede seguir usando los archivos antiguos que tiene en memoria.
# Si algún archivo cambió, se olvidan todos juntos para que se vuelvan a leer.
version = max(f.stat().st_mtime for carpeta in ("pantallas", "primer_paso") for f in (Path(__file__).parent / carpeta).glob("*.py"))
if getattr(sys, "version_primer_paso", None) != version:
    for modulo in [m for m in sys.modules if m.split(".")[0] in ("pantallas", "primer_paso")]:
        del sys.modules[modulo]
    sys.version_primer_paso = version

from pantallas import comun, estilo, guia, joven, negocio  # noqa: E402
from pantallas.comun import S, completar_demo, dato, datos, etiquetas, ir, md, nombres, persona, pesos, reiniciar, titulo  # noqa: E402
from primer_paso import confianza, costos, pedidos, reglas  # noqa: E402

ENLACE = "https://hackatun2026-whnpgzbeg5cwzu9gao4uwm.streamlit.app/"  # si cambia, hay que crear de nuevo assets/qr.svg



def leer_secrets() -> None:
    """En la app publicada, la clave está en Secrets de Streamlit. Se lee siempre, por si se agregó con la app abierta."""
    try:
        guardadas = st.secrets.to_dict()
    except FileNotFoundError:
        return  # en el computador se usa el archivo .env
    for grupo in (guardadas, *(v for v in guardadas.values() if isinstance(v, dict))):
        for nombre, valor in grupo.items():
            if nombre.upper() in ("GEMINI_API_KEY", "ANTHROPIC_API_KEY") and str(valor).strip():
                os.environ[nombre.upper()] = str(valor).strip()


def inicio() -> None:
    with st.container(key="tarjeta-azul_inicio"):
        texto, dibujo = st.columns([5, 6], gap="large", vertical_alignment="center")
        with texto:
            titulo("Donde otros buscan empleo, nosotros creamos oportunidades",
                   "El problema de una pyme se convierte en la primera experiencia de un joven.")
        dibujo.image("assets/portada.svg", width="stretch")
    st.header("¿Cómo quieres entrar?")
    a, b = st.columns(2, gap="medium")
    with a, st.container(key="tarjeta_entrada_negocio", height="stretch"):
        st.image("assets/negocio.svg", width="stretch")
        st.markdown("## Tengo un negocio")
        st.write("Cuenta qué te preocupa. Nosotros lo ordenamos y tú decides.")
        st.button("Entrar como negocio", type="primary", width="stretch", on_click=ir, args=("negocio",))
    with b, st.container(key="tarjeta_entrada_joven", height="stretch"):
        st.image("assets/joven.svg", width="stretch")
        st.markdown("## Busco experiencia")
        st.write("Encuentra trabajos pagados y haz crecer tu CV, aunque estés partiendo.")
        st.button("Entrar como joven", type="primary", width="stretch", on_click=ir, args=("joven",))
    with st.container(horizontal=True):
        st.button("Recibí un CV", on_click=ir, args=("comprobar",), kwargs={"volver_a": "inicio"}, icon=":material/verified:",
                  key="ir_comprobar")
        st.button("Soy guía", on_click=ir, args=("guia",), icon=":material/rate_review:")
    en_tu_celular()
    como_ganamos()
    cuanto_cuesta()
    dolores()


def en_tu_celular() -> None:
    """Código QR para que el público abra la app sin instalar nada."""
    with st.container(key="tarjeta_qr"):
        codigo, texto = st.columns([1, 2], gap="large", vertical_alignment="center")
        codigo.image("assets/qr.svg", width=260)
        with texto:
            st.subheader("Pruébala en tu celular")
            st.write("Abre la cámara, apunta al código y toca el enlace. No tienes que instalar nada ni crear una cuenta.")
            st.caption("Es una demostración: no escribas ni digas datos personales.")
            st.link_button("Abrir el enlace", ENLACE, icon=":material/open_in_new:")


def como_ganamos() -> None:
    """De dónde sale el ingreso de la plataforma, con el mismo reparto que se usa al pagar."""
    total = 100_000
    r = reglas.repartir_pago({"pago": total, "firma": True})
    partes = ((r["por_persona"] * 2, "para los dos jóvenes"), (r["guia"], "para quien los guía"),
              (r["validador"], "para el profesional que firma"), (r["plataforma"], "para Primer Paso"))
    with st.container(key="tarjeta_ingresos"):
        st.subheader("¿Cómo gana dinero Primer Paso?")
        st.write(f"Con una comisión del {reglas.REPARTO['plataforma']:.0%} de cada proyecto. "
                 "Está incluida en el precio que ve la pyme. Si no hay proyecto, no ganamos.")
        st.markdown(f"**Si una pyme paga {md(pesos(total))}:**")
        st.html('<div class="reparto" aria-hidden="true">' + "".join(
            f'<i class="{"propia" if n == 3 else ""}" style="flex:{monto}"></i>' for n, (monto, _) in enumerate(partes)) + "</div>")
        for columna, (monto, quien) in zip(st.columns(4), partes):
            with columna:
                dato(pesos(monto), quien)
        st.caption("Los montos son antes de impuestos. Si el trabajo no necesita firma, esa parte va para los jóvenes.")
        with st.expander(f"¿Por qué {reglas.REPARTO['plataforma']:.0%} y no más?"):
            st.markdown(("- **Porque saldría del bolsillo de los jóvenes.** En un proyecto de $70.000, subir la comisión a 30% bajaría "
                           "lo que recibe cada joven de $22.750 a $17.500, antes de impuestos.\n"
                           "- **O la pyme pagaría más.** Son negocios a los que ya les cuesta contratar ayuda.\n"
                           "- **Queremos crecer con más proyectos,** no con una parte mayor de cada uno.").replace("$", "\\$"))
            st.caption("El 15% es nuestra propuesta inicial. Un piloto debe mostrar si cubre los costos de operar.")
        with st.expander("Calcula los ingresos de la plataforma"):
            cantidad = st.slider("Proyectos al mes", 10, 500, 100, 10, key="ingresos_proyectos")
            precio = st.slider("Precio promedio de cada proyecto ($)", 30_000, 200_000, 70_000, 10_000, key="ingresos_precio")
            comision = cantidad * reglas.repartir_pago({"pago": precio, "firma": True})["plataforma"]
            dato(pesos(comision), "al mes para Primer Paso, antes de pagar sus costos")
            st.caption("Es un ejemplo, no una proyección de ventas. Falta validar cuántos proyectos se harían.")
        st.write("Los jóvenes no pagan por entrar, postular ni descargar su CV.")


def cuanto_cuesta() -> None:
    """Costo de un piloto de tres meses, con la fuente de cada precio."""
    partidas = costos.piloto()
    total = sum(p["monto"] for p in partidas)
    queda = costos.queda_por_proyecto(70_000, reglas.repartir_pago({"pago": 70_000, "firma": True})["plataforma"])
    with st.container(key="tarjeta_costos"):
        st.subheader("¿Cuánto cuesta implementarlo?")
        a, b, c = st.columns(3)
        with a:
            dato(pesos(total), f"un piloto de {costos.MESES} meses")
        with b:
            dato(pesos(costos.tecnologia_mes()), "al mes en servidor e IA")
        with c:
            dato(ceil(costos.tecnologia_mes() / queda), "proyectos al mes pagan la tecnología")
        st.html('<div class="costos">' + "".join(
            f'<div><span><b>{escape(p["que"])}</b><small>{escape(p["detalle"])}. '
            + (f'Fuente: <a href="{escape(costos.FUENTES[p["fuente"]])}">{escape(p["fuente"])}</a>' if p["fuente"] else "Supuesto nuestro, falta cotizar")
            + f'</small></span><strong>{pesos(p["monto"])}</strong></div>' for p in partidas) + "</div>")
        st.markdown("**" + md(f"De cada proyecto de $70.000 nos quedan {pesos(queda)}:") + "** " + md("la comisión menos el cobro con tarjeta, "
                       "de 2,89% + IVA") + f" ([Flow]({costos.FUENTES['Flow']})).")
        st.caption(f"Recuperar el piloto tomaría cerca de {ceil(total / queda / 100) * 100:,} proyectos".replace(",", ".")
                   + ", sin contar los sueldos de operar después. Por eso partiríamos con un fondo o una empresa aliada. "
                     f"Precios consultados el 15-12-2026. Usamos un dólar de ${costos.DOLAR}, como supuesto.".replace("$", "\\$"))


def dolores() -> None:
    """Los cinco problemas que atendemos, con la cifra y su fuente."""
    areas = datos()["pyme"]["areas"]
    with st.container(key="tarjeta_dolores"):
        st.subheader("Cinco problemas reales de las pymes en Chile")
        st.html('<div class="dolores">' + "".join(
            f'<div><b class="cifra">{escape(e["cifra"])}</b><div><b>{escape(areas[e["area"]]["nombre"])}</b>'
            f'<p>{escape(e["texto"])}</p><a href="{escape(e["enlace"])}">{escape(e["fuente"])}</a></div>'
            f'<div class="ayuda"><small>En qué ayudamos</small>{escape(e["ayuda"])}</div></div>'
            for e in datos()["evidencia"]) + "</div>")
        st.caption("Cada cifra viene de una encuesta distinta, así que no se pueden comparar entre ellas.")


def comprobar() -> None:
    """Para quien contrata: si el trabajo es real, a qué se parece en su empresa y qué falta por ver."""
    titulo("¿Es real lo que dice este CV?", "Escribe el código que aparece junto a cada trabajo del CV.")
    with st.container(key="tarjeta_comprobar"):
        texto = st.text_input("Código", key="codigo", placeholder="PP-XXXX-XXXX")
        terminados = [op for op in S.ops.values() if op["estado"] == reglas.CERRADA]
        if not texto and terminados:
            st.markdown("**¿No tienes un código? Prueba con uno de estos trabajos:**")
            for n, op in enumerate(terminados[:3]):
                quien = S.joven_id if S.joven_id in (op["lidera"], op["apoya"]) else op["lidera"]
                st.button(f"{persona(quien)} · {op['pedido']['titulo']}", on_click=ir, args=("comprobar",),
                          key=f"codigo_ejemplo_{n}", icon=":material/verified:", kwargs={"codigo": confianza.codigo(op, quien)})
    encontrado = confianza.buscar(texto, S.ops) if texto else None
    if encontrado:
        trabajo_comprobado(*encontrado)
    elif texto:
        st.error("No encontramos ese código. Revisa que esté bien escrito.")
    st.button("Volver", on_click=ir, args=(S.volver_a,), key="volver_comprobar", icon=":material/arrow_back:")


def trabajo_comprobado(op: dict, joven_id: str) -> None:
    pedido, d, lidera = op["pedido"], datos(), op["lidera"] == joven_id
    otra = d["jovenes"][op["apoya"] if lidera else op["lidera"]]
    with st.container(key="tarjeta-hecha_trabajo"):
        etiquetas(("Trabajo comprobado", "verde"))
        st.subheader(pedido["titulo"])
        st.markdown(f"**{persona(joven_id)}** {'lideró' if lidera else 'apoyó'} este trabajo para una pyme de "
                    f"{d['pyme']['rubro'].lower()}, junto a una persona de {otra['especialidad']}.  \n"
                    f"**Demostró:** {nombres(op['demostradas'][joven_id])}.")
        if confianza.recomendacion(op):
            comun.cita(confianza.recomendacion(op), "Quien dirige la pyme, después de recibir y pagar este trabajo")
        st.markdown("**Se aprobó porque cumplió esto:**\n" + "\n".join(f"- {md(c)}" for c in pedidos.criterios(pedido)))
        st.markdown(f"**Revisó:** {d['guias'][pedido['area']]['nombre']}, guía."
                    + (f"  \n**Firmó:** {d['validadores'][pedido['area']]['profesion'].lower()}." if pedido["firma"] else "")
                    + ("  \n**Recibió un comentario y lo corrigió** antes de entregar." if op["corregido"] else ""))
        st.caption("No mostramos el nombre de la pyme ni sus cifras.")
    igual = d["equivalencias"][pedido["id"]]
    with st.container(key="tarjeta_equivale"):
        st.subheader("¿Y esto sirve en una empresa más grande?")
        a, b = st.columns(2, gap="large")
        a.markdown(f"**Ya hizo algo parecido a esto**  \n{igual['parecido']}.  \nEs una tarea de: {igual['cargo'].lower()}.")
        b.markdown(f"**Todavía no ha vivido esto**  \n{igual['falta']}.  \nSe aprende en la inducción.")
        st.markdown("**Pregúntale en la entrevista:** ¿qué fue lo más difícil y cómo lo resolviste?")
        st.caption("La equivalencia es una propuesta nuestra. Falta validarla con personas que contratan.")


def barra() -> None:
    with st.container(key="barra", horizontal=True, vertical_alignment="center"):
        st.html('<div class="marca">Primer Paso</div>', width="stretch")
        st.button("Escuchar", on_click=comun.leer_en_voz_alta, icon=":material/volume_up:", key="escuchar")
        st.button("Letra normal" if S.letra_grande else "Letra grande", on_click=cambiar_letra,
                  icon=":material/format_size:", key="letra")
        with st.popover("Recorrido", icon=":material/explore:", key="menu_demo", on_change="rerun"):
            recorrido()


def recorrido() -> None:
    """Guía para quien prueba la app: la historia en cinco pasos, con el que sigue destacado."""
    propios = {} if S.con_ejemplos else S.ops  # los ejemplos no cuentan como avance
    estados = {op["estado"] for op in propios.values()}
    hechos = [bool(propios), bool(estados - {reglas.PUBLICADA}), bool(estados & {reglas.REVISADA, reglas.APROBADA, reglas.CERRADA})]
    hechos.append(reglas.CERRADA in estados)
    sigue = hechos.index(False) if False in hechos else 4
    en_curso = bool(estados - {reglas.PUBLICADA, reglas.CERRADA})  # si ya tomó un trabajo, vuelve a él
    joven_demo = datos()["jovenes"][S.joven_id]["nombre"]
    pasos = (("demo_negocio", "Rosa pide ayuda", "Cuenta su problema y elige qué resolver", "negocio"),
             ("demo_joven", f"{joven_demo} toma un trabajo", "Ve cuánto recibirá y lo entrega", "joven"),
             ("demo_guia", "Marta lo revisa", "Aprueba el trabajo o pide cambios", "guia"),
             ("demo_cv", f"{joven_demo} recibe su nuevo CV", "Mira el antes y el después, y descárgalo", "cv"),
             ("demo_comprobar", "Una empresa comprueba el CV", "Revisa si la experiencia es real", "comprobar"))
    st.markdown("### Prueba la app en 5 pasos")
    st.caption("Ponte en el lugar de cada persona. Son personajes ficticios.")
    with st.container(key="recorrido", gap="small"):
        for n, (clave, nombre, detalle, vista) in enumerate(pasos):
            listo = n < 3 and hechos[n]
            extra = {"comprobar": {"volver_a": "inicio"}, "cv": {"pestana_joven": "cv"}, "joven": {"pestana_joven": "trabajo" if en_curso else "oportunidades"}}
            st.button(f"**{nombre}** {detalle}", key=clave, width="stretch", type="primary" if n == sigue else "secondary",
                      icon=":material/check_circle:" if listo else f":material/counter_{n + 1}:", on_click=ir,
                      args=("joven" if vista == "cv" else vista,), kwargs=extra.get(vista))
    with st.container(key="recorrido_pie", horizontal=True, gap="small"):
        st.button("Inicio", on_click=ir, args=("inicio",), icon=":material/home:", key="demo_inicio")
        st.button("Empezar de nuevo", on_click=reiniciar, icon=":material/restart_alt:", key="demo_reiniciar")
    with st.expander("Opciones para presentar"):
        st.button("Terminar todos los trabajos", on_click=completar_demo, disabled=not S.ops, width="stretch", key="demo_completar",
                  help=None if S.ops else "Primero publica un pedido como Rosa")
        st.button("¿Se sostiene el modelo?", on_click=ir, args=("viabilidad",), width="stretch", key="demo_viabilidad")
        st.selectbox("Joven que protagoniza", list(datos()["jovenes"]), key="joven_id",
                     format_func=lambda j: f"{datos()['jovenes'][j]['nombre']} · {datos()['jovenes'][j]['especialidad']}")


def cambiar_letra() -> None:
    S.letra_grande = not S.letra_grande


comun.iniciar()
estilo.aplicar(S.letra_grande)
barra()
leer_secrets()
if S.vista in ("joven", "guia", "comprobar") and (not S.ops or S.con_ejemplos not in ("", S.joven_id)):
    comun.cargar_ejemplos()
if S.con_ejemplos and S.vista in ("joven", "guia", "comprobar"):
    st.caption("Estás viendo trabajos de ejemplo, con datos ficticios. Se borran cuando publicas un pedido como negocio.")
{"inicio": inicio, "negocio": negocio.pantalla, "joven": joven.pantalla, "guia": guia.pantalla,
 "viabilidad": guia.modelo_sostenible, "comprobar": comprobar}[S.vista]()
if S.vista == "joven":
    joven.navegacion()
comun.ejecutar_scripts()
