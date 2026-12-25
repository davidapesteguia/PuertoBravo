"""La gestión de stock de tus negocios en una partida de verdad: la política de reposición, la caja común, el almacén de la
localidad, los lotes, la limpieza automática, la producción de tus plantas y la mensajería (gestion_locales.py,
almacenes_locales.py, lotes_almacenes.py y produccion_legal.py). En cada ciclo, el dinero cuadra: lo que sale de las cajas
es lo que cuesta, y las unidades ni se pierden ni aparecen."""
from juego import almacenes_locales as A, config, menus_gestion_locales as MG, dependiente as D, gestion_locales as G, locales as L, lotes_almacenes as LO, produccion_legal as PL
from juego.estado_almacenes import EstadoAlmacenes
from pruebas.test_186_clientela import _tienda


def _con_politica(robot, **opciones):
    p, l, e = _tienda(robot, llamadas_plantilla="no", **opciones)
    tope = A.tope_seccion()
    assert G.guardar_politica(p, [l.id], {**G.politica_serie(), "activa": True, "minimo": 2, "objetivo": tope, "tope_diario": 100000, "reserva": 0}) == 1
    return p, l, e


def _dinero(p, l):
    return p.j.dinero + p.j.banco + p.j.almacenes.caja + A.caja_local(p, l.id)


def _sid(p, l, e):
    return A.secciones(p, l, e)[0][0]["id"]


def _llega_todo(p):
    p.reloj += 24 * 60
    p.sis.clientela._repartos(A.minuto(p) + 10 ** 6)


def test_las_opciones_y_sus_valores_de_serie():
    for k in ("gestion_stock", "mensajeria_propia", "limpieza_automatica", "produccion_legal"):
        assert config.POR_DEFECTO[k] is True


def test_una_partida_vieja_carga_sin_politicas_ni_almacenes():
    e = EstadoAlmacenes()
    e.de_dict({"cl_repartos": []})
    assert e.politicas == {} and e.caja == 0 and e.almacenes == {} and e.fletes == {}


def test_la_politica_nunca_pide_mas_de_lo_que_cabe_y_cobra_lo_justo(robot):
    p, l, e = _con_politica(robot, reparto_negocios="al_momento")
    sid = _sid(p, l, e)
    e["genero"][sid] = 0
    p.j.almacenes.caja = 5000
    antes = _dinero(p, l)
    coste = L.coste_unidades(p, l, sid, D.AJ.entero("genero_tope"))
    p.sis.almacenes.revisar(l, e, A.minuto(p))
    assert e["genero"][sid] == D.AJ.entero("genero_tope")          # ni una unidad de más: lo que se paga, entra
    assert antes - _dinero(p, l) == coste                              # sale de las cajas justo lo que cuesta


def test_con_repartidor_lo_pagado_es_lo_que_llega(robot):
    p, l, e = _con_politica(robot)
    for k in e["genero"]:
        e["genero"][k] = 0
    p.j.almacenes.caja = 5000
    tuyo = p.j.dinero + p.j.banco
    p.sis.almacenes.revisar(l, e, A.minuto(p))
    pagado = 5000 - p.j.almacenes.caja
    esperado = sum(L.coste_unidades(p, l, k, D.AJ.entero("genero_tope")) for k in e["genero"])
    assert pagado == esperado and p.j.dinero + p.j.banco == tuyo        # nunca de tu dinero
    _llega_todo(p)
    assert all(v == D.AJ.entero("genero_tope") for v in e["genero"].values())


def test_sin_caja_no_cobra_nada_ni_de_tu_bolsillo(robot):
    p, l, e = _con_politica(robot)
    sid = _sid(p, l, e)
    e["genero"][sid] = 0
    tuyo = p.j.dinero + p.j.banco
    p.sis.almacenes.revisar(l, e, A.minuto(p))
    assert p.j.almacenes.incidencias[l.id] == "caja" and p.j.dinero + p.j.banco == tuyo and not p.sis.clientela.en_camino(l)


def test_una_politica_inactiva_no_apaga_la_reposicion_de_opciones(robot):
    p, l, e = _tienda(robot, clientela_repone="solo")
    G.guardar_politica(p, [l.id], G.politica_serie())                 # guardada, pero sin activar
    assert not p.sis.almacenes.gestionado(l.id)
    sid = _sid(p, l, e)
    e["genero"][sid] = 0
    dinero = p.j.dinero
    p.sis.clientela._agotado(l, e, {"id": sid, "nombre": "Fruta"})
    assert p.j.dinero < dinero and p.sis.clientela.en_camino(l)


def test_ciclo_almacen_compra_reparto_y_cobro_cuadra(robot):
    p, l, e = _con_politica(robot)
    sid = _sid(p, l, e)
    assert G.aportar(p, "dinero", 3000) and p.j.almacenes.caja == 3000
    assert A.configurar(p, l.mapa, 60)
    coste = A.coste_compra(p, l.mapa, sid, 30)
    assert A.comprar(p, l.mapa, sid, 30, coste) == "" and p.j.almacenes.caja == 3000 - coste
    e["genero"][sid] = 0
    for k in e["genero"]:
        if k != sid:
            e["genero"][k] = D.AJ.entero("genero_tope")
    caja = p.j.almacenes.caja
    p.sis.almacenes.revisar(l, e, A.minuto(p))
    tope = D.AJ.entero("genero_tope")
    stock = p.j.almacenes.almacenes[l.mapa]["stock"]
    assert stock[sid] == 30 - tope and caja - p.j.almacenes.caja == A.flete(None)      # del almacén: solo el flete, una vez
    _llega_todo(p)
    assert e["genero"][sid] == tope and stock[sid] + e["genero"][sid] == 30


def test_lote_y_venta_del_almacen(robot):
    p, l, e = _con_politica(robot)
    sid = _sid(p, l, e)
    p.j.almacenes.caja = 2000
    A.configurar(p, l.mapa, 40)
    A.comprar(p, l.mapa, sid, 20, A.coste_compra(p, l.mapa, sid, 20))
    e["genero"][sid] = 0
    oferta = LO.cotizar(p, l.mapa, p.dia)
    caja = p.j.almacenes.caja
    assert oferta["pagos"] and LO.confirmar(p, l.mapa, A.minuto(p), oferta)
    assert caja - p.j.almacenes.caja == sum(x[0] for x in oferta["pagos"].values())
    hechas, fallidas = LO.confirmar_todo(p, A.minuto(p), {})
    assert hechas == [] and fallidas == []
    queda = p.j.almacenes.almacenes[l.mapa]["stock"][sid]
    importe = A.precio_venta(p, l.mapa, sid, queda)
    caja = p.j.almacenes.caja
    assert A.vender(p, l.mapa, sid, queda, importe) == "" and p.j.almacenes.caja == caja + importe
    assert sid not in p.j.almacenes.almacenes[l.mapa]["stock"]


def test_la_reserva_se_queda_en_la_caja_y_se_puede_sacar(robot):
    p, l, e = _con_politica(robot)
    G.guardar_politica(p, [l.id], {**p.j.almacenes.politicas[l.id], "reserva": 300})
    assert p.sis.almacenes.reservar(l.id, 500) == 200 and A.caja_local(p, l.id) == 300
    assert G.traspasar_caja(p, l.id) == 300 and p.j.almacenes.caja == 300
    banco = p.j.banco
    assert G.retirar(p, "banco", 300) and p.j.banco == banco + 300 and p.j.almacenes.caja == 0
    assert not G.retirar(p, "banco", 1)


def test_local_que_deja_de_ser_tuyo_devuelve_reparto_y_caja(robot):
    p, l, e = _con_politica(robot)
    sid = _sid(p, l, e)
    p.j.almacenes.caja = 1000
    A.configurar(p, l.mapa, 40)
    A.comprar(p, l.mapa, sid, 10, A.coste_compra(p, l.mapa, sid, 10))
    e["genero"][sid] = D.AJ.entero("genero_tope") - 4
    oferta = A.cotizar_envio(p, l, e, sid, 4)
    assert A.enviar(p, l.id, sid, 4, oferta) == ""
    p.j.cajas[l.id] = 77
    p.j.locales.pop(l.id)                                           # ya no es tuyo
    _llega_todo(p)
    assert p.j.almacenes.almacenes[l.mapa]["stock"][sid] == 10
    assert "vuelve al almacén" in str(robot.app.voz.historial)
    banco = p.j.banco
    p.sis.almacenes._al_dia(p.dia)
    assert p.j.banco == banco + 77 and l.id not in p.j.cajas


def test_limpieza_automatica_cobra_una_vez(robot):
    p, l, e = _con_politica(robot)
    p.j.almacenes.caja = 1000
    G.poner_limpieza(p, l.id, 60)
    assert p.sis.almacenes.limpiar_al_cierre(l, 30.0, p.dia, 120)
    assert p.j.almacenes.caja == 1000 - 120
    assert not p.sis.almacenes.limpiar_al_cierre(l, 30.0, p.dia, 120)        # ese día ya está
    p.sis.almacenes.limpiado(l.id, p.dia + 1)                                   # limpiado a mano o por teléfono
    assert not p.sis.almacenes.limpiar_al_cierre(l, 30.0, p.dia + 1, 120)


def test_la_produccion_va_a_los_estantes_y_cuesta_materia_prima(robot, monkeypatch):
    p, l, e = _con_politica(robot)
    sid = _sid(p, l, e)
    planta = next(x for x in p.lugares.values() if x.tipo == "negocio" and x.mapa == l.mapa and x.id != l.id)
    p.j.propiedades.append(planta.id)
    monkeypatch.setitem(PL.PRODUCCION, planta.id, {"id": planta.id, "seccion": sid, "ritmo": 5, "coste_pct": 50})
    e["genero"][sid] = 0
    p.j.almacenes.caja = 1000
    p.sis.produccion._al_dia(p.dia + 1)
    precio = A.catalogo(p, l.mapa)[sid][1]
    assert e["genero"][sid] == 5 and p.j.almacenes.caja == 1000 - int(round(5 * precio * 0.5))
    p.sis.produccion._al_dia(p.dia + 1)                                         # una vez por noche
    assert e["genero"][sid] == 5


def test_los_fletes_de_tu_mensajeria_entran_una_vez(robot, monkeypatch):
    p, l, e = _con_politica(robot)
    mensajeria = next(x for x in p.lugares.values() if x.tipo == "negocio" and x.id != l.id)
    p.j.propiedades.append(mensajeria.id)
    monkeypatch.setattr(A, "mensajeria_propia", lambda p_, mid: mensajeria)
    A.anotar_flete(p, l.mapa, 20, None)
    p.j.cobro_negocios = "banco"
    banco = p.j.banco
    p.repartir_ingresos_negocios(0, {})
    assert p.j.banco == banco + 20 and p.j.almacenes.fletes == {}
    banco = p.j.banco
    p.repartir_ingresos_negocios(0, {})
    assert p.j.banco == banco


def _ultima_empresa(p):
    return p.j.clientela.repartos[-1]["empresa"]


def test_tu_mensajeria_lleva_a_veces_el_genero_que_encargas_y_el_porte_vuelve_a_ti(robot, monkeypatch):
    from juego import clientela as C
    p, l, e = _tienda(robot)
    mensajeria = p.lugares.get("of_mensajeria") or next(x for x in p.lugares.values() if x.tipo == "negocio" and x.id != l.id)
    p.j.propiedades.append(mensajeria.id)
    monkeypatch.setattr(A, "mensajeria_propia", lambda p_, mid: mensajeria if mid == l.mapa else None)
    sid = _sid(p, l, e)
    C.AJ.n["reparto_propio_pct"] = 100
    p.sis.clientela._pedir(l, {}, coste=200, sumar={sid: 1})
    porte = int(200 * C.AJ("reparto_propio_porte_pct") / 100.0)
    assert _ultima_empresa(p) == mensajeria.nombre and p.j.almacenes.fletes == {mensajeria.id: porte}
    assert "se queda en casa" in robot.dicho()
    p.j.cobro_negocios = "banco"
    banco = p.j.banco
    p.repartir_ingresos_negocios(0, {})
    assert p.j.banco == banco + porte and p.j.almacenes.fletes == {}         # vuelve a ti a medianoche, una vez
    C.AJ.n["reparto_propio_pct"] = 0                          # no siempre: las de fuera siguen trabajando
    p.sis.clientela._pedir(l, {}, coste=200, sumar={sid: 1})
    assert _ultima_empresa(p) in C.AJ.lista("repartidores") and p.j.almacenes.fletes == {}
    C.AJ.n["reparto_propio_pct"] = 35


def test_sin_mensajeria_tuya_el_genero_lo_lleva_una_empresa_de_fuera(robot):
    from juego import clientela as C
    p, l, e = _tienda(robot)
    assert A.mensajeria_propia(p, l.mapa) is None
    C.AJ.n["reparto_propio_pct"] = 100
    p.sis.clientela._pedir(l, {}, coste=200, sumar={_sid(p, l, e): 1})
    assert _ultima_empresa(p) in C.AJ.lista("repartidores") and p.j.almacenes.fletes == {}
    C.AJ.n["reparto_propio_pct"] = 35


def test_la_mensajeria_relampago_comprada_es_tu_mensajeria(robot):
    p, l, e = _tienda(robot)
    m = p.lugares.get("of_mensajeria")
    if m is None:
        import pytest
        pytest.skip("Sin el mod Oficios y recados no está la Mensajería Relámpago")
    p.j.propiedades.append(m.id)
    assert A.mensajeria_propia(p, m.mapa) is m


def test_en_un_servidor_no_hay_nada(robot):
    p, l, e = _con_politica(robot)
    p.en_servidor = True
    try:
        assert not A.activo(p) and not p.sis.almacenes.gestionado(l.id) and not G.aportar(p, "dinero", 10)
    finally:
        p.en_servidor = False


def test_con_la_opcion_en_no_vuelve_lo_de_siempre(robot):
    p, l, e = _con_politica(robot, gestion_stock=False)
    assert not p.sis.almacenes.gestionado(l.id)


def _abrir(robot, empieza):
    m = robot.app.pila[-1]
    o = next(o for o in m.opciones if o.texto.startswith(empieza))
    assert o.ayuda
    o.accion()
    return robot.app.pila[-1]


def test_los_menus_del_movil_se_recorren_con_su_ayuda(robot):
    p, l, e = _con_politica(robot)
    p.j.almacenes.caja = 500
    A.configurar(p, l.mapa, 40)
    ops = MG.opciones_movil(p)
    assert len(ops) == 1 and ops[0].ayuda
    ops[0].accion()
    raiz = robot.app.pila[-1]
    assert all(o.ayuda for o in raiz.opciones)
    m = _abrir(robot, "Todos los negocios")
    assert any(l.nombre in o.texto for o in m.opciones)
    m.opciones[0].accion()
    detalle = robot.app.pila[-1]
    assert all(o.ayuda for o in detalle.opciones) and any(o.texto.startswith("Guardar la política") for o in detalle.opciones)
    robot.app.cerrar(detalle)
    robot.app.cerrar(m)
    caja = _abrir(robot, "Caja común")
    assert any("500 euros" in o.texto for o in caja.opciones)
    robot.app.cerrar(caja)
    alm = _abrir(robot, "Almacenes por localidad")
    alm.opciones[0].accion()
    menu = robot.app.pila[-1]
    assert any(o.texto.startswith("Ocupación") for o in menu.opciones) and all(o.ayuda for o in menu.opciones)
    _abrir(robot, "Reponer lo que falta")
