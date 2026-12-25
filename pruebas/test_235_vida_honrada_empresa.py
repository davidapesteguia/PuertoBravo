"""La vida honrada con más recorrido, jugada como una persona: llegando a los sitios, pulsando Intro y eligiendo en los
menús y en el móvil.

- La Oficina de Empleo manda gente a tus negocios (plantilla_oficina.py): no es perfecta, y decides tú.
- Licitaciones y contratos grandes (licitaciones.py): ganar limpio, jugar sucio y perder la empresa, y los plazos.
- Lo que se oye de taxista o de repartidor (charla_pasajeros.py), y los datos en el casino y en la comisaría.
- Tu puesto en el mercado (puesto_mercado.py): el pescadero, el banco de alimentos y un equipo de jóvenes del barrio.
Con las opciones apagadas, nada de esto sale."""
import json
import os
import random

import pygame
import pytest

from juego import config, licitaciones as LI, menus_movil, opciones_dep, plantilla_oficina as PO, puesto_mercado as PM, rutas
from juego import charla_pasajeros as CP, negocios_vida as NV, vida_honrada as VH
from juego.entidades import Jugador
from juego.i18n import tr
from juego.menus import Menu
from ayudas import partida, elegir, texto, al_juego, camino_corto
from ayudas.menus import opciones_del_menu, secciones_del_menu, cambiar_opcion

OPCIONES = ("plantilla_oficina", "licitaciones", "charla_pasajeros", "puesto_mercado")
NEGOCIO = "lavanderia"


def _p(robot, dinero=5000, **kw):
    p = partida(robot, dinero=dinero, **kw)
    camino_corto(robot.app)
    p.j.salud = p.j.salud_max
    NV.AJ.n["falta_pct"] = 0                                  # sin faltas al azar de la plantilla de siempre
    return p


def _negocio(p, nivel=1, rep=50.0):
    l = p.lug(NEGOCIO)
    if l.id not in p.j.propiedades:
        p.j.propiedades.append(l.id)
    e = p.hon_emp(l)
    e["nivel"], e["rep"] = nivel, rep
    return l


def _cima(robot):
    m = robot.app.pila[-1]
    assert isinstance(m, Menu), robot.dicho()[-300:]
    return m


def _entrar(robot, p, lid):
    """Va andando hasta el sitio y pulsa Intro. Devuelve su menú."""
    al_juego(robot)
    l = p.lug(lid)
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    x, y, _ = p.mundo.plaza_junto_a(l)
    p.j.x, p.j.y = x, y
    robot.tecla(pygame.K_RETURN)
    robot.frames(2)
    m = _cima(robot)
    assert l.nombre in str(m.titulo() if callable(m.titulo) else m.titulo), (m.titulo, robot.dicho()[-300:])
    return m


def _textos(robot):
    return [texto(o) for o in _cima(robot).opciones]


def _hay(robot, trozo):
    return any(trozo in t for t in _textos(robot))


def _medianoche(p):
    p.dia_nuevo(p.dia + 1)


def _todo(robot):
    """Todo lo que ha dicho la voz en la prueba (robot.dicho() da solo lo último, y a medianoche se dicen muchas cosas)."""
    return " | ".join(robot.app.voz.registro)


# ====================================================================== las opciones y los datos
def test_cada_opcion_con_su_ayuda_en_vida_y_en_la_foto(robot):
    assert config.POR_DEFECTO["plantilla_oficina"] == "normal" and config.OPCIONES["plantilla_oficina"] == ["normal", "suave", "dura", "no"]
    assert config.POR_DEFECTO["licitaciones"] == "normal" and config.OPCIONES["licitaciones"] == ["normal", "limpias", "duras", "no"]
    assert config.POR_DEFECTO["charla_pasajeros"] == "normal" and config.OPCIONES["charla_pasajeros"] == ["normal", "pocas", "muchas", "no"]
    assert config.POR_DEFECTO["puesto_mercado"] is True
    robot.nueva_partida()
    ops = opciones_del_menu(robot)
    secciones = secciones_del_menu(robot)
    for k in OPCIONES:
        assert k in opciones_dep.FOTO, k
        assert ops[k].ayuda and len(ops[k].ayuda) > 200, k
        seccion = next(t for t, claves in secciones if k in claves)
        assert seccion.startswith(tr("Vida, reputación y consecuencias")), (k, seccion)
    r = cambiar_opcion(robot, "plantilla_oficina", deshacer=False)
    assert r.antes == "normal" and r.despues == "suave"
    r = cambiar_opcion(robot, "licitaciones", deshacer=True)
    assert r.antes == "normal" and r.despues == "limpias"


def test_los_datos_traen_los_numeros_las_frases_y_todo_lo_que_se_nombra():
    with open(os.path.join(rutas.DATOS, "vida_honrada.json"), encoding="utf-8") as f:
        d = json.load(f)
    for seccion, aj in (("ajuste_plantilla_oficina", PO.AJ), ("ajuste_licitaciones", LI.AJ), ("ajuste_charla_pasajeros", CP.AJ), ("ajuste_puesto_mercado", PM.AJ)):
        assert set(d[seccion][0]) == set(aj._n) | set(aj._l) | {"id"}, seccion
    rasgos = {r["id"]: r for r in d["rasgos_empleado"]}
    assert {"trabajador", "impuntual", "sisa", "novato", "normal"} <= set(rasgos)
    for r in rasgos.values():
        assert set(r["decisiones"]) <= set(PO.DECISIONES), r["id"]
        assert not r["corrige_a"] or r["corrige_a"] in rasgos, r["id"]
        assert r["pistas"], r["id"]
    pistas = {x["id"]: x for x in d["pistas_pasajeros"]}
    assert {x["uso"] for x in pistas.values()} == set(CP.USOS)
    for c in d["charlas_pasajeros"]:
        assert not c["pista"] or c["pista"] in pistas, c["id"]
    assert any(c["pista"].startswith("casino") for c in d["charlas_pasajeros"] if "taxi" in c["trabajos"])
    assert any("reparto" in c["trabajos"] for c in d["charlas_pasajeros"])
    assert {r["estilo"] for r in d["empresas_rivales"]} >= {"limpia", "precios", "soborno", "trampa"}
    from juego import mundo
    ids = {str(l.get("id")) for l in mundo.cargar_datos()["ciudad"].get("lugares", [])}
    assert "mercado_pb" in ids and "mercado_pb" in d["ajuste_puesto_mercado"][0]["mercados"]
    from editor import esquema
    for seccion in mundo.SECCIONES_VIDA_HONRADA:
        assert any(s[0] == seccion for s in esquema.SECCIONES), seccion


def test_los_estados_se_guardan_y_se_leen():
    j = Jugador()
    j.plantilla_oficina.registrados = ["x"]
    j.licitaciones.ganadas = 3
    j.charla_pasajeros.pistas = [{"id": "casino_bote", "hasta": 9}]
    j.puesto_mercado.puesto = "mercado_pb"
    otro = Jugador()
    otro.de_dict(j.a_dict())
    assert otro.plantilla_oficina.registrados == ["x"] and otro.licitaciones.ganadas == 3
    assert otro.charla_pasajeros.pistas[0]["id"] == "casino_bote" and otro.puesto_mercado.puesto == "mercado_pb"


# ====================================================================== la Oficina de Empleo
def test_la_oficina_manda_gente_y_el_que_llega_tarde_acaba_en_tus_manos(robot, datos_de_serie):
    p = _p(robot)
    l = _negocio(p, nivel=2)
    _entrar(robot, p, "empleo_pb")
    elegir(robot, "La bolsa de empleo para tus negocios")
    elegir(robot, f"{l.nombre}: no está en la bolsa")
    assert p.sis.plantilla_oficina.registrado(l) and "bolsa" in robot.dicho()
    _cima(robot).refrescar(False)
    elegir(robot, f"Ver quién te manda la oficina para {l.nombre}")
    cands = p.j.plantilla_oficina.candidatos[l.id]
    assert len(cands) == PO.AJ.entero("candidatos")
    c = cands[0]
    c["rasgo"] = "impuntual"
    elegir(robot, c["n"])
    elegir(robot, f"Contratar a {c['n']} de plantilla")
    assert p.hon_emp(l)["emp"] == 1
    x = p.sis.plantilla_oficina.gente(l)[0]
    assert x["n"] == c["n"] and x["rasgo"] == "impuntual" and not x["conocido"]
    assert "aún no sabes" in p.sis.plantilla_oficina.describir(x)
    # tres mañanas llegando tarde: se nota en la caja y te toca decidir
    VH.ficha("rasgos", "impuntual")["incidencia_pct"] = 100
    for _ in range(3):
        _medianoche(p)
        assert p.sis.plantilla_oficina.factor(l) < 1.0
    f_mio = p.sis.plantilla_oficina.factor(l)
    f1 = p.sis.negocios.factor(l)
    p.j.plantilla_oficina.hoy[l.id] = 1.0
    assert abs(f1 - p.sis.negocios.factor(l) * f_mio) < 1e-9       # entra en lo que da el negocio a medianoche
    p.j.plantilla_oficina.hoy[l.id] = f_mio
    assert x["conocido"] and "llega tarde" in _todo(robot) and "Te toca decidir" in _todo(robot)
    # en el negocio: formarle, y aprende
    VH.ficha("rasgos", "impuntual")["formar_pct"] = 100
    _entrar(robot, p, NEGOCIO)
    elegir(robot, "Tu gente de la Oficina de Empleo: 1 por decidir")
    elegir(robot, "Por decidir")
    assert _hay(robot, "Despedir a") and _hay(robot, "Dar otra oportunidad") and _hay(robot, "Formar a")
    assert all(o.ayuda for o in _cima(robot).opciones)
    dinero = p.j.dinero
    elegir(robot, f"Formar a {x['n']}")
    assert x["rasgo"] == "normal" and p.j.dinero == dinero - int(VH.ficha("rasgos", "impuntual")["formar_precio"])
    assert "Ha aprendido" in robot.dicho() and not p.sis.plantilla_oficina.asuntos()


def test_quien_se_lleva_genero_no_se_sabe_al_principio_y_despedir_le_saca_de_la_plantilla(robot, datos_de_serie):
    p = _p(robot)
    l = _negocio(p, nivel=2)
    po = p.sis.plantilla_oficina
    po.alta(l)
    for c, rasgo in zip(po.candidatos(l)[:2], ("sisa", "trabajador")):
        c["rasgo"] = rasgo
    otro = po.candidatos(l)[1]
    _entrar(robot, p, "empleo_pb")
    elegir(robot, "La bolsa de empleo")
    elegir(robot, f"Ver quién te manda la oficina para {l.nombre}")
    sisa = po.candidatos(l)[0]
    elegir(robot, sisa["n"])
    elegir(robot, "Contratar a")
    elegir(robot, otro["n"])
    elegir(robot, "Contratar a")
    assert p.hon_emp(l)["emp"] == 2
    VH.ficha("rasgos", "sisa")["incidencia_pct"] = 100
    VH.ficha("rasgos", "trabajador")["incidencia_pct"] = 0
    x = next(y for y in po.gente(l) if y["n"] == sisa["n"] and y["rasgo"] == "sisa")
    for k in range(4):
        _medianoche(p)
        if k < 3:
            assert not po.asuntos() and not x["conocido"]       # falta género, pero no se sabe quién
    assert "inventario" in _todo(robot) or "faltan unos euros" in _todo(robot)
    assert len(po.asuntos()) == 1 and x["conocido"] and "se lleva el género" in _todo(robot)
    menus_movil.movil(p)
    elegir(robot, "Vida honrada")
    elegir(robot, "Tu gente de la Oficina de Empleo: 1 por decidir")
    elegir(robot, "Por decidir")
    elegir(robot, f"Despedir a {sisa['n']}")
    assert p.hon_emp(l)["emp"] == 1
    assert [x["n"] for x in po.gente(l)] == [otro["n"]]
    assert "Despides a " + sisa["n"] in robot.dicho()


def test_un_turno_suelto_cubre_la_falta_y_se_nota_en_la_caja(robot, datos_de_serie):
    p = _p(robot)
    l = _negocio(p, nivel=2)
    po = p.sis.plantilla_oficina
    po.alta(l)
    c = po.candidatos(l)[0]
    c["rasgo"] = "normal"                                        # sin incidencias al azar
    p.j.negocios_vida.faltan[l.id] = 1
    _entrar(robot, p, "empleo_pb")
    elegir(robot, "La bolsa de empleo")
    elegir(robot, f"Ver quién te manda la oficina para {l.nombre}")
    elegir(robot, c["n"])
    dinero = p.j.dinero
    elegir(robot, "Que cubra un turno hoy")
    assert p.j.dinero == dinero - po.jornal(l)
    assert p.j.negocios_vida.faltan[l.id] == 0 and po.factor(l) > 1.0
    assert "cubre hoy un turno" in robot.dicho()
    assert p.hon_emp(l)["emp"] == 0                               # no entra en la plantilla
    _medianoche(p)
    assert "salió redondo" in _todo(robot)


# ====================================================================== las licitaciones
def _empresa(robot, p):
    l = _negocio(p, nivel=3, rep=90.0)
    p.j.ciudadania = 80.0
    LI.AJ.n["anuncio_pct"] = 0
    for r in VH.tabla("rivales"):
        r["fuerza_min"], r["fuerza_max"] = 0, 1
    p.sis.licitaciones.anunciar(random.Random(3))
    for r in p.j.licitaciones.abierta["rivales"]:
        r["trampa"] = False
    return l


def _ofertar(robot, p, precio="Precio normal", juego="Jugar limpio"):
    menus_movil.movil(p)
    elegir(robot, "Vida honrada")
    elegir(robot, "Licitaciones: A concurso")
    elegir(robot, "Presentar la oferta")
    elegir(robot, precio)
    elegir(robot, juego)


def test_ganar_limpio_y_cumplir_las_entregas_a_tiempo(robot, datos_de_serie):
    p = _p(robot)
    l = _empresa(robot, p)
    c = p.sis.licitaciones.concurso()
    assert "Sale a concurso" in robot.dicho()
    _ofertar(robot, p)
    assert [o["juego"] for o in p.j.licitaciones.abierta["ofertas"]] == ["limpio"] and "sobre queda sellado" in robot.dicho()
    al_juego(robot)
    while p.j.licitaciones.abierta:
        _medianoche(p)
    ct = p.j.licitaciones.contrato
    assert ct and ct["lid"] == l.id and "es tuyo" in _todo(robot)
    dinero = p.j.dinero
    for k in range(ct["entregas"]):
        p.reloj = 9 * 60                                          # por la mañana: la entrega no cruza la medianoche
        _entrar(robot, p, NEGOCIO)
        elegir(robot, "Licitaciones:")
        elegir(robot, "Hacer tú la entrega de hoy")
        if k < ct["entregas"] - 1:
            assert p.j.licitaciones.contrato["hechas"] == k + 1
            al_juego(robot)
            _medianoche(p)
    assert not p.j.licitaciones.contrato and p.j.licitaciones.ganadas == 1
    assert "Contrato cumplido" in _todo(robot) and f"Cobras {c['valor']} euros" in _todo(robot)
    assert p.j.dinero > dinero


def test_jugar_sucio_y_que_te_pillen_cuesta_la_empresa(robot, datos_de_serie):
    p = _p(robot, dinero=50000)
    l = _empresa(robot, p)
    LI.AJ.n["soborno_pillado_pct"] = 100
    _ofertar(robot, p, juego="Sobornar a quien decide")
    al_juego(robot)
    while p.j.licitaciones.abierta:
        _medianoche(p)
    assert l.id not in p.j.propiedades and l.id not in p.j.empresa
    assert p.j.licitaciones.inhabilitado > p.dia and "te quedas sin la empresa" in _todo(robot)
    assert p.sis.licitaciones.motivo()


def test_un_dato_del_taxi_destapa_al_rival_que_soborna(robot, datos_de_serie):
    p = _p(robot)
    _empresa(robot, p)
    a = p.j.licitaciones.abierta
    a["rivales"][0]["trampa"] = True
    p.sis.charla_pasajeros.dar_pista("licitacion_soborno")
    menus_movil.movil(p)
    elegir(robot, "Vida honrada")
    elegir(robot, "Licitaciones: A concurso")
    elegir(robot, "Usar lo que oíste")
    assert a["denunciado"] == a["rivales"][0]["id"] and "queda fuera" in robot.dicho()
    assert not p.sis.charla_pasajeros.pistas("licitacion")


def test_si_se_pasa_el_plazo_rompen_el_contrato(robot, datos_de_serie):
    p = _p(robot)
    l = _empresa(robot, p)
    _ofertar(robot, p)
    al_juego(robot)
    while p.j.licitaciones.abierta:
        _medianoche(p)
    ct = dict(p.j.licitaciones.contrato)
    rep = p.hon_emp(l)["rep"]
    while p.j.licitaciones.contrato:
        _medianoche(p)
    assert p.dia > ct["fin"] and p.j.licitaciones.perdidas == 1 and p.hon_emp(l)["rep"] < rep
    assert "Rompen el contrato" in _todo(robot)


OTRO = "bar_puerto"


def _textos(robot):
    return [str(o.texto() if callable(o.texto) else o.texto) for o in _cima(robot).opciones]


def _dos_empresas(robot, p):
    l = _empresa(robot, p)
    otro = p.lug(OTRO)
    p.j.propiedades.append(otro.id)
    e = p.hon_emp(otro)
    e["nivel"], e["rep"] = 2, 70.0
    return l, otro


def test_con_dos_negocios_eliges_cual_se_presenta_y_el_segundo_solo_sobornando(robot, datos_de_serie):
    p = _p(robot, dinero=50000)
    l, otro = _dos_empresas(robot, p)
    menus_movil.movil(p)
    elegir(robot, "Vida honrada")
    elegir(robot, "Licitaciones: A concurso")
    elegir(robot, "Presentar la oferta")
    assert _cima(robot).titulo.startswith("Con qué negocio")
    elegir(robot, otro.nombre)                                    # no el más asentado: el que eliges tú
    elegir(robot, "Precio normal")
    elegir(robot, "Jugar limpio")
    assert [o["lid"] for o in p.j.licitaciones.abierta["ofertas"]] == [otro.id]
    elegir(robot, "Presentar otro negocio: candidatura 2 de 3")   # queda uno: ni se pregunta cuál
    elegir(robot, "Precio normal")
    ops = _textos(robot)
    assert not any(t.startswith(("Jugar limpio", "Conseguir las ofertas")) for t in ops) and any(t.startswith("Sobornar") for t in ops)
    elegir(robot, "Sobornar a quien decide")
    assert [(o["lid"], o["juego"]) for o in p.j.licitaciones.abierta["ofertas"]] == [(otro.id, "limpio"), (l.id, "soborno")]
    assert "Presentar otro negocio" not in " ".join(_textos(robot))       # no te quedan negocios asentados


def test_si_pillan_un_soborno_caen_todas_las_candidaturas(robot, datos_de_serie):
    p = _p(robot, dinero=50000)
    l, otro = _dos_empresas(robot, p)
    LI.AJ.n["soborno_pillado_pct"] = 100
    lic = p.sis.licitaciones
    lic.presentar(otro, "normal", "limpio")
    lic.presentar(l, "normal", "soborno")
    assert lic.presentar(l, "normal", "soborno") is None                  # cada negocio, una vez
    dinero = p.j.dinero + p.j.banco
    multa = int(VH.num(lic.concurso(), "valor") * LI.AJ("multa_pct") / 100.0)
    lic.resolver(random.Random(1))
    assert l.id not in p.j.propiedades and otro.id in p.j.propiedades     # el sobornado se pierde; el limpio, no
    assert p.j.dinero + p.j.banco == dinero - 2 * multa                   # una multa por candidatura
    assert lic.precintado(otro) and p.ingreso_negocio(otro) == 0 and otro not in lic.empresas()
    assert "va en el mismo saco" in _todo(robot)
    _entrar(robot, p, OTRO)
    assert any(t.startswith("Precintado hasta el día") for t in _textos(robot))
    al_juego(robot)
    for _ in range(LI.AJ.entero("precinto_dias")):
        _medianoche(p)
    assert not lic.precintado(otro) and p.ingreso_negocio(otro) > 0


def test_el_tope_de_candidaturas_sale_de_los_datos(robot, datos_de_serie):
    p = _p(robot, dinero=50000)
    l, otro = _dos_empresas(robot, p)
    LI.AJ.n["max_candidaturas"] = 1
    lic = p.sis.licitaciones
    lic.presentar(l, "normal", "soborno")
    assert not lic.puede_otra() and lic.presentar(otro, "normal", "soborno") is None
    assert len(lic.ofertas()) == 1


def test_una_partida_de_antes_con_una_sola_oferta_se_sigue_resolviendo(robot, datos_de_serie):
    p = _p(robot)
    l = _empresa(robot, p)
    a = p.j.licitaciones.abierta
    a.pop("ofertas")
    a["oferta"] = {"lid": l.id, "precio": "normal", "juego": "limpio"}
    assert [o["lid"] for o in p.sis.licitaciones.ofertas()] == [l.id] and not p.sis.licitaciones.puede_otra()
    al_juego(robot)
    while p.j.licitaciones.abierta:
        _medianoche(p)
    assert p.j.licitaciones.contrato["lid"] == l.id


# ====================================================================== lo que se oye trabajando
def _taxi_en_marcha(p):
    """El cliente acaba de subir al taxi (trabajos.py, fase «llevar») y va al sitio más lejano de la ciudad."""
    x, y = p.pos()
    lejos = max(p.mundo.lugares.values(), key=lambda l: (l.x - x) ** 2 + (l.y - y) ** 2)
    p.trabajo = {"tipo": "taxi", "hechas": 0, "ganado": 0, "limite": None, "fase": "llevar", "lugar": lejos, "dist": 300, "texto": ""}


def test_los_pasajeros_hablan_y_el_dato_del_casino_se_juega_en_el_casino(robot, datos_de_serie):
    p = _p(robot)
    al_juego(robot)
    CP.AJ.n.update(charla_pct=100, pista_pct=100, primera_seg=0.1, entre_seg=0.2)
    for c in VH.tabla("charlas"):
        if c.get("pista") and c["pista"] != "casino_ruleta":
            c["pista"] = ""
    VH.ficha("pistas", "casino_ruleta")["acierto_pct"] = 100
    _taxi_en_marcha(p)
    robot.frames(60)
    assert "casino" in _todo(robot) and "Te quedas con el dato" in _todo(robot)
    assert [f["id"] for f in p.sis.charla_pasajeros.pistas()] == ["casino_ruleta"]
    p.trabajo = None
    dinero = p.j.dinero
    _entrar(robot, p, "casino")
    elegir(robot, "Jugar siguiendo lo que oíste")
    assert p.j.dinero == dinero - CP.AJ.entero("casino_apuesta") + int(CP.AJ.entero("casino_apuesta") * 3)
    assert "¡Sale!" in robot.dicho() and not p.sis.charla_pasajeros.pistas()
    menus_movil.movil(p)
    elegir(robot, "Vida honrada")
    assert _hay(robot, "Lo que oyes trabajando: 0 datos")


def test_al_repartir_se_oye_un_golpe_y_se_cuenta_en_la_comisaria(robot, datos_de_serie):
    p = _p(robot)
    al_juego(robot)
    CP.AJ.n.update(reparto_pct=100, pista_pct=100)
    for c in VH.tabla("charlas"):
        if "reparto" in c.get("trabajos", []) and c.get("pista") != "policia_almacen":
            c["pista"] = ""
            c["trabajos"] = ["taxi"]
    _taxi_en_marcha(p)
    p.trabajo.update(tipo="paqueteria")
    robot.frames(2)
    p.trabajo["hechas"] = 1                                       # entregas el paquete
    robot.frames(2)
    assert "Al entregar" in _todo(robot) and p.sis.charla_pasajeros.tiene("policia_almacen")
    p.trabajo = None
    dinero, prestigio = p.j.dinero, p.j.ciudadania
    _entrar(robot, p, "comisaria")
    elegir(robot, "Contar a la policía lo que oíste")
    assert p.j.dinero == dinero + 300 and p.j.ciudadania > prestigio and "recompensa" in robot.dicho()


def test_con_la_charla_apagada_se_viaja_en_silencio(robot):
    p = _p(robot, charla_pasajeros="no")
    al_juego(robot)
    CP.AJ.n.update(charla_pct=100, primera_seg=0.1, entre_seg=0.1)
    _taxi_en_marcha(p)
    robot.frames(30)
    assert p.j.charla_pasajeros.oidas == 0


# ====================================================================== el puesto del mercado
def test_el_puesto_crece_ayudando_y_llega_un_equipo_de_jovenes(robot, datos_de_serie):
    p = _p(robot)
    st = p.j.puesto_mercado
    _entrar(robot, p, "mercado_pb")
    dinero = p.j.dinero
    elegir(robot, "Alquilar un puesto")
    assert st.puesto == "mercado_pb" and p.j.dinero == dinero - PM.AJ.entero("alquiler_semana")
    _cima(robot).refrescar(False)
    dinero = p.j.dinero
    elegir(robot, "Trabajar en tu puesto")
    assert p.j.dinero > dinero and st.dias == 1 and "Vendes por" in robot.dicho()
    # una mano al pescadero y otra en el banco de alimentos
    _entrar(robot, p, "lonja")
    elegir(robot, "Echar una mano a Tomás")
    assert st.pescadero == PM.AJ("confianza_ayuda") and "Te lo agradece" in robot.dicho()
    elegir(robot, "Echar una mano a Tomás")
    assert "Hoy ya has echado una mano" in robot.dicho()
    _entrar(robot, p, "comedor_social")
    prestigio = p.j.ciudadania
    elegir(robot, "Echar una mano en el banco de alimentos")
    assert st.banco == PM.AJ("confianza_ayuda") and p.j.ciudadania > prestigio
    # con confianza, género y clientes; con el puesto bien, los jóvenes
    st.pescadero, st.banco, st.dias, st.ventas, st.trabajado = 60.0, 60.0, 10, 2000, -1
    PM.AJ.n["info_pct"] = 100
    _entrar(robot, p, "mercado_pb")
    elegir(robot, "Trabajar en tu puesto")
    assert "género bueno" in robot.dicho() and "Vienen clientes" in robot.dicho() and "Te quedas con el dato" in robot.dicho()
    _cima(robot).refrescar(False)
    elegir(robot, "Conocer a jóvenes del barrio")
    cands = list(st.candidatos)
    assert {c["g"] for c in cands} == {"h", "m"}
    elegir(robot, cands[0]["n"])
    assert [x["n"] for x in st.equipo] == [cands[0]["n"]] and "equipo de trabajo" in robot.dicho()
    # a quien tientan con un trabajillo turbio, se le habla
    PM.AJ.n["tentacion_pct"] = 100
    al_juego(robot)
    _medianoche(p)
    x = st.equipo[0]
    assert x["tentado"] == p.dia and "trabajillo" in _todo(robot)
    _entrar(robot, p, "mercado_pb")
    elegir(robot, f"A {x['n']} le han ofrecido")
    animo = x["animo"]
    elegir(robot, f"Sentarte a hablar con {x['n']}")
    assert x["tentado"] == -1 and x["animo"] > animo and st.equipo == [x]


def test_sin_dinero_para_el_alquiler_se_pierde_el_puesto(robot):
    p = _p(robot)
    st = p.j.puesto_mercado
    _entrar(robot, p, "mercado_pb")
    elegir(robot, "Alquilar un puesto")
    al_juego(robot)
    p.j.dinero = 0
    while st.puesto:
        _medianoche(p)
    assert "lo pierdes" in _todo(robot)


# ====================================================================== apagado, todo como siempre
@pytest.mark.parametrize("clave", OPCIONES)
def test_con_la_opcion_apagada_no_sale_nada(robot, clave):
    p = _p(robot, **{clave: "no" if clave != "puesto_mercado" else False})
    l = _negocio(p, nivel=3, rep=90.0)
    p.j.ciudadania = 80.0
    p.sis.plantilla_oficina.alta(l)
    p.sis.charla_pasajeros.st.pistas = [{"id": "casino_bote", "hasta": p.dia + 3}]
    sitio, trozo = {"plantilla_oficina": ("empleo_pb", "La bolsa de empleo"), "licitaciones": (None, "Licitaciones"),
                    "charla_pasajeros": ("casino", "Jugar siguiendo lo que oíste"), "puesto_mercado": ("mercado_pb", "Alquilar un puesto")}[clave]
    if sitio:
        _entrar(robot, p, sitio)
        assert not _hay(robot, trozo)
    else:
        LI.AJ.n["anuncio_pct"] = 100
        al_juego(robot)
        _medianoche(p)
        assert not p.j.licitaciones.abierta
    if clave == "plantilla_oficina":
        assert p.sis.plantilla_oficina.factor(l) == 1.0
