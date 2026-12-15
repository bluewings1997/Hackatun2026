"""Pruebas de las reglas y del flujo completo. Ejecutar: python -m pytest"""

import copy
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from primer_paso import carga, equipos, evolucion, finanzas, gamificacion, reglas, traductor

JOVENES, HABILIDADES = carga.cargar_jovenes(), carga.cargar_habilidades()
MISIONES, GUIAS, PYME = carga.cargar_misiones(), carga.cargar_guias(), carga.cargar_pyme()
MODELO = traductor.entrenar(carga.cargar_frases())
APP = str(Path(__file__).resolve().parent.parent / "app.py")


# --- Datos
def test_los_datos_son_consistentes():
    for mision in MISIONES.values():
        pide = set(mision["habilidades"])
        assert pide <= set(HABILIDADES)
        assert set(mision["criticas"]) <= pide
        assert {h for e in mision["entregables"] for h in e["habilidades"]} <= pide
        assert mision["guia"] in GUIAS
        revisiones = {r for a in PYME["areas"].values() for r in a["revisiones"]}
        assert {m for e in mision["entregables"] for m in e["mejoras"]} <= revisiones
    for joven in JOVENES:
        assert joven["demostradas"] <= joven["conocidas"] <= set(HABILIDADES)
        assert 18 <= joven["edad"] <= 29


def test_los_guias_cumplen_los_requisitos_de_su_nivel():
    for g in GUIAS.values():
        assert gamificacion.nivel_joven(g["misiones"], g["habilidades"], g["acompanadas"], g["evaluacion"]) == "Guía"
        assert g["historia"][0]["nivel"] == "Aprendiz"


# --- Traductor
def test_traductor_acierta_en_frases_que_no_vio():
    frases = carga.cargar_frases("frases_prueba.csv")
    entrenamiento = {f["texto"] for f in carga.cargar_frases()}
    assert not entrenamiento & {f["texto"] for f in frases}
    aciertos = sum(MODELO.predict([f["texto"]])[0] == f["mision"] for f in frases)
    assert aciertos / len(frases) >= 0.8


@pytest.mark.parametrize("texto", ["Me demandaron por una deuda", "Tengo una citación judicial", "Me van a embargar"])
def test_lo_judicial_se_deriva(texto):
    assert traductor.traducir(MODELO, texto)["estado"] == "derivar"


def test_demanda_de_productos_no_es_judicial():
    assert traductor.traducir(MODELO, "Bajó la demanda de mis productos")["estado"] != "derivar"


def test_si_no_entiende_no_adivina():
    """Puede decir que duda o que no tiene misión, pero nunca asignar una."""
    for texto in ("asdf qwer zxcv", "hola buenas tardes", "12345 67890"):
        assert traductor.traducir(MODELO, texto)["estado"] != "clara"


# --- Equipos
@pytest.mark.parametrize("mision_id", list(MISIONES))
def test_cada_mision_encuentra_equipo_que_cumple_las_reglas(mision_id):
    mision = MISIONES[mision_id]
    for equipo in equipos.armar_equipos(JOVENES, mision, HABILIDADES):
        conocidas = set().union(*(j["conocidas"] for j in equipo["integrantes"]))
        assert set(mision["criticas"]) <= conocidas
        assert equipo["cobertura"] >= equipos.COBERTURA_MINIMA
    assert equipos.armar_equipos(JOVENES, mision, HABILIDADES)


def test_puntaje_calculado_a_mano():
    """Camila: (8x0,5 + 7x0,5 + 9x1 + 10x0,5 + 6x1) / 40 = 27,5 / 40"""
    camila = next(j for j in JOVENES if j["nombre"] == "Camila")
    assert equipos.crecimiento(camila, MISIONES["financiamiento"], HABILIDADES) == pytest.approx(0.6875)
    mejor = equipos.armar_equipos(JOVENES, MISIONES["financiamiento"], HABILIDADES)[0]
    assert {j["nombre"] for j in mejor["integrantes"]} == {"Camila", "Matías"}
    assert mejor["puntaje"] == pytest.approx(0.6 * 0.6875 + 0.4 * 1)


def test_ni_edad_ni_misiones_previas_cambian_la_recomendacion():
    otros = copy.deepcopy(JOVENES)
    for joven in otros:
        joven["edad"], joven["misiones"], joven["nombre"] = 18, 99, "X"
    for mision in MISIONES.values():
        antes = [e["puntaje"] for e in equipos.armar_equipos(JOVENES, mision, HABILIDADES)]
        assert antes == [e["puntaje"] for e in equipos.armar_equipos(otros, mision, HABILIDADES)]


# --- Reglas
@pytest.mark.parametrize("campo,valor", [("pago", 0), ("plazo_dias", 0), ("entregables", []), ("habilidades", [])])
def test_no_se_publica_una_mision_incompleta(campo, valor):
    with pytest.raises(reglas.ReglaIncumplida):
        reglas.validar_publicacion({**MISIONES["financiamiento"], campo: valor})


@pytest.mark.parametrize("total", [150000, 99999, 100001])
def test_el_pago_siempre_suma_el_total(total):
    pago = reglas.repartir_pago(total, 2)
    assert pago["por_persona"] * 2 + pago["guia"] + pago["validador"] + pago["plataforma"] == total


def test_sin_revision_del_guia_no_hay_firma_ni_entrega():
    entregables = {"F1": {"estado": reglas.REVISADO}, "F2": {"estado": reglas.EN_REVISION}}
    with pytest.raises(reglas.ReglaIncumplida):
        reglas.firmar(entregables)
    assert reglas.visibles_para_pyme(entregables) == []
    with pytest.raises(reglas.ReglaIncumplida):
        reglas.cambiar_estado("En revisión", "Aprobada", entregables=entregables)


def test_no_se_cierra_sin_pago():
    with pytest.raises(reglas.ReglaIncumplida):
        reglas.cambiar_estado("Aprobada", "Cerrada")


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
    proyeccion = finanzas.proyectar(flujo, 500, meses=2)
    caja = proyeccion.groupby("escenario")["caja"].last()
    assert caja["Esperado"] == pytest.approx(500 + 300 * 2)
    assert caja["Prudente"] == pytest.approx(500 + (900 - 700) * 2)
    assert finanzas.respaldos(mov)["porcentaje"] == pytest.approx(600 / 1400)


@pytest.mark.parametrize("fila", [
    ["no es fecha", "ingreso", "Ventas", 1000, "si"],
    ["2026-01-10", "ingreso", "Ventas", -5, "si"],
    ["2026-01-10", "prestamo", "Ventas", 1000, "si"],
])
def test_archivo_con_errores_se_explica(fila):
    with pytest.raises(finanzas.ArchivoInvalido, match="fila 2"):
        finanzas.preparar(movimientos([fila]))


def test_archivo_sin_columnas_se_explica():
    with pytest.raises(finanzas.ArchivoInvalido, match="monto"):
        finanzas.preparar(pd.DataFrame({"fecha": ["2026-01-01"]}))


# --- Gamificación
def test_niveles():
    nivel = gamificacion.nivel_joven
    assert nivel(0, 0) == "Aprendiz"
    assert nivel(1, 2) == "Junior"
    assert nivel(4, 5) == "Referente"
    assert nivel(6, 6, 2, 4.5) == "Guía"
    assert nivel(50, 13, 0, 5) == "Referente", "sin acompañar a otros no se llega a guía"
    assert nivel(50, 13, 9, 3.0) == "Referente", "con mala evaluación no se llega a guía"


def test_simulacion():
    base = evolucion.simular()
    assert base.iloc[0]["formados"] == 0
    assert (base["externos"] >= 0).all()
    con_mas = evolucion.simular(acepta=0.9).iloc[-1]["formados"]
    assert con_mas > base.iloc[-1]["formados"]
    assert evolucion.mes_autonomo(evolucion.simular(acepta=0)) is None


# --- Privacidad y demo completa
def test_el_pasaporte_no_revela_datos_de_la_pyme():
    texto = reglas.crear_pasaporte(JOVENES[0], MISIONES["financiamiento"], GUIAS["marta"], PYME["rubro"],
                                   [{"titulo": "X", "rol": "Lidera", "habilidades": ["facturas"]}], HABILIDADES, "Junior")
    assert PYME["nombre"] not in texto and PYME["persona"] not in texto and "$" not in texto


def boton(app, texto):
    return next(b for b in app.button if texto in b.label)


def test_demo_de_principio_a_fin():
    app = AppTest.from_file(APP, default_timeout=60).run()
    app.text_area(key="texto").set_value("El banco me rechazó el crédito y tengo las facturas desordenadas")
    boton(app, "Encontrar mi misión").click().run()
    boton(app, "Publicar misión").click().run()
    assert {"Camila", "Matías"} <= {s.value for s in app.subheader}
    boton(app, "El equipo acepta").click().run()
    assert boton(app, "Ricardo firma").disabled

    app.button(key="devuelve_F1").click().run()
    assert app.session_state["estado"] == "En curso"
    app.button(key="corrige_F1").click().run()
    for clave in ("F1", "F2", "F3"):
        app.button(key=f"aprueba_{clave}").click().run()
    boton(app, "Ricardo firma").click().run()
    assert app.session_state["estado"] == "Aprobada"
    boton(app, "Confirmar pago").click().run()

    assert app.session_state["estado"] == "Cerrada"
    metricas = {m.label: m.value for m in app.metric}
    assert metricas["Nivel"] == "Junior"
    assert metricas["Habilidades demostradas"] == "2"
    boton(app, "aprendiz a guía").click().run()
    assert not app.exception


def test_se_pueden_devolver_varios_entregables_a_la_vez():
    app = AppTest.from_file(APP, default_timeout=60).run()
    app.text_area(key="texto").set_value("El banco me rechazó el crédito")
    for texto in ("Encontrar mi misión", "Publicar misión", "El equipo acepta"):
        boton(app, texto).click().run()
    app.button(key="devuelve_F1").click().run()
    app.button(key="devuelve_F2").click().run()
    assert not app.exception
    app.button(key="corrige_F1").click().run()
    assert app.session_state["estado"] == "En curso", "todavía queda uno por corregir"
    app.button(key="corrige_F2").click().run()
    assert app.session_state["estado"] == "En revisión"


@pytest.mark.parametrize("texto", ["Guardo los datos de mis clientes sin clave", "No llegan clientes a mi local"])
def test_las_otras_misiones_llegan_hasta_el_equipo(texto):
    app = AppTest.from_file(APP, default_timeout=60).run()
    app.text_area(key="texto").set_value(texto)
    boton(app, "Encontrar mi misión").click().run()
    boton(app, "Publicar misión").click().run()
    assert not app.exception
    assert any("llega hasta aquí" in i.value for i in app.info)
