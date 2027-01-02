"""El establo en una casa de ciudad, hecho a mano o por una cuadrilla, y las mejoras de cualquier establo (establo_obra.py)."""
import json

import pytest

from juego import config, menus_juego
from juego import establo_casa as EC
from juego import establo_obra as EO
from pruebas.ayudas import al_juego, elegir, partida
from pruebas.ayudas.menus import cambiar_opcion


def _casa(robot, **cfg):
    p = partida(robot, dinero=40000, **cfg)
    casa = p.lugares["casa_abuela"]
    casa.d.pop("terreno_animales", None)
    if casa.id not in p.j.propiedades:
        p.j.propiedades.append(casa.id)
    p.j.x, p.j.y = casa.x, casa.y
    return p, casa, p.sis.establo_casa, p.sis.establo_obra


def _dias(p, n):
    for _ in range(n):
        p.dia += 1
        p.sis.establo_obra._al_dia(p.dia)
        p.sis.establo_casa._al_dia(p.dia)


@pytest.mark.parametrize("genero", ["h", "m"])
def test_con_tus_manos_una_jornada_al_dia(robot, genero):
    p, casa, es, ob = _casa(robot)
    p.j.genero = genero
    assert config.POR_DEFECTO["establo_ciudad"] == "normal" and not es.con_terreno(casa)
    menus_juego.lugar(p, casa)
    dinero = p.j.dinero
    elegir(robot, "Construir un establo detrás de la casa")
    elegir(robot, "Con tus manos")
    assert p.j.dinero == dinero - EO.AJ.entero("manos_precio") and es.establo(casa) is None
    for i in range(EO.AJ.entero("manos_jornadas")):
        assert ob.obra(casa)["quedan"] == EO.AJ.entero("manos_jornadas") - i
        ob.trabajar(casa)
        if ob.obra(casa):
            antes = ob.obra(casa)["quedan"]
            ob.obra(casa)["ultimo"] = p.dia
            ob.trabajar(casa)
            assert ob.obra(casa)["quedan"] == antes and "Por hoy ya has hecho bastante" in robot.dicho()
            p.dia += 1
    assert ob.obra(casa) is None and es.establo(casa)["calidad"] == "bueno" and "última teja" in robot.dicho()
    assert es.max_caballos() == EC.AJ.entero("caballos_max") and "[" not in robot.dicho()[-800:]
    al_juego(robot)


def test_se_trabaja_y_se_deja_desde_el_menu(robot):
    p, casa, es, ob = _casa(robot)
    ob.empezar(casa, "manos")
    menus_juego.lugar(p, casa)
    elegir(robot, "El establo, en obras")
    elegir(robot, "Trabajar una jornada")
    assert ob.obra(casa)["quedan"] == EO.AJ.entero("manos_jornadas") - 1
    dinero, vale = p.j.dinero, ob.valor_obra(casa)
    elegir(robot, "Dejar la obra")
    elegir(robot, "Sí, dejarla")
    assert vale > 0 and p.j.dinero == dinero + vale and ob.obra(casa) is None and es.establo(casa) is None
    al_juego(robot)


@pytest.mark.parametrize("calidad", EO.CALIDADES)
def test_la_cuadrilla_tarda_sus_dias_segun_la_calidad(robot, calidad):
    p, casa, es, ob = _casa(robot)
    dinero, dias = p.j.dinero, EO.AJ.entero(calidad + "_dias")
    ob.empezar(casa, calidad)
    assert p.j.dinero == dinero - EO.AJ.entero(calidad + "_precio")
    ob.empezar(casa, calidad)
    assert p.j.dinero == dinero - EO.AJ.entero(calidad + "_precio")          # no se paga dos veces
    _dias(p, dias - 1)
    assert es.establo(casa) is None
    _dias(p, 1)
    assert es.establo(casa)["calidad"] == calidad and "La cuadrilla ha terminado" in robot.dicho()
    assert ob.tiene(casa, "bebedero") == ob.tiene(casa, "ventanas") == (calidad == "mejor")


def test_sin_dinero_no_empieza(robot):
    p, casa, _, ob = _casa(robot)
    p.j.dinero = p.j.banco = 0
    ob.empezar(casa, "mejor")
    assert ob.obra(casa) is None


def test_cuanto_mejor_menos_se_resienten(robot):
    p, casa, es, ob = _casa(robot)
    quedan = []
    for calidad in EO.CALIDADES:
        p.j.establo_casa.casas.clear()
        ob.empezar(casa, calidad)
        _dias(p, EO.AJ.entero(calidad + "_dias"))
        es.establo(casa).update(vacas=1, comida=0, cuidado=100.0)
        _dias(p, 1)
        quedan.append(es.establo(casa)["cuidado"])
    assert quedan == sorted(quedan) and quedan[0] < quedan[1] < quedan[2]
    assert quedan[0] == 100 - EC.AJ("descuido")                               # como un establo de antes


def test_las_mejoras_valen_en_un_establo_de_antes(robot):
    p, casa, es, ob = _casa(robot)
    p.j.establo_casa.casas[casa.id] = {"vacas": 2, "leche": 0.0, "comida": 10, "cuidado": 50.0, "costo": 2500}      # como lo guardaba la 1.8.11
    menus_juego.lugar(p, casa)
    elegir(robot, "El establo:")
    elegir(robot, "Mejorar el establo")
    for texto in ("Bebedero", "Ordeñadora", "Ventanas", "Pasto"):
        elegir(robot, texto)
    dinero = p.j.dinero
    elegir(robot, "Pasto: ya está")
    assert p.j.dinero == dinero and set(es.establo(casa)["mejoras"]) == set(EO.MEJORAS)
    assert es.establo(casa)["costo"] == 2500 + sum(EO.AJ.entero(k + "_precio") for k in EO.MEJORAS)
    _dias(p, 1)
    e = es.establo(casa)
    assert e["comida"] == 9                                                   # una come del pasto
    assert e["cuidado"] == 50 + EC.AJ("mejora") + EO.AJ("bebedero_mejora")
    assert e["leche"] == round(2 * (EC.AJ("leche_dia") + EO.AJ("ordenadora_leche")) * e["cuidado"] / 100, 2)
    assert ob.horas_ordenar(casa, EC.AJ("ordenar_horas")) == EO.AJ("ordenadora_horas")
    al_juego(robot)


def test_con_pasto_una_sola_vaca_no_gasta_comida(robot):
    p, casa, es, _ = _casa(robot)
    p.j.establo_casa.casas[casa.id] = {"vacas": 1, "leche": 0.0, "comida": 0, "cuidado": 100.0, "costo": 0, "mejoras": ["pasto"]}
    _dias(p, 1)
    assert es.establo(casa)["cuidado"] == 100 and es.litros(casa) == EC.AJ.entero("leche_dia") and "sin comida" not in robot.dicho()


def test_en_facil_la_cuadrilla_acaba_al_momento(robot):
    p, casa, es, ob = _casa(robot, establo_ciudad="facil")
    ob.empezar(casa, "sencillo")
    assert es.establo(casa) is not None and ob.obra(casa) is None
    p.j.establo_casa.casas.clear()
    ob.empezar(casa, "manos")
    ob.trabajar(casa)
    assert es.establo(casa) is not None


def test_con_no_la_obra_espera_y_en_el_atico_no_cabe(robot):
    p, casa, es, ob = _casa(robot)
    ob.empezar(casa, "sencillo")
    p.cfg["establo_ciudad"] = "no"
    _dias(p, 10)
    assert ob.obra(casa)["quedan"] == EO.AJ.entero("sencillo_dias") and ob.opciones_casa(casa) == []
    p.cfg["establo_ciudad"] = "normal"
    p.cfg["establo_casa"] = "no"
    assert not ob.activa()
    p.cfg["establo_casa"] = "normal"
    assert ob.activa() and not ob.se_puede(p.lugares["atico"])
    p.j.propiedades.remove(casa.id)
    _dias(p, 1)
    assert p.j.establo_casa.obras == {} and es.establo(casa) is None


def test_guarda_y_carga_la_obra_y_una_partida_de_antes(robot):
    p, casa, _, ob = _casa(robot)
    ob.empezar(casa, "mejor")
    guardada = json.loads(json.dumps(p.a_dict()))
    robot.app.empezar_partida(json.loads(json.dumps(guardada)))
    p = robot.app.partida
    assert p.j.establo_casa.obras[casa.id]["como"] == "mejor"
    del guardada["jugador"]["establos_obras"]
    robot.app.empezar_partida(guardada)
    assert robot.app.partida.j.establo_casa.obras == {}


def test_la_opcion_esta_en_el_menu(robot):
    _casa(robot)
    assert cambiar_opcion(robot, "establo_ciudad", deshacer=False) is not None
    robot.app.cfg["establo_ciudad"] = "normal"
