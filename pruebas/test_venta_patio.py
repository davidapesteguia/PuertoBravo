"""Vender en los mercados y las tiendas lo que da tu casa, y sus encargos (venta_patio.py, issue 348)."""
import json

import pytest

from juego import config, menus_juego
from juego import venta_patio as VP
from juego.estado_tiendas_casa import EstadoVentaPatio
from pruebas.ayudas import al_juego, elegir, partida, texto
from pruebas.ayudas.menus import cambiar_opcion


def _p(robot, **cfg):
    p = partida(robot, dinero=20000, **dict({"patio_cria": "facil"}, **cfg))
    p.lluvia = False
    p.j.encima.clear()
    return p, p.sis.venta_patio


def _patio(p, **mas):
    casa = p.lugares["casa_abuela"]
    if casa.id not in p.j.propiedades:
        p.j.propiedades.append(casa.id)
    p.j.patio_casa.casas[casa.id] = dict({"bancales": [], "gallinero": True, "gallinas": 2, "gallos": 1, "pollitos": [5, 6, 7], "huevos": 0, "grano": 50, "flores": False}, **mas)
    return casa


def _lleva(p, ident, n):
    p._meter(p.j.encima, p._lote_de(p.producto(ident), n))


def _abrir(robot, p, lugar):
    al_juego(robot)
    l = p.lugares[lugar]
    p.j.x, p.j.y = l.x, l.y
    menus_juego.lugar(p, l)
    return l


def _hay(robot, trozo):
    return any(trozo in texto(o) for o in robot.app.pila[-1].opciones)


@pytest.mark.parametrize("genero", ["h", "m"])
def test_se_venden_huevos_y_verdura_con_tope_y_confianza(robot, genero):
    assert config.POR_DEFECTO["venta_patio"] == "normal"
    p, v = _p(robot)
    p.j.genero = genero
    _lleva(p, "huevos", 5)
    _lleva(p, "lechuga", 10)
    _lleva(p, "pollo", 1)
    l = _abrir(robot, p, "mercado_pb")
    dinero = p.j.dinero
    elegir(robot, "Vender huevos, fruta y verdura: 12 unidades")
    assert dinero < p.j.dinero < dinero + 5 * 2 + 7 * 1
    assert sum(x["n"] for x in p.j.encima) == 4 and any(x["id"] == "pollo" for x in p.j.encima)      # el pollo no es tuyo de casa
    assert v.confianza(l) == VP.AJ.entero("confianza_venta") and v.quedan_hoy(l) == 0
    assert _hay(robot, "Hoy ya no te compran más")
    p.dia += 1
    assert v.quedan_hoy(l) == VP.AJ.entero("tope_dia")
    assert "[" not in robot.dicho()[-800:]


def test_lo_caducado_no_se_vende_y_una_gasolinera_no_compra(robot):
    p, v = _p(robot)
    p.dia = 20
    _lleva(p, "huevos", 3)
    p.j.encima[0]["cad"] = p.dia - 1
    assert v._cuantas(p.lugares["mercado_pb"]) == (0, 0)
    _lleva(p, "huevos", 3)
    assert v._cuantas(p.lugares["tienda_paco"])[0] == 3
    assert v.opciones_lugar(p.lugares["gasolinera"]) == []


def test_nunca_pagan_mas_de_lo_que_cuesta(robot):
    p, v = _p(robot)
    for l in ("mercado_pb", "tienda_paco"):
        v.st().confianza[l] = 100
        assert v._factor(p.lugares[l]) < 1


def test_los_pollitos_van_en_la_caja_al_mercado_o_vuelven_al_patio(robot):
    p, v = _p(robot, venta_patio="sin_encargos")
    casa = _patio(p)
    patio = p.sis.patio_casa
    patio.menu(casa)
    elegir(robot, "Meter los pollitos en una caja")
    elegir(robot, "Meter una gallina en una caja")
    assert v.st().pollitos == [5, 6, 7] and patio.pollitos(casa) == [] and patio.gallinas(casa) == 1
    elegir(robot, "Soltar en el patio")
    assert patio.pollitos(casa) == [5, 6, 7] and patio.gallinas(casa) == 2 and not v.en_caja()
    elegir(robot, "Meter los pollitos en una caja")
    _abrir(robot, p, "tienda_paco")
    assert not _hay(robot, "Vender las aves")
    _abrir(robot, p, "mercado_pb")
    assert not _hay(robot, "Aceptar un encargo")
    dinero = p.j.dinero
    elegir(robot, "Vender las aves de la caja")
    assert p.j.dinero == dinero + 3 * VP.AJ.entero("pollito_precio") and not v.en_caja()


def test_sin_sitio_no_se_sueltan_y_con_la_opcion_apagada_se_recuperan(robot):
    p, v = _p(robot, venta_patio="no")
    casa = _patio(p)
    v.st().pollitos = [3] * 10
    v.soltar(casa)
    assert len(v.st().pollitos) == 10
    v.st().pollitos = []
    assert v.opciones_patio(casa, lambda f: f) == [] and v.opciones_lugar(p.lugares["mercado_pb"]) == []
    p.sis.patio_casa.patio(casa)["pollitos"] = []
    v.st().pollitos = [3]
    v.soltar(casa)
    assert p.sis.patio_casa.pollitos(casa) == [3]


def test_encargo_de_pollitos_y_de_verdura(robot):
    p, v = _p(robot)
    l = _abrir(robot, p, "mercado_pb")
    elegir(robot, "Aceptar un encargo: pollitos")
    e = dict(v.st().encargo)
    p.dia = e["hasta"] - 1
    assert [(x["lugar"], x["hora"]) for x in p.agenda_entradas() if x["clave"] == "venta_patio"] == [(l.id, False)]
    elegir(robot, "Entregar el encargo")
    assert v.st().encargo and "Todavía no lo llevas todo" in robot.dicho()
    v.st().pollitos = [4] * (e["n"] + 1)
    dinero = p.j.dinero
    elegir(robot, "Entregar el encargo")
    assert p.j.dinero == dinero + e["pago"] and len(v.st().pollitos) == 1 and not v.st().encargo
    assert v.confianza(l) == VP.AJ.entero("confianza_encargo") and v.oferta(l) is None
    p.dia = v.st().libre
    t = _abrir(robot, p, "tienda_paco")
    elegir(robot, "Aceptar un encargo: fruta o verdura")
    e = dict(v.st().encargo)
    _lleva(p, "huevos", 6)
    _lleva(p, "lechuga", e["n"])
    dinero = p.j.dinero
    elegir(robot, "Entregar el encargo")
    assert p.j.dinero == dinero + e["pago"] and [x["id"] for x in p.j.encima] == ["huevos"] and v.confianza(t) > 0


def test_fuera_de_la_epoca_de_criar_el_mercado_pide_verdura(robot, monkeypatch):
    p, v = _p(robot, patio_cria="normal")
    l = p.lugares["mercado_pb"]
    monkeypatch.setattr(VP.PC.TM, "estacion", lambda p: "invierno")
    assert v.oferta(l)["que"] == "verdura"
    _patio(p)
    assert v.oferta(l)["que"] == "pollitos"                        # ya tienes alguno
    monkeypatch.setattr(VP.PC.TM, "estacion", lambda p: "verano")
    p.j.patio_casa.casas.clear()
    assert v.oferta(l)["que"] == "pollitos"


def test_un_encargo_fallado_quita_confianza_y_se_puede_dejar(robot):
    p, v = _p(robot)
    l = p.lugares["mercado_pb"]
    v.st().confianza[l.id] = 50
    v.aceptar(l)
    p.dia = v.st().encargo["hasta"]
    v._al_dia()
    assert v.st().encargo                                          # el último día todavía vale
    p.dia += 1
    v._al_dia()
    assert not v.st().encargo and v.confianza(l) == 50 - VP.AJ.entero("confianza_falla") and "No llegaste a tiempo" in robot.dicho()
    p.dia = v.st().libre
    v.aceptar(l)
    v.dejar(l)
    assert not v.st().encargo


def test_se_guarda_y_una_partida_vieja_carga_vacia(robot):
    p, v = _p(robot)
    v.aceptar(p.lugares["mercado_pb"])
    v.st().pollitos = [2]
    d = json.loads(json.dumps(p.j.a_dict()))
    nuevo = EstadoVentaPatio()
    nuevo.de_dict(d)
    assert nuevo.pollitos == [2] and nuevo.encargo == v.st().encargo
    viejo = EstadoVentaPatio()
    viejo.de_dict({})
    assert viejo.encargo == {} and viejo.pollitos == [] and viejo.confianza == {}


def test_la_opcion_y_sin_servidor(robot):
    p, v = _p(robot)
    cambiar_opcion(robot, "venta_patio")
    p.cfg["venta_patio"] = "normal"
    p.en_servidor = True
    assert not v.activa()
