"""Entrar en un lugar: casas, tiendas, armerías, surtidores, comida, hospital, comisaría, talleres, desguaces, negocios, bares y casino.

Sale de juego/menus_juego.py (issue 102, 1.8.5). menus_juego lo vuelve a importar: todo se llama como antes."""
from . import cocina_negocios, contenido
from .i18n import tr
import random
from . import mundo as M
from .combate import ayuda_arma, ficha_corta
from .menus import Menu, Opcion
from .suenos import regalado_a
from . import recuperar_regalo
from . import armas_categorias, trucos_mundo
from . import oficios_jugados
from . import bingo, tragaperras
from . import menus_carretera, menus_contrabando
from . import locales, venta_lugares
from . import taxi_alquilado
from . import gasolinera_propia, gato_casa, heridas
from . import vehiculos_electricos as EL
from .formato import euros


# ========================================================================= lugares
def cerrado_hasta(p, l):
    """Qué misión abre un sitio cerrado hasta completarla (foro 978: no se sabía por qué seguía cerrado)."""
    m = next((x for x in p.datos["misiones"] if x["id"] == l.get("requiere")), None)
    if m is None:
        return ""
    if not p.cumple_decision(m):
        return " " + tr("Con lo que has decidido en la historia, este sitio ya no se abrirá para ti.")
    q = p.lugares.get(m.get("lugar"))
    if q is None:
        return " " + tr("Se abre al completar la misión «{titulo}».").format(titulo=m.get("titulo", ""))
    return " " + tr("Se abre al completar la misión «{titulo}», que se coge en {lugar}.").format(titulo=m.get("titulo", ""), lugar=q.nombre)


def lugar(p, l):
    app = p.app
    j = p.j
    if not p.lugar_abierto(l):
        app.son("error")
        app.decir(tr('{nombre}. Está cerrado: aquí todavía no te conocen.').format(nombre=(l.nombre)) + cerrado_hasta(p, l), True)
        return
    if p.entrada_vetada(l):                                      # lo atracaste hace poco: no te abren, o llaman a la policía
        return
    portero = p.portero_no_deja(l)                               # oliendo mal, en el club o el casino no entras (necesidades.py)
    if portero:
        app.son("error")
        app.decir(f"{l.nombre}. {portero}", True)
        return
    from . import encuentros
    abierto, cerrado_txt = encuentros.local_abierto(p, l)        # con los horarios de los locales, cada uno abre a sus horas
    if not abierto:
        app.son("error")
        app.decir(cerrado_txt, True)
        return
    if p.hon_negativa(l):                                        # con el nivel exigente, donde te evitan hay comercios que no te atienden
        return
    en_coche = j.veh is not None
    if p.sis.mar_abierto.es_suyo(l):                             # el paso a alta mar y el barco faro (mar_abierto.py)
        if en_coche and abs(j.veh.vel) > 3 and l.get("mar_abierto") != "paso":
            app.decir(tr("Detén el vehículo primero."), True)
            return
        p.sis.mar_abierto.menu_lugar(p, l)
        return
    if en_coche and p.sis.ventanilla_comida.atiende(l):          # pedir comida sin bajarte (ventanilla_comida.py)
        p.sis.ventanilla_comida.abrir(l)
        return
    if en_coche and p.sis.negocios_mas.abrir_en_vehiculo(l):     # un lavadero: se entra con el vehículo
        return
    from .combustible import tiene_surtidor
    if en_coche and tiene_surtidor(l) and p.gasta(j.veh):
        pass                                                     # en una gasolinera se reposta sin bajarse
    elif en_coche and not p.truco_en_vehiculo_al_sitio() and l.tipo not in ("taller", "desguace", "casa", "casa_pareja", "carrera", "salida", "muelle", "estacion", "embarcadero", "pesca", "monumento", "helipuerto", "tesoro", "aeropuerto", "tranvia", "tren",
                                     "exportacion", "escondite", "solar", "materiales", "obra_ajena"):      # al solar, al almacén y a la obra, con la furgoneta (constructor.py)
        app.decir(tr('{nombre}. Bájate del vehículo con F para entrar.').format(nombre=(l.nombre)), True)
        return
    if en_coche and abs(j.veh.vel) > 3 and not p.truco_en_vehiculo_al_sitio():
        app.decir(tr("Detén el vehículo primero."), True)
        return
    p.entrar_bajo_techo(l)                                       # si te sigue el helicóptero de la policía, al entrar deja de verte
    from . import menus_lugares as ml
    f = {"casa": _casa, "casa_pareja": _casa, "armeria": _armeria, "tienda": _tienda, "farmacia": _farmacia, "comida": _comida,
         "pizzeria": _comida, "hospital": _hospital, "comisaria": _comisaria, "taller": _taller,
         "desguace": _desguace, "casino": _casino, "bar": _bar, "negocio": _negocio, "taxi": _taxi,
         "carrera": _carrera, "periodico": _periodico, "salida": ml.salida, "estacion": ml.estacion,
         "embarcadero": ml.embarcadero, "muelle": ml.muelle, "pesca": ml.punto_pesca, "nautica": ml.nautica,
         "concesionario": ml.concesionario, "banco": ml.banco, "loteria": ml.loteria, "empenos": ml.empenos,
         "pescaderia": ml.pescaderia, "gimnasio": ml.gimnasio, "ropa": ml.ropa, "cine": ml.cine,
         "hotel": ml.hotel, "taberna": ml.taberna, "tranvia": ml.tranvia, "tren": ml.tren, "aeropuerto": ml.aeropuerto}.get(l.tipo)
    if l.tipo in ("helipuerto", "protectora", "feria", "tesoro"):
        from . import menus_extra as mx
        f = {"helipuerto": mx.helipuerto, "protectora": mx.protectora, "feria": mx.feria, "tesoro": mx.tesoro}[l.tipo]
    if l.tipo in ("club", "proveedor"):
        from . import menus_adultos as ma
        f = {"club": ma.club, "proveedor": ma.proveedor}[l.tipo]
    if l.tipo in ("empleo", "academia", "ong"):
        from . import menus_vida as mv
        f = {"empleo": mv.empleo, "academia": mv.academia, "ong": mv.ong}[l.tipo]
    if l.tipo in ("exportacion", "contrabando", "taller_armas", "escondite"):          # los negocios del crimen (imperio.py)
        from . import menus_imperio as mi
        f = {"exportacion": mi.exportacion, "contrabando": mi.contrabando, "taller_armas": mi.taller_armas, "escondite": mi.escondite}[l.tipo]
    if l.tipo in ("sede_banda", "base_rival"):                    # tus sedes y las bases rivales (sedes_banda.py, 1.8.5)
        f = p.sis.sedes.menu_lugar
    from . import iglesias
    if f is None and iglesias.es_suyo(p, l):                     # una iglesia o la congregación (iglesias.py, menus_iglesia.py)
        from . import menus_iglesia
        f = menus_iglesia.menu_lugar
    from . import ciudad_viva
    if f is None and ciudad_viva.es_suyo(p, l):                  # el estadio, la universidad o la biblioteca (ciudad_viva.py, 1.8.1)
        f = ciudad_viva.menu_lugar
    from . import trabajos_mundo
    if f is None and trabajos_mundo.es_suyo(p, l):               # la mina, la cooperativa del campo o la terminal del ferry (issue 68)
        from . import menus_trabajos_mundo
        f = menus_trabajos_mundo.menu_lugar
    from . import museos
    if f is None and museos.es_suyo(p, l):                       # un museo o el cementerio (museos.py, menus_museo.py)
        from . import menus_museo
        f = menus_museo.menu_lugar
    from . import constructor
    if f is None and constructor.es_suyo(p, l):                  # urbanismo, inmobiliaria, almacén de materiales, la obra de otros y tu solar (constructor.py, issue 91)
        from . import menus_constructor
        f = menus_constructor.menu_lugar
    from . import joyeria
    if f is None and joyeria.es_suyo(p, l):                      # una joyería: tasar, vender, comprar, encargar, tallar y el taller (joyeria.py, 1.8.4)
        from . import menus_joyeria
        f = menus_joyeria.menu_lugar
    if f is None and menus_carretera.es_suyo(p, l):             # la central de cargas y el parque de rampas (issue 156)
        f = menus_carretera.menu_lugar
    if f is None and p.sis.marli.es_suyo(l):                     # la cabaña de Marli, la curandera (marli_menus.py)
        f = p.sis.marli.menu_lugar
    if f is None and not en_coche and p.alc_es_despacho(l):      # el ayuntamiento: el registro, tu despacho, y lo que ya había (alcaldia.py, 1.8.4, issue 87)
        from . import menus_alcaldia
        f = menus_alcaldia.menu_lugar
    from . import justicia
    if f is None and justicia.es_juzgado(p, l):                   # los juzgados: tu juicio, o entregarte (justicia.py, menus_justicia.py)
        from . import menus_justicia
        f = menus_justicia.menu_juzgado
    from . import menus_mejoras
    if f is None and not en_coche and menus_mejoras.tiene_menu(p, l):     # los juzgados con un divorcio pendiente, sin el juicio y la cárcel (divorcio.py)
        f = menus_mejoras.menu_lugar
    from . import menus_familia
    if f is None and not en_coche and menus_familia.tiene_menu(p, l):     # los servicios sociales con una adopción a medias (familia.py)
        f = menus_familia.menu_lugar
    from . import menus_mente_vida
    if f is None and not en_coche and menus_mente_vida.tiene_menu(p, l):  # la notaría: el testamento (vida_sigue.py, 1.8.3)
        f = menus_mente_vida.menu_lugar
    from . import acrobacias
    if f is None and not en_coche and l.id in acrobacias.SALTOS_EDIFICIO:     # un sitio alto desde el que se salta en paracaídas (issue 58)
        f = acrobacias.menu_edificio
    if f is None and not en_coche and __import__("juego.nochevieja", fromlist=["x"]).es_suyo(p, l):     # la plaza en Nochevieja (nochevieja.py, 1.8.4, foro)
        f = __import__("juego.nochevieja", fromlist=["x"]).menu_lugar
    if f is None and not en_coche and p.sis.civica.es_suyo(l):        # el Parque de bomberos o los juzgados sin otro menú (vida_civica.py)
        f = p.sis.civica.menu_lugar
    if f is None and not en_coche and p.sis.naturaleza.es_sitio(l):  # un sitio de naturaleza o una cuadra: pasear, observar, escuchar, montar (naturaleza.py)
        f = _sitio_naturaleza
    if f is None and p.vida_realista() and p.tiene_fuente(l):        # en un parque o una plaza hay una fuente (necesidades.py)
        _menu_lugar(p, l, [Opcion(l.desc or l.nombre, ayuda=tr("Cómo es este sitio. Intro lo vuelve a leer.")), Opcion(tr("Beber agua de la fuente"), lambda: app.decir(p.beber_en_fuente(), True),
                                                                ayuda=tr("Gratis. Quita la sed, con la vida realista."))])
        return
    if f is None:
        from . import ocio
        if not en_coche and ocio.menu_lugar(p, l, mas=bool(oficios_jugados.extras(p, l))):      # la bolera, el club deportivo, el hipódromo, el coto o el campo de golf
            oficios_jugados.en_menu(p, l, app.pila[-1])          # con el fútbol del club, la equitación del hipódromo, montar en el coto...
            return
        if not en_coche and oficios_jugados.extras(p, l):        # un sitio sin menú propio en el que se hace algo: alquilar una bici en la plaza Mayor
            _menu_lugar(p, l, [Opcion(l.desc or l.nombre, ayuda=tr("Cómo es este sitio. Intro lo vuelve a leer."))])
            return
        app.decir(f"{l.nombre}. {l.desc}", True)
        return
    arriba = app.pila[-1] if app.pila else None
    if p.acompanante and l.tipo in ("casa", "casa_pareja"):  # llegar juntos a casa: antes de que te reciba nadie (issue 29)
        from . import sistemas
        sistemas.visita_con_acompanante(p, l)
    if not en_coche and l.tipo not in ("salida", "muelle", "embarcadero", "estacion", "pesca", "tesoro", "helipuerto", "carrera", "taxi", "tranvia", "tren", "aeropuerto", "escondite"):
        p.entrar_interior(l)
    f(p, l)
    if app.pila and app.pila[-1] is not arriba:
        oficios_jugados.en_menu(p, l, app.pila[-1])              # los menús que no pasan por _menu_lugar: los oficios, los deportes, los alquileres...
    p.sis.civica.tras_menu_lugar(l, en_coche)                    # rescates, juicios y la redacción, en el menú del sitio (vida_civica.py)
    if app.pila and app.pila[-1] is p:
        p.salir_interior(silencio=True)
    elif not en_coche and app.pila and isinstance(app.pila[-1], Menu):
        p.sis.ambiente_interiores.vestibulo(l)                   # la estación y el aeropuerto: se abren sin puerta, y suenan por dentro
        from . import atracos, sistemas
        sistemas.con_recorrido(p, l, app.pila[-1], Opcion)
        atracos.con_atraco(p, l, app.pila[-1], Opcion)           # todo local con caja en los datos se puede atracar
        if p.vida_realista() and p.tiene_fuente(l):              # y si tiene fuente, se bebe (necesidades.py)
            app.pila[-1].opciones.insert(max(0, len(app.pila[-1].opciones) - 1),
                                         Opcion(tr("Beber agua de la fuente"), lambda: app.decir(p.beber_en_fuente(), True), ayuda=tr("Gratis. Quita la sed, con la vida realista.")))
        from . import menus_capo
        menus_capo.opciones_lugar(p, l, app.pila[-1])            # cajero, fichas del casino y gestor (capo.py)
        from . import menus_imperio
        menus_imperio.opciones_lugar(p, l, app.pila[-1])         # sabotear los camiones o el local de una empresa de la bolsa (imperio.py)
        if f is not acrobacias.menu_edificio:
            acrobacias.con_salto(p, l, app.pila[-1], Opcion)     # desde lo alto de un hotel, por ejemplo, se salta en paracaídas
        from . import locales
        locales.opciones_lugar(p, l, app.pila[-1])               # trabajar de dependiente, y tomar un local o llevarlo (issue 55)
        from . import tactica
        tactica.opciones_lugar(p, l, app.pila[-1])               # el encargo de suministro: entregar, comprar, asaltar o producir (tactica.py)
        from . import menus_vida_prot
        menus_vida_prot.opciones_lugar(p, l, app.pila[-1])       # la peluquería, la barbería, los tatuajes y el láser (issue 60)
        menus_mejoras.opciones_lugar(p, l, app.pila[-1])         # ceder un negocio tuyo (issue 74) y el divorcio en los juzgados (1.8.2)
        menus_familia.opciones_lugar(p, l, app.pila[-1])         # el embarazo, el parto y el médico en el hospital; la adopción (familia.py)
        menus_mente_vida.opciones_lugar(p, l, app.pila[-1])      # la terapia, la lavandería y la lavadora de casa (mente.py, vida_sigue.py, 1.8.3)
        __import__("juego.menus_constructor", fromlist=["x"]).opciones_lugar(p, l, app.pila[-1])     # lo que construiste: obras, averías, seguro y cuarto secreto (issue 91)
        __import__("juego.nochevieja", fromlist=["x"]).opciones_lugar(p, l, app.pila[-1])     # en Nochevieja, vivirla en la plaza con los tuyos (1.8.4, foro)
    # el menú del local: lo de abajo se le añade solo si sigue arriba (una cita interactiva abre el suyo encima)
    menu_local = app.pila[-1] if not en_coche and app.pila and isinstance(app.pila[-1], Menu) and app.pila[-1] is not p else None
    if p.acompanante:
        from . import sistemas
        sistemas.visita_con_acompanante(p, l)
        if p.acompanante and menu_local is not None and app.pila[-1] is menu_local:
            sistemas.con_acompanante_en_local(p, l, menu_local, Opcion)       # invitarle a algo o regalarle un décimo
    if l.tipo in ("bar", "taberna") and menu_local is not None and app.pila[-1] is menu_local:
        from . import sistemas
        sistemas.con_cartas(p, menu_local, Menu, Opcion)
    if menu_local is not None and app.pila[-1] is menu_local:
        from . import ocio
        ocio.con_ocio(p, l, menu_local)                          # billar, dardos, pulsos, póquer, licencias y la venta de la caza (1.8.0)
        from . import ocio_mesa
        ocio_mesa.con_mesa(p, l, menu_local)                     # brisca, tute, mus, parchís, ajedrez, el karaoke y el tablón de los torneos (1.8.3)


def menu_acrobacias(p):
    """El móvil: saltos con rampa, medallas de las escuelas, paracaidismo, carreras aéreas y pecios (issue 58)."""
    from . import acrobacias, escuelas, pecios
    app, j = p.app, p.j

    def saltos():
        ops = [Opcion(r["nombre"] + (tr(": hecho") if r["id"] in j.saltos else tr(". Pista: {pista}").format(pista=r["pista"]) if r["pista"] else tr(": sin hacer")),
                      ayuda=tr("Un salto con rampa. Los que te faltan dicen dónde buscarlos.")) for r in acrobacias.RAMPAS]
        app.abrir(Menu(app, p.saltos_txt(), ops or [Opcion(tr("No hay saltos"), ayuda=tr("En estos datos no hay rampas."))]))

    def retos():
        ops = [Opcion(tr("{nombre}: {m}").format(nombre=r["nombre"], m=escuelas.medalla_txt((j.retos.get(r["id"]) or {}).get("m"))),
                      ayuda=tr("Un reto de la escuela de vuelo o de la de navegación. Se hacen en los aeropuertos y helipuertos, y en los embarcaderos.")) for r in escuelas.RETOS]
        app.abrir(Menu(app, p.medallas_txt(), ops or [Opcion(tr("No hay retos"), ayuda=tr("En estos datos no hay retos."))]))

    def dianas():
        ops = [Opcion(tr("{nombre}: tu mejor marca, {n} puntos").format(nombre=d["nombre"], n=int(j.paracaidismo.get(d["id"], 0))),
                      ayuda=tr("Una diana para tomar tierra con el paracaídas.")) for d in acrobacias.DIANAS]
        app.abrir(Menu(app, tr("Paracaídas: llevas {n}").format(n=j.paracaidas), ops or [Opcion(tr("No hay dianas"), ayuda=tr("En estos datos no hay dianas."))]))

    def hallazgos():
        ops = []
        for pe in pecios.PECIOS:
            n = sum(1 for c in pe["cosas"] if pe["id"] + ":" + c["id"] in j.pecios)
            ops.append(Opcion(tr("{nombre}: {n} de {t}").format(nombre=pe["nombre"], n=n, t=len(pe["cosas"])),
                              ayuda=", ".join(c["nombre"] for c in pe["cosas"] if pe["id"] + ":" + c["id"] in j.pecios) or tr("Aún no has sacado nada de este pecio.")))
        app.abrir(Menu(app, p.pecios_txt(), ops or [Opcion(tr("No hay pecios"), ayuda=tr("En estos datos no hay pecios."))]))
    aire = [c for c in p.datos["carreras"] if c.get("tipo") == "aire"]
    app.abrir(Menu(app, tr("Acrobacias, medallas y buceo"), [
        Opcion(lambda: p.saltos_txt(), saltos, ayuda=tr("La lista de los saltos con rampa: los hechos y, de los que faltan, una pista.")),
        Opcion(lambda: p.medallas_txt(), retos, ayuda=tr("Tu mejor medalla en cada reto de las escuelas.")),
        Opcion(lambda: tr("Paracaídas: llevas {n}. Saltos hechos: {s}").format(n=j.paracaidas, s=j.stats.get("saltos_paracaidas", 0)), dianas, ayuda=tr("Tus mejores marcas en cada diana.")),
        Opcion(lambda: tr("Carreras aéreas ganadas: {n} de {t}").format(n=sum(1 for c in aire if c["id"] in j.stats["carreras"]), t=len(aire)), ayuda=tr("Se corren desde los aeropuertos y los helipuertos.")),
        Opcion(lambda: p.pecios_txt() + (tr(". Tienes el equipo de buceo con propulsor") if j.equipo_buceo else tr(". El equipo de buceo con propulsor se compra en las tiendas náuticas")), hallazgos,
               ayuda=tr("Lo que has sacado de cada pecio del fondo del mar."))]))


def menu_agua(p):
    """El móvil: cómo está el agua de cada zona, lo que has sacado de ella y la bolsa de basura (issue 67)."""
    from . import limpieza as L
    app = p.app
    d = p.limpieza_estado()
    zonas = list(L.ZONAS) + [p.limpieza_zona_id(i) for i in d["zonas"] if ":" in i]
    ops = [Opcion(tr("Bolsa de basura: ") + (", ".join(x.get("n", "") for x in d["bolsa"]) if d["bolsa"] else tr("vacía")),
                  ayuda=tr("Lo que has sacado con la caña y no es un pez. Se deja en un contenedor del puerto o de la lonja: la cooperativa paga un poco o, si no cobras, sube tu prestigio."))]
    def gps(z):
        def f():
            from . import menus_extra
            if p._limpieza_sitio_aqui(z) is not None and p.mundo.tipo == "mar" and not any(s["xy"] for s in z["sitios"] if s["mapa"] == p.mundo.id):
                return app.decir(tr("Ya estás en {zona}: aquí mismo se limpia.").format(zona=z["nombre"]), True)
            menus_extra._volver_al_juego(p)
            if not p.limpieza_gps_zona(z):
                app.son("error")
                p.decir(tr("No encuentro cómo llevarte a {zona}.").format(zona=z["nombre"]), True)
        return f
    for z in [z for z in zonas if z]:
        kg = L._num(d["kilos"].get(z["id"]), 0.0)
        ops.append(Opcion(tr("{zona}: {estado}. Has sacado {kilos}. Intro lo marca en el GPS").format(zona=z["nombre"][:1].upper() + z["nombre"][1:], estado=L.estado_txt(p.limpieza_valor(z)), kilos=L.kilos_txt(kg)),
                          gps(z),
                          ayuda=tr("Cuanto más limpia está, menos basura sacas pescando y más peces buenos pican. Si nadie limpia, empeora un poco cada día. "
                                   "Intro marca en el GPS dónde se limpia esa agua: en el mar, su zona; en tierra, su embarcadero o su punto de pesca, "
                                   "donde se empieza la limpieza. Si está en otra localidad, te guía hasta el camino.")))
    app.abrir(Menu(app, p.limpieza_txt(), ops))


def _menu_lugar(p, l, ops, intro=None):
    ops = __import__("juego.golpes_oficios", fromlist=["x"]).con_lugar(p, l, ops)      # uniformes, retos a navaja, sitios, materiales, asignaturas (1.8.3)
    ops = oficios_jugados.con_lugar(p, l, ops)                   # trabajar de enfermero, abogado, socorrista... (1.8.6, issue 141)
    m = Menu(p.app, lambda: tr('{nombre}. Tienes {dinero} euros').format(nombre=(l.nombre), dinero=(p.j.dinero)), ops, intro=intro)
    p.app.abrir(m)
    return m


def _sitio_naturaleza(p, l):
    """Un camino, un prado, la ribera, la espesura, las dunas o una cuadra: lo que se hace lo ponen los subsistemas (naturaleza y deportes)."""
    _menu_lugar(p, l, [Opcion(l.desc or l.nombre, ayuda=tr("Cómo es este sitio. Intro lo vuelve a leer."))])


def _comprar_comida(p, c, factor=1.0):
    """Comer o beber en el local. Lo de una carta (vida.json, cartas) dice en los datos cuánta hambre y cuánta sed quita;
    lo de la lista general de comidas, solo la salud, y el hambre la quita el comer."""
    de_carta = "hambre" in c or "sed" in c
    bebida = c.get("tipo") == "bebida"

    def f():
        precio = int(c["precio"] * factor)
        j = p.j
        if de_carta:
            apetece = p.vida_realista() and ((j.hambre >= 15 and c.get("hambre", 0) > 0) or (j.sed >= 15 and c.get("sed", 0) > 0))
        else:
            apetece = p.vida_realista() and j.hambre >= 15           # con vida realista se come por hambre, aunque la salud esté entera
        from . import cafeina
        apetece = apetece or (cafeina.unidades(c) > 0 and cafeina.activo(p))     # un café se toma sin sed (cafeina.py, 1.8.4)
        if j.salud >= j.salud_max and not apetece:
            if not p.vida_realista():
                p.app.decir(tr("No tienes hambre: tu salud está al máximo."), True)
            elif bebida:
                p.app.decir(tr("Ahora no tienes sed. La tecla V te dice cómo vas de hambre, de sed y de sueño."), True)
            else:
                p.app.decir(tr("Ahora no tienes hambre. La tecla V te dice cómo vas de hambre y de sueño."), True)
            return
        if p.pagar(precio):
            j.salud = min(j.salud_max, j.salud + c.get("salud", 0))
            if de_carta:
                p.mez.sonar("beber" if bebida else "comer", cat="interfaz")      # sin el hambre de serie de p.son: la dicen los datos
                p.tomar(c.get("hambre", 0), c.get("sed", 0))
            else:
                p.son("comer", cat="interfaz")
            cafe = cafeina.tomar(p, c)                           # el café, el té o la bebida energética (cafeina.py, 1.8.4)
            p.sis.salud.al_comer(c, getattr(p, "_local", None))      # lo de un puesto de la calle a veces sienta mal (salud.py)
            p.app.decir(tr('{nombre}. Salud {int}.{hambre}').format(nombre=(c['nombre']), int=(int(j.salud)), hambre=(p.necesidades_txt())) + cafe, True)
    return f


def carta_de(p, l):
    """Los platos y bebidas de la carta de un local (su campo «carta», de la sección cartas de vida.json), o None si no
    tiene: entonces sirve la lista general de comidas, como siempre."""
    cid = l.get("carta")
    if not cid:
        return None
    carta = next((c for c in p.datos.get("cartas", []) if isinstance(c, dict) and c.get("id") == cid), None)
    platos = [x for x in (carta or {}).get("platos", []) if isinstance(x, dict) and x.get("nombre") and x.get("precio") is not None]
    return platos or None


def _que_quita(p, c):
    """Lo que hace un plato de la carta, para su ayuda: cuánta hambre y sed quita y cuánta salud da."""
    partes = []
    if p.vida_realista():
        for clave, nombre in (("hambre", tr("hambre")), ("sed", tr("sed"))):
            v = int(c.get(clave, 0) or 0)
            if v:
                partes.append(tr("le quita {v} de 100 a tu {nombre}").format(v=v, nombre=nombre))
    if c.get("salud"):
        partes.append(tr("te da {v} de salud").format(v=int(c["salud"])))
    txt = (c.get("desc", "") + " ") if c.get("desc") else ""
    return txt + (tr("Se toma al momento: ") + ", ".join(partes) + "." if partes else tr("Se toma al momento.")) + __import__("juego.cafeina", fromlist=["x"]).ayuda_txt(p, c)


def opciones_carta(p, l, factor=1.0):
    """Las opciones del menú para pedir lo de la carta del local."""
    cn = p.sis.cocina_negocios
    return [Opcion(lambda c=c: tr('{nombre}: {int} euros').format(nombre=(c['nombre']), int=(int(c['precio'] * factor))) + (tr(". Hoy no queda") if cn.falta_para(l, c.get("id")) else ""),
                   _pedir_plato(p, l, c, factor), ayuda=_que_quita(p, c)) for c in (carta_de(p, l) or [])]


def _pedir_plato(p, l, c, factor):
    """En un negocio tuyo, lo que pides sale de su cocina, y lo que no se puede hacer no se sirve (cocina_negocios.py)."""
    comprar = _comprar_comida(p, c, factor)

    def f():
        cn = p.sis.cocina_negocios
        falta = cn.falta_para(l, c.get("id"))
        if falta:
            p.app.son("error")
            return p.app.decir(tr("No se puede servir: en tu cocina falta {lista}.").format(lista=cocina_negocios.junta(falta)), True)
        antes = p.j.dinero + p.j.banco
        comprar()
        if p.j.dinero + p.j.banco < antes:
            cn.servido_a_ti(l, c.get("id"))
        return None
    return f


def opcion_pedir_carta(p, l):
    """En un bar o una taberna con carta: pedir algo de comer o de beber, en un submenú."""
    if not carta_de(p, l):
        return []
    factor = p.mercado("comida", l.id)

    def abrir():
        mm = Menu(p.app, lambda: tr('La carta de {nombre}. Tienes {dinero} euros').format(nombre=(l.nombre), dinero=(p.j.dinero)),
                  opciones_carta(p, l, factor) + _agua(p) + [Opcion(tr("Volver"), lambda: p.app.cerrar(mm))])
        p.app.abrir(mm)
    return [Opcion(tr("Pedir de la carta: algo de comer o de beber"), abrir, ayuda=tr("Lo que sirven aquí, con su precio. Cada cosa dice cuánta hambre y cuánta sed quita con la vida realista, y cuánta salud da."))]


def _comprar_walkman(p):
    o = next((x for x in p.datos["objetos"] if x["id"] == "walkman"), {"nombre": tr("Reproductor con auriculares"), "precio": 75, "desc": ""})

    def f():
        if p.j.objetos.get("walkman"):
            p.app.decir(tr("Ya tienes uno. Se enciende con Mayúsculas R, a pie."), True)
        elif p.pagar(o["precio"]):
            p.j.objetos["walkman"] = 1
            p.son("dinero", cat="interfaz")
            p.app.decir(tr('{nombre} comprado. A pie, Mayúsculas R lo enciende y cambia de emisora.').format(nombre=(o['nombre'])), True)
    return Opcion(lambda: tr('{nombre}: {precio} euros').format(nombre=(o['nombre']), precio=(o['precio'])) + (tr(". Ya lo tienes") if p.j.objetos.get("walkman") else ""), f, ayuda=o.get("desc", ""))


def _comprar_escaner(p):
    """El escáner de frecuencias de la policía (issue 56): con él, cuando te buscan, oyes la radio de la policía."""
    o = next((x for x in p.datos["objetos"] if x["id"] == "escaner"), {"nombre": tr("Escáner de frecuencias de la policía"), "precio": 450, "desc": ""})

    def f():
        if p.j.objetos.get("escaner"):
            p.app.decir(tr("Ya tienes uno. Cuando te busque la policía, oirás lo que dicen."), True)
        elif p.pagar(o["precio"]):
            p.j.objetos["escaner"] = 1
            p.son("dinero", cat="interfaz")
            p.app.decir(tr('{nombre} comprado. Cuando te busque la policía, oirás su radio: la emisora suena y el juego dice lo que hablan.').format(nombre=(o['nombre']))
                        + ("" if p.cfg["radio_policia"] else tr(" Ahora mismo la radio de la policía está quitada en Opciones, La calle.")), True)
    return Opcion(lambda: tr('{nombre}: {precio} euros').format(nombre=(o['nombre']), precio=(o['precio'])) + (tr(". Ya lo tienes") if p.j.objetos.get("escaner") else ""), f, ayuda=o.get("desc", ""))


def _comprar_objeto(p, ident):
    if ident == "chaleco":                                       # se lleva puesto (proteccion_piezas.py)
        return p.sis.proteccion.opcion_chaleco()
    o = next(x for x in p.datos["objetos"] if x["id"] == ident)

    def f():
        if p.pagar(o["precio"]):
            p.j.objetos[ident] = p.j.objetos.get(ident, 0) + 1
            p.son("dinero", cat="interfaz")
            p.app.decir(tr('{nombre} comprado. Tienes {v}.').format(nombre=(o['nombre']), v=(p.j.objetos[ident])), True)

    def varios(n):                                               # Mayúsculas Intro: cuántos, de una vez (foro 1057)
        if p.pagar(int(o["precio"]) * n):
            p.j.objetos[ident] = p.j.objetos.get(ident, 0) + n
            p.son("dinero", cat="interfaz")
            p.app.decir(tr('Compras {n}: {nombre}. Tienes {v}.').format(n=n, nombre=o['nombre'], v=p.j.objetos[ident]), True)
    return Opcion(lambda: tr('{nombre}: {precio} euros').format(nombre=(o['nombre']), precio=(o['precio'])), f,
                  ayuda=o["desc"] + " " + tr("Mayúsculas Intro compra varios de una vez: dices cuántos."), varios=varios)


def _casa(p, l):
    from .menus_juego import menu_guardar  # sigue allí, o se importa allí (issue 102)
    app = p.app
    j = p.j
    from . import mudanza
    ajena = l.tipo == mudanza.TIPO                           # la casa de tu pareja (mudanza.py, issue 83): no es tuya
    if ajena and not mudanza.es_hogar(p, l):                 # no vives allí: la puerta, y lo de mudarte
        mudanza.menu_visita(p, l, _menu_lugar)
        return
    aviso = p.mud_al_entrar(l) if ajena else ""             # sus normas de la casa: lo que se ve al llegar
    if ajena and not mudanza.es_hogar(p, l):                 # y si era la última, te ha echado
        return
    if l.id not in j.propiedades and not ajena:
        precio, aid = p.sis.mercado_precios.precio_compra("casa", l, l.id, venta_lugares.precio_valido(l))      # lo que dice el mercado, si se mueve

        dueno = p.sv_dueno(l)
        if dueno:                                            # en un servidor: ya es de otro jugador
            oferta = p.sv_oferta(l)
            _menu_lugar(p, l, [Opcion(tr('Esta vivienda es de {dueno}, otro jugador. ').format(dueno=(dueno)) + (tr('La vende por {oferta} euros').format(oferta=(oferta)) if oferta else tr("No está en venta")),
                               ayuda=tr("En un servidor, cada vivienda es de un solo jugador. Si su dueño la vende, aquí sale el precio."))]
                        + ([Opcion(tr('Comprársela por {oferta} euros').format(oferta=(oferta)), lambda: p.red.enviar({"t": "prop_adquirir", "lugar": l.id}),
                                   ayuda=tr("Se lo pides al servidor: si tienes el dinero y sigue en venta, la vivienda pasa a ser tuya."))] if oferta else [])
                        + [Opcion(tr("Descripción"), lambda: app.decir(l.desc, True), ayuda=tr("Dice cómo es este sitio."))])
            return

        otro = p.vp_dueno_casa(l)                            # es de otro de tus protagonistas (vida_protagonista.py)
        if otro:
            _menu_lugar(p, l, [Opcion(tr("Esta casa es de {n}, otro de tus protagonistas. No está en venta.").format(n=otro),
                                      ayuda=tr("Para entrar en ella, cambia a su vida desde el móvil, en Protagonistas.")),
                               Opcion(tr("Descripción"), lambda: app.decir(l.desc, True), ayuda=tr("Dice cómo es este sitio."))])
            return

        if p.sis.casa_hijos.menu_puerta(l, _menu_lugar):     # es de un hijo tuyo: se le visita (casa_hijos.py)
            return

        if not venta_lugares.se_vende(l):                    # sin un precio válido no se vende, y menos por cero (issue 178)
            _menu_lugar(p, l, [Opcion(venta_lugares.no_en_venta_txt(l), ayuda=tr("Aquí no hay nada que comprar. Si es de un mod, a quien lo hizo le falta ponerle precio.")),
                               Opcion(tr("Descripción"), lambda: app.decir(l.desc, True), ayuda=tr("Dice cómo es este sitio."))])
            return

        def comprar():
            n, cual = p.sis.mercado_precios.precio_compra("casa", l, l.id, venta_lugares.precio_valido(l))      # el de ahora: si ha cambiado, se dice antes
            if p.sis.mercado_precios.confirmar(cual, n) and p.pagar(n):
                p.sis.mercado_precios.pagado(l, n)
                j.propiedades.append(l.id)
                p.sv_comprado(l)
                app.cerrar(m)
                app.son("mision_ok")
                app.decir(tr('¡{nombre} es tuya! Aquí puedes guardar la partida, descansar y dejar {get} vehículos.').format(nombre=(l.nombre), get=(l.get('garaje', 0))), True)
        p.sis.mercado_precios.visto(aid, precio)
        m = _menu_lugar(p, l, [Opcion(tr('Comprar por {precio} euros').format(precio=(precio)), comprar, ayuda=l.desc)] + __import__("juego.menus_honrado", fromlist=["x"]).opcion_hipoteca(p, l, lambda: app.cerrar(m))
                        + p.sis.casa_hijos.opciones_compra(l, lambda: app.cerrar(m))      # para un hijo mayor
                        + [Opcion(tr("Descripción"), lambda: app.decir(l.desc, True), ayuda=tr("Dice cómo es este sitio."))], tr("Esta vivienda está en venta"))
        return
    if p.alquilada(l.id):                                    # vive un inquilino: solo se ve el contrato y se puede recuperar
        from . import alquiler
        alquiler.menu_alquilada(p, l, Menu, Opcion, _menu_lugar)
        return
    garaje = [] if ajena else j.garajes.setdefault(l.id, [])     # en casa de tu pareja no tienes garaje

    def descansar():
        if j.estrellas:
            app.son("error")
            app.decir(tr("No puedes descansar con la policía en la puerta."), True)
            return
        p.pasar_horas(8, dormir=True)
        j.salud = j.salud_max
        p.son("pasan_horas", cat="interfaz")
        from . import sistemas
        app.decir(tr('Duermes ocho horas. Salud al máximo.{al_dormir_en_casa} Son las {hora_txt} del día {dia}.').format(al_dormir_en_casa=(sistemas.al_dormir_en_casa(p, l)), hora_txt=(p.hora_txt()), dia=(p.dia)), True)
        from . import guardar_escaso
        guardado = guardar_escaso.al_dormir(p, l)                # con el modo exigente de guardar, dormir en casa guarda (1.8.3)
        if guardado:
            app.decir(guardado.strip())
        if l.id == j.convive_casa and j.convive:                 # has dormido en casa, con quien vive contigo
            j.convive_hoy["visto"] = p.dia
            p.peticion_cumplida("dormir")

    def esconderse():
        p.pasar_horas(3)
        p._fin_persecucion()
        p.son("pasan_horas", cat="interfaz")
        app.decir(tr('Te quedas tres horas con las persianas bajadas. La policía deja de buscarte. Son las {hora_txt}.').format(hora_txt=(p.hora_txt())), True)
        m.refrescar(False)

    def guardar_veh(v=None):
        v = v or j.veh
        if v is None or v.muerto:
            return
        if v.tag:
            app.son("error")
            app.decir(p.motivo_ajeno(v), True)
            return
        if v.modelo.get("vuela"):
            app.son("error")
            app.decir(tr("Una aeronave no cabe en el garaje de una casa: se guarda en un hangar, en un helipuerto, un aeropuerto o un aeródromo."), True)
            return
        if len(garaje) >= int(l.get("garaje", 0)):
            app.son("error")
            app.decir(tr("El garaje está lleno."), True)
            return
        garaje.append(p._ficha_garaje(v))
        if p.chofer and p.chofer.get("veh") is v:
            p.despedir_chofer(callar=True)
        if j.veh is v:
            p.salir_vehiculo(forzado=True)
            j.x, j.y = l.x, l.y
        p.quitar_vehiculo(v)
        p.ultimo_veh = None
        p.son_puerta(v)
        app.decir(tr('{nombre} guardado en el garaje.').format(nombre=(v.nombre)), True)
        m.refrescar(False)

    def sacar(k):
        def f():
            d = garaje.pop(k)
            x, y, di = p.mundo.plaza_junto_a(l)
            v = p._veh_de_dict(dict(d, rumbo=di * 90.0), x, y)
            app.cerrar(m)
            app.decir(tr('{nombre} te espera en la calle. {situar}.').format(nombre=(v.nombre), situar=(p.situar(x, y, tr('Está')))), True)
            p.hacer_mio(v)                                      # lo que sale de tu garaje es tuyo: ya no se pierde en la calle
        return f

    def nombres():
        """Ponerle nombre al vehículo que traes, al que has dejado cerca o a los del garaje."""
        from .misvehiculos import nombre_completo

        def ops_n():
            cosas = ([j.veh] if j.veh and not j.veh.tag else []) + ([p.tu_vehiculo(90)] if not j.veh and p.tu_vehiculo(90) is not None else [])
            lista = [Opcion(tr('{nombre_completo}, en la calle').format(nombre_completo=(nombre_completo(p, v.nombre, v.modelo['id']))), lambda v=v: p.renombrar_vehiculo(v, lambda: mn.refrescar(False)),
                            ayuda=tr("Intro y escribes el nombre. Si lo dejas en blanco, vuelve a llamarse como su modelo.")) for v in cosas]
            lista += [Opcion(tr('{nombre_completo}, en el garaje').format(nombre_completo=(nombre_completo(p, d.get('nombre'), d['modelo']))), lambda d=d: p.renombrar_vehiculo(d, lambda: mn.refrescar(False)),
                             ayuda=tr("Intro y escribes el nombre. Si lo dejas en blanco, vuelve a llamarse como su modelo.")) for d in garaje]
            return lista or [Opcion(tr("No hay ningún vehículo aquí al que ponerle nombre"),
                                    ayuda=tr("Ven con el vehículo, déjalo aparcado cerca o guárdalo en el garaje, y vuelve a entrar."))]
        mn = Menu(app, tr("A qué vehículo le pones nombre"), ops_n)
        app.abrir(mn)

    def ops():
        lista = []
        if not p.mision:
            lista.append(Opcion(tr("Guardar la partida"), lambda: menu_guardar(p), ayuda=tr("Elige una ranura para guardar la partida tal como está. Si todas están ocupadas, eliges cuál sustituir o borras alguna.")))
        if j.veh and not ajena:
            lista.append(Opcion(tr('Meter {nombre} en el garaje').format(nombre=(j.veh.nombre)), guardar_veh,
                                ayuda=tr("Guardas el vehículo en el que has venido y te quedas a pie en la puerta. No caben las aeronaves ni los vehículos que no puedes quedarte, y nada si el garaje está lleno.")))
        elif not j.veh:
            # el del que te has bajado, uno tuyo aparcado o el que te ha traído tu chófer y te espera aquí al lado
            cerca, metros = p.vehiculo_tuyo_cerca(90) if not ajena else (None, 0)
            if cerca is not None and metros <= 90:
                lista.append(Opcion(tr('Meter en el garaje {nombre}, que has dejado a {int} metros').format(nombre=(cerca.nombre), int=(int(metros))), lambda: guardar_veh(cerca),
                                    ayuda=tr("Guarda el vehículo del que te has bajado, sin tener que volver a por él.")))
            elif cerca is not None and int(l.get("garaje", 0)):
                lista.append(Opcion(tr('Tu vehículo, {nombre}, está aparcado a {metros}: acércalo a menos de 90 metros para meterlo en el garaje').format(nombre=cerca.nombre, metros=M.metros(metros)),
                                    ayuda=tr("Desde aquí no se puede guardar: tráelo más cerca, o mándalo desde el móvil, en Mis vehículos o en Servicios.")))
            lista.append(Opcion(tr("Descansar ocho horas y recuperar la salud"), descansar,
                                ayuda=tr("Pasan ocho horas y la salud se llena. No se puede mientras te busca la policía.")))
            if 0 < j.estrellas <= 2 and not ajena:                # en casa de tu pareja no te escondes (mudanza.py)
                lista.append(Opcion(tr("Esconderte hasta que la policía deje de buscarte"), esconderse,
                                    ayuda=tr("Pasan tres horas con las persianas bajadas y la policía deja de buscarte. Solo sale con uno o dos niveles de búsqueda.")))
        lista += p.sis.furgon.opciones_garaje(l)                 # abrir dentro un furgón blindado guardado (furgon_blindado.py)
        for k, d in enumerate(garaje):
            lista.append(Opcion(tr('Sacar del garaje: {get}').format(get=(d.get('nombre', d['modelo']))), sacar(k),
                                ayuda=tr("El vehículo sale a la calle, aparcado junto a la casa. Sigue siendo tuyo: no se pierde aunque te alejes.")))
        if garaje or j.veh or p.tu_vehiculo(90) is not None:
            lista.append(Opcion(tr("Ponerle nombre a un vehículo"), nombres,
                                ayuda=tr("Bautiza el vehículo que traes o cualquiera de los del garaje. El juego dirá ese nombre al subir, al localizarlo y en las listas.")))
        if not ajena:
            lista.append(Opcion(tr('Garaje: {len} de {get} plazas ocupadas').format(len=(len(garaje)), get=(l.get('garaje', 0))),
                            ayuda=tr("Para guardar un vehículo, ven con él hasta la puerta y pulsa Intro sin bajarte, o déjalo aparcado cerca y entra: la opción de meterlo sale en este menú. "
                                  "También puedes mandarlo desde el móvil, en Mis vehículos o en Servicios. Para sacar uno, elige Sacar del garaje. "
                                  "Lo que sacas de aquí sigue siendo tuyo en la calle: no desaparece, y lo tienes en el móvil, en Mis vehículos.")))
        if j.perro and j.perro_en_casa and p.sis.mascotas.perro_vive_en(l):      # solo en la casa donde lo dejaste (foro, 1327)
            lista.append(Opcion(tr('{perro} te espera en casa: llévatelo contigo').format(perro=(j.perro)), lambda: (p.llamar_perro(), m.refrescar(False)),
                                ayuda=tr("Sale de casa y vuelve a ir contigo.")))
        elif j.perro and not j.perro_en_casa and p.perro() is not None:
            lista.append(Opcion(tr('Dejar a {perro} en casa').format(perro=(j.perro)), lambda: (p.mandar_perro_a_casa(l), m.refrescar(False)), ayuda=tr("Se queda aquí, con comida y agua, hasta que vuelvas a por él o lo llames desde el móvil.")))
        from . import convivencia, domicilio, laboratorio, sistemas
        lista += convivencia.opciones_casa(p, l, Menu, Opcion)
        lista += mudanza.opciones_casa(p, l)                     # en casa de tu pareja: un mueble de regalo, tus cosas e irte (issue 83)
        lista += __import__("juego.menus_familia", fromlist=["x"]).opciones_casa(p, l)     # tus hijos en casa (familia.py)
        lista += __import__("juego.ocio_mesa", fromlist=["x"]).opciones_casa(p, l)         # juegos de mesa con tu pareja, tus hijos o un amigo (1.8.3)
        if not ajena:
            lista += __import__("juego.epocas", fromlist=["x"]).opciones_casa(p, l, Opcion)    # el baúl de la herencia, si te lo has llevado a casa (1.8.4)
        if not p.domicilio_motivo() or j.pedido:
            lista.append(Opcion(lambda: tr("Pedir comida a domicilio") + (": " + p.pedido_txt() if j.pedido else ""), lambda: domicilio.menu_domicilio(p),
                                ayuda=tr("Eliges de la carta, pagas el pedido y el envío, y al rato llaman al timbre. Quita el hambre y la sed de la vida realista y da algo de salud. "
                                      "Mientras estás en este menú el tiempo no corre: sal a la puerta y espera cerca.")))
        from . import menus_cocina
        lista += menus_cocina.opcion_casa(p, l) + p.sis.casa_limpia.opciones_casa(l) + p.sis.patio_casa.opciones_casa(l) + p.sis.establo_casa.opciones_casa(l)      # la cocina, limpiar la casa, su patio y su establo
        puestos = len(sistemas.muebles_de(j, l))
        cuantos = sum(1 for mu in sistemas.MUEBLES if mu[1] != "garaje" or int(l.get("garaje", 0)))
        if not ajena:                                            # su casa la amuebla tu pareja: se le regala (mudanza.py)
            lista.append(Opcion(tr('Amueblar la casa: {puestos} de {cuantos} cosas puestas').format(puestos=(puestos), cuantos=(cuantos)), lambda: sistemas.menu_muebles(p, l, Menu, Opcion),
                            ayuda=tr("Un sofá, una cocina nueva, una cama de las buenas, una bañera, plantas y cuadros, y un banco de herramientas si la casa tiene garaje. "
                                  "Cada cosa mejora lo que haces en su habitación al recorrer la casa por dentro, o lo que descansas al dormir.")))
        lista += laboratorio.opciones_casa(p, l, Menu, Opcion)
        from . import mochila, vestuario
        lista.append(Opcion(lambda: tr('Vestirte: {aspecto_txt}').format(aspecto_txt=(p.aspecto_txt())), lambda: vestuario.menu_vestirte(p, l),
                            ayuda=tr("Tu ropa, tu calzado y tus complementos: todo lo que has comprado alguna vez. Te lo pones sin pagar. "
                                  "Cambiarte de ropa despista a la policía si te busca poco y no hay agentes cerca.")))
        if not ajena:                                            # en su casa no tienes armario tuyo (mudanza.py)
            lista.append(Opcion(lambda: tr('Armario: {almacen_txt}').format(almacen_txt=(p.almacen_txt(l.id))), lambda: mochila.menu_armario(p, l),
                            ayuda=tr("Guarda aquí objetos de la mochila, mercancía y armas, y sácalos cuando los necesites. "
                                  "Lo que está en casa no te lo quita la policía ni se pierde si te tumban.")))
        from . import alquiler
        lista += alquiler.opciones_casa(p, l, Menu, Opcion, lambda: app.cerrar(m))
        lista += p.sis.campo_vida.opciones_casa(l, lambda: m.refrescar(False))      # abrirla como casa rural, si está en un pueblo (campo_vida.py)
        lista += __import__("juego.venta_casa", fromlist=["x"]).opciones_casa(p, l, Menu, Opcion, lambda: app.cerrar(m))     # venderla y mudarte a otra (1.8.4, foro)
        lista += __import__("juego.menus_enlinea", fromlist=["x"]).opciones_propiedad(p, l)
        if not j.veh:
            lista.append(Opcion(tr("Recorrer la casa por dentro"), recorrer,
                                ayuda=tr("Entras y vas de una habitación a otra con las flechas: salón, cocina, baño, dormitorio y garaje. En cada una, Intro hace lo suyo. "
                                      "En la cocina se guarda la compra, se abre la nevera y la despensa, y se cocina.")))
        return lista

    def recorrer():
        from . import sistemas
        app.son("puerta_entrar")
        app.abrir(sistemas.Interior(p, l, {"descansar": descansar, "garaje": lambda: app.decir(
            tr('Garaje: {len} de {get} plazas ocupadas').format(len=(len(garaje)), get=(l.get('garaje', 0))) + ("." if not garaje else ": " + ", ".join(d.get("nombre", d["modelo"]) for d in garaje) + ".") +
            tr(" Para sacar un vehículo, usa el menú de la casa."), True)}))
    m = _menu_lugar(p, l, ops, " ".join(x for x in (aviso, p.saludo_de_casa(l), p.sis.armas_casa.hijos_al_entrar(l), p.sis.casa_limpia.al_llegar(l)) if x) or None)


SIN_SILENCIADOR = ("escopeta", "escopeta_combate", "ametralladora", "minigun", "lanzacohetes", "ballesta")


def donde_se_vende(a):
    """El tipo de local donde se compra un arma: lo dicen sus datos. Si no dicen nada, en la armería."""
    return a.get("donde") or "armeria"


def se_vende_en(a, tipo):
    """¿Se vende esa arma en ese tipo de local? En el suyo («donde») y en los de «tambien_en», como el espray de defensa,
    que está en las farmacias y en algunas tiendas."""
    otros = a.get("tambien_en") if isinstance(a.get("tambien_en"), list) else []
    return tipo == donde_se_vende(a) or tipo in otros


def armas_en_venta(p, l, factor=1.0, con_arma=False):
    """Las armas que se venden en un local que no es una armería (una tienda, una casa de empeños), y su munición."""
    j = p.j

    def comprar(a):
        def f():
            if a["id"] not in j.armas:
                if p.pagar(int(a["precio"] * factor)):
                    p.dar_arma(a["id"], a.get("balas", 0))
                    p.son("dinero", cat="interfaz")
            elif a["tipo"] == "defensa":                         # un espray nuevo: el viejo, a la basura, y otra vez todas las pulverizaciones
                from .defensa import cargas, carga_txt
                if j.armas[a["id"]]["cargador"] >= cargas(a):
                    p.app.decir(tr('Tu {nombre} está lleno: {v}.').format(nombre=(a['nombre'].lower()), v=(carga_txt(cargas(a)))), True)
                elif p.pagar(int(a["precio"] * factor)):
                    j.armas[a["id"]]["cargador"] = cargas(a)
                    p.son("dinero", cat="interfaz")
                    p.app.decir(tr('Compras otro espray: {v}.').format(v=(carga_txt(cargas(a)))), True)
            elif a["tipo"] == "cuerpo":
                p.app.decir(tr('Ya tienes {nombre}.').format(nombre=(a['nombre'])), True)
            elif p.pagar(int(a.get("precio_balas", 0) * factor)):
                j.armas[a["id"]]["reserva"] += a.get("balas", 0)
                p.son("recarga", cat="interfaz")
                p.app.decir(tr('Munición comprada. Reserva: {reserva} balas.').format(reserva=(j.armas[a['id']]['reserva'])), True)
        return f

    def texto(a):
        def f():
            if a["id"] not in j.armas:
                return tr('{nombre}: {int} euros. {capitalize}').format(nombre=(a['nombre']), int=(int(a['precio'] * factor)), capitalize=(ficha_corta(a).capitalize()))
            if a["tipo"] == "defensa":
                from .defensa import carga_txt
                return tr('Otro {nombre}, lleno: {int} euros. Al tuyo le quedan {v}').format(nombre=(a['nombre'].lower()), int=(int(a['precio'] * factor)), v=(carga_txt(j.armas[a['id']]['cargador'])))
            if a["tipo"] == "cuerpo":
                return tr('{nombre}: ya la tienes').format(nombre=(a['nombre']))
            return tr('Munición para {nombre}, {get} balas: {int} euros. Tienes {reserva} de reserva').format(nombre=(a['nombre']), get=(a.get('balas', 0)), int=(int(a.get('precio_balas', 0) * factor)), reserva=(j.armas[a['id']]['reserva']))
        return f
    from . import epocas
    lista = [(a, Opcion(texto(a), comprar(a), ayuda=ayuda_arma(a))) for a in p.datos["armas"] if a.get("precio", 0) > 0 and se_vende_en(a, l.tipo)
             and (a["id"] in j.armas or epocas.se_vende_aqui(p, a, "arma"))]          # cada local, lo de su época (1.8.4)
    return lista if con_arma else [o for a, o in lista]


def _armeria(p, l):
    app = p.app
    j = p.j
    factor = float(l.get("descuento", 1.0)) * p.mercado("armas", l.id)
    mk = p.sis.mercado_precios

    def precio_arma(a):
        """Lo de siempre, o lo que dice el mercado con los precios vivos (mercado_precios.py)."""
        return mk.precio_compra("arma", l, a["id"], int(a["precio"] * factor))

    def comprar(a):
        def f():
            if a["id"] not in j.armas:
                n, aid = precio_arma(a)
                if mk.confirmar(aid, n) and p.pagar(n):
                    p.dar_arma(a["id"], a.get("balas", 0))
                    p.son("dinero", cat="interfaz")
                    grupos.refrescar()
            else:
                if p.pagar(int(a["precio_balas"] * factor)):
                    j.armas[a["id"]]["reserva"] += a["balas"]
                    p.son("recarga", cat="interfaz")
                    app.decir(tr('Munición comprada. Reserva: {reserva} balas.').format(reserva=(j.armas[a['id']]['reserva'])), True)
        return f

    def mejorar(a, cual, precio):
        def f():
            if p.pagar(int(precio * factor)):
                j.armas[a["id"]][cual] = True
                if cual == "silenciador":
                    j.armas[a["id"]].pop("silenciador_usos", None)       # uno nuevo, sin gastar (heridas.py)
                p.son("recarga", cat="interfaz")
                app.decir(tr('{v} montado en {nombre}.').format(v=(tr('Silenciador') if cual == 'silenciador' else tr('Cargador ampliado')), nombre=(a['nombre'])), True)
                grupos.refrescar()
        return f

    def bloques():
        """Lo de cada categoría (armas_categorias.py); con la lista de siempre, todo seguido y en este orden."""
        armas, mias, municion, accesorios = [], [], [], []
        for a in p.datos["armas"]:
            if a["precio"] <= 0:
                continue
            if a["id"] not in j.armas:
                if not armas_categorias.en_venta(p, a):          # la de otro tipo de local, la de su opción o la de otra época
                    continue
                n, aid = precio_arma(a)
                armas.append(Opcion(tr('{nombre}: {int} euros. {capitalize}').format(nombre=(a['nombre']), int=(mk.visto(aid, n)), capitalize=(ficha_corta(a).capitalize())), comprar(a), ayuda=ayuda_arma(a)))
                continue
            if a["tipo"] in ("fuego", "explosivo"):
                from .combate import unidad
                municion.append(Opcion(tr('Munición para {nombre}, {balas} {unidad}: {int} euros. Tienes {reserva} de reserva').format(nombre=(a['nombre']), balas=(a['balas']), unidad=(unidad(a, a['balas'])), int=(int(a['precio_balas'] * factor)), reserva=(j.armas[a['id']]['reserva'])), comprar(a), ayuda=ayuda_arma(a)))
            if armas_categorias.activo(p):                       # por categorías, también lo que ya llevas, para no olvidarlo
                mias.append(Opcion(tr("{nombre}: ya la tienes").format(nombre=a["nombre"]) + p.sis.numeros_armas.txt(a["id"]), ayuda=ayuda_arma(a)))
        for a in p.datos["armas"]:                              # mejoras para las armas de fuego que ya tienes
            if a["id"] in j.armas and a["tipo"] == "fuego":
                mio = j.armas[a["id"]]
                gastado = mio.get("silenciador") and int(mio.get("silenciador_usos", heridas.AJ.entero("silenciador_usos"))) <= heridas.AJ.entero("silenciador_aviso")
                if gastado:                                      # el tuyo está muy gastado: uno nuevo, sin esperar a que se rompa
                    accesorios.append(Opcion(tr('Silenciador nuevo para {nombre}, que el tuyo está gastado: {int} euros').format(nombre=(a['nombre']), int=(int(p.precio('silenciador', 900) * factor))), mejorar(a, "silenciador", p.precio("silenciador", 900)),
                                        ayuda=tr("Cambia el silenciador gastado por uno nuevo, que vuelve a aguantar todos sus disparos.")))
                if not mio.get("silenciador") and a.get("ruido", 2) > 0 and a["id"] not in SIN_SILENCIADOR and not a.get("sin_silenciador"):
                    accesorios.append(Opcion(tr('Silenciador para {nombre}: {int} euros').format(nombre=(a['nombre']), int=(int(p.precio('silenciador', 900) * factor))), mejorar(a, "silenciador", p.precio("silenciador", 900)),
                                        ayuda=tr("Los disparos dejan de oírse desde lejos: la gente no huye y nadie llama a la policía por el ruido. Lo que hagas a la vista de alguien se sigue viendo. Se pierde con el arma si te detienen.")))
                if not mio.get("ampliado") and a.get("cargador", 0) > 1:
                    accesorios.append(Opcion(tr('Cargador ampliado para {nombre}, de {cargador} a {int} balas: {int2} euros').format(nombre=(a['nombre']), cargador=(a['cargador']), int=(int(a['cargador'] * 1.5)), int2=(int(p.precio('cargador_ampliado', 600) * factor))), mejorar(a, "ampliado", p.precio("cargador_ampliado", 600)),
                                        ayuda=tr("Caben la mitad más de balas, así que recargas menos veces. Se pierde con el arma si te detienen.")))
        armas += trucos_mundo.armeria(p, Opcion, comprar, factor, grupos.refrescar)      # las minas, el lanzallamas y el extintor, y sus cargas
        municion += trucos_mundo.armeria(p, Opcion, comprar, factor, grupos.refrescar, municion=True)
        pr = p.sis.proteccion                                    # por categorías, sin un menú más en medio
        protecciones = (pr.lista_armeria if armas_categorias.activo(p) and pr.piezas() else pr.opciones_armeria)(factor, grupos.refrescar)
        return [(armas_categorias.ARMAS, tr("Las armas que se venden aquí y, detrás, las que ya tienes."), armas + mias),
                (armas_categorias.MUNICION, tr("Balas para tus armas y, si la usas, munición especial."), municion + p.sis.heridas.opciones_armeria(Opcion, factor, grupos.refrescar)),
                (armas_categorias.PROTECCIONES, tr("Chalecos, cascos y protecciones, y reparar los tuyos."), protecciones),
                (armas_categorias.ACCESORIOS, tr("Silenciadores y cargadores ampliados para las armas de fuego que tienes, y ganzúas."), accesorios + [_comprar_objeto(p, "ganzua")])]

    def ops():
        return grupos.opciones() + [
            Opcion(tr('Galería de tiro: {precio} euros la tanda').format(precio=(p.precio('galeria_tiro', 20))), tiro, ayuda=tr("Diez dianas que suenan a la izquierda, al centro o a la derecha. Mejora tu puntería y da premio con siete aciertos.")),
            p.sis.numeros_armas.opcion()]

    def tiro():
        if p.pagar(p.precio("galeria_tiro", 20)):
            from .pantallas import TiroAlBlanco
            while len(app.pila) > 1 and app.pila[-1] is not p:
                app.pila.pop()
            app.abrir(TiroAlBlanco(app, p))
    grupos = armas_categorias.Grupos(p, bloques)
    grupos.menus.append(_menu_lugar(p, l, ops, tr("F1 describe cada arma")))


def tiene_surtidor_rueda(p, l):
    """Las gasolineras venden ruedas de repuesto cuando las averías están activadas."""
    from . import combustible as C
    return C.tiene_surtidor(l) and p.averias_activas()


def _surtidor(p, l):
    """Las opciones del surtidor de una gasolinera, con el combustible activado."""
    from . import combustible as C
    if not (C.tiene_surtidor(l) and p.combustible_activo()):
        return []
    app = p.app
    pl = C.precio_litro(l) * gasolinera_propia.factor(p, l, "litro")      # en la tuya, a precio de coste
    kwh = EL.precio_kwh(l) * gasolinera_propia.factor(p, l, "kwh")
    bid = max(1, int(round(C.PRECIO_BIDON * gasolinera_propia.factor(p, l, "bidon"))))

    def electrico():                                             # el punto de carga de los eléctricos (vehiculos_electricos.py, issue 169)
        v = p.vehiculo_para_repostar()
        return v is not None and EL.electrico(v.modelo)

    def echar(litros):
        def f():
            v = p.vehiculo_para_repostar()
            if v is None or C.deposito(v.modelo) <= 0:
                app.son("error")
                app.decir(tr("No tienes aquí ningún vehículo que reposte. Ven con él, o déjalo aparcado al lado."), True)
                return
            el = EL.electrico(v.modelo)
            precio = kwh if el else pl
            n = p.repostar(v, litros, precio=precio)
            if n and el:
                app.decir(tr('Cargas {kwh} kilovatios hora en {nombre}: {euros}.{combustible_txt}').format(
                    kwh=int(round(n)), nombre=v.nombre, euros=euros(max(1, int(round(n * precio)))), combustible_txt=p.combustible_txt(v)), True)
            elif n:
                app.decir(tr('{int} litros a {nombre}: {max} euros.{combustible_txt}').format(int=(int(round(n))), nombre=(v.nombre), max=(max(1, int(round(n * pl)))), combustible_txt=(p.combustible_txt(v))), True)
            elif C.capacidad(v) - p.litros(v) < 0.5:
                app.decir(tr("La batería ya está llena.") if el else tr("El depósito ya está lleno."), True)
        return f

    def bidon():
        if p.pagar(bid):
            p.j.objetos["bidon"] = p.j.objetos.get("bidon", 0) + 1
            p.son("dinero", cat="interfaz")
            app.decir(tr('Bidón de gasolina comprado. Llevas {bidon}.').format(bidon=(p.j.objetos['bidon'])), True)

    def bidones(n):                                              # Mayúsculas Intro: cuántos (foro 1057)
        if p.pagar(bid * n):
            p.j.objetos["bidon"] = p.j.objetos.get("bidon", 0) + n
            p.son("dinero", cat="interfaz")
            app.decir(tr('Compras {n} bidones de gasolina. Llevas {bidon}.').format(n=n, bidon=p.j.objetos['bidon']), True)

    def cuanto():
        v = p.vehiculo_para_repostar()
        if v is None or C.deposito(v.modelo) <= 0:
            return tr("Llenar el depósito: ven con tu vehículo o déjalo aparcado al lado")
        hueco = C.capacidad(v) - p.litros(v)
        if EL.electrico(v.modelo):
            return tr('Cargar del todo la batería de {nombre} en el punto de carga: {kwh} kilovatios hora, {euros}').format(
                nombre=v.nombre, kwh=int(round(hueco)), euros=euros(int(round(hueco * kwh))))
        return tr('Llenar el depósito de {nombre}: {int} litros, {int2} euros').format(nombre=(v.nombre), int=(int(round(hueco))), int2=(int(round(hueco * pl))))

    def diez():
        if electrico():
            return tr('Cargar diez kilovatios hora: {euros}').format(euros=euros(int(round(10 * kwh))))
        return tr('Echar diez litros: {int} euros').format(int=(int(round(10 * pl))))
    return [Opcion(cuanto, echar(None), ayuda=tr("Llena el depósito del vehículo que llevas o del que has dejado aparcado al lado; si es eléctrico, le carga la batería en el punto de carga. Se paga al momento.")),
            Opcion(diez, echar(10),
                   ayuda=tr("Echa diez litros al vehículo que llevas o al que has dejado aparcado al lado, o lo que quepa si falta menos; a uno eléctrico, diez kilovatios hora de batería. Se paga al momento.")),
            Opcion(lambda: tr('Bidón de gasolina de {LITROS_BIDON} litros: {PRECIO_BIDON} euros. Llevas {get}').format(LITROS_BIDON=(C.LITROS_BIDON), PRECIO_BIDON=bid, get=(p.j.objetos.get('bidon', 0))), bidon,
                   ayuda=tr("Para llevarlo encima. Si te quedas tirado, se lo echas al depósito desde el móvil, en Servicios. Mayúsculas Intro compra varios de una vez: dices cuántos."),
                   varios=bidones)] + ([Opcion(tr("Es tu gasolinera: pagas a precio de coste"), ayuda=tr("El combustible, la carga y los bidones te salen por lo que te cuestan a ti."))]
                                       if gasolinera_propia.factor(p, l, "litro") < 1 else [])


def _tienda(p, l):
    _menu_lugar(p, l, opciones_tienda(p, l))


def opciones_tienda(p, l):
    """Lo que se hace en una tienda: el surtidor si es una gasolinera, la comida, lo que vende y el atraco. También en una
    gasolinera construida por ti (constructor.py), encima de lo de tu negocio, y allí sin el atraco."""
    app = p.app
    j = p.j

    def atracar():
        p.atracar_local(l)                                       # el mismo atraco que el de cualquier local con caja (atracos.py)
    factor = p.mercado("comida", l.id)
    ops = _surtidor(p, l) + _agua(p)
    if tiene_surtidor_rueda(p, l):
        from . import realismo as R

        def repuesto():
            if p.pagar(int(R.aj("precio_rueda"))):
                j.objetos["rueda"] = j.objetos.get("rueda", 0) + 1
                p.son("dinero", cat="interfaz")
                app.decir(tr('Rueda de repuesto comprada. Llevas {rueda}.').format(rueda=(j.objetos['rueda'])), True)
        ops.append(Opcion(lambda: tr('Rueda de repuesto: {int} euros. Llevas {get}').format(int=(int(R.aj('precio_rueda'))), get=(j.objetos.get('rueda', 0))), repuesto,
                          ayuda=tr("Si pinchas, la cambias tú desde el móvil, en Servicios, con el vehículo parado.")))
    ops += [Opcion(lambda c=c: tr('{nombre}, recupera {salud} de salud: {int} euros').format(nombre=(c['nombre']), salud=(c['salud']), int=(int(c['precio'] * factor))), _comprar_comida(p, c, factor),
                  ayuda=tr("Comes al momento y recuperas esa salud. Con la salud al máximo no comes, salvo que tengas hambre con la vida realista.")) for c in p.datos["comidas"][:3:2]]
    from . import menus_cocina
    ops += menus_cocina.opcion_rapida(p, l)                      # la comida para casa: lo mismo que en los pasillos, sin pasear
    vende = l.get("vende")                                      # lo que vende además de comida; sin el campo, de todo, como siempre
    hay = (lambda ident: True) if not isinstance(vende, list) else (lambda ident: ident in vende)
    ops += ([_comprar_objeto(p, "botiquin")] if hay("botiquin") else []) + ([_comprar_objeto(p, "ganzua")] if hay("ganzua") else []) \
        + ([_comprar_walkman(p)] if hay("walkman") else []) + ([_comprar_escaner(p)] if hay("escaner") else []) + [o for a, o in armas_en_venta(p, l, con_arma=True) if hay(a["id"])] \
        + ([_comprar_objeto(p, "pienso")] if p.j.perro and hay("pienso") else []) \
        + (gato_casa.opciones_compra(p) if hay("pienso") or hay(gato_casa.COMIDA) else []) \
        + [_comprar_objeto(p, o["id"]) for o in p.datos["objetos"] if isinstance(vende, list) and o["id"] in vende
           and o["id"] not in ("botiquin", "ganzua", "walkman", "escaner", "pienso", gato_casa.COMIDA)] \
        + __import__("juego.portatil", fromlist=["x"]).opciones_tienda(p, l) \
        + [__import__("juego.loteria", fromlist=["x"]).opcion_en_local(p, l), Opcion(tr("Atracar la tienda"), atracar, ayuda=tr("Necesitas un arma de fuego en la mano. La policía te buscará, y la tienda te recuerda: durante unos días no te dejan entrar."))]
    if l.get("como") == "tienda" and l.id in j.propiedades:     # tu gasolinera construida no la atracas
        ops = [o for o in ops if o.texto != tr("Atracar la tienda")]
    return ops


def _salud_intima(p):
    """Opciones de farmacias y hospitales del contenido para adultos."""
    if not p.modo_adulto():
        return []
    art = p.articulo_intimo("preservativos") or p.articulos_intimos()[0]       # la tienda íntima está en los datos (noches.json)
    return [Opcion(lambda: tr('{nombre}: {precio} euros. Llevas {get}').format(nombre=(art['nombre']), precio=(art['precio']), get=(p.j.intimos.get('preservativos', 0))), lambda: p.comprar_articulo(art), ayuda=art["desc"]),
            Opcion(tr('Prueba de salud sexual, gratis. El tratamiento, si hace falta, {precio} euros').format(precio=(p.precio('tratamiento_its', 120))), p.prueba_y_tratamiento,
                   ayuda=tr("La prueba es gratis. Si da positivo, pagas el tratamiento en el acto y te curas en unos días."))]


def _farmacia(p, l):
    _menu_lugar(p, l, [_comprar_objeto(p, "botiquin")] + p.sis.salud.opciones_farmacia() + p.sis.farmacia_clinica.opciones_farmacia() + armas_en_venta(p, l) + _salud_intima(p))      # y el espray, lo de cada enfermedad y el botiquín (salud.py, farmacia_clinica.py)


def _agua(p):
    """Con la vida realista, en cualquier sitio donde se come o se compra se puede beber agua."""
    if not p.vida_realista():
        return []

    def f():
        if p.j.sed < 15:
            p.app.decir(tr("Ahora no tienes sed."), True)
        elif p.pagar(p.precio("agua", 1)):
            p.son("beber", cat="interfaz")
            p.app.decir(tr("Una botella de agua fresca.") + p.necesidades_txt(), True)
    return [Opcion(tr('Botella de agua: {precio} euros').format(precio=(p.precio('agua', 1))), f, ayuda=tr("Quita la sed. La comida también quita algo, pero menos."))]


def factor_comida(p, l):
    """Lo que suben o bajan los precios de la carta en ese sitio."""
    return (3.0 if l.get("caro") else 1.0) * p.mercado("comida", l.id)


def _comida(p, l):
    factor = factor_comida(p, l)
    if carta_de(p, l):                                           # su propia carta: helados en la heladería, pizzas en la pizzería...
        ops = opciones_carta(p, l, factor)
    else:
        ops = [Opcion(lambda c=c: tr('{nombre}, recupera {salud} de salud: {int} euros').format(nombre=(c['nombre']), salud=(c['salud']), int=(int(c['precio'] * factor))), _comprar_comida(p, c, factor),
                      ayuda=tr("Comes al momento y recuperas esa salud. Con la salud al máximo no comes, salvo que tengas hambre con la vida realista.")) for c in p.datos["comidas"]]
    ops += _agua(p)
    if l.tipo == "pizzeria":
        def trabajar():
            p.app.cerrar(m)
            p.empezar_pizzas()
        ops.append(Opcion(tr("Trabajar repartiendo pizzas"), trabajar, ayuda=tr("Cuatro entregas contrarreloj. Cuanto antes llegues, más propina.")))
    ops += p.opciones_vehiculo_oficio(l, Opcion, lambda: p.app.cerrar(m))     # la furgoneta de los helados de la heladería (1.8.3, trabajos.py)
    m = _menu_lugar(p, l, ops)


def _hospital(p, l):
    j = p.j

    def curar():
        falta = int(j.salud_max - j.salud)
        if falta <= 0:
            p.app.decir(tr("Estás como una rosa. No necesitas nada."), True)
        elif p.pagar(int(falta * p.precio("cura_punto", 2) * p.sis.salud.factor_hospital())):      # con seguro médico, más barato (salud.py)
            j.salud = j.salud_max
            p.son("curar", cat="interfaz")
            p.app.decir(tr("Te curan. Salud al máximo."), True)
    ops = [Opcion(lambda: tr('Que te curen: {v} euros. Salud actual {int}').format(v=int(max(0, int(j.salud_max - j.salud)) * p.precio('cura_punto', 2) * p.sis.salud.factor_hospital()), int=(int(j.salud))), curar,
                  ayuda=tr("Te dejan la salud al máximo. Pagas por cada punto que te falta; si no te falta ninguno, no pagas nada.")), _comprar_objeto(p, "botiquin")]
    ops[1:1] = p.vc_opciones_hospital(Opcion) + p.sis.salud.opciones_hospital() + p.sis.riesgos_campo.opciones_hospital()      # un hueso roto, el médico de cabecera, el dentista, el seguro y la vacuna del tétanos
    if p.modo_adulto():
        from . import menus_adultos as ma
        ops.append(Opcion(tr('Desintoxicación: {precio} euros y dos días en la clínica').format(precio=(p.precio('desintoxicacion', 800))), lambda: ma.desintoxicar(p), ayuda=tr("Elimina todas tus dependencias.")))
        ops += _salud_intima(p)
    _menu_lugar(p, l, ops)


def _comisaria(p, l):
    j = p.j

    def sobornar():
        if not j.estrellas:
            p.app.decir(tr("No te busca nadie."), True)
            return
        if p.sis.pagos.pagar_soborno(p.precio("soborno_estrella", 400) * j.estrellas):
            p._fin_persecucion()
            p.app.decir(tr("Un sobre cambia de manos y tu expediente desaparece. Ya no te buscan."), True)
    from . import agente, recompensas
    m = _menu_lugar(p, l, lambda: [Opcion(lambda: tr('Pagar un soborno para que dejen de buscarte: {v} euros').format(v=(p.precio('soborno_estrella', 400) * j.estrellas)), sobornar,
                                          ayuda=tr("Pagas por cada nivel de búsqueda que tienes y la policía deja de buscarte al momento. Si no te busca nadie, no pagas.")),
                                   Opcion(lambda: tr('Tu historial: {detenciones} detenciones').format(detenciones=(j.stats['detenciones'])), ayuda=tr("Cuántas veces te han detenido en toda la partida.")),
                                   Opcion(lambda: tr("Antecedentes penales. ") + p.hon_antecedentes_txt(), lambda: __import__("juego.menus_honrado", fromlist=["x"]).menu_antecedentes(p, l),
                                          ayuda=tr("Lo que consta en tu ficha, cuándo caduca y cómo atenuarlo: servicios a la comunidad o un abogado."))] + agente.opciones_comisaria(p, l, Menu, Opcion, lambda: m.refrescar(False))
                    + recompensas.opciones_comisaria(p, l, Menu, Opcion, lambda: m.refrescar(False))
                    + __import__("juego.detenidos", fromlist=["x"]).opciones_comisaria(p, l, Menu, Opcion, lambda: m.refrescar(False))
                    + __import__("juego.trucos_mundo", fromlist=["x"]).opciones_comisaria(p, Opcion, lambda: m.refrescar(False))
                    + __import__("juego.grabaciones", fromlist=["x"]).opciones_comisaria(p, l, Opcion)      # la licencia de detective y las grabaciones del oficio de policía (1.8.3)
                    + __import__("juego.reserva_policia", fromlist=["x"]).opciones_comisaria(p, l, Menu, Opcion, lambda: m.refrescar(False))      # agente especial de reserva (1.8.3)
                    + __import__("juego.foro_banda", fromlist=["x"]).opciones_comisaria(p, Opcion)      # tus vehículos robados y la unidad contra las bandas (1.8.4)
                    + __import__("juego.policia_golpes", fromlist=["x"]).opciones_comisaria(p, l, Opcion, lambda: m.refrescar(False))      # tu vehículo en el depósito tras un golpe (1.8.4, issue 90)
                    + p.sis.mal_aparcado.opciones_comisaria(l, Opcion, lambda: m.refrescar(False)))      # lo que se llevó la grúa por dejarlo en la calzada (mal_aparcado.py)


def _taller(p, l):
    app = p.app
    j = p.j
    aparcado = None
    if not j.veh:                                                # a pie: el tuyo, o el de tu chófer, aparcado aquí al lado también vale
        c = getattr(p, "chofer", None)
        cerca = [u for u in (p.vc_dejado_en(l), p.tu_vehiculo(30), c.get("veh") if c else None)      # primero el que trajiste con la grúa
                 if u is not None and not u.muerto and u.ardiendo < 0 and u.dist(l.x, l.y) < 30 and not u.modelo.get("vuela")]
        aparcado = cerca[0] if cerca else None
    from . import talleres
    if not j.veh and aparcado is None and talleres.es_taller(p, l):          # el oficio de mecánico y tu taller (issue 72, menus_taller.py)
        from . import menus_taller
        menus_taller.menu_pie(p, l)
        return
    if not j.veh and aparcado is None:
        if p.local_atracable(l):                                 # a pie no hay nada que reparar, pero la caja está ahí
            _menu_lugar(p, l, [Opcion(tr("Ven con un vehículo para repararlo, pintarlo o mejorarlo"),
                                      ayuda=tr("A pie no hay nada que reparar. Vuelve conduciendo el vehículo y párate en la puerta."))])
        else:
            app.decir(tr('{nombre}. Ven con un vehículo para repararlo o pintarlo.').format(nombre=(l.nombre)), True)
        return
    v = j.veh or aparcado

    def coste():
        from .biblioteca import factor_taller                    # si sabes mecánica, te cobran menos (biblioteca.py)
        return int((p.precio("reparacion_base", 40) + (1 - v.salud / v.salud_max) * max(300, v.modelo["valor"]) * 0.3) * factor_taller(p))

    def reparar():
        reventada = getattr(v, "reventada", False) and getattr(v, "pinchada", False)
        motor = getattr(v, "motor_roto", False) or getattr(v, "motor_aviso", False)      # el ruido raro o el fallo del motor (desgaste.py)
        if v.salud >= v.salud_max and not reventada and not motor:
            app.decir(tr("El vehículo está perfecto."), True)
        elif p.pagar(coste()):
            if reventada:                                        # una rueda reventada a tiros se cambia al reparar (tuneo.py)
                v.pinchada = v.reventada = False
            v.salud = v.salud_max
            p.sis.desgaste.reparar_motor(v)
            p.son("reparar", cat="interfaz")
            app.decir(tr("Vehículo reparado al 100 por ciento, motor incluido.") if motor else tr("Vehículo reparado al 100 por ciento."), True)

    def pintar():
        x, y = p.pos()
        if any(e.tipo == "policia" and not e.muerto and e.dist(x, y) < 45 for e in p.personas) or any(p.es_patrulla(o) and o.dist(x, y) < 45 for o in p.vehiculos):
            app.son("error")
            app.decir(tr("¡Tienes a la policía encima! Despístalos un poco antes de pintar."), True)
            return
        if p.pagar(p.precio("pintura", 300)):
            p.son("pintura", cat="interfaz")
            p._fin_persecucion()
            v.color = None                                       # de otro color: la radio de la policía ya no lo describe igual
            app.decir(tr("Pintura nueva y matrículas nuevas. La policía ya no busca este vehículo."), True)
    from . import realismo as R
    from . import sistemas

    def rueda():
        if not getattr(v, "pinchada", False):
            app.decir(tr("No tiene ninguna rueda pinchada."), True)
        elif p.pagar(int(R.aj("precio_cambio_rueda"))):
            v.pinchada = False
            v.pinchos = False
            v.reventada = False
            p.son("reparar", cat="interfaz")
            app.decir(tr("Rueda cambiada. Vuelve a rodar bien."), True)

    def revision():
        if p.pagar(int(R.aj("precio_revision"))):
            p.pasar_revision(v)
            p.son("reparar", cat="interfaz")
            app.decir(tr('Revisión pasada: aceite, frenos y ruedas. {nombre} queda como debe.').format(nombre=(v.nombre)), True)

    def nombre():
        if v.tag:
            app.son("error")
            app.decir(p.motivo_ajeno(v), True)
        else:
            p.renombrar_vehiculo(v)

    def repuesto():
        if p.pagar(int(R.aj("precio_rueda"))):
            j.objetos["rueda"] = j.objetos.get("rueda", 0) + 1
            p.son("dinero", cat="interfaz")
            app.decir(tr('Rueda de repuesto comprada. Llevas {rueda}.').format(rueda=(j.objetos['rueda'])), True)
    averias = [Opcion(lambda: tr('Cambiar la rueda pinchada: {int} euros').format(int=(int(R.aj('precio_cambio_rueda')))) if getattr(v, "pinchada", False) else tr("Ruedas: ninguna pinchada"), rueda,
                      ayuda=tr("Si tu vehículo tiene una rueda pinchada, te la cambian y vuelve a rodar bien. Si no, no pagas nada.")),
               Opcion(lambda: tr('Pasar la revisión: {int} euros. Lleva {int2} kilómetros').format(int=(int(R.aj('precio_revision'))), int2=(int(getattr(v, 'km', 0)))) + (tr(". Le toca") if getattr(v, "revision_debida", False) else ""), revision,
                      ayuda=tr("Aceite, frenos y ruedas. Si le toca y no la pasas, los frenos van perdiendo. Arregla también un pinchazo y el motor que hace ruidos raros o falla.")),
               Opcion(lambda: tr('Rueda de repuesto: {int} euros. Llevas {get}').format(int=(int(R.aj('precio_rueda'))), get=(j.objetos.get('rueda', 0))), repuesto,
                      ayuda=tr("Para llevarla encima. Si pinchas, la cambias tú desde el móvil, en Servicios, con el vehículo parado."))] if p.averias_activas() else         [Opcion(lambda: tr('Cambiar la rueda que reventaron los pinchos de la policía: {int} euros').format(int=(int(R.aj('precio_cambio_rueda')))), rueda,
                ayuda=tr("Te cambian la rueda que pisó la banda de pinchos y el vehículo vuelve a correr y a frenar como siempre."))] if getattr(v, "pinchos", False) and getattr(v, "pinchada", False) else []
    _menu_lugar(p, l, [Opcion(lambda: (tr('{nombre}, aparcado aquí al lado. ').format(nombre=v.nombre) if aparcado is not None else "")
                              + tr('Reparar {nombre}: {coste} euros. Estado {int} por ciento').format(nombre=(v.nombre), coste=(coste()), int=(int(100 * v.salud / v.salud_max))), reparar,
                              ayuda=tr("Lo dejan al 100 por ciento, también el motor si hace ruidos raros o falla. Cuanto más dañado está y más vale, más cuesta.")),
                       Opcion(tr('Pintar y cambiar matrículas: {precio} euros. Elimina la búsqueda policial').format(precio=(p.precio('pintura', 300))), pintar,
                              ayuda=tr("Pintura y matrículas nuevas: la policía deja de buscarte y de buscar este vehículo. No se puede con agentes o una patrulla cerca."))] + averias + sistemas.opciones_taller(p, v, Opcion) +
                [Opcion(lambda: tr('Ponerle nombre: se llama {nombre}').format(nombre=(v.nombre)), nombre,
                        ayuda=tr("Bautiza este vehículo, gratis. El juego dirá ese nombre al subir, al localizarlo y en las listas, y el vehículo queda a tu nombre: ya no se pierde en la calle.")),
                 Opcion(lambda: sistemas.resumen(v) + p.averias_txt(v) + ("" if p.puede_ser_mio(v) or p.en_servidor else ". " + p.motivo_ajeno(v) if v.tag else ""),
                        ayuda=tr("Las mejoras que lleva este vehículo y sus averías, si tiene. Intro lo vuelve a leer."))]
                + _taller_oficio(p, l, v, aparcado is not None))


def _taller_oficio(p, l, v, a_pie):
    """Lo del oficio de mecánico en el menú de reparar (issue 72): en tu taller, repararlo o mejorarlo tú y, de noche, el
    desguace clandestino; y a pie, con tu vehículo en la puerta, también trabajar aquí."""
    from . import talleres
    # en un servidor (1.8.1, taller_red.py): que te lo arregle otro jugador de turno aquí, o que se diga que no hay nadie
    red = p.tlr_opciones_taller(l, v) if (l.tipo == "taller" or l.id in talleres._POR_LUGAR) else []
    if not talleres.es_taller(p, l):
        return red
    from . import menus_taller
    return red + menus_taller.opciones_vehiculo(p, l, v) + (menus_taller.opciones_pie(p, l, con_vehiculo=True) if a_pie else [])


def _desguace(p, l):
    app = p.app
    j = p.j
    from . import desguace
    radio = desguace.AJ("radio_aparcado")
    aparcado, metros = (None, None) if j.veh else p.vehiculo_tuyo_cerca(radio)
    if not j.veh and (aparcado is None or metros > radio):
        def encargo():
            if p.mision or p.trabajo:
                app.son("error")
                app.decir(tr("Termina antes lo que tienes entre manos."), True)
            else:
                p.empezar_encargo_coche(l)
        if aparcado is not None:                                 # el tuyo está aparcado, pero lejos: cuánto falta
            vender_txt = tr('Tu vehículo, {nombre}, está aparcado a {metros}: para venderlo, acércalo a menos de {radio} metros de la puerta, o entra montado en él').format(
                nombre=aparcado.nombre, metros=M.metros(metros), radio=int(radio))
        else:
            vender_txt = tr("Para vender un vehículo, ven montado en él o déjalo aparcado junto a la puerta")
        _menu_lugar(p, l, [Opcion(tr("Pedir un encargo de coche"), encargo, ayuda=tr("Te piden un modelo concreto: róbalo donde te digan y tráelo en buen estado. Se puede repetir siempre que quieras.")),
                           Opcion(vender_txt,
                                  ayuda=tr('Aquí compran vehículos para despiece. Vuelve montado en el que quieras vender, o déjalo aparcado a menos de {radio} metros de la puerta y entra a pie, y te dicen cuánto dan.').format(radio=int(radio)))]
                   + __import__("juego.trucos_mundo", fromlist=["x"]).opciones_mercado(p, l, Opcion, lambda: app.cerrar()))      # el mercado de segunda mano (trucos)
        return
    v = j.veh or aparcado

    def precio():
        return p.precio_receptador(v, desguace.precio(p, v, l), l)       # si hoy lo busca el receptador de este desguace, con su prima (tactica.py)

    def vender():
        if v.tag:
            app.son("error")
            app.decir(p.motivo_ajeno(v), True)
            return
        if desguace.cupo_lleno(p, l):
            app.son("error")
            app.decir(desguace.frase_lleno(), True)
            return
        dicho = " ".join(x for x in (desguace.comentario(p, v), p.sis.palmares.frase_tasar(v, l)) if x)      # y lo que ha ganado (palmares.py)
        n = precio()
        if n <= 0:
            app.son("error")
            app.decir(desguace.por_que_no(v), True)
            return
        app.cerrar(m)
        if p.chofer and p.chofer.get("veh") is v:
            p.despedir_chofer(callar=True)
        if j.veh is v:
            p.salir_vehiculo(forzado=True)
        p.quitar_vehiculo(v)
        if getattr(p, "ultimo_veh", None) is v:
            p.ultimo_veh = None
        j.x, j.y = l.x, l.y
        j.stats["vendidos"] += 1
        prima = p.prima_receptador(v, l)
        desguace.apuntar_venta(p, l, v)
        if dicho:
            p.decir(dicho)
        if prima:
            p.receptador_vendido(v, l)
        p.dar_dinero(n, tr('Vendes {nombre}').format(nombre=(v.nombre)))
    def texto():
        n = precio()
        if n <= 0:
            return tr('{nombre}: aquí no lo compran. {motivo}').format(nombre=(v.nombre), motivo=(desguace.por_que_no(v)))
        extra = desguace.gastado_en_mejoras(v) and not desguace.robado(v)
        return tr('Vender {nombre} por {precio} euros').format(nombre=(v.nombre), precio=(n)) +             (tr(', aparcado a {metros}').format(metros=M.metros(v.dist(*p.pos()))) if v is not j.veh else "") + (tr(", con parte de lo que pagaste en mejoras") if extra else "") +             (tr(", con la prima del receptador: hoy busca este modelo") if p.prima_receptador(v, l) else "") + (". " + p.sis.palmares.frase_tasar(v, l) if p.sis.palmares.extra(v, n, l) else "")
    m = _menu_lugar(p, l, [Opcion(texto, vender,
                                  ayuda=tr("Te pagan al momento y el vehículo desaparece. Dan más cuanto más vale y mejor está, y por las carreras que ha ganado, y menos si es robado o si ya les has vendido otros del mismo modelo. "
                                           "De uno tuyo, comprado o mejorado en un taller, te devuelven además parte de lo que pagaste en mejoras. Un autobús, un barco o una aeronave se pagan como chatarra; "
                                           "un vehículo oficial o uno alquilado no se compran. Cada desguace compra unos pocos al día."))]
                   + __import__("juego.trucos_mundo", fromlist=["x"]).opciones_mercado(p, l, Opcion, lambda: app.cerrar(m)))      # el mercado de segunda mano (trucos)


def _negocio(p, l):
    app = p.app
    j = p.j
    precio, aid = p.sis.mercado_precios.precio_compra("negocio", l, l.id, venta_lugares.precio_valido(l))      # lo que dice el mercado, si se mueve
    ingresos = venta_lugares.entero(l, "ingresos")
    if l.get("solo_sin_conexion") and not contenido.permite(p, "negocios_mas"):          # los negocios nuevos de la 1.8.6 no existen en el mundo común
        p.sis.contenido.avisar("negocios_mas")                   # por qué, una vez por sesión
        _menu_lugar(p, l, [Opcion(tr("Este negocio solo se lleva jugando sin conexión: en un servidor, los negocios son los del mundo común."),
                                  ayuda=contenido.motivo(p, "negocios_mas") + " " + str(l.desc or ""))])
        return
    if l.id in j.propiedades and p.sis.licitaciones.menu_precintado(l):
        return
    if l.id in j.propiedades:
        mm = _menu_lugar(p, l, lambda: (opciones_tienda(p, l) if l.get("como") == "tienda" else []) + [      # tu gasolinera construida (constructor.py)
            Opcion(lambda: tr('Es tuyo. Da {ingreso_negocio} euros cada día, a medianoche').format(ingreso_negocio=(p.ingreso_negocio(l))),
                   ayuda=tr("Lo que te da este negocio cada medianoche, según cómo lo cobres. Puede subir o bajar según lo atiendas.")),
            *p.sis.cuenta_negocio.opciones_negocio(l),           # de dónde sale esa cifra
            *p.sis.ampliaciones.opciones_negocio(l),             # máquinas e instalaciones (ampliar_negocios.py)
            Opcion(lambda: tr('Forma de cobro de todos tus negocios: {cobro_txt}').format(cobro_txt=(p.cobro_txt())), lambda: (p.cambiar_cobro(), mm.refrescar(False)),
                   ayuda=tr("Intro cambia entre las tres formas: que te lo traigan en mano cada medianoche, que te lo ingresen en el banco, o venir tú a recogerlo, con un diez por ciento más.")),
        ] + ([Opcion(lambda: tr('Recoger la caja: {int} euros').format(int=(int(j.cajas.get(l.id, 0)))), lambda: (p.recoger_caja(l), mm.refrescar(False)),
                     ayuda=tr("Te llevas lo que hay en la caja, con un diez por ciento más por venir en persona. En la caja caben siete días."))] if j.cobro_negocios == "recoger" else [])
            + __import__("juego.menus_honrado", fromlist=["x"]).opciones_negocio(p, l, lambda: mm.refrescar(False))
            + __import__("juego.menus_imperio", fromlist=["x"]).opciones_discoteca(p, l, lambda: mm.refrescar(False))
            + __import__("juego.locales", fromlist=["x"]).opciones_negocio(p, l, lambda: mm.refrescar(False))
            + __import__("juego.menus_enlinea", fromlist=["x"]).opciones_propiedad(p, l)
            + menus_contrabando.opciones_negocio(p, l, lambda: mm.refrescar(False))      # la trastienda oculta (contrabando_pesado.py)
            + p.sis.negocios_mas.opciones_negocio(l, lambda: mm.refrescar(False))      # lo propio de los negocios nuevos (1.8.6)
            + p.sis.produccion.opciones_lugar(l))                # lo que produce si es una planta (produccion_legal.py)
        return

    suyo = regalado_a(p, l)
    if suyo:                                                 # se lo regalaste para su sueño: es suyo, no está en venta (foro 1047)
        _menu_lugar(p, l, [Opcion(tr("Este negocio es de {n}: se lo regalaste para su sueño. No está en venta").format(n=suyo),
                                  ayuda=tr("Lo lleva a su manera y lo que da es suyo, no tuyo. Puedes entrar como cliente.")),
                           *recuperar_regalo.opciones_local(p, l),      # comprárselo o negociarlo (recuperar_regalo.py)
                           Opcion(tr("Descripción"), lambda: app.decir(l.desc, True), ayuda=tr("Dice cómo es este sitio."))])
        return

    dueno = p.sv_dueno(l)
    if dueno:                                                # en un servidor: el negocio es de otro jugador, y se le puede atracar
        oferta = p.sv_oferta(l)
        _menu_lugar(p, l, [
            Opcion(tr('Este negocio es de {dueno}, otro jugador. ').format(dueno=(dueno)) + (tr('Lo vende por {oferta} euros').format(oferta=(oferta)) if oferta else tr("No está en venta")),
                   ayuda=tr("En un servidor, cada negocio es de un solo jugador. Si su dueño lo vende, aquí sale el precio.")),
        ] + ([Opcion(tr('Comprárselo por {oferta} euros').format(oferta=(oferta)), lambda: p.sv_sin_sitio_negocio(l) or p.red.enviar({"t": "prop_adquirir", "lugar": l.id}),
                    ayuda=tr("Se lo pides al servidor: si tienes el dinero y sigue en venta, el negocio pasa a ser tuyo."))] if oferta else [])
            + ([Opcion(tr('Quedarte con él a la fuerza: le pagas {n} euros').format(n=p.sv_forzosa(l)), lambda: p.sv_forzar_negocio(l),
                       ayuda=tr('Aunque {dueno} no lo venda, el servidor te deja quedártelo pagándole más de lo que vale. No vale con los negocios de tu banda ni de una banda aliada, ni con uno que ha cambiado de dueño hace muy poco: {dias} días.').format(dueno=dueno, dias=int(p.sv["info"].get("forzosa_dias") or 0)))]
               if p.sv_forzosa(l) else []) + [
            Opcion(tr("Atracar el negocio"), lambda: (__import__("juego.menus_extra", fromlist=["x"])._volver_al_juego(p), p.sv_robar_negocio(l)),
                   ayuda=tr('Con un arma en la mano. Salta la alarma, a {dueno} y a su banda les llega el aviso, y tienes que aguantar en la puerta veinte segundos, a pie y sin alejarte. Si lo consigues te llevas la caja del día, {ingresos} euros, que a él se le descuentan a medianoche. A cada negocio solo se le puede vaciar la caja una vez al día.').format(dueno=(dueno), ingresos=(ingresos))),
            Opcion(tr("Descripción"), lambda: app.decir(l.desc, True), ayuda=tr("Dice cómo es este sitio."))])
        return

    if not venta_lugares.se_vende(l):                        # sin precio o sin lo que da no se vende, y menos por cero (issue 178)
        _menu_lugar(p, l, p.sis.negocios_mas.opciones_cliente(l) + [
            Opcion(venta_lugares.no_en_venta_txt(l), ayuda=tr("Puedes entrar como cliente, pero no comprarlo. Si es de un mod, a quien lo hizo le falta ponerle precio y lo que da al día.")),
            Opcion(tr("Descripción"), lambda: app.decir(l.desc, True), ayuda=tr("Dice cómo es este sitio."))])
        return

    def comprar():
        if p.sv_sin_sitio_negocio(l):
            return
        n, cual = p.sis.mercado_precios.precio_compra("negocio", l, l.id, venta_lugares.precio_valido(l))      # el de ahora: si ha cambiado, se dice antes
        if p.sis.mercado_precios.confirmar(cual, n) and p.sis.pagos.pagar(n):
            p.sis.mercado_precios.pagado(l, n)
            j.propiedades.append(l.id)
            p.sv_comprado(l)
            app.cerrar(m)
            app.son("mision_ok")
            app.decir(tr('¡{nombre} es tuyo! Ganarás {ingresos} euros cada día.').format(nombre=(l.nombre), ingresos=(ingresos)), True)
            locales.comprar_tomado(p, l)                     # si lo habías tomado, deja de estarlo: no sale ni paga dos veces
    p.sis.mercado_precios.visto(aid, precio)
    m = _menu_lugar(p, l, p.sis.negocios_mas.opciones_cliente(l) + [Opcion(tr('Comprar el negocio por {precio} euros. Da {ingresos} euros al día').format(precio=(precio), ingresos=(ingresos)), comprar, ayuda=l.desc)]
                    + p.truco_opciones_negocio(l, Opcion, lambda: app.cerrar(m))      # a plazos y sin entrada, con el truco (trucos_mundo.py)
                    + ([] if p.sv_sin_sitio_negocio(l, callar=True) else __import__("juego.menus_honrado", fromlist=["x"]).opcion_hipoteca(p, l, lambda: app.cerrar(m))))


def _taxi(p, l):
    from .menus_juego import menu_viaje  # sigue allí, o se importa allí (issue 102)
    app = p.app

    def alquilar(modelo="taxi"):
        if p.pagar(p.precio("alquiler_taxi", 40)):
            x, y, d = p.mundo.plaza_junto_a(l)
            v = p.crear_vehiculo(modelo, x, y, d, None)
            v.propio = True
            v.alquilado = True                                   # no es tuyo para venderlo en un desguace
            app.cerrar(m)
            if modelo == "taxi":
                app.decir(tr('Tienes un taxi en la calle. {situar}. Sube con F y pulsa J para empezar a hacer carreras.').format(situar=(p.situar(x, y, tr('Está')))), True)
            else:
                app.decir(tr('Tu {nombre} de alquiler te espera en la calle. {situar}. Sube con F y pulsa J para empezar a hacer carreras.').format(
                    nombre=v.modelo["nombre"].lower(), situar=p.situar(x, y, tr('Está'))), True)
    # los otros taxis que alquila la parada, como el eléctrico (campo «vehiculos_oficio», issue 169)
    otros = [Opcion(tr('Alquilar {nombre} para trabajar de taxista: {precio}').format(nombre=mo["nombre"].lower(), precio=euros(p.precio('alquiler_taxi', 40))),
                    lambda mo=mo: alquilar(mo["id"]), ayuda=mo.get("desc") or tr("Te lo dejan aparcado en la calle. Súbete con F y pulsa J para empezar a hacer carreras."))
             for mo in p.otros_vehiculos_oficio(l, "taxi")] if not taxi_alquilado.con_llaves(p) else []      # con las llaves, los da opciones_parada

    def viajar():
        if p.j.estrellas or p.mision:
            app.son("error")
            app.decir(tr("Ahora mismo ningún taxista quiere llevarte."), True)
            return
        app.cerrar(m)
        menu_viaje(p)
    llaves = taxi_alquilado.opciones_parada(p, l, lambda: app.cerrar(m))      # con sus llaves, para devolverlo (taxi_alquilado.py)
    m = _menu_lugar(p, l, [Opcion(tr("Que te lleven a otro lugar"), viajar,
                                  ayuda=tr("Eliges el destino y el taxi te lleva. El precio depende de la distancia, y pasa el tiempo del viaje. No te llevan si te busca la policía ni durante una misión."))]
                    + (llaves or [Opcion(tr('Alquilar un taxi para trabajar de taxista: {precio} euros').format(precio=(p.precio('alquiler_taxi', 40))), alquilar,
                                         ayuda=tr("Te dejan un taxi aparcado en la calle. Súbete con F y pulsa J para empezar a hacer carreras y cobrar por cada una."))]) + otros)


def _carrera(p, l):
    app = p.app
    if not p.j.veh:
        app.decir(tr('{nombre}. Ven con un vehículo si quieres correr.').format(nombre=(l.nombre)), True)
        return

    def correr(c):
        def f():
            app.cerrar(m)
            p.empezar_carrera(c)
        return f
    ops = [Opcion(tr('{nombre}: premio de {premio} euros, {tiempo} segundos').format(nombre=(c['nombre']), premio=(c['premio']), tiempo=(c['tiempo'])) + (tr(", ya ganada") if c["id"] in p.j.stats["carreras"] else ""), correr(c),
                  ayuda=tr("Empieza al momento: pasa por los puntos de control antes de que se acabe el tiempo. La primera vez que la ganas cobras el premio entero; las siguientes, un tercio."))
           for c in p.datos["carreras"] if c.get("mapa", "puerto_bravo") == p.mundo.id and c.get("tipo") != "aire"]      # las aéreas, en los campos (escuelas.py)
    m = _menu_lugar(p, l, ops or [Opcion(tr("Hoy no hay carreras"), ayuda=tr("En esta localidad no se corre ninguna carrera."))])


def _periodico(p, l):
    if p.pe_activo():                                             # el Diario de Puerto Bravo de cada mañana y la redacción (periodico.py, 1.8.3)
        return __import__("juego.menus_mundo_cuenta", fromlist=["x"]).menu_quiosco(p, l, _portada_txt(p, l), _portada)
    if p.truco("noticias_mundo"):                                 # con el truco, el periódico de hoy con lo que pasa en tu partida (trucos_mundo.py)
        return __import__("juego.trucos_mundo", fromlist=["x"]).menu_periodico(p, l, _portada)
    _portada(p, l)


def _portada(p, l):
    p.app.decir(_portada_txt(p, l), True)


def _portada_txt(p, l):
    n = len(p.completadas)
    titulares = [tr("Hoy en El Faro: el Ayuntamiento promete arreglar el reloj de la plaza por decimoquinta vez."),
                 tr("Hoy en El Faro: suben los robos de coches en el Barrio Viejo."),
                 tr("Hoy en El Faro: tiroteo en el puerto, la policía no encuentra testigos."),
                 tr("Hoy en El Faro: ¿quién paga a Los Calaveras? Una investigación de Marta Salgado."),
                 tr("Hoy en El Faro: el empresario Octavio Belmonte niega cualquier relación con el crimen organizado."),
                 tr("Hoy en El Faro: atraco millonario en el Casino Belmonte."),
                 tr("Hoy en El Faro: el comisario Varela, detenido. Las grabaciones que hunden a Belmonte."),
                 tr("Hoy en El Faro: Puerto Bravo respira. Belmonte, a disposición judicial.")]
    deportes = p.est_titular() if hasattr(p, "est_titular") else ""          # el Atlético Bravo (estadio.py)
    return f"{l.nombre}. {titulares[min(len(titulares) - 1, n * len(titulares) // 21)]}" + (" " + deportes if deportes else "")


def _bar(p, l):
    app = p.app
    j = p.j

    def beber():
        if p.pagar(p.precio("cana_tapa", 4)):
            p.ha_bebido(50)
            j.salud = min(j.salud_max, j.salud + 10)
            p.son("comer", cat="interfaz")
            app.decir(tr('Una caña y una tapa. Salud {int}.').format(int=(int(j.salud))), True)

    def hablar():
        app.decir(tr("Encarna: ") + p.objetivo_txt(sugerir=True), True)
    from . import loteria
    ops = [Opcion(tr('Tomar una caña con tapa: {precio} euros').format(precio=(p.precio('cana_tapa', 4))), beber, ayuda=tr("Recuperas diez de salud y, con la vida realista, se te quita casi toda la sed."))] + opcion_pedir_carta(p, l) + [
           Opcion(tr("Hablar con Encarna"), hablar, ayuda=tr("Encarna te dice qué tienes que hacer ahora o por dónde deberías pasarte.")), loteria.opcion_en_local(p, l)]
    if p.modo_adulto():
        ops.insert(1, Opcion(tr('Tomar una copa: {precio} euros').format(precio=(p.precio('copa_bar', 6))), lambda: p.consumir("alcohol", de_inventario=False) if p.pagar(p.precio("copa_bar", 6)) else None, ayuda=tr("Alcohol: sube el ánimo, pero caminas torcido y apuntas peor.")))
    _menu_lugar(p, l, ops)


# ========================================================================== casino
def _casino(p, l):
    app = p.app
    from . import menus_extra as mx
    _menu_lugar(p, l, [Opcion(tr("Las tragaperras"), lambda: _tragaperras(p, l), ayuda=tr("Las máquinas del casino, cada una con su forma de jugar: tres rodillos, cinco rodillos por líneas, la rueda de la fortuna, el Gran Bote o las que cuentan una historia.")),
                       Opcion(tr("Mesa de blackjack"), lambda: _blackjack(p), ayuda=tr("Apuestas 20, 100 o 500 euros y juegas contra la banca a acercarte a 21 sin pasarte.")),
                       Opcion(tr("Ruleta"), lambda: mx.ruleta(p), ayuda=tr("Apuestas al rojo o al negro, a par o impar, a una docena o a un solo número. Con el cero pierdes."))]
               + bingo.opciones_lugar(p, l))


def _tragaperras(p, l=None):
    """Las tragaperras del sitio, cada una con su forma de jugar (tragaperras.py, 1.8.6, issue 135)."""
    return tragaperras.abrir(p, l)


def _blackjack(p):
    app = p.app
    e = {"fase": "apuesta", "apuesta": 0, "yo": [], "banca": []}
    nombres = {1: "as", 11: "jota", 12: "reina", 13: "rey"}

    def carta():
        return random.randint(1, 13)

    def nom(c):
        return nombres.get(c, str(c))

    def total(mano):
        t = sum(min(c, 10) for c in mano)
        if 1 in mano and t + 10 <= 21:
            t += 10
        return t

    def fin(resultado):
        a = e["apuesta"]
        tb = total(e["banca"])
        txt = tr('La banca tiene {join}: {tb}. ').format(join=(', '.join(nom(c) for c in e['banca'])), tb=(tb))
        if resultado == "gana":
            p.dar_dinero(a * 2)
            txt += tr('¡Ganas {a} euros!').format(a=(a))
        elif resultado == "blackjack":
            p.dar_dinero(int(a * 2.5))
            txt += tr('¡Blackjack! Ganas {int} euros.').format(int=(int(a * 1.5)))
        elif resultado == "empate":
            p.j.dinero += a
            txt += tr("Empate. Recuperas la apuesta.")
        else:
            txt += tr('Pierdes {a} euros.').format(a=(a))
        e["fase"] = "apuesta"
        m.i = 0
        m.refrescar(False)
        app.decir(txt + tr(' Tienes {dinero} euros.').format(dinero=(p.j.dinero)), True)

    def plantarse():
        while total(e["banca"]) < 17:
            e["banca"].append(carta())
        ty, tb = total(e["yo"]), total(e["banca"])
        fin("gana" if tb > 21 or ty > tb else "empate" if ty == tb else "pierde")

    def pedir():
        e["yo"].append(carta())
        t = total(e["yo"])
        if t > 21:
            app.decir(tr('Sacas {nom}: {t}. Te pasas.').format(nom=(nom(e['yo'][-1])), t=(t)), True)
            fin("pierde")
        elif t == 21:
            plantarse()
        else:
            app.decir(tr('Sacas {nom}. Tienes {t}.').format(nom=(nom(e['yo'][-1])), t=(t)), True)

    def apostar(a):
        def f():
            if not p.pagar(a):
                return
            e.update(fase="juego", apuesta=a, yo=[carta(), carta()], banca=[carta(), carta()])
            if total(e["yo"]) == 21:
                fin("blackjack" if total(e["banca"]) != 21 else "empate")
                return
            m.i = 0
            m.refrescar(False)
            app.decir(tr('Tienes {nom} y {nom2}: {total}. La banca enseña {nom3}. Pedir carta.').format(nom=(nom(e['yo'][0])), nom2=(nom(e['yo'][1])), total=(total(e['yo'])), nom3=(nom(e['banca'][0]))), True)
        return f

    def ops():
        if e["fase"] == "apuesta":
            return [Opcion(tr('Apostar {a} euros').format(a=(a)), apostar(a),
                           ayuda=tr("Pagas la apuesta y os reparten dos cartas a ti y dos a la banca. Si ganas, te llevas otro tanto; con un blackjack de salida, una vez y media; si empatas, recuperas la apuesta.")) for a in (20, 100, 500)]
        return [Opcion(tr("Pedir carta"), pedir, ayuda=tr("Te dan otra carta. Si pasas de 21, pierdes; si llegas justo a 21, te plantas solo.")),
                Opcion(tr("Plantarse"), plantarse, ayuda=tr("Te quedas con lo que tienes. La banca saca cartas hasta llegar a 17 o más, y gana quien se acerque más a 21 sin pasarse.")),
                Opcion(lambda: tr('Tu mano: {join}: {total}. La banca enseña {nom}').format(join=(', '.join(nom(c) for c in e['yo'])), total=(total(e['yo'])), nom=(nom(e['banca'][0]))),
                       ayuda=tr("Tus cartas, lo que suman y la carta que enseña la banca. Intro lo vuelve a leer."))]
    m = Menu(app, tr("Blackjack. Gana quien se acerque más a 21 sin pasarse"), ops)
    app.abrir(m)
