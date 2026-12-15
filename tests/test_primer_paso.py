"""Pruebas de las reglas y del recorrido completo. Ejecutar: python -m pytest"""

import copy
import io
import zipfile
from pathlib import Path
from xml.dom import minidom

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from primer_paso import (acuerdo, agente, carga, cifras, confianza, cv, equipos, evolucion, finanzas, gamificacion, pago,
                         pedidos, reglas, viabilidad)

JOVENES, HABILIDADES = carga.cargar_jovenes(), carga.cargar_habilidades()
SUB, GUIAS, PYME = carga.cargar_subproblemas(), carga.cargar_guias(), carga.cargar_pyme()
VALIDADORES = carga.cargar_validadores()
MODELO = agente.entrenar(carga.cargar_frases())
APP = str(Path(__file__).resolve().parent.parent / "app.py")
PROBLEMA = "El banco me rechazó el crédito y tengo las facturas desordenadas. Además casi no llegan clientes nuevos."


def analizar(texto):
    return agente.analizar(texto, MODELO, SUB)


def pedido_claro(clave="respaldos", **cambios):
    pedido = pedidos.redactar(SUB[clave], "algo que dije")
    pedido.update(tiene_insumos=True, **cambios)
    return pedido


def cerrada(clave, lidera, apoya, demostradas, orden=1):
    op = reglas.publicar(pedido_claro(clave))
    op.update(lidera=lidera, apoya=apoya, demostradas=demostradas, estado=reglas.CERRADA, orden=orden)
    return op


# --- Datos
def test_los_datos_son_consistentes():
    revisiones = {a: set(i["revisiones"]) for a, i in PYME["areas"].items()}
    for s in SUB.values():
        assert s["critica"] in s["habilidades"] and set(s["habilidades"]) <= set(HABILIDADES)
        assert s["mejora"] in revisiones[s["area"]] and s["mejora"] not in PYME["cumple"], s["id"]
        assert set(s["necesita"]) <= set(SUB) and s["area"] in GUIAS
        assert not s["firma"] or s["area"] in VALIDADORES
    for j in JOVENES.values():
        assert j["demostradas"] <= j["conocidas"] <= set(HABILIDADES) and 18 <= j["edad"] <= 29
    assert {f["subproblema"] for f in carga.cargar_frases()} == set(SUB) | {agente.SIN_MISION}


def test_las_guias_cumplen_los_requisitos_de_su_nivel():
    for g in GUIAS.values():
        assert gamificacion.nivel_joven(g["misiones"], g["habilidades"], g["acompanadas"], g["evaluacion"]) == "Guía"
        assert g["historia"][0]["nivel"] == "Aprendiz"


# --- Agente
def test_divide_el_problema_y_propone_lo_que_falta():
    estado = analizar(PROBLEMA)
    origen = {t: i["origen"] for t, i in estado.temas.items()}
    assert origen == {"respaldos": "dicho", "credito": "dicho", "redes": "dicho", "flujo": "sugerido"}
    orden = list(estado.temas)
    assert orden.index("respaldos") < orden.index("credito") and orden.index("flujo") < orden.index("credito")


def test_entiende_casos_que_no_estan_en_el_entrenamiento():
    vistas = {f["texto"] for f in carga.cargar_frases()}
    bien = 0
    for caso in carga.cargar_casos():
        assert caso["texto"] not in vistas
        dichos = {t for t, i in analizar(caso["texto"]).temas.items() if i["origen"] == "dicho"}
        bien += dichos == set(caso["esperado"])
    assert bien / len(carga.cargar_casos()) >= 0.8


@pytest.mark.parametrize("texto", ["Me demandaron por una deuda", "Tengo una citación judicial", "Me van a embargar"])
def test_lo_judicial_se_deriva(texto):
    estado = analizar(texto)
    assert estado.derivar and not estado.temas


def test_demanda_de_productos_no_es_judicial():
    assert not analizar("Bajó la demanda de mis productos").derivar


@pytest.mark.parametrize("texto", ["asdf qwer zxcv", "hola buenas tardes", "se me arrancó el gato"])
def test_si_no_entiende_pregunta_y_no_afirma(texto):
    estado = analizar(texto)
    assert not estado.temas and (estado.preguntas or estado.fuera)


def test_la_persona_puede_responder_y_corregir():
    estado = analizar("asdf qwer zxcv")
    agente.responder(estado, "asdf qwer zxcv", "credito", MODELO, SUB)
    assert set(estado.temas) == {"credito", "respaldos", "flujo"} and not estado.preguntas
    estado = analizar("Mi logo se ve antiguo")
    agente.corregir(estado, "imagen", "catalogo", MODELO, SUB)
    assert list(estado.temas) == ["catalogo"]


# --- Buen requerimiento
def test_un_pedido_sin_respuesta_no_se_publica():
    pedido = pedidos.redactar(SUB["respaldos"], "x")
    assert not pedidos.esta_claro(pedido)
    with pytest.raises(reglas.ReglaIncumplida):
        reglas.publicar(pedido)
    assert reglas.publicar(pedido_claro())["estado"] == reglas.PUBLICADA


@pytest.mark.parametrize("texto,vago", [
    ("Que quede bonito", True), ("Que sea mejor y rápido", True),
    ("Que incluya 10 fotos", False), ("Que mi mamá lo entienda sin ayuda", False)])
def test_detecta_criterios_vagos(texto, vago):
    assert pedidos.es_vago(texto) is vago
    assert pedidos.esta_claro(pedido_claro(criterio_propio=texto)) is not vago


def test_el_plazo_considera_la_ayuda_y_el_apuro():
    assert pedidos.plazo(pedido_claro()) == 5
    assert pedidos.plazo({**pedido_claro(sin_apuro=True), "tiene_insumos": False}) == 5 + 3 + 5


# --- Equipos
@pytest.mark.parametrize("clave", list(SUB))
def test_cada_pedido_encuentra_un_equipo_que_cumple(clave):
    lista = equipos.armar_equipos(JOVENES, SUB[clave], HABILIDADES)
    assert lista
    for e in lista:
        lidera, apoya = JOVENES[e["lidera"]], JOVENES[e["apoya"]]
        assert SUB[clave]["critica"] in lidera["conocidas"] and lidera["especialidad"] != apoya["especialidad"]
        assert e["cobertura"] >= equipos.COBERTURA_MINIMA


def test_puntaje_calculado_a_mano():
    """Camila conoce facturas (8) y planillas (10): avanza 0,5. A Matías le falta facturas: (8x1 + 10x0,5) / 18."""
    e = equipos.evaluar_dupla(JOVENES["J01"], JOVENES["J03"], SUB["respaldos"], HABILIDADES)
    assert (e["lidera"], e["apoya"]) == ("J01", "J03")
    assert e["puntaje"] == pytest.approx(0.6 * (0.5 + 13 / 18) / 2 + 0.4)


def test_ni_edad_ni_trabajos_previos_cambian_la_recomendacion():
    otros = copy.deepcopy(JOVENES)
    for j in otros.values():
        j.update(edad=18, misiones=99, nombre="X", comuna="X")
    for s in SUB.values():
        assert equipos.armar_equipos(JOVENES, s, HABILIDADES) == equipos.armar_equipos(otros, s, HABILIDADES)


# --- Reglas
@pytest.mark.parametrize("clave", list(SUB))
def test_el_pago_siempre_suma_el_total(clave):
    p = reglas.repartir_pago(SUB[clave])
    assert p["por_persona"] * 2 + p["guia"] + p["validador"] + p["plataforma"] == SUB[clave]["pago"]
    assert (p["validador"] > 0) is SUB[clave]["firma"]


@pytest.mark.parametrize("clave", list(SUB))
def test_todos_los_trabajos_superan_el_minimo_por_hora(clave):
    assert pago.cumple_minimo(reglas.repartir_pago(SUB[clave])["por_persona"], SUB[clave]["horas"] / 2)


def test_un_pago_bajo_no_se_publica():
    assert pago.MINIMO_HORA == 3818
    with pytest.raises(reglas.ReglaIncumplida, match="mínimo"):
        reglas.publicar(pedido_claro(pago=30_000))


def test_el_pasaje_se_paga_aparte():
    pedido = pedido_claro(presencial=True)
    assert pago.costo(pedido) == pedido["pago"] + 6_000
    assert reglas.repartir_pago(pedido) == reglas.repartir_pago(pedido_claro()), "el pasaje no reemplaza ni cambia el pago"


def test_sin_revision_ni_firma_ni_pago_no_se_avanza():
    op = reglas.publicar(pedido_claro())
    with pytest.raises(reglas.ReglaIncumplida, match="equipo"):
        reglas.avanzar(op, reglas.EN_CURSO)
    op.update(lidera="J01", apoya="J03")
    with pytest.raises(reglas.ReglaIncumplida, match="identidad"):
        reglas.avanzar(op, reglas.EN_CURSO)
    op["verificadas"] = {"J01", "J03"}
    op["reservado"] = True
    for quien in ("pyme", "J01", "J03", "guia"):
        acuerdo.aceptar(op, quien)
    with pytest.raises(reglas.ReglaIncumplida, match="acuerdo"):
        reglas.avanzar(op, reglas.EN_CURSO)  # falta el profesional que firma
    acuerdo.aceptar(op, "profesional")
    op["reservado"] = False
    with pytest.raises(reglas.ReglaIncumplida, match="reserve el pago"):
        reglas.avanzar(op, reglas.EN_CURSO)
    op["reservado"] = True
    for estado in (reglas.EN_CURSO, reglas.EN_REVISION):
        reglas.avanzar(op, estado)
    with pytest.raises(reglas.ReglaIncumplida):
        reglas.avanzar(op, reglas.APROBADA)
    reglas.avanzar(op, reglas.REVISADA)
    with pytest.raises(reglas.ReglaIncumplida, match="firma"):
        reglas.avanzar(op, reglas.APROBADA)
    op["firmado"] = True
    reglas.avanzar(op, reglas.APROBADA)
    with pytest.raises(reglas.ReglaIncumplida, match="pago"):
        reglas.avanzar(op, reglas.CERRADA)
    reglas.avanzar(op, reglas.CERRADA, pagado=True)


# --- Evolución
OPS = {
    "respaldos": cerrada("respaldos", "J01", "J03", {"J01": ["facturas", "planillas"], "J03": ["planillas"]}, 1),
    "flujo": cerrada("flujo", "J03", "J01", {"J03": ["flujo_caja"], "J01": ["planillas", "flujo_caja"]}, 2),
}


def test_evolucion_del_joven():
    r = evolucion.avance_joven(JOVENES["J01"], evolucion.trabajos_de("J01", OPS))
    assert (r["nivel_antes"], r["nivel_ahora"], r["misiones"]) == ("Aprendiz", "Junior", 2)
    assert r["sabia"] == {"facturas", "planillas"} and r["aprendidas"] == {"flujo_caja"}
    assert r["areas"] == ["finanzas"] and r["companeros"] == ["J03"]


def test_evolucion_de_la_pyme():
    r = evolucion.avance_pyme(PYME, JOVENES, OPS)
    assert (r["salud_antes"]["finanzas"], r["salud_ahora"]["finanzas"]) == (20, 60)
    assert {m["area"] for m in r["mejoras"]} == {"finanzas", "personas"}
    sin_cerrar = evolucion.avance_pyme(PYME, JOVENES, {"x": {**OPS["flujo"], "estado": reglas.APROBADA}})
    assert not sin_cerrar["mejoras"], "solo cuenta lo que se terminó y pagó"


# --- Confianza
def test_el_comprobante_solo_calza_con_el_trabajo_real():
    codigo = confianza.codigo(OPS["respaldos"], "J01")
    assert confianza.buscar(codigo.lower(), OPS) == (OPS["respaldos"], "J01")
    assert confianza.buscar("PP-AAAA-AAAA", OPS) is None
    alterado = {**OPS["respaldos"], "demostradas": {"J01": ["facturas", "planillas", "flujo_caja"]}}
    assert confianza.codigo(alterado, "J01") != codigo
    assert confianza.buscar(codigo, {"x": {**OPS["respaldos"], "estado": reglas.APROBADA}}) is None


def test_solo_se_recomienda_un_trabajo_terminado_y_sin_datos_privados():
    op = cerrada("respaldos", "J01", "J03", {"J01": ["facturas"], "J03": []}, 1)
    codigo = confianza.codigo(op, "J01")
    with pytest.raises(reglas.ReglaIncumplida, match="terminado y pagado"):
        confianza.recomendar({**op, "estado": reglas.APROBADA}, confianza.FRASES, "", PYME)
    for texto in ("Dulces Rosa quedó feliz", "Escríbanme al +56 9 1234 5678", "Ahorré $50.000", "Gané 200 mil pesos", "a@b.cl"):
        with pytest.raises(reglas.ReglaIncumplida, match="nombres ni cifras"):
            confianza.recomendar(op, [], texto, PYME)
    confianza.recomendar(op, confianza.FRASES[:1], "Terminaron en 4 días", PYME)
    assert confianza.recomendacion(op) == "Cumplieron lo que pedí. Terminaron en 4 días."
    assert confianza.codigo(op, "J01") == codigo, "recomendar después no invalida un CV ya enviado"


def test_la_recomendacion_llega_al_cv_sin_contar_como_otro_trabajo():
    op = cerrada("respaldos", "J01", "J03", {"J01": ["facturas"], "J03": []}, 1)
    crear = lambda: cv.crear(JOVENES["J01"], evolucion.trabajos_de("J01", {"respaldos": op}), HABILIDADES, "Pastelería",
                             GUIAS, VALIDADORES)
    antes = crear()
    confianza.recomendar(op, confianza.FRASES[:1], "", PYME)
    assert "recomendó" not in cv.a_html(antes) and "Cumplieron lo que pedí" in cv.a_html(crear())
    assert cv.indicadores(crear()) == cv.indicadores(antes)


def test_la_verificacion_exige_todos_los_pasos():
    assert not confianza.esta_verificada(None)
    assert not confianza.esta_verificada({"identidad": True})
    assert confianza.esta_verificada(confianza.confirmar())


def test_si_el_acuerdo_cambia_hay_que_aceptarlo_de_nuevo(monkeypatch):
    op = reglas.publicar(pedido_claro("redes"))
    op.update(lidera="J10", apoya="J01")
    for quien in acuerdo.partes(op):
        acuerdo.aceptar(op, quien)
    assert "profesional" not in op["acuerdos"] and not acuerdo.faltan(op)
    monkeypatch.setattr(acuerdo, "DURACION", "Otra duración")
    assert acuerdo.faltan(op) == acuerdo.partes(op)


def test_cada_promesa_tiene_respaldo_legal_y_la_copia_es_un_word_valido():
    for lista in acuerdo.CLAUSULAS.values():
        assert all(normas and set(normas) <= set(acuerdo.NORMAS) for _, _, normas in lista)
    op = reglas.publicar(pedido_claro())
    op.update(lidera="J01", apoya="J03")
    acuerdo.aceptar(op, "pyme")
    with zipfile.ZipFile(io.BytesIO(acuerdo.a_word(op, {"J01": "Camila"}))) as z:
        texto = z.read("word/document.xml").decode("utf-8")
        minidom.parseString(texto)
    assert "Camila" in texto and "todavía no acepta" in texto and acuerdo.huella("pyme", "respaldos") in texto


# --- Cifras
def test_cuentas_calculadas_a_mano():
    e = {"veces": 2, "monto": 10_000, "factor": 1, "meses": 12}
    assert cifras.perdida_mensual(e) == 20_000
    assert [cifras.resultado(e, 60_000, m) for m in cifras.ESCENARIOS.values()] == [-60_000, 60_000, 180_000]
    assert cifras.meses_para_recuperar([e], 60_000) == 6
    assert cifras.meses_para_recuperar([{**e, "meses": 3}], 60_000) is None, "la mejora termina antes de recuperar el pago"


def test_la_respuesta_de_la_pyme_reemplaza_la_estimacion():
    assert [cifras.parte_que_mejoro(m) for m in (None, 0.0, 1.0)] == [0.5, 0.0, 1.0]


def test_el_iva_perdido_sale_de_los_movimientos():
    e = cifras.desde_movimientos({"cantidad": 24, "monto": 24 * 119_000}, 12)
    assert cifras.perdida_mensual(e) == 2 * 19_000


def test_retencion_de_honorarios():
    assert cifras.liquido(100_000, 10) == {"bruto": 100_000, "tasa": 0.1525, "retencion": 15_250, "liquido": 84_750, "por_hora": 10_000}
    assert cifras.liquido(100_000, 10, 2027)["liquido"] == 84_000 and cifras.liquido(100_000, 10, 2040)["tasa"] == 0.17


def test_todos_los_pedidos_tienen_cuentas():
    ejemplos = carga.cargar_cifras()
    assert set(ejemplos) == set(SUB)
    assert all(cifras.perdida_mensual(e) > 0 and 1 <= e["meses"] <= 12 for e in ejemplos.values())


# --- CV
def crear_cv(joven="J01", ops=OPS):
    return cv.crear(JOVENES[joven], evolucion.trabajos_de(joven, ops), HABILIDADES, PYME["rubro"], GUIAS, VALIDADORES)


def test_el_cv_crece_solo_con_trabajos_aprobados():
    antes, ahora = cv.indicadores(crear_cv(ops={})), cv.indicadores(crear_cv())
    assert antes == {"Trabajos comprobables": 0, "Habilidades demostradas": 0, "Logros con cifras": 0}
    assert ahora == {"Trabajos comprobables": 2, "Habilidades demostradas": 3, "Logros con cifras": 2}


@pytest.mark.parametrize("joven", list(JOVENES))
def test_el_cv_protege_datos_y_es_un_word_valido(joven):
    documento = crear_cv(joven)
    texto = cv.a_html(documento)
    assert PYME["nombre"] not in texto and PYME["persona"] not in texto and "$" not in texto
    assert f"{JOVENES[joven]['edad']} años" not in texto
    with zipfile.ZipFile(io.BytesIO(cv.a_word(documento))) as z:
        for nombre in z.namelist():
            minidom.parseString(z.read(nombre))
        assert JOVENES[joven]["apellido"] in z.read("word/document.xml").decode("utf-8")


# --- Finanzas
def movimientos(filas):
    return pd.DataFrame(filas, columns=finanzas.COLUMNAS)


def test_flujo_y_proyeccion_calculados_a_mano():
    mov = finanzas.preparar(movimientos([
        ["2026-01-10", "ingreso", "Ventas", 1000, "si"],
        ["2026-01-12", "gasto", "Insumos", 600, "no"],
        ["2026-02-10", "ingreso", "Ventas", 1000, "Sí"],
        ["2026-02-12", "gasto", "Insumos", 800, "si"],
    ]))
    flujo = finanzas.flujo_mensual(mov)
    assert flujo["neto"].tolist() == [400, 200]
    caja = finanzas.proyectar(flujo, 500, meses=2).groupby("escenario")["caja"].last()
    assert caja["Esperado"] == pytest.approx(500 + 300 * 2)
    assert caja["Prudente"] == pytest.approx(500 + (900 - 700) * 2)
    assert finanzas.respaldos(mov)["porcentaje"] == pytest.approx(600 / 1400)


@pytest.mark.parametrize("fila", [
    ["no es fecha", "ingreso", "Ventas", 1000, "si"],
    ["2026-01-10", "ingreso", "Ventas", -5, "si"],
    ["2026-01-10", "prestamo", "Ventas", 1000, "si"],
])
def test_movimientos_con_errores_se_explican(fila):
    with pytest.raises(finanzas.ArchivoInvalido, match="fila 2"):
        finanzas.preparar(movimientos([fila]))


# --- Gamificación y viabilidad
def test_niveles():
    nivel = gamificacion.nivel_joven
    assert [nivel(0, 0), nivel(1, 2), nivel(4, 5), nivel(6, 6, 2, 4.5)] == ["Aprendiz", "Junior", "Referente", "Guía"]
    assert nivel(50, 13, 0, 5) == "Referente", "sin acompañar a otros no se llega a guía"
    assert nivel(50, 13, 9, 3.0) == "Referente", "con mala evaluación no se llega a guía"


def test_simulacion():
    base = viabilidad.simular()
    assert base.iloc[0]["formados"] == 0 and (base["externos"] >= 0).all()
    assert viabilidad.simular(acepta=0.9).iloc[-1]["formados"] > base.iloc[-1]["formados"]
    assert viabilidad.mes_autonomo(viabilidad.simular(acepta=0)) is None


# --- Pantallas
def abrir():
    app = AppTest.from_file(APP, default_timeout=60).run()
    assert not app.exception
    return app


def tocar(app, clave):
    boton = app.button(key=clave)
    assert not boton.disabled, clave
    boton.click().run()
    assert not app.exception, clave


def publicar_pedidos(app, texto=PROBLEMA, rechazar=()):
    tocar(app, "demo_negocio")
    app.text_area(key="texto").set_value(texto)
    tocar(app, "continuar_contar")
    temas = list(app.session_state["analisis"].temas)
    assert app.button(key="confirmar_temas").disabled, "la persona dueña debe validar cada tema"
    for t in temas:
        app.session_state[f"decide_{t}"] = "No es esto" if t in rechazar else "Sí, lo necesito"
    app.run()
    tocar(app, "confirmar_temas")
    for t in [t for t in temas if t not in rechazar]:
        assert app.button(key=f"pedido_listo_{t}").disabled
        app.session_state[f"insumos_{t}"] = "Sí, lo tengo"
        app.run()
        tocar(app, f"pedido_listo_{t}")
    assert app.button(key="publicar").disabled, "primero acepta el acuerdo de reserva"
    app.checkbox(key="acepta_pyme").check().run()
    app.session_state["modalidad"] = pago.HORARIO
    app.run()
    assert app.button(key="publicar").disabled, "con horario fijo corresponde un contrato"
    app.session_state["modalidad"] = pago.RESULTADO
    app.run()
    tocar(app, "publicar")


def test_recorrido_completo():
    app = abrir()
    publicar_pedidos(app, rechazar=("redes",))
    assert set(app.session_state["ops"]) == {"respaldos", "flujo", "credito"}

    tocar(app, "demo_joven")
    assert not [b for b in app.button if b.key == "postula_credito"], "el crédito espera a los otros dos pasos"
    tocar(app, "postula_respaldos")
    assert app.session_state["ops"]["respaldos"]["estado"] == reglas.PUBLICADA, "primero confirma quién es"
    assert app.button(key="empezar").disabled
    app.checkbox(key="acepta_J01_respaldos").check().run()
    tocar(app, "empezar")
    assert app.button(key="enviar_respaldos").disabled
    for n in range(2):
        app.checkbox(key=f"listo_respaldos_{n}").check()
    app.run()
    tocar(app, "enviar_respaldos")

    tocar(app, "demo_guia")
    tocar(app, "devuelve_respaldos")
    tocar(app, "demo_joven")
    for n in range(2):
        app.checkbox(key=f"listo_respaldos_{n}").check()
    app.run()
    tocar(app, "enviar_respaldos")
    tocar(app, "demo_guia")
    tocar(app, "aprueba_respaldos")
    tocar(app, "firma_respaldos")
    tocar(app, "demo_negocio")
    tocar(app, "pagar_respaldos")
    assert app.session_state["ops"]["respaldos"]["estado"] == reglas.CERRADA
    assert app.session_state["ops"]["respaldos"]["corregido"]
    assert "mejoró en 2 aspectos" in app.title[0].value
    app.text_input(key="palabras_respaldos").set_value("Dulces Rosa los recomienda").run()
    assert app.warning and not app.session_state["ops"]["respaldos"]["recomendacion"]["texto"], "no se guarda nada privado"
    app.text_input(key="palabras_respaldos").set_value("Me ayudaron a entender mis gastos").run()
    assert not app.warning
    app.session_state["siguiente_respaldos"] = "Una práctica"
    app.session_state["ops"]["respaldos"]["siguiente"] = "Una práctica"
    app.run()

    tocar(app, "demo_joven")
    tocar(app, "nav_cv")
    tocar(app, "nav_evolucion")
    assert "2 habilidades más" in app.title[0].value
    assert any("quiere ofrecerte una práctica" in m.value for m in app.markdown)

    tocar(app, "demo_comprobar")
    app.text_input(key="codigo").set_value(confianza.codigo(app.session_state["ops"]["respaldos"], "J01")).run()
    assert any("Camila" in m.value for m in app.markdown) and not app.error
    app.text_input(key="codigo").set_value("PP-0000-0000").run()
    assert app.error and not app.exception


def test_terminar_todo_sirve_como_plan_b():
    app = abrir()
    publicar_pedidos(app)
    tocar(app, "demo_completar")
    assert {o["estado"] for o in app.session_state["ops"].values()} == {reglas.CERRADA}
    tocar(app, "demo_joven")
    for pestana in ("trabajo", "cv", "evolucion", "oportunidades"):
        tocar(app, f"nav_{pestana}")


def test_quien_necesita_horario_puede_preparar_un_contrato():
    app = abrir()
    tocar(app, "demo_negocio")
    app.text_area(key="texto").set_value("Mi logo se ve antiguo")
    tocar(app, "continuar_contar")
    app.session_state["decide_imagen"] = "Sí, lo necesito"
    app.run()
    tocar(app, "confirmar_temas")
    app.session_state["insumos_imagen"] = "Sí, lo tengo"
    app.run()
    tocar(app, "pedido_listo_imagen")
    app.session_state["modalidad"] = pago.HORARIO
    app.run()
    tocar(app, "agregar_contratar")
    assert [p["id"] for p in app.session_state["pedidos"]] == ["imagen", "contratar"]
    assert "trabajador nuevo" in app.title[0].value


@pytest.mark.parametrize("texto", ["Me demandaron por una deuda", "asdf qwer zxcv", "Necesito un electricista", "hola",
                                   "Necesito un electricista. Necesito un electricista.", "asdf qwer. asdf qwer."])
def test_casos_especiales_no_rompen_la_pantalla(texto):
    app = abrir()
    tocar(app, "demo_negocio")
    app.text_area(key="texto").set_value(texto)
    tocar(app, "continuar_contar")


def test_evidencia_y_equivalencias_completas():
    evidencia, equivalencias = carga.cargar_evidencia(), carga.cargar_equivalencias()
    assert {e["area"] for e in evidencia} == set(PYME["areas"]) and len(evidencia) == 5
    assert all(e["enlace"].startswith("https://") and e["fuente"] for e in evidencia)
    assert set(equivalencias) == set(SUB)
    assert all(set(e) == {"cargo", "parecido", "falta"} for e in equivalencias.values())


def test_vistas_restantes_y_reinicio():
    app = abrir()
    for clave in ("demo_guia", "demo_viabilidad", "demo_joven", "letra", "escuchar", "demo_reiniciar"):
        tocar(app, clave)
    assert app.session_state["vista"] == "inicio" and app.session_state["letra_grande"]
