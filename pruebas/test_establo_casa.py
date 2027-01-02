"""El establo de tus casas y tener más de un caballo (establo_casa.py, deportes.py), con las partidas de antes y las nuevas."""
import json

import pytest

from juego import config, constructor, menus_juego
from juego import establo_casa as EC
from juego.entidades import Jugador
from pruebas.ayudas import al_juego, elegir, partida, texto
from pruebas.ayudas.menus import cambiar_opcion


def _casa(robot, **cfg):
    p = partida(robot, dinero=40000, **cfg)
    casa = p.lugares["casa_abuela"]
    casa.d["terreno_animales"] = True
    if casa.id not in p.j.propiedades:
        p.j.propiedades.append(casa.id)
    p.j.x, p.j.y = casa.x, casa.y
    return p, casa, p.sis.establo_casa


@pytest.fixture(autouse=True)
def _sin_marca(robot):
    yield
    for l in (robot.app.partida.lugares.values() if robot.app.partida else ()):
        l.d.pop("terreno_animales", None)


def _dias(p, n):
    for _ in range(n):
        p.dia += 1
        p.sis.deportes._al_dia(p.dia)
        p.sis.establo_casa._al_dia(p.dia)


def _caballo(p, nombre="Lucero", **mas):
    return dict({"n": nombre, "forma": 80, "carino": 50, "ultimo": p.dia}, **mas)


@pytest.mark.parametrize("genero", ["h", "m"])
def test_se_construye_y_la_leche_va_a_la_nevera(robot, genero):
    p, casa, es = _casa(robot)
    p.j.genero = genero
    assert config.POR_DEFECTO["establo_casa"] == "normal"
    menus_juego.lugar(p, casa)
    dinero = p.j.dinero
    elegir(robot, "Construir un establo")
    assert p.j.dinero == dinero - EC.AJ.entero("precio")
    elegir(robot, "Comprar una vaca")
    elegir(robot, "Echar comida")
    _dias(p, 1)
    assert es.litros(casa) == EC.AJ.entero("leche_dia")
    antes = p._total(p.de_sitio(casa, "nevera"))
    robot.app.pila[-1].refrescar(False)
    elegir(robot, "Ordeñar")
    assert p._total(p.de_sitio(casa, "nevera")) == antes + EC.AJ.entero("leche_dia") and es.litros(casa) == 0
    assert any(x["id"] == "leche" for x in p.despensa(casa)) and "Ordeñas a mano" in robot.dicho()
    assert "[" not in robot.dicho()[-800:]
    al_juego(robot)


def test_sin_terreno_no_se_puede_y_se_dice(robot):
    p, casa, es = _casa(robot, establo_ciudad="no")
    casa.d.pop("terreno_animales")
    assert not es.con_terreno(casa)
    menus_juego.lugar(p, casa)
    dinero = p.j.dinero
    elegir(robot, "Construir un establo")
    assert es.establo(casa) is None and p.j.dinero == dinero and "Aquí no hay sitio" in robot.dicho()
    es.construir(casa)
    assert es.establo(casa) is None
    assert all(es.con_terreno(p.lug(i)) for i in EC.AJ.lista("casas_terreno"))


def test_con_cuadra_en_el_plano_cuesta_menos(robot):
    p, _, es = _casa(robot)
    plano = next(x for x in constructor.PLANOS if x["id"] == "granja_establo")
    par = next(x for x in constructor.PARCELAS if x["suelo"] != "rustico" and x["ancho"] >= plano["ancho"] and x["fondo"] >= plano["fondo"])
    hecho = constructor.plano_de_datos(plano, par)
    lid = constructor.lid_de(par["id"])

    class Casa:
        id, tipo, d = lid, "casa", {"constructor": par["id"]}

        def get(self, k, serie=None):
            return self.d.get(k, serie)
    constructor.estado(p)["proyectos"][par["id"]] = {"parcela": par["id"], "hecho": {"edificio": "chale", "plano": hecho}}
    assert es.tiene_cuadra(Casa()) and es.con_terreno(Casa()) and es.precio(Casa()) == EC.AJ.entero("precio_cuadra")


def test_lo_que_no_cabe_en_la_nevera_espera(robot):
    p, casa, es = _casa(robot)
    es.construir(casa)
    es.establo(casa).update(vacas=2, leche=9.0)
    p._meter(p.despensa(casa), p._lote_de(p.producto("huevos"), p.sitio_cabe(casa, "nevera") - 4))
    es.ordenar(casa)
    assert p.sitio_cabe(casa, "nevera") == 0 and es.litros(casa) == 5 and "quedan litros por guardar, 5" in robot.dicho()
    es.ordenar(casa)
    assert es.litros(casa) == 5 and "está llena" in robot.dicho()


def test_con_hambre_dan_menos_y_nadie_se_muere(robot):
    p, casa, es = _casa(robot)
    p.j.deportes.caballo = _caballo(p)
    es.construir(casa)
    es.establo(casa)["vacas"] = 2
    es.traer(casa, p.sis.deportes.caballos()[0])
    _dias(p, 20)
    c = p.j.deportes.caballo
    assert es.vacas(casa) == 2 and es.litros(casa) == 0 and es.establo(casa)["cuidado"] == 0 and c["forma"] == 0
    assert robot.dicho().count("se han quedado sin comida") == 1
    es.echar_comida(casa)
    _dias(p, 1)
    assert 0 < es.establo(casa)["cuidado"] < 100


def test_en_facil_comen_solos_y_con_no_todo_se_queda_quieto(robot):
    p, casa, es = _casa(robot, establo_casa="facil")
    p.j.deportes.caballo = _caballo(p)
    es.construir(casa)
    es.establo(casa)["vacas"] = 1
    es.traer(casa, p.j.deportes.caballo)
    _dias(p, 10)
    assert p.j.deportes.caballo["forma"] == 80 and es.litros(casa) == EC.AJ.entero("leche_max")
    p.cfg["establo_casa"] = "normal"
    _dias(p, 1)
    assert p.j.deportes.caballo["forma"] == 80 - EC.AJ.entero("hambre_forma")       # hambre sí, pero no los diez días de golpe
    p.cfg["establo_casa"] = "no"
    antes, dinero = json.dumps([es.establo(casa), p.j.deportes.caballo["forma"]]), p.j.dinero + p.j.banco
    _dias(p, 10)
    assert json.dumps([es.establo(casa), p.j.deportes.caballo["forma"]]) == antes and p.j.dinero + p.j.banco == dinero
    assert es.opciones_casa(casa) == []
    p.cfg["establo_casa"] = "normal"


def test_el_segundo_caballo_hace_falta_un_establo(robot):
    p, casa, es = _casa(robot)
    dp = p.sis.deportes
    p.j.deportes.equitacion = 3
    assert "Ya tienes caballo" in dp.comprar_caballo()
    assert "hace falta un establo" in dp.comprar_caballo() and len(dp.caballos()) == 1
    hipodromo = p.lug("hipodromo")
    assert not [o for o in dp.opciones_lugar(hipodromo) if "Comprar un caballo" in texto(o)]
    es.construir(casa)
    assert [o for o in dp.opciones_lugar(hipodromo) if "Comprar un caballo" in texto(o)]
    assert "Ya tienes caballo" in dp.comprar_caballo()
    uno, dos = dp.caballos()
    assert uno["n"] != dos["n"] and uno is p.j.deportes.caballo
    assert uno["n"] in dp.comprar_caballo() and len(dp.caballos()) == 2
    coto = [texto(o) for o in dp.opciones_lugar(p.lug("vs_coto"))]
    assert sum("Montar a" in t for t in coto) == 2


def test_en_casa_no_se_paga_cuadra_y_se_monta_y_se_cepilla(robot):
    p, casa, es = _casa(robot)
    p.j.deportes.caballo, p.j.deportes.mas_caballos = _caballo(p), [_caballo(p, "Brisa")]
    es.construir(casa)
    menus_juego.lugar(p, casa)
    elegir(robot, "El establo:")
    elegir(robot, "Traerte aquí a Brisa")
    dinero = p.j.dinero + p.j.banco
    es.establo(casa)["comida"] = 10
    _dias(p, 1)
    assert p.j.dinero + p.j.banco == dinero - 25                 # solo el que sigue en el hipódromo
    brisa = p.sis.deportes.caballos()[1]
    robot.app.pila[-1].refrescar(False)
    elegir(robot, "Brisa. Forma")
    elegir(robot, "Cepillarlo")
    forma = brisa["forma"]
    assert forma == 80 + EC.AJ.entero("cepillar_forma")
    elegir(robot, "Cepillarlo")
    assert brisa["forma"] == forma and "Hoy ya has cepillado" in robot.dicho()
    elegir(robot, "Salir a montar")
    assert brisa["forma"] == min(100, forma + 10)
    elegir(robot, "Llevarlo a la cuadra")
    assert "casa" not in brisa
    al_juego(robot)


def test_la_batida_usa_el_caballo_en_mejor_forma(robot):
    p, _, _ = _casa(robot)
    p.j.deportes.caballo, p.j.deportes.mas_caballos = _caballo(p, forma=10), [_caballo(p, "Brisa", forma=90)]
    assert p.sis.caza_mayor.caballo()["n"] == "Brisa"
    p.j.deportes.mas_caballos = []
    assert p.sis.caza_mayor.caballo() is None


def test_perder_la_casa_o_desmontar_devuelve_los_caballos(robot):
    p, casa, es = _casa(robot)
    p.j.deportes.caballo = _caballo(p)
    es.construir(casa)
    es.traer(casa, p.j.deportes.caballo)
    p.j.propiedades.remove(casa.id)
    _dias(p, 1)
    assert p.j.establo_casa.casas == {} and "casa" not in p.j.deportes.caballo and "vuelve a la cuadra" in robot.dicho()
    p.j.propiedades.append(casa.id)
    es.construir(casa)
    es.establo(casa)["vacas"] = 1
    es.traer(casa, p.j.deportes.caballo)
    dinero, vale = p.j.dinero, es.valor(casa)
    es.desmontar(casa)
    assert vale > 0 and p.j.dinero == dinero + vale and "casa" not in p.j.deportes.caballo


def test_una_partida_de_antes_carga_con_su_caballo_y_la_nueva_guarda_los_dos(robot):
    p, casa, es = _casa(robot)
    p.j.deportes.caballo = _caballo(p)
    vieja = json.loads(json.dumps(p.a_dict()))
    for k in ("dp_mas_caballos", "establos_casas"):
        assert k in vieja["jugador"]
        del vieja["jugador"][k]                                  # como la guardaba la 1.8.10
    robot.app.empezar_partida(vieja)
    p = robot.app.partida
    assert [c["n"] for c in p.sis.deportes.caballos()] == ["Lucero"] and p.j.establo_casa.casas == {}
    casa = p.lugares[casa.id]
    casa.d["terreno_animales"] = True
    es = p.sis.establo_casa
    es.construir(casa)
    p.j.deportes.equitacion = 3
    p.sis.deportes.comprar_caballo("Brisa")
    es.traer(casa, p.sis.deportes.caballos()[1])
    es.establo(casa).update(vacas=2, leche=4.5)
    guardada = json.loads(json.dumps(p.a_dict()))
    assert guardada["jugador"]["dp_caballo"]["n"] == "Lucero"     # donde lo busca también la 1.8.10
    robot.app.empezar_partida(guardada)
    p = robot.app.partida
    assert [(c["n"], c.get("casa")) for c in p.sis.deportes.caballos()] == [("Lucero", None), ("Brisa", casa.id)]
    assert p.j.establo_casa.casas[casa.id]["vacas"] == 2 and p.j.establo_casa.casas[casa.id]["leche"] == 4.5


def test_sin_caballo_ni_establo_no_hay_nada_raro(robot):
    p, _, _ = _casa(robot)
    assert p.sis.deportes.caballos() == [] and "No tienes caballo" in p.sis.deportes.montar()
    _dias(p, 3)
    assert Jugador().deportes.mas_caballos == []


def test_la_opcion_esta_en_el_menu(robot):
    _casa(robot)
    c = cambiar_opcion(robot, "establo_casa", deshacer=False)
    assert c is not None
    robot.app.cfg["establo_casa"] = "normal"
