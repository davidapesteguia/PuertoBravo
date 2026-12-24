"""1.8.9, avisos del foro 1510 y 1511 y de una jugadora: la voz de Windows por la misma salida que el juego, el barco que se
iba con el motor apagado, quien te lleva y los semáforos, la edad el día del cumpleaños y el ruido entre inquilinos."""
import math

import pytest

from juego import inquilinos_trato as T
from juego import piloto_vehiculos as PV
from juego import sapi
from juego import voz as V
from juego.entidades import Vehiculo


# ------------------------------------------------------------------ la voz de Windows
class _Salida:
    def __init__(self, nombre):
        self.nombre = nombre

    def GetDescription(self):
        return self.nombre


class _Lista(list):
    @property
    def Count(self):
        return len(self)

    def Item(self, i):
        return self[i]


class _Objeto:
    """El objeto de voz de Windows, de mentira: con sus salidas conectadas y la que tiene puesta."""

    def __init__(self, *nombres):
        self.salidas = _Lista(_Salida(n) for n in nombres)
        self.AudioOutput = self.salidas[0]
        self.miradas = 0

    def GetAudioOutputs(self):
        self.miradas += 1
        return self.salidas


ALTAVOCES, CASCOS = "Altavoces (Realtek High Definition Audio)", "Auriculares (HyperX Cloud Alpha Wireless)"


@pytest.fixture
def voz_windows(monkeypatch):
    """Una voz de Windows de verdad por dentro, con el objeto de Windows de mentira (no suena nada)."""
    pytest.importorskip("accessible_output2.outputs.sapi5")

    def nueva():
        v = sapi.clase().__new__(sapi.clase())
        v.object = _Objeto(ALTAVOCES, CASCOS)
        return v
    monkeypatch.setattr(sapi, "nueva", nueva)
    monkeypatch.setattr(V.Voz, "ajustar_sapi", lambda self, *a: None)
    return nueva


def test_con_la_voz_de_windows_el_juego_habla(voz_windows):
    """El nombre del parámetro tapaba el módulo y, con la voz de Windows en lugar del lector, el juego se quedaba mudo."""
    v = V.Voz(True)
    assert v.salida is not None and v.sapi is True


@pytest.mark.parametrize("nombre", [CASCOS, "OpenAL Soft on " + CASCOS, CASCOS[:31]])
def test_la_voz_de_windows_va_por_donde_suena_el_juego(voz_windows, nombre):
    v = V.Voz(True)
    donde = [nombre]
    v.por_donde = lambda: donde[0]
    v.paso()
    assert v.salida.object.AudioOutput.nombre == CASCOS
    donde[0] = ALTAVOCES                                         # se quitan los cascos: el juego vuelve a los altavoces, y ella también
    v.paso()
    assert v.salida.object.AudioOutput.nombre == ALTAVOCES
    for _ in range(50):
        v.paso()
    assert v.salida.object.miradas == 2                          # no pregunta a Windows en cada fotograma


def test_la_voz_del_gps_va_por_los_cascos_desde_la_primera_frase(voz_windows):
    c = V.CanalVoz("gps")
    c.por_donde = lambda: CASCOS
    assert c.abrir().object.AudioOutput.nombre == CASCOS


def test_una_salida_que_aun_no_esta_se_vuelve_a_intentar(voz_windows):
    v = voz_windows()
    nueva = "Altavoz (Bluetooth)"
    assert not v.llevar_a(nueva, ahora=0.0) and v.object.AudioOutput.nombre == ALTAVOCES
    v.object.salidas.append(_Salida(nueva))
    assert not v.llevar_a(nueva, ahora=0.5)                      # no insiste en cada fotograma
    assert v.llevar_a(nueva, ahora=3.0) and v.object.AudioOutput.nombre == nueva


def test_el_juego_dice_a_la_voz_por_donde_suena(robot):
    robot.app.mez.nombre_salida = CASCOS
    assert robot.app.voz.por_donde() == CASCOS


# ------------------------------------------------------------------ el barco
class _MarAbierto:
    """Todo agua: para probar solo si el piloto mueve el barco."""
    id, tipo = "mar", "mar"

    def transitable(self, x, y):
        return True


@pytest.mark.parametrize("que", ["motor_apagado", "ancla"])
@pytest.mark.parametrize("ident", ["lancha", "moto_agua"])
def test_el_barco_no_se_va_con_el_motor_apagado_ni_con_el_ancla(robot, monkeypatch, que, ident):
    p = robot.nueva_partida()
    modelo = next(m for m in p.datos["vehiculos"] if m["id"] == ident) if isinstance(p.datos["vehiculos"], list) else p.datos["vehiculos"][ident]
    v = Vehiculo(modelo, 100.0, 100.0, 0)
    p.cfg["piloto_gps"] = True
    monkeypatch.setattr(p, "mundo", _MarAbierto())
    monkeypatch.setattr(p, "gastar_combustible", lambda v, dt: True)
    p.gps = {"dest": (100.0, 400.0), "nombre": "el faro"}
    ruta = lambda mundo, a, b, margen=0: [b]                     # noqa: E731
    setattr(v, que, True)
    robot.app.voz.registro.clear()
    for _ in range(200):
        PV.paso(p, v, 0.05, (), ruta)
    assert (v.x, v.y) == (100.0, 100.0) and v.vel == 0.0
    dicho = [t for t in robot.app.voz.registro if "El piloto espera" in t]
    assert len(dicho) == 1 and ("motor" in dicho[0] if que == "motor_apagado" else "ancla" in dicho[0])
    setattr(v, que, False)                                       # arranca o leva el ancla: sigue solo
    for _ in range(200):
        PV.paso(p, v, 0.05, (), ruta)
    assert math.hypot(v.x - 100.0, v.y - 100.0) > 10


# ------------------------------------------------------------------ quien te lleva
def test_quien_te_lleva_no_copia_tu_modo_del_piloto(robot, monkeypatch):
    p = robot.nueva_partida()
    p.cfg["piloto_estilo"] = "mucha_prisa"
    assert p.piloto_ritmo()[1] is True                           # conduces tú: tu modo manda
    p.chofer = {"nombre": "Noa, tu pareja", "estado": "contigo", "veh": None}
    monkeypatch.setattr(p, "chofer_conduce", lambda: True)
    assert p.estilo_piloto() == "normal" and p.piloto_ritmo()[:2] == (False, False)
    import pygame
    esperado = [("prisa", False), ("mucha_prisa", True), ("normal", False)]
    for estilo, salta in esperado:                               # Mayúsculas Y: se lo pides
        assert p.chofer_tecla(pygame.K_y, True)
        assert p.estilo_piloto() == estilo and p.piloto_ritmo()[1] is salta and "Noa" in p.app.voz.registro[-1]
    assert p.cfg["piloto_estilo"] == "mucha_prisa"               # lo tuyo no se toca


# ------------------------------------------------------------------ la edad
def test_cumple_un_anio_el_dia_de_su_cumpleanos(robot):
    p = robot.nueva_partida()
    p.cfg["envejecer"] = "despacio"
    pers = next(x for x in p.dato_adulto("personas") if x.get("edad"))
    p.j.relaciones[pers["id"]] = {"afinidad": 80, "estado": "pareja", "n": 1}
    p.j.pareja = pers["id"]
    antes = p.vs_edad_de(pers)
    p.vs_ficha("s:" + pers["id"], pers)["cumple"] = p.dia + 3
    edades = []
    for _ in range(61 + 3):                                      # dos cumpleaños: el año de los cumpleaños tiene 60 días
        p.dia += 1
        p.dia_vida_sigue()
        edades.append(p.vs_edad_de(pers) - antes)
    assert edades[1] == 0 and edades[2] == 1                     # la víspera, los de antes; ese día, uno más
    assert max(b - a for a, b in zip(edades, edades[1:])) == 1 and edades == sorted(edades)
    assert edades[-1] == 2
    p.cfg["envejecer"] = "no"                                    # sin envejecer, nadie cumple
    p.vs_ficha("s:" + pers["id"])["cumple"] = p.dia + 1
    quieta = p.vs_edad_de(pers)
    p.dia += 1
    p.dia_vida_sigue()
    assert p.vs_edad_de(pers) == quieta


# ------------------------------------------------------------------ los inquilinos
def test_solo_se_quejan_del_ruido_los_que_viven_cerca(robot, monkeypatch):
    p = robot.nueva_partida()
    casas = [x for x in p.lugares.values() if x.tipo == "casa"]
    centro, cerca = p.lug("piso_centro"), p.lug("of_piso")
    lejos = max((x for x in casas if x.mapa == centro.mapa), key=lambda x: math.hypot(x.x - centro.x, x.y - centro.y))
    fuera = next(x for x in casas if x.mapa != centro.mapa)
    assert T.se_oyen(p, "piso_centro", cerca.id)
    assert not T.se_oyen(p, "piso_centro", lejos.id) and not T.se_oyen(p, "piso_centro", fuera.id)
    monkeypatch.setitem(T.AJ.n, "vecinos_metros", 0)
    assert T.se_oyen(p, "piso_centro", lejos.id)                 # con cero, como antes
