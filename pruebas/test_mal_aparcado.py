"""Las multas por dejar tu vehículo en mitad de la calzada (mal_aparcado.py): la patrulla multa al que lleva un rato en el
carril y no al aparcado junto a la acera; si reincides, con el mismo vehículo o con varias multas en pocos días, la grúa se
lo lleva al depósito municipal, que cobra cada día desde el primero hasta que te lo traen o lo recoges en una comisaría."""
import json
import os

from juego import config, mal_aparcado as MA, opciones_dep, rutas
from pruebas.ayudas import partida
from pruebas.ayudas.menus import cambiar_opciones


class _Siempre:
    """Un azar en el que la patrulla pasa siempre."""
    def random(self):
        return 0.0


def _coche(p, en_calzada=True, metros=20.0):
    """Un coche tuyo a unos metros de la nave: en mitad del carril o aparcado junto al bordillo. Tú no vas dentro."""
    l = p.lug("nave")
    (ax, ay), _ = p.mundo.ancla(l.x, l.y)
    t, _, _ = p.mundo.via_cercana(ax, ay)
    x, y = (ax + metros, ay) if t == "H" else (ax, ay + metros)
    d = 1 if t == "H" else 0
    if not en_calzada:
        x, y, d = p.mundo.plaza_en(x, y)
    v = p.crear_vehiculo("sedan", x, y, d, None)
    p.hacer_mio(v, callar=True)
    return v


def _pasan(p, minutos):
    p.reloj += minutos


def _revisar(p):
    p.sis.mal_aparcado.revisar(_Siempre())


def _dinero(p):
    return p.j.dinero + p.j.banco


def _con_multa(robot, **opciones):
    p = partida(robot, **opciones)
    p._poblar = lambda: None
    p.j.dinero, p.j.banco = 2000, 0
    return p


def test_la_opcion_esta_activada_de_serie_se_explica_y_trae_sus_datos(robot):
    partida(robot)
    c = cambiar_opciones(robot, ["multas_aparcar"])["multas_aparcar"]
    assert c.ayuda and c.antes is config.POR_DEFECTO["multas_aparcar"] is True and c.despues is False
    assert "multas_aparcar" in opciones_dep.FOTO
    with open(os.path.join(rutas.DATOS, "policia_golpes.json"), encoding="utf-8") as f:
        d = json.load(f)["mal_aparcado"][0]
    assert set(d) == {"id"} | set(MA.AJ._n) | set(MA.AJ._l) and d["multa"] == 70 and d["dia_deposito"] == 100


def test_en_la_calzada_te_multan_tras_la_gracia_y_junto_a_la_acera_no(robot):
    p = _con_multa(robot)
    v = _coche(p)
    bien = _coche(p, en_calzada=False, metros=-40.0)
    assert p.sis.mal_aparcado.en_calzada(v) and not p.sis.mal_aparcado.en_calzada(bien)
    _revisar(p)
    _pasan(p, MA.AJ("gracia_minutos") - 5)
    _revisar(p)
    assert _dinero(p) == 2000                                    # todavía en la gracia
    _pasan(p, 10)
    _revisar(p)
    assert _dinero(p) == 1930 and "70 euros" in robot.dicho() and "mitad de la calzada" in robot.dicho() and v in p.vehiculos
    _pasan(p, 30)
    _revisar(p)
    assert _dinero(p) == 1930                                    # ya lo multaron hace poco
    assert list(p.j.mal_aparcado.multados) == [str(v.mio_n)]


def test_con_la_opcion_en_no_o_dentro_del_coche_nadie_multa(robot):
    p = _con_multa(robot, multas_aparcar=False)
    _coche(p)
    for _ in range(3):
        _revisar(p)
        _pasan(p, 500)
    assert _dinero(p) == 2000 and not p.j.mal_aparcado.multas
    p.cfg["multas_aparcar"] = True
    v = _coche(p, metros=60.0)
    p.vehiculos = [x for x in p.vehiculos if x is v]
    p._subir(v, False, callar=True)
    for _ in range(3):
        _revisar(p)
        _pasan(p, 500)
    assert _dinero(p) == 2000


def test_el_mismo_coche_horas_despues_se_lo_lleva_la_grua_y_el_deposito_cobra_cada_dia(robot):
    p = _con_multa(robot)
    v = _coche(p)
    _revisar(p)
    _pasan(p, MA.AJ("gracia_minutos") + 1)
    _revisar(p)
    assert _dinero(p) == 1930
    _pasan(p, MA.AJ("reincide_minutos") + 1)
    _revisar(p)
    assert v not in p.vehiculos and _dinero(p) == 1860 and "La grúa se lleva" in robot.dicho()
    x, = p.sis.mal_aparcado.deposito()
    assert x["nombre"] == v.nombre and p.sis.mal_aparcado.coste(x) == 100       # el primer día ya cuenta
    p.dia += 2
    assert p.sis.mal_aparcado.coste(x) == 300
    traido = p.sis.mal_aparcado.traer(x)
    assert traido is not None and traido in p.vehiculos and p.es_mio(traido) and traido.modelo["id"] == "sedan"
    assert _dinero(p) == 1860 - 300 - p.precio("traer_vehiculo", 150) and not p.sis.mal_aparcado.deposito()
    assert not p.mis_lejos


def test_varias_multas_en_pocos_dias_traen_la_grua_aunque_sea_otro_coche(robot):
    p = _con_multa(robot)
    ahora = p.dia * 1440 + p.reloj
    p.j.mal_aparcado.multas = [ahora - 3000, ahora - 1500]       # dos multas esta semana, a otros coches
    v = _coche(p)
    _revisar(p)
    _pasan(p, MA.AJ("gracia_minutos") + 1)
    _revisar(p)
    assert v not in p.vehiculos and len(p.sis.mal_aparcado.deposito()) == 1


def test_sin_dinero_no_te_lo_traen_y_en_la_comisaria_lo_recoges_pagando_solo_el_deposito(robot):
    p = _con_multa(robot)
    v = _coche(p)
    p.j.mal_aparcado.multas = [p.dia * 1440 + p.reloj] * 2
    _revisar(p)
    _pasan(p, MA.AJ("gracia_minutos") + 1)
    _revisar(p)
    x, = p.sis.mal_aparcado.deposito()
    p.j.dinero = 200
    assert p.sis.mal_aparcado.traer(x) is None and p.j.dinero == 200 and p.sis.mal_aparcado.deposito() == [x] and not p.mis_lejos
    assert "el depósito son 100 euros y traerlo" in robot.dicho()
    com = next(l for l in p.mundo.lugares.values() if l.tipo == "comisaria")
    op, = p.sis.mal_aparcado.opciones_comisaria(com, lambda texto, f, ayuda="": (texto, f))
    assert op[0] == f"Recoger {v.nombre} del depósito municipal: 100 euros"
    op[1]()
    assert p.j.dinero == 100 and not p.sis.mal_aparcado.deposito() and "te devuelven" in robot.dicho()


def test_en_el_movil_solo_sale_con_algo_en_el_deposito(robot):
    p = _con_multa(robot)
    Op = lambda texto, f=None, ayuda="": (texto, f)      # noqa: E731
    assert p.sis.mal_aparcado.opciones_movil(None, Op, lambda: None) == []
    p.j.mal_aparcado.deposito.append({"ficha": {"modelo": "sedan", "salud": 100, "nombre": "Sedán", "mejoras": {}}, "nombre": "Sedán", "dia": p.dia})
    (texto, _), = p.sis.mal_aparcado.opciones_movil(None, Op, lambda: None)
    assert callable(texto) and "del depósito municipal: tienes 1" in texto()
