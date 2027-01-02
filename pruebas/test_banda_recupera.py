"""Tus guardaespaldas y los de tu banda recuperan la salud al dormir y con las horas (banda_heridos.py, issue 349)."""
import pytest

from juego import banda_heridos as BH
from pruebas.ayudas.menus import cambiar_opcion


def _herido(robot, modo, salud=42.0):
    p = robot.nueva_partida()
    p.cfg["banda_recupera"] = modo
    a = p.crear_aliado()
    a.salud_max, a.salud = 140.0, salud
    return p, a


@pytest.mark.parametrize("modo,durmiendo,despierto", [("normal", True, True), ("dormir", True, False), ("no", False, False)])
def test_segun_la_opcion(robot, modo, durmiendo, despierto):
    p, a = _herido(robot, modo)
    p.pasar_horas(1)
    assert (a.salud > 42) is despierto
    a.salud = 42.0
    p.pasar_horas(8, dormir=True)
    assert (a.salud == 140) is durmiendo
    assert ("han descansado" in robot.dicho()) is durmiendo


def test_jugando_suben_despacio_y_sin_pasarse(robot):
    p, a = _herido(robot, "normal")
    p.pasar_necesidades(60)
    assert a.salud == pytest.approx(42 + 140 * BH.AJ("recupera_hora_pct") / 100)
    a.salud = 139.9
    p.pasar_necesidades(60)
    assert a.salud == 140 and "han descansado" not in robot.dicho()


def test_en_el_suelo_no_cuenta_y_sin_vida_realista_tambien_va(robot):
    p, a = _herido(robot, "normal", 0.0)
    a.noqueado = 20.0
    p.pasar_horas(8, dormir=True)
    assert a.salud == 0 and p.sis.heridos.noqueado(a)
    p.cfg["vida_realista"] = False
    a.noqueado, a.salud = 0.0, 42.0
    p.pasar_horas(8, dormir=True)
    assert a.salud == 140


def test_la_opcion(robot):
    p, a = _herido(robot, "normal")
    cambiar_opcion(robot, "banda_recupera")
