"""La lógica de fallar y reintentar, probada en todas las misiones del juego, una por una.

Dos situaciones por misión:
- te detienen, o pierdes el conocimiento, en el primer tramo de acción: la misión se falla, se puede reintentar desde el
  principio, y al reintentar vuelve a ese tramo sin darse por hecha;
- te detienen cuando ya solo queda la escena final: la misión no se falla y se completa al leerla.
"""
import pygame

from juego.grabaciones import PantallaGrabacion
from juego.menus import Dialogo, Menu
from juego.suenos_noche_escena import PantallaSueno

HABLADOS = ("dialogo", "dar", "decision")


def _limpiar(robot, p):
    for _ in range(40):
        c = robot.app.pila[-1]
        if c is p:
            break
        if isinstance(c, Menu) and not c.escapable:
            c.i = len(c.opciones) - 1
            robot.tecla(pygame.K_RETURN)
        else:
            robot.app.cerrar(c)
    if p.mision:
        p._limpiar_mision()
    p.transicion = False
    p._fin_persecucion()
    p.j.salud = p.j.salud_max
    p.j.dinero = 5000


def _empezar(robot, p, m):
    l = p.lugares[m["lugar"]]
    if p.j.veh:
        v = p.j.veh
        p.salir_vehiculo(forzado=True)
        p.quitar_vehiculo(v)
    if l.mapa != p.mundo.id:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.teletransportar(l.x, l.y)
    if p.mundo.tipo == "mar":                                    # a una misión del mar se llega embarcado, no a nado
        p._subir(p.crear_vehiculo("lancha", l.x, l.y, 0.0, None), False, callar=True)
    p.completadas = [x for x in p.completadas if x != m["id"]]
    # Los pasos que dependen de una decisión de una misión anterior (Rocaviva, 1.8.1): jugando, esa decisión ya está
    # tomada al llegar aquí. Si esta prueba no la ha tomado aún, se da por elegida la primera opción, como en _escenas.
    propias = {q.get("clave") for q in m["pasos"] if q["tipo"] == "decision"}
    for q in m["pasos"]:
        if q.get("si_clave") and q["si_clave"] not in propias and not isinstance(p.decisiones.get(q["si_clave"]), dict):
            p.decisiones[q["si_clave"]] = {"opcion": 1, "texto": "", "mision": "prueba"}
    p.iniciar_mision(m)


def _escenas(robot, p, parar_en_final=False):
    """Pasa escenas y decisiones. Con parar_en_final, se detiene en la escena tras la que ya no queda nada que hacer."""
    for _ in range(120):
        c = robot.app.pila[-1]
        ms = p.mision
        if ms and parar_en_final and isinstance(c, (Dialogo, Menu)) and c is not p:
            resto = ms["def"]["pasos"][ms["paso"]:]
            por_decidir = {q.get("clave") for q in resto if q["tipo"] == "decision"}       # tras una decisión aún por tomar puede venir más acción
            if all(q["tipo"] in HABLADOS or (not p.cumple_decision(q) and q.get("si_clave") not in por_decidir) for q in resto) and any(
                    q["tipo"] not in HABLADOS for q in ms["def"]["pasos"][:ms["paso"]]):
                return True
        if isinstance(c, Dialogo):
            robot.tecla(pygame.K_ESCAPE)
        elif isinstance(c, Menu) and c is not p and "fallida" not in c.titulo:
            c.i = 0
            robot.tecla(pygame.K_RETURN)
        elif isinstance(c, PantallaSueno):                       # el sueño de Marli: Intro lo sigue, y elige lo primero
            robot.tecla(pygame.K_RETURN)
        elif isinstance(c, PantallaGrabacion):                   # la grabación por capas: Escape la deja y pasa a la pregunta
            robot.tecla(pygame.K_ESCAPE)
        else:
            return False
    return False


def _hasta_la_accion(robot, p):
    """Pasa escenas hasta el primer tramo de acción. Falso si alguna no se acaba."""
    _escenas(robot, p)
    robot.frames(4)
    for _ in range(20):                                          # un «ve a» al sitio donde ya estás se cumple solo y abre otra escena
        if not (p.mision and _tipo(p) in HABLADOS and robot.app.pila[-1] is not p):
            return True
        _escenas(robot, p)
        robot.frames(4)
    return False


def _tipo(p):
    ms = p.mision
    return ms["def"]["pasos"][ms["paso"]]["tipo"] if ms and 0 <= ms["paso"] < len(ms["def"]["pasos"]) else None


def test_fallar_y_reintentar_en_todas_las_misiones(robot):
    p = robot.nueva_partida()
    p.cfg["sucesos"] = False
    p.cfg["adultos"] = True
    robot.app.aplicar_adultos()
    malas = []
    probadas = 0
    for m in list(p.datos["misiones"]):
        if m.get("lugar") not in p.lugares or m.get("tutorial"):
            continue
        if all(q["tipo"] in HABLADOS or (q["tipo"] == "ir" and q.get("lugar") == m["lugar"]) for q in m["pasos"]):
            continue                                             # solo escenas, o llegar a donde ya empieza (un epílogo): no hay nada que fallar
        for modo in ("detener", "morir"):
            _limpiar(robot, p)
            _empezar(robot, p, m)
            if not _hasta_la_accion(robot, p):
                malas.append((m["id"], modo, "una escena no se acaba", type(robot.app.pila[-1]).__name__))
                continue
            if not p.mision:
                malas.append((m["id"], modo, "se acaba sola al empezar"))
                continue
            tipo0, paso0 = _tipo(p), p.mision["paso"]
            if l_mapa := p.lugares[m["lugar"]].mapa:
                pass
            p.j.estrellas = 3
            (p.detener(True) if modo == "detener" else p.morir())
            for _ in range(6):
                if isinstance(robot.app.pila[-1], Dialogo):
                    robot.tecla(pygame.K_ESCAPE)
            c = robot.app.pila[-1]
            if not (isinstance(c, Menu) and "fallida" in c.titulo) or p.mision is not None:
                malas.append((m["id"], modo, tipo0, "no sale el menú de misión fallida", getattr(c, "titulo", str(c))[:80]))
                continue
            c.i = next(k for k, o in enumerate(c.opciones) if o.texto.startswith("Reintentar desde el principio"))
            robot.tecla(pygame.K_RETURN)
            _hasta_la_accion(robot, p)
            robot.frames(16)
            _hasta_la_accion(robot, p)
            if m["id"] in p.completadas:
                malas.append((m["id"], modo, tipo0, "se da por completada al reintentar"))
            elif not p.mision or p.mision["paso"] != paso0:
                malas.append((m["id"], modo, tipo0, "al reintentar no vuelve al mismo tramo", _tipo(p)))
            probadas += 1
    _limpiar(robot, p)
    assert not malas, malas
    assert probadas > 120


def test_detenido_con_solo_la_escena_final_por_leer_en_todas_las_misiones(robot):
    p = robot.nueva_partida()
    p.cfg["sucesos"] = False
    p.cfg["adultos"] = True
    robot.app.aplicar_adultos()
    malas = []
    probadas = 0
    for m in list(p.datos["misiones"]):
        if m.get("lugar") not in p.lugares or m.get("tutorial") or m.get("repetible"):
            continue
        pasos = m["pasos"]
        if pasos[-1]["tipo"] != "dialogo" or not any(q["tipo"] not in HABLADOS for q in pasos):
            continue
        if pasos[-1].get("si_clave"):                             # la escena final depende de una decisión (mrl4): no siempre se llega
            continue
        _limpiar(robot, p)
        _empezar(robot, p, m)
        en_final = False
        for _ in range(40):                                      # se dan por hechos los tramos de acción, uno a uno
            if _escenas(robot, p, parar_en_final=True):
                en_final = True
                break
            if not p.mision:
                break
            ms = p.mision
            if ms.get("veh") is not None and _tipo(p) == "entregar":
                p.quitar_vehiculo(ms["veh"])
                ms["veh"] = None
                p.gps = None
                p.app.son("llegada")
                p._siguiente_paso()
            else:
                if _tipo(p) == "robar" and ms.get("veh") is not None:
                    p.quitar_vehiculo(ms["veh"])
                    ms["veh"] = None
                if ms.get("veh_objetivo") is not None:
                    p.quitar_vehiculo(ms["veh_objetivo"])
                    ms["veh_objetivo"] = None
                p._paso_hecho()
        if not en_final or not p.mision:
            malas.append((m["id"], "no se llega a la escena final", _tipo(p)))
            continue
        ms = p.mision
        p.j.estrellas = 3
        p.detener(True)
        robot.tecla(pygame.K_ESCAPE)                             # la escena del calabozo
        if p.mision is not ms or any(isinstance(c, Menu) and "fallida" in c.titulo for c in robot.app.pila):
            malas.append((m["id"], "se falla con todo hecho"))
            continue
        _escenas(robot, p)
        if m["id"] not in p.completadas or p.mision is not None:
            malas.append((m["id"], "no se completa tras la escena final"))
        probadas += 1
    _limpiar(robot, p)
    assert not malas, malas
    assert probadas > 60
