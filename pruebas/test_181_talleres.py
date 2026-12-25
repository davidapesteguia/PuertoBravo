"""El oficio de mecánico y tu propio taller (issue 72, 1.8.1): el turno jugado en los talleres del mapa (las pruebas de oído,
la máquina de diagnosis, el diagnóstico, el presupuesto según el cliente, el elevador, las estanterías, desmontar y montar
en orden, probar y entregar), las tareas de entre coches, la paga y la prima, el contrato fijo de los talleres, la mano con
la mecánica que abarata el taller, el trabajo rápido de siempre, el servicio de grúa con coches averiados, tu propio
taller (en persona, mecánicos, máquinas, piezas, precios, fama, tus mejoras, restauraciones y el desguace clandestino con
su redada), el servidor, la opción apagada, las partidas antiguas, el editor y los sonidos."""
import os
import random

import pygame

from juego import catalogo_sonidos, enlinea, locales, menus_juego, menus_taller as MT, mundo as M, rutas, sintesis, talleres as T
from juego.entidades import Jugador
from juego.menus import Menu
from pruebas.cuentas import SONIDOS

NUEVOS = ("averia_bielas", "averia_turbo", "averia_encendido", "averia_correa", "averia_pastillas", "averia_rodamiento", "averia_caja", "averia_suspension",
          "ralenti_sano", "elevador_taller", "llave_impacto", "carraca", "gato_hidraulico", "compresor", "aceite_cae", "diagnosis_pitido", "pistola_pintura",
          "grua_cabrestante", "radio_taller", "taller_ambiente", "chapa_martillo", "telefono_taller")


def _partida(robot, **opciones):
    p = robot.nueva_partida()
    for k, v in dict(dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada"), **opciones).items():
        p.cfg[k] = v
    p.t_evento = 1e9
    for v in [v for v in p.vehiculos if v is not p.j.veh]:
        p.quitar_vehiculo(v)
    p.personas = []
    p.t_poblar = 1e9
    return p


def _ir(robot, p, lugar, hora=10 * 60):
    l = p.lugares[lugar]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    p.reloj = float(hora)
    robot.frames(1)
    return l


def _entrar(robot, p, l):
    menus_juego.lugar(p, l)
    return robot.app.pila[-1]


def _elegir(robot, empieza):
    m = robot.app.pila[-1]
    assert isinstance(m, Menu), m
    m.i = next(k for k, o in enumerate(m.opciones) if o.texto.startswith(empieza))
    robot.tecla(pygame.K_RETURN)


def _textos(robot):
    return [o.texto for o in robot.app.pila[-1].opciones]


def _dicho(robot):
    return robot.dicho()


def _reparar_entero(robot, t, pant):
    """Juega con las teclas un coche entero de un turno: diagnóstico bueno, presupuesto, herramienta, pasos y entrega."""
    c = t.coche
    a = c["averia"]
    if c["fase"] == "diagnostico":
        robot.tecla(pygame.K_d)
        _elegir(robot, a["nombre"])
    if t.coche is None:
        return False                                             # le has mandado a otro taller
    assert t.coche["fase"] == "presupuesto"
    robot.tecla(pygame.K_RETURN)
    m = robot.app.pila[-1]
    claves = [k for k, _, _ in t.opciones_presupuesto()]
    buena = next(k for k in ("lista", "verdad", "ensenar", "explicar", "firme", "descuento") if k in claves)
    m.i = claves.index(buena)
    robot.tecla(pygame.K_RETURN)
    if t.coche is None or t.coche is not c:
        return False
    if a["requiere"] == "elevador" and not t.elevado:
        robot.tecla(pygame.K_e)
    robot.tecla(pygame.K_h)
    est = robot.app.pila[-1]
    est.i = next(k for k, h in enumerate(T.HERRAMIENTAS) if h["id"] == a["herramienta"])
    robot.tecla(pygame.K_RETURN)
    for fase in ("desmontar", "montar"):
        if fase == "montar":
            robot.tecla(pygame.K_p)
            est = robot.app.pila[-1]
            est.i = next(k for k, (ident, _, _) in enumerate(est._cosas) if ident == a["pieza"])
            robot.tecla(pygame.K_RETURN)
        for _ in range(len(a[fase])):
            robot.tecla(pygame.K_RETURN)
            m = robot.app.pila[-1]
            k = c["desmontados"] if fase == "desmontar" else c["montados"]
            m.i = next(i for i, (clave, _) in enumerate(t.opciones_paso()) if clave == str(k))
            robot.tecla(pygame.K_RETURN)
    assert c["fase"] == "probar"
    if t.elevado:
        robot.tecla(pygame.K_e)
    robot.tecla(pygame.K_RETURN)
    return True


# ====================================================================== 1. el turno de mecánico, jugado con las teclas
def test_el_taller_a_pie_ofrece_el_turno_jugado_y_el_rapido(robot):
    p = _partida(robot)
    l = _ir(robot, p, "taller_chispas")
    _entrar(robot, p, l)
    textos = _textos(robot)
    assert any(t.startswith("Trabajar aquí de mecánico, jugando el turno") for t in textos)
    assert any(t.startswith("Turno rápido de ayudante de mecánico") for t in textos)
    assert any(t.startswith("Quién manda aquí: El Chispas") for t in textos)
    assert any(t.startswith("Tu mano con la mecánica") for t in textos)
    dinero, reloj = p.j.dinero, p.reloj
    _elegir(robot, "Turno rápido de ayudante")
    assert p.j.dinero > dinero and p.j.jornada_dia == p.dia and (p.reloj - reloj) % 1440 == 480


def test_un_turno_entero_con_las_teclas_cobra_y_da_practica(robot):
    p = _partida(robot)
    l = _ir(robot, p, "taller_chispas")
    _entrar(robot, p, l)
    random.seed(7)
    _elegir(robot, "Trabajar aquí de mecánico")
    pant = robot.app.pila[-1]
    assert isinstance(pant, MT.PantallaTaller) and pant.a_salvo and p.j.jornada_dia == p.dia
    t = pant.turno
    t.n = 2
    t.tarea = None
    assert t.coche is not None and t.coche["fase"] in ("diagnostico", "presupuesto")
    dinero, practica = p.j.dinero, p.tal()["practica"]
    for _ in range(2):
        if t.coche is None:
            if t.tarea:
                t.tarea = None
            robot.tecla(pygame.K_RETURN)
        _reparar_entero(robot, t, pant)
    t.tarea = None
    robot.tecla(pygame.K_RETURN)                                 # ya no quedan coches: se acaba el turno
    assert pant not in robot.app.pila and t.terminado
    assert p.j.dinero > dinero and p.tal()["practica"] > practica and p.j.stats["turnos_taller"] == 1


def test_el_intermitente_que_va_rapido_se_encuentra_y_se_arregla_con_las_teclas(robot):
    a = T.averia("intermitente")
    assert a in T.averias_de(["pequena"]) and a["pieza"] == "bombilla" and a["herramienta"] == "destornillador"
    p = _partida(robot)
    l = _ir(robot, p, "taller_chispas")
    _entrar(robot, p, l)
    random.seed(7)
    _elegir(robot, "Trabajar aquí de mecánico")
    pant = robot.app.pila[-1]
    t = pant.turno
    t.n, t.tarea = 1, None
    t.coche = t._coche(a, T.CLIENTES[0], "sedán", False)
    assert t.probar("motor") in T.AJ.lista("frases_motor_bien")
    assert t.probar("carretera") in T.AJ.lista("frases_carretera_bien")
    sonados = []
    sonar = p.son
    p.son = lambda nombre, *a_, **k: (sonados.append(nombre), sonar(nombre, *a_, **k))[1]
    assert "tic-tac va el doble de rápido" in t.probar("vista")
    p.son = sonar
    assert "intermitente_rapido" in sonados
    assert "B 2 4 9 0" in t.probar("diagnosis")
    assert _reparar_entero(robot, t, pant)
    assert t.coche is None and t.hechos == 1


def test_las_pruebas_suenan_y_dicen_lo_que_toca(robot):
    p = _partida(robot)
    l = _ir(robot, p, "taller_chispas")
    t = MT.Turno(p, l, rng=random.Random(3))
    t.nuevo_coche()
    t.coche["averia"] = T.averia("bielas")
    assert t.probar("motor") in [x for x in T.AJ.lista("frases_motor_mal")]
    assert t.probar("carretera") in T.AJ.lista("frases_carretera_bien")
    texto = t.probar("diagnosis")
    assert "P 0 3 2 5" in texto and "Picado" in texto
    t.coche["averia"] = T.averia("pastillas")
    assert t.probar("motor") in T.AJ.lista("frases_motor_bien")
    assert t.probar("carretera") in T.AJ.lista("frases_carretera_mal")
    assert "sin códigos de error" in t.probar("diagnosis")
    t.coche["averia"] = T.averia("neumatico")
    assert "clavo" in t.probar("vista")
    p.tal()["practica"] = 80                                     # con mano, te suena a lo que es
    assert "te suena a un neumático pinchado" in t.probar("vista")


def test_un_mal_diagnostico_cuesta_tiempo_y_a_la_tercera_se_va(robot):
    p = _partida(robot)
    l = _ir(robot, p, "taller_chispas")
    t = MT.Turno(p, l, rng=random.Random(5))
    t.nuevo_coche()
    c = t.coche
    c["averia"] = T.averia("pastillas")
    c["fase"] = "diagnostico"
    c["cliente"] = next(x for x in T.CLIENTES if x["clase"] == "normal")
    c["clase"] = "normal"
    malas = [a for a in t.candidatas() if a["id"] != "pastillas"]
    antes = t.minutos
    t.diagnosticar(malas[0]["id"])
    assert c["mal"] == 1 and t.minutos - antes >= T.AJ("min_mal_diagnostico") and c["nota"] < 100
    t.diagnosticar(malas[1]["id"])
    texto = t.diagnosticar(malas[2]["id"])
    assert t.coche is None and t.enfadados == 1 and "otro taller" in texto


def test_sin_elevador_no_se_hacen_los_trabajos_grandes(robot):
    p = _partida(robot)
    l = _ir(robot, p, "sl_taller2")                              # Neumáticos La Marina: sin elevador
    t = MT.Turno(p, l, rng=random.Random(1))
    assert "grande" not in t.clases
    t.nuevo_coche()
    t.coche["averia"] = T.averia("embrague")
    t.coche["fase"] = "diagnostico"
    texto = t.diagnosticar("embrague")
    assert "elevador" in texto and t.coche is None
    assert "no hay elevador" in t.elevar()


def test_los_clientes_tienen_cada_uno_su_presupuesto(robot):
    p = _partida(robot)
    l = _ir(robot, p, "taller_chispas")
    t = MT.Turno(p, l, rng=random.Random(2))
    claves = {}
    for cl in T.CLIENTES:
        t.coche = t._coche(T.averia("pastillas"), cl, "sedán", False)
        t.coche["fase"] = "presupuesto"
        claves[cl["clase"]] = {k for k, _, _ in t.opciones_presupuesto()}
    assert {"verdad", "prometer", "delante"} <= claves["prisa"]
    assert {"desguace", "descuento"} <= claves["barato"]
    assert {"ensenar", "echar"} <= claves["desconfiado"]
    assert {"explicar", "enganar"} <= claves["mayor"]
    assert {"firme", "gratis", "policia", "jefe"} <= claves["pandillero"]
    prestigio = p.j.ciudadania
    t.coche = t._coche(T.averia("pastillas"), next(x for x in T.CLIENTES if x["clase"] == "mayor"), "sedán", False)
    t.coche["fase"] = "presupuesto"
    t.presupuesto("explicar")
    assert t.coche["fase"] == "desmontar" and p.j.ciudadania > prestigio
    t.coche = t._coche(T.averia("pastillas"), next(x for x in T.CLIENTES if x["clase"] == "pandillero"), "sedán", False)
    t.coche["fase"] = "presupuesto"
    t.presupuesto("policia")
    assert t.coche is None


def test_los_pasos_van_en_orden_con_la_herramienta_y_la_pieza_buenas(robot):
    p = _partida(robot)
    l = _ir(robot, p, "taller_chispas")
    t = MT.Turno(p, l, rng=random.Random(4))
    t.coche = t._coche(T.averia("pastillas"), T.CLIENTES[0], "sedán", False)
    t.coche["fase"] = "desmontar"
    assert "ninguna herramienta" in t.hacer_paso("0")
    t.coger_herramienta("carraca")
    assert "no sale" in t.hacer_paso("0")
    t.coger_herramienta("llave_impacto")
    assert "todavía no" in t.hacer_paso("2")
    for k in range(3):
        assert "Hecho" in t.hacer_paso(str(k))
    assert t.coche["fase"] == "montar"
    assert "falta la pieza" in t.hacer_paso("0")
    t.coger_pieza("bujias")
    assert "no es lo que lleva" in t.hacer_paso("0")
    t.coger_pieza("pastillas")
    for k in range(3):
        t.hacer_paso(str(k))
    assert t.coche["fase"] == "probar"
    t.elevado = True
    assert "Baja antes" in t.probar_y_entregar()
    t.elevado = False
    t.probar_y_entregar()
    assert t.coche is None and t.contentos + t.enfadados == 1


def test_las_tareas_de_entre_coches(robot):
    p = _partida(robot)
    l = _ir(robot, p, "taller_chispas")
    t = MT.Turno(p, l, rng=random.Random(6))
    t.nueva_tarea("telefono")
    libre = next(h for h, ok in t.tarea["agenda"].items() if ok and (h in ("9:00", "11:00")) == (t.tarea["def"]["franja"] == "manana"))
    assert "agenda" in t.titulo_tarea()
    assert "bien hecho" in t.hacer_tarea(libre) and t.tareas_hechas == 1
    t.nueva_tarea("pedido")
    menos = min(t.tarea["cuenta"], key=t.tarea["cuenta"].get)
    t.hacer_tarea(menos)
    assert t.tareas_hechas == 2
    t.nueva_tarea("companero")
    t.hacer_tarea("destornillador" if t.tarea["herramienta"] != "destornillador" else "carraca")
    assert t.tareas_mal == 1
    t.nueva_tarea("herramientas")
    while t.tarea:
        h = T.herramienta(t.tarea["herramientas"][0])
        t.hacer_tarea(h["sitio"])
    assert t.tareas_hechas >= 3


def test_en_el_pedido_la_pieza_que_escasea_no_sale_siempre_la_primera(robot):
    p = _partida(robot)
    l = _ir(robot, p, "taller_chispas")
    t = MT.Turno(p, l, rng=random.Random(6))
    puestos = set()
    for _ in range(40):
        t.nueva_tarea("pedido")
        ops = t.opciones_tarea()
        menos = min(t.tarea["cuenta"].values())
        buenas = [k for k, (pid, _texto, _ayuda) in enumerate(ops) if t.tarea["cuenta"][pid] == menos]
        assert len(buenas) == 1
        puestos.add(buenas[0])
        t.tarea = None
    assert len(puestos) > 1


# ====================================================================== 2. contrato, mecánica y opción
def test_el_contrato_de_los_talleres_cuenta_el_turno_y_paga_la_prima_al_banco(robot):
    p = _partida(robot)
    c = next(x for x in p.datos["empleos_fijos"] if x["id"] == T.EMPLEO)
    assert [x["nombre"] for x in c["puestos"]] == ["aprendiz", "mecánic[o|a]", "oficial de primera", "jef[e|a] de taller"]
    assert "taller:turno" in c["cuenta"] and "jornada:mecanico" in c["cuenta"] and "oficio:grua" in c["cuenta"]
    assert p.hon_firmar(c) and p.tal_puesto() == 0
    l = _ir(robot, p, "taller_chispas")
    t = MT.Turno(p, l)
    t.hechos, t.contentos, t.atendidos, t.notas = 3, 3, t.n, [90, 90, 90]
    banco, dinero = p.j.banco, p.j.dinero
    texto = MT.terminar(p, t)
    assert "cuenta para tu nómina" in texto and p.j.contrato["turnos"] == 1 and p.j.banco > banco and p.j.dinero == dinero
    from juego import menus_honrado
    assert any(o.texto.startswith("Ir a hacer un turno en un taller") for o in menus_honrado.opciones_ir_a_trabajar(p, c))
    assert "turnos de mecánico" in menus_honrado.cuenta_txt(p, c)


def test_la_mano_con_la_mecanica_abarata_el_taller(robot):
    p = _partida(robot, vida_biblioteca=False)
    from juego import biblioteca
    assert biblioteca.factor_taller(p) == 1.0
    p.tal_practicar(50)
    assert p.tal_mecanica() == 50 and biblioteca.factor_taller(p) < 1.0
    p.cfg["vida_talleres"] = False
    assert biblioteca.factor_taller(p) == 1.0


def test_con_la_opcion_apagada_el_taller_es_el_de_siempre(robot):
    p = _partida(robot, vida_talleres=False)
    l = _ir(robot, p, "taller_chispas")
    antes = len(robot.app.pila)
    menus_juego.lugar(p, l)
    assert len(robot.app.pila) == antes or not any(t.startswith("Trabajar aquí de mecánico") for t in _textos(robot))


def test_una_partida_antigua_sin_talleres_carga(robot):
    p = _partida(robot)
    d = p.a_dict()
    d["jugador"].pop("talleres", None) if isinstance(d.get("jugador"), dict) else None
    j = Jugador()
    del j.talleres
    j.talleres = None
    p.j.talleres = None
    assert p.tal()["practica"] == 0.0 and p.tal()["mios"] == {}


# ====================================================================== 3. la grúa
def test_la_grua_trae_coches_averiados_que_se_arreglan_alli_o_se_remolcan(robot):
    p = _partida(robot)
    T.AJ.n["grua_averia_pct"] = 100
    try:
        assert not MT.grua_averias(p)                            # sin ser del oficio, la grúa es la de siempre
        assert p.hon_firmar(next(x for x in p.datos["empleos_fijos"] if x["id"] == T.EMPLEO))
        assert MT.grua_averias(p)
        l = _ir(robot, p, "taller_chispas")
        x, y, d = p.mundo.plaza_junto_a(l)
        g = p.crear_vehiculo("grua", x + 20, y, d, "aparcado")
        p._subir(g, False, callar=True)
        p.alternar_trabajo()
        t = p.trabajo
        assert t["tipo"] == "grua" and t["fase"] == "averia" and T.averia(t["averia"])
        dinero = p.j.dinero
        MT.menu_auxilio(p, t)
        a = T.averia(t["averia"])
        m = robot.app.pila[-1]
        assert any(o.texto.startswith("Arrancarlo y escuchar") for o in m.opciones)
        _elegir(robot, "Engancharlo y remolcarlo")
        assert t["fase"] == "remolcar" and t["lugar"].tipo == "taller"
        MT.remolque_entregado(p, t)
        assert p.j.dinero > dinero and p.trabajo is not None
        del a
    finally:
        T.AJ.n["grua_averia_pct"] = T.AJ._n["grua_averia_pct"]


# ====================================================================== 4. tu propio taller
def _mi_taller(p, lugar="taller_chispas"):
    l = p.lugares[lugar]
    locales.tomar(p, l, "sin_dueno", elegir=False)
    locales.cambiar_modo(p, l, "propio")
    return l


def test_tu_taller_en_persona_cobra_tu_y_gana_fama(robot):
    p = _partida(robot)
    l = _ir(robot, p, "taller_chispas")
    _mi_taller(p)
    assert T.es_mio(p, l)
    _entrar(robot, p, l)
    assert any(t.startswith("Abrir hoy tu taller y reparar en persona") for t in _textos(robot))
    _elegir(robot, "Abrir hoy tu taller")
    pant = robot.app.pila[-1]
    t = pant.turno
    assert isinstance(pant, MT.PantallaTaller) and t.propio is p.tal_mio(l)
    t.n = 1
    fama = p.tal_fama(l)
    dinero = p.j.dinero
    while t.coche and t.coche["averia"]["requiere"]:
        t.coche = None
        t.atendidos = 0
        t.nuevo_coche()
    _reparar_entero(robot, t, pant)
    t.tarea = None
    robot.tecla(pygame.K_RETURN)
    assert pant not in robot.app.pila and p.j.dinero > dinero and p.tal_fama(l) != fama
    assert "Hoy ya has llevado" in p.tal_motivo_turno(l)


def test_tu_taller_mecanicos_maquinas_piezas_y_precios(robot):
    p = _partida(robot)
    l = _ir(robot, p, "taller_chispas")
    _mi_taller(p)
    p.j.dinero = 50000
    e = p.tal_mio(l)
    assert "grande" not in p.tal_clases(l) and "tuneo" in p.tal_clases(l)
    MT.comprar_maquina(p, l, "elevador")
    MT.comprar_maquina(p, l, "cabina")
    assert "grande" in p.tal_clases(l) and "chapa" in p.tal_clases(l) and p.j.dinero == 50000 - 6000 - 9000
    MT.mecanicos(p, l, 2)
    assert e["mecanicos"] == 2
    e["piezas"]["pastillas"] = 0
    assert MT.coste_piezas(p, l) > 0
    MT.pedir_piezas(p, l)
    assert e["piezas"]["pastillas"] == T.AJ.entero("piezas_tope")
    MT.precios(p, l)
    assert e["precios"] == "altos"
    banco = p.j.banco
    p.dia_talleres()
    assert p.j.banco != banco
    MT.menu_negocio(p, l)
    assert any(t.startswith("Comprar una máquina de diagnosis") for t in _textos(robot))


def test_montar_tu_una_mejora_y_reparar_tu_vehiculo(robot):
    p = _partida(robot)
    l = _ir(robot, p, "taller_chispas")
    _mi_taller(p)
    p.j.dinero = 20000
    x, y, d = p.mundo.plaza_junto_a(l)
    v = p.crear_vehiculo("sedan", x, y, d, "aparcado")
    p.hacer_mio(v, callar=True)
    v.salud = v.salud_max / 2
    textos = [o.texto for o in MT.opciones_vehiculo(p, l, v)]
    assert any(t.startswith("Repararlo tú mismo en tu taller") for t in textos) and any(t.startswith("Montar tú una mejora") for t in textos)
    from juego import sistemas
    a = T.averia("tuneo_nitro")
    coste = int(sistemas.precio(v, "nitro") * T.AJ("mejora_piezas_pct") / 100.0)
    dinero = p.j.dinero
    pant = MT.trabajo_suelto(p, l, a, lambda turno: "hecho" if turno.hechos else "no", coche="sedán")
    t = pant.turno
    robot.frames(1)
    t.coger_herramienta(a["herramienta"])
    for k in range(len(a["desmontar"])):
        t.hacer_paso(str(k))
    t.coger_pieza(a["pieza"])
    for k in range(len(a["montar"])):
        t.hacer_paso(str(k))
    robot.tecla(pygame.K_RETURN)
    assert pant not in robot.app.pila and t.hechos == 1
    del coste, dinero


def _coche_en_mi_taller(robot, p):
    l = _ir(robot, p, "taller_chispas")
    _mi_taller(p)
    p.j.dinero = 50000
    x, y, d = p.mundo.plaza_junto_a(l)
    v = p.crear_vehiculo("sedan", x, y, d, "aparcado")
    p.hacer_mio(v, callar=True)
    return l, v


def _montar_lo_abierto(robot):
    """El trabajo suelto que se acaba de abrir, hecho entero: su herramienta, sus pasos y su pieza."""
    pant = robot.app.pila[-1]
    assert isinstance(pant, MT.PantallaTaller), robot.dicho()
    t, a = pant.turno, pant.turno.suelto
    robot.frames(1)
    t.coger_herramienta(a["herramienta"])
    for k in range(len(a["desmontar"])):
        t.hacer_paso(str(k))
    t.coger_pieza(a["pieza"])
    for k in range(len(a["montar"])):
        t.hacer_paso(str(k))
    robot.tecla(pygame.K_RETURN)
    assert pant not in robot.app.pila and t.hechos == 1
    return a


def test_en_tu_taller_se_monta_todo_lo_que_monta_un_taller_cualquiera(robot):
    from juego import sistemas, tuneo
    p = _partida(robot)
    l, v = _coche_en_mi_taller(robot, p)
    assert {a["mejora"] for a in T.AVERIAS if a["clase"] == "tuneo"} >= set(sistemas.MEJORAS)      # cada mejora, su trabajo de tuneo
    MT.menu_montar_mejora(p, l, v)
    textos = _textos(robot)
    for k in tuneo.ofrecidas(p, v.modelo):
        assert any(t.startswith(sistemas.MEJORAS[k]["nombre"] + ",") or t.startswith(sistemas.MEJORAS[k]["nombre"] + ":") for t in textos), k


def test_los_frenos_se_montan_con_la_pieza_de_cada_nivel(robot):
    p = _partida(robot)
    l, v = _coche_en_mi_taller(robot, p)
    piezas = []
    for n in (1, 2, 3):
        MT.menu_montar_mejora(p, l, v)
        _elegir(robot, f"Frenos, nivel {n} de 3")
        piezas.append(_montar_lo_abierto(robot)["pieza"])
        assert v.mejoras["frenos"] == n
    assert piezas == ["discos_freno", "latiguillos_metalicos", "bomba_freno"]
    MT.menu_montar_mejora(p, l, v)
    assert "Frenos: ya al máximo" in _textos(robot)


def test_el_claxon_se_elige_de_oido_y_lo_montas_tu(robot):
    from juego import tuneo
    p = _partida(robot)
    l, v = _coche_en_mi_taller(robot, p)
    assert len(tuneo.CLAXONES) >= 2
    c = tuneo.CLAXONES[1]
    MT.menu_montar_mejora(p, l, v)
    _elegir(robot, "Claxon: elegirlo de oído")
    assert robot.app.pila[-1].titulo == "Claxones"
    _elegir(robot, c["nombre"])
    assert _montar_lo_abierto(robot)["pieza"] == "kit_claxon"
    assert tuneo.claxon_elegido(v) is c


def test_en_tu_taller_vienen_a_tunear_los_de_siempre_aunque_haya_mas_trabajos(robot):
    p = _partida(robot)
    l = _ir(robot, p, "taller_chispas")
    _mi_taller(p)
    t = MT.Turno(p, l, propio=p.tal_mio(l), rng=random.Random(4))
    T.AJ.n["tuneo_pct"] = 0
    assert not any(t._elegir_averia()[0]["clase"] == "tuneo" for _ in range(60))
    T.AJ.n["tuneo_pct"] = 100
    vistas = [t._elegir_averia()[0] for _ in range(200)]
    assert all(a["clase"] == "tuneo" for a in vistas) and len({a["id"] for a in vistas}) > 10
    frenos = {a["pieza"] for a in vistas if a["id"] == "tuneo_frenos"}
    assert len(frenos) > 1 and frenos <= {"discos_freno", "latiguillos_metalicos", "bomba_freno"}     # el cliente pide uno de los tres niveles
    T.AJ.n["tuneo_pct"] = 30


def test_restaurar_chatarra_y_venderla(robot):
    p = _partida(robot)
    l = _ir(robot, p, "taller_chispas")
    _mi_taller(p)
    p.j.dinero = 500000                                       # hoy puede tocar un deportivo de los más caros
    p.tal_mio(l)["maquinas"].append("cabina")
    MT.menu_restaurar(p, l)
    _elegir(robot, "Comprar en el desguace un")
    e = p.tal_mio(l)
    assert len(e["restauraciones"]) == 1
    r = e["restauraciones"][0]
    r["fases"] = []
    dinero = p.j.dinero
    MT.vender_restaurado(p, l, r)
    assert p.j.dinero > dinero and not e["restauraciones"] and p.j.stats["coches_restaurados"] == 1


def test_de_noche_el_desguace_clandestino_y_la_redada(robot):
    p = _partida(robot)
    l = _ir(robot, p, "taller_chispas", hora=23 * 60)
    _mi_taller(p)
    p.j.dinero = 5000
    x, y, d = p.mundo.plaza_junto_a(l)
    v = p.crear_vehiculo("sedan", x, y, d, "aparcado")
    v.robado = True
    textos = [o.texto for o in MT.opciones_vehiculo(p, l, v)]
    assert any(t.startswith("De noche: repintarlo") for t in textos) and any(t.startswith("De noche: despiezarlo") for t in textos)
    MT.repintar(p, l, v, T.AJ.entero("repintar_sin_cabina"))
    assert p.es_mio(v) and not v.robado and p.tal_mio(l)["calor"] > 0
    p.reloj = 10 * 60
    assert not any(o.texto.startswith("De noche") for o in MT.opciones_vehiculo(p, l, p.crear_vehiculo("sedan", x, y, d, "aparcado")))
    p.tal_mio(l)["calor"] = 1000
    p.dia_talleres()
    assert p.tal_precintado(l) > 0 and p.j.stats["redadas_taller"] == 1
    assert "precintado" in p.tal_motivo_turno(l)


# ====================================================================== 5. servidor, editor y sonidos
def test_en_un_servidor_el_turno_y_su_prima_valen_y_tu_taller_no(robot):
    p = _partida(robot)
    datos = M.cargar_datos(traducir=False)
    assert "talleres" in enlinea.empleos_para_servidor(datos)["puestos"]
    assert enlinea.encargos_para_servidor(datos).get("taller_prima", 0) > 0
    p.en_servidor = True
    try:
        l = p.lugares["taller_chispas"]
        assert not T.es_mio(p, l)
        textos = [o.texto for o in MT.opciones_pie(p, l)]
        assert any(t.startswith("Trabajar aquí de mecánico") for t in textos) and any(t.startswith("Tu propio taller: solo sin conexión") for t in textos)
    finally:
        p.en_servidor = False


def test_el_editor_lo_edita_todo():
    from editor.esquema import ESQUEMAS, SECCIONES
    secciones = {c: e for c, _, e in SECCIONES}
    for sec in ("talleres", "talleres_mapa", "averias_taller", "herramientas_taller", "piezas_taller", "clientes_taller", "maquinas_taller", "tareas_taller"):
        assert sec in secciones and secciones[sec] in ESQUEMAS, sec
    campos = {c["k"] for c in ESQUEMAS[secciones["talleres"]]["campos"]}
    assert campos == set(T.AJ._n) | set(T.AJ._l) | {"id"}


def test_los_datos_estan_completos_y_los_carga_el_mundo():
    d = M.cargar_datos()
    assert len(T.TALLERES) >= 8 and {t["lugar"] for t in T.TALLERES} >= {"taller_chispas", "pintura", "taller_playa", "mf_taller", "sl_taller", "sl_taller2", "vs_taller"}
    for a in T.AVERIAS:
        assert T.herramienta(a["herramienta"]) and (T.pieza(a["pieza"]) or (not a["pieza"] and a["clase"] in ("domicilio", "campo"))), a["id"]   # 1.8.4: a domicilio, sin pieza
        assert not a["sonido"] or a["sonido"] in catalogo_sonidos.FICHAS, a["sonido"]
    assert {a["clase"] for a in T.AVERIAS} >= {"pequena", "grande", "chapa", "tractor", "tuneo", "restauracion"}
    assert {c["clase"] for c in T.CLIENTES} == set(T.CLASES_CLIENTE)
    assert d["talleres_mapa"] and d["averias_taller"]


def test_los_sonidos_nuevos_estan_en_todos_los_packs_con_su_grupo():
    S = sintesis.generar()
    assert sintesis.VERSION_CACHE >= 39 and len(S) == SONIDOS
    for n in NUEVOS:
        assert n in S and catalogo_sonidos.grupo_de(n) and catalogo_sonidos.describir(n), n
    for carpeta in ("por_defecto", "realista", "alternativo", "retro", "envolvente"):
        archivos = {os.path.splitext(f)[0] for f in os.listdir(os.path.join(rutas.PACKS, carpeta)) if f.lower().endswith(rutas.EXT_AUDIO)}
        assert set(NUEVOS) <= archivos and len(archivos) == SONIDOS, carpeta
    genny = os.path.join(rutas.base(), "componentes_extra", "sonidos_genny", "pack")
    assert set(NUEVOS) <= {os.path.splitext(f)[0] for f in os.listdir(genny)}
    for a in T.AVERIAS:
        assert not a["sonido"] or a["sonido"] in S, a["id"]
    for h in T.HERRAMIENTAS:
        assert h["sonido"] in S, h["id"]
    assert {"radio_taller", "taller_ambiente"} <= sintesis.BUCLES
