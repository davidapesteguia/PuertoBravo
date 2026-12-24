"""1.8.4, foro: «más interacciones con los inquilinos de las propiedades que tenemos alquiladas». Quien vive en una casa tuya
alquilada tiene nombre, sexo, edad, profesión y forma de ser, guardados con el contrato; desde la puerta se le llama para
charlar, visitarle, preguntarle qué se cuenta o pedirle el baño, comida, una cama, dinero o cobijo; la confianza sube y
baja, recuerda los favores, a veces sale un suceso con su elección, y si le tratas mal se va o te denuncia. Con su opción."""
import json
import random

import pytest

from juego import config, inquilinos_trato as T, opciones_dep as dep
from juego.menus import Menu, Opcion


@pytest.fixture(autouse=True)
def numeros_de_serie():
    """Las pruebas tocan los números del trato: al acabar, los de antes."""
    antes = dict(T.AJ.n)
    yield T.AJ.n
    T.AJ.n.clear()
    T.AJ.n.update(antes)


def _partida(robot, **opciones):
    p = robot.nueva_partida()
    for k, v in dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada", **opciones).items():
        p.cfg[k] = v
    p.t_evento = 1e9
    p.j.dinero = 100000
    p.personas[:] = []
    p.reloj = 12 * 60.0
    casa = p.lug("piso_centro")
    if casa.id not in p.j.propiedades:
        p.j.propiedades.append(casa.id)
    p.alquilar_casa(casa)
    assert p.alquilada(casa.id)
    return p, casa


def _cima(robot):
    m = robot.app.pila[-1]
    assert isinstance(m, Menu)
    return m


def _elegir(robot, m, empieza):
    o = next(o for o in m.opciones if o.texto.startswith(empieza))
    o.accion()


# ====================================================================== quién vive allí
def test_la_ficha_se_guarda_con_el_contrato_y_no_cambia(robot):
    p, casa = _partida(robot)
    a = p.j.alquiladas[casa.id]
    assert "trato" not in a                                      # se crea la primera vez que hace falta
    f = T.ficha(p, casa.id)
    assert f["nombre"] and f["genero"] in ("h", "m") and 16 <= f["edad"] <= 110 and f["profesion"] and f["personalidad"]
    assert 0 <= f["confianza"] <= 100
    assert T.ficha(p, casa.id) is f and a["trato"] is f
    json.dumps(p.j.alquiladas)                                   # se guarda con la partida
    # una partida antigua, sin ficha: la recibe igual, la misma para el mismo contrato
    del a["trato"]
    g = T.ficha(p, casa.id)
    assert (g["nombre"], g["edad"], g["profesion"]) == (f["nombre"], f["edad"], f["profesion"])
    assert T.ficha(p, "no_existe") is None
    assert f["nombre"].split(" ")[0] in T.ficha_txt(p, casa)


def test_hombres_y_mujeres_con_su_profesion(robot):
    p, casa = _partida(robot)
    a = p.j.alquiladas[casa.id]
    vistos = set()
    for i in range(40):
        a["inquilino"] = "alguien que no está en la lista"          # el perfil de cualquier otro: hombre o mujer al azar
        a["desde"] = i
        f = T.nueva_ficha(p, casa.id, a)
        pf = T.perfil("generico")
        assert f["profesion"] in (pf["profesiones_m"] if f["genero"] == "m" else pf["profesiones_h"])
        vistos.add(f["genero"])
    assert vistos == {"h", "m"}
    a["inquilino"] = "una enfermera del hospital"
    f = T.nueva_ficha(p, casa.id, a)
    assert f["genero"] == "m" and f["profesion"] == "enfermera" and f["perfil"] == "enfermera"


# ====================================================================== la puerta
def test_llamar_a_la_puerta_desde_el_menu_de_la_casa(robot):
    from juego import menus_juego
    p, casa = _partida(robot)
    menus_juego._casa(p, casa)
    m = _cima(robot)
    assert any(o.texto.startswith("Llamar a la puerta de") for o in m.opciones), [o.texto for o in m.opciones]
    T.AJ.n["suceso_pct"] = 0
    _elegir(robot, m, "Llamar a la puerta de")
    m = _cima(robot)
    textos = [o.texto for o in m.opciones]
    nombre = T.nombre_corto(T.ficha(p, casa.id))
    assert nombre in robot.dicho() and any(t.startswith("Charlar") for t in textos) and any(t.startswith("Pedirle un sitio para dormir") for t in textos)
    assert all(o.ayuda for o in m.opciones if not o.texto.startswith(("Despedirte", "Volver")))
    assert not any(t.startswith("Pedirle cobijo") for t in textos)      # nadie te persigue


def test_apagado_o_en_un_servidor_no_hay_trato(robot):
    from juego import menus_juego
    p, casa = _partida(robot, inquilinos_trato="apagado")
    assert T.opciones_puerta(p, casa, Menu, Opcion) == []
    menus_juego._casa(p, casa)
    assert not any(o.texto.startswith("Llamar a la puerta") for o in _cima(robot).opciones)
    p.cfg["inquilinos_trato"] = "normal"
    assert T.opciones_puerta(p, casa, Menu, Opcion)
    p.en_servidor = True
    try:
        assert T.opciones_puerta(p, casa, Menu, Opcion) == [] and not T.activo(p)
    finally:
        p.en_servidor = False


# ====================================================================== la confianza
def test_charlar_y_visitar_suben_la_confianza_una_vez_al_dia(robot):
    p, casa = _partida(robot)
    f = T.ficha(p, casa.id)
    f["confianza"] = 50.0
    T.charlar(p, casa.id)
    assert f["confianza"] == 50 + T.AJ("charla_conf")
    t = T.charlar(p, casa.id)
    assert f["confianza"] == 50 + T.AJ("charla_conf") and t
    T.visitar(p, casa.id)
    assert f["confianza"] == 50 + T.AJ("charla_conf") + T.AJ("visita_conf")


def test_con_poca_confianza_se_niega_y_con_mucha_ayuda(robot):
    p, casa = _partida(robot)
    f = T.ficha(p, casa.id)
    f["personalidad"] = "amable"
    f["confianza"] = 5.0
    p.j.dinero = 0
    assert T.pedir_prestado(p, casa.id) and p.j.dinero == 0 and f["confianza"] < 5
    T.dormir(p, casa.id)
    assert f.get("dormido") is None
    f["confianza"] = 95.0
    T.pedir_prestado(p, casa.id)
    renta = p.j.alquiladas[casa.id]["renta"]
    assert p.j.dinero == int(renta * T.AJ("prestamo_rentas")) and f["te_presto"] == p.j.dinero
    assert "debes" in T.pedir_prestado(p, casa.id)
    dia = p.dia
    T.dormir(p, casa.id)
    assert f["dormido"] == dia
    # a la semana, lo que te prestó se descuenta del alquiler
    p.dia = f["descuenta"]
    antes = p.j.dinero
    T.dia(p, random.Random(1))
    assert "te_presto" not in f and p.j.dinero <= antes


def test_el_cobijo_te_esconde_de_la_policia_y_luego_lo_sabe(robot):
    p, casa = _partida(robot)
    f = T.ficha(p, casa.id)
    assert "Nadie te persigue" in T.cobijo(p, casa.id)
    p.j.estrellas = 2
    f["confianza"] = 90.0
    T.cobijo(p, casa.id, random.Random(1))
    assert p.j.estrellas == 0 and f.get("sabe")
    # sin confianza, pero te debe un favor: te lo devuelve ahora
    f["confianza"] = 0.0
    f["favores"] = 1
    p.j.estrellas = 2
    T.cobijo(p, casa.id, random.Random(1))
    assert p.j.estrellas == 0 and f["favores"] == 0
    # sin nada: te cierra la puerta
    p.j.estrellas = 2
    T.cobijo(p, casa.id, random.Random(1))
    assert p.j.estrellas == 2


# ====================================================================== los sucesos
def test_los_sucesos_vienen_de_los_datos_y_son_coherentes():
    from juego import mundo as M
    M.cargar_datos()
    assert len(T.SUCESOS) >= 12 and len(T.PERSONALIDADES) >= 6 and len(T.PERFILES) >= 10
    tipos = {s["tipo"] for s in T.SUCESOS}
    assert {"rebaja", "cafe", "comida", "prestamo", "queja_vivienda", "vecino", "cumple", "trabajo", "favor", "romance"} <= tipos
    for s in T.SUCESOS:
        assert s["tipo"] in T.TIPOS_SUCESO and s["texto"] and len(s["elecciones"]) >= 2
        for e in s["elecciones"]:
            assert e["texto"] and e.get("ayuda") and e.get("efecto", "") in T.EFECTOS
    assert any(not x.get("texto") for x in T.PERFILES)               # uno para cualquier otro inquilino
    from juego import alquiler
    textos = {x.get("texto") for x in T.PERFILES}
    assert set(alquiler.AJ.lista("inquilinos")) <= textos and set(alquiler.AJ.lista("inquilinos_amueblada")) <= textos
    for x in T.PERSONALIDADES + T.PERFILES:
        assert set(x.get("info") or []) <= set(T.INFO)


def _suceso(tipo):
    return next(s for s in T.SUCESOS if s["tipo"] == tipo)


def test_prestarle_dinero_y_que_te_lo_devuelva(robot):
    p, casa = _partida(robot)
    f = T.ficha(p, casa.id)
    s = _suceso("prestamo")
    renta = p.j.alquiladas[casa.id]["renta"]
    antes, conf = p.j.dinero, f["confianza"]
    T.aplicar_eleccion(p, casa.id, f, s, 0)
    assert p.j.dinero == antes - 2 * renta and f["prestado"] == 2 * renta and f["favores"] == 1 and f["confianza"] > conf
    assert f["recuerdos"]
    p.dia = f["devuelve"]
    T.dia(p, random.Random(2))
    assert p.j.dinero >= antes and "prestado" not in f


def test_perdonar_el_alquiler_y_bajarlo(robot):
    p, casa = _partida(robot)
    f = T.ficha(p, casa.id)
    s = next(s for s in T.SUCESOS if s["id"] == "rebaja_justo")
    T.aplicar_eleccion(p, casa.id, f, s, 1)                         # perdonarle una semana
    a = p.j.alquiladas[casa.id]
    cobrado = a["cobrado"]
    T.AJ.n["suceso_pct"] = 0
    p.dia_alquiler()
    assert a["cobrado"] == cobrado
    renta = a["renta"]
    T.aplicar_eleccion(p, casa.id, f, s, 0)                         # bajárselo un 10 por ciento
    assert a["renta"] == round(renta * 0.9)


def test_la_queja_de_la_casa_queda_pendiente_y_se_arregla(robot):
    p, casa = _partida(robot)
    f = T.ficha(p, casa.id)
    s = _suceso("queja_vivienda")
    i = next(k for k, e in enumerate(s["elecciones"]) if e.get("efecto") == "pendiente")
    T.aplicar_eleccion(p, casa.id, f, s, i)
    assert isinstance(f["pendiente"], dict) and f["pendiente"]["problema"]
    f["confianza"] = 50.0
    p.dia += T.AJ.entero("pendiente_dias") + 1
    T.dia(p, random.Random(1))
    assert f["confianza"] < 50
    conf, antes = f["confianza"], p.j.dinero
    assert T.arreglar(p, casa.id)
    assert "pendiente" not in f and p.j.dinero < antes and f["confianza"] > conf


def test_un_suceso_al_llamar_con_su_eleccion(robot):
    p, casa = _partida(robot)
    f = T.ficha(p, casa.id)
    f["confianza"] = 60.0
    T.AJ.n["suceso_pct"] = 100
    T.llamar(p, casa, Menu, Opcion, random.Random(4))
    m = _cima(robot)
    assert not m.escapable and len(m.opciones) >= 2 and f["suceso"] == p.dia
    m.opciones[-1].accion()                                      # la última respuesta: siempre la más neutra o la negativa
    assert any(o.texto.startswith("Charlar") for o in _cima(robot).opciones)
    # una vez al día como mucho
    assert T.suceso_para(p, casa.id, f, random.Random(4)) is None


def test_cumpleanos_te_invita_y_si_faltas_se_nota(robot):
    p, casa = _partida(robot)
    f = T.ficha(p, casa.id)
    f["confianza"] = 70.0
    from juego.vida_sigue import AJG
    f["cumple"] = (p.dia + 1) % AJG.entero("anio_dias")
    T.dia(p, random.Random(1))
    assert f.get("invita") == p.dia + 1
    p.dia += 1
    assert T.suceso_para(p, casa.id, f, random.Random(1))["tipo"] == "cumple"
    p.dia += 1
    conf = f["confianza"]
    T.dia(p, random.Random(1))
    assert "invita" not in f and f["confianza"] < conf


def test_quejas_del_ruido_entre_vecinos(robot):
    p, casa = _partida(robot)
    T.AJ.n["vecinos_pct"] = 100
    lejos, otra = next(l for l in p.lugares.values() if l.tipo == "casa" and l.mapa != casa.mapa), p.lug("of_piso")
    for vecina, seguidas in ((lejos, 5), (otra, 1)):             # quien vive en la otra punta no oye nada (foro 1510); quien vive al lado, sí
        p.j.alquiladas = {casa.id: p.j.alquiladas[casa.id]}
        p.j.propiedades.append(vecina.id)
        p.j.alquiladas[vecina.id] = {"desde": p.dia, "renta": 40, "inquilino": "dos estudiantes", "cobrado": 0}
        for i in range(seguidas):
            T.dia(p, random.Random(5 + i))
        assert vecina is otra or not [f for _, _, f in T.fichas(p) if f.get("queja_de")]
    quejas = [f for _, _, f in T.fichas(p) if f.get("queja_de")]
    assert len(quejas) == 1
    f = quejas[0]
    lid = next(l for l, _, x in T.fichas(p) if x is f)
    s = T.suceso_para(p, lid, f, random.Random(1))
    assert s["tipo"] == "vecino"
    T.aplicar_eleccion(p, lid, f, s, 0)                          # hablar con el vecino
    assert "queja_de" not in f


# ====================================================================== tratarle mal
def test_si_le_tratas_muy_mal_se_va(robot):
    p, casa = _partida(robot)
    f = T.ficha(p, casa.id)
    T.cambiar_renta(p, casa.id, True)
    T.cambiar_renta(p, casa.id, True)
    T.cambiar_renta(p, casa.id, True)
    assert p.j.alquiladas[casa.id]["renta"] > p.renta_de(casa) * T.AJ("abuso_pct") / 100
    f["confianza"] = 12.0
    T.AJ.n["irse_pct"] = 100
    T.AJ.n["denuncia_pct"] = 0
    # con tranquilo, nadie se va
    p.cfg["inquilinos_trato"] = "tranquilo"
    T.dia(p, random.Random(1))
    assert p.alquilada(casa.id)
    p.cfg["inquilinos_trato"] = "normal"
    T.dia(p, random.Random(1))
    assert not p.alquilada(casa.id)
    assert p.j.stats.get("inquilinos_idos") == 1


def test_si_sabe_que_te_escondiste_te_denuncia(robot):
    p, casa = _partida(robot)
    f = T.ficha(p, casa.id)
    f["confianza"] = 2.0
    f["sabe"] = True
    T.AJ.n["denuncia_pct"] = 100
    p.j.estrellas = 0
    antes = p.j.puntos_busqueda
    T.dia(p, random.Random(1))
    assert p.j.puntos_busqueda > antes and not p.alquilada(casa.id)


def test_te_devuelve_el_favor_cuando_vas_sin_dinero(robot):
    p, casa = _partida(robot)
    f = T.ficha(p, casa.id)
    f["favores"] = 1
    p.j.dinero = 0
    p.j.banco = 0
    T.dia(p, random.Random(1))
    assert p.j.dinero > 0 and f["favores"] == 0


def test_romance_solo_si_te_atrae_y_vive_sin_pareja(robot):
    p, casa = _partida(robot)
    f = T.ficha(p, casa.id)
    f["perfil"] = "enfermera"
    f["genero"] = "m"
    f["edad"] = 30
    if not p.vida_sentimental():
        pytest.skip("sin vida sentimental en esta configuración")
    p.cfg["atraccion"] = "hombres"
    assert not T.puede_romance(p, f)
    p.cfg["atraccion"] = "mujeres"
    assert T.puede_romance(p, f)
    f["perfil"] = "jubilados"
    assert not T.puede_romance(p, f)


# ====================================================================== la opción, los datos y el editor
def test_opcion_datos_y_editor(robot):
    from juego import mundo as M, menus_juego
    M.cargar_datos()
    assert config.POR_DEFECTO["inquilinos_trato"] == "normal"
    assert config.OPCIONES["inquilinos_trato"] == ["normal", "tranquilo", "animado", "apagado"]
    assert "inquilinos_trato" in dep.FOTO
    assert T.AJ("confianza_inicial") == 50 and len(T.AJ.lista("problemas_vivienda")) >= 4
    from editor.esquema import ESQUEMAS, SECCIONES
    for sec in T.SECCIONES:
        assert any(s[0] == sec for s in SECCIONES)
    claves = {c["k"] for c in ESQUEMAS["ajuste_inquilinos"]["campos"]}
    assert set(T.AJ._n) <= claves and set(T.AJ._l) <= claves
    menus_juego.opciones(robot.app)
    reg = robot.app.pila[-1].registro
    assert any(getattr(o, "clave", None) == "inquilinos_trato" and o.ayuda for _, ops in reg.secciones for o in ops)
