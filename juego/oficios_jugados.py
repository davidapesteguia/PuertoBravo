"""Oficios que se juegan (1.8.6, issue 141): enfermero, médico, abogado, periodista, fotógrafo, profesor, socorrista,
cocinero, DJ, cartero, guía, guardacostas y soldado.

Cada oficio se trabaja en su sitio (el hospital, la comisaría, la redacción de El Muelle, el chiringuito de la playa...):
en el menú del lugar sale «Trabajar de...». Una jornada son unos cuantos casos, sacados al azar de los de ese oficio:
cada uno cuenta una situación y te pregunta qué haces, con tres respuestas; según lo que elijas, sale bien, regular o mal,
y se cuenta lo que pasa. Al final cobras según cómo te ha ido, y con las jornadas bien hechas subes de categoría y cobras
más. Algunos piden algo antes: un título, una carrera, estar en forma o haber hecho antes de enfermero.

Todo lo de cada oficio (sitios, requisitos, paga, casos, respuestas y lo que pasa) está en los datos: evolucion.json,
sección oficios_jugados, y en el editor. Opción «Oficios que se juegan» (Opciones, Vida, reputación y consecuencias): sí
o no. Solo sin conexión. Subsistema p.sis.oficios; lo de cada oficio, en j.oficios_jugados (estado_evolucion.py).
"""
import random

from . import contenido, menus_cocina_negocios
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion, SALIDAS
from .formato import euros
from . import portatil, adultos_ciudad, cruces

AJ = Ajustes("oficios_jugados_aj", {"regular_pct": 40, "categoria_jornadas": 5, "categoria_pct": 15, "categorias": 4, "prestigio_bien": 0.5},
             {"frases_fin": [tr("Acaba tu jornada de {oficio}: {bien} bien, {regular} regular y {mal} mal. Cobras {euros}.")],
              "frases_sube": [tr("Te suben de categoría: ahora eres {oficio} de nivel {n}. Cobrarás más.")],
              "frases_hoy": [tr("Hoy ya has trabajado de {oficio}. Vuelve mañana.")],
              "frases_requisito_titulo": [tr("Para trabajar de {oficio} hace falta uno de estos estudios: {lista}.")],
              "frases_requisito_habilidad": [tr("Para trabajar de {oficio} hace falta estar en forma: {hab} de nivel {n}.")],
              "frases_requisito_objeto": [tr("Para {oficio} hace falta {objeto}.")],
              "frases_requisito_hora": [tr("{oficio}: solo entre las {a} y las {b}.")],
              "frases_requisito_oficio": [tr("Para trabajar de {oficio} hace falta haber hecho antes {n} jornadas bien de {otro}.")]},
             cero=("regular_pct", "categoria_pct", "prestigio_bien"))

_AZAR = random.Random()                                         # sus tiradas no tocan el azar del resto del juego
_DATOS = {"oficios": []}
HABILIDAD_TXT = {"conduccion": tr("conducción"), "punteria": tr("puntería"), "resistencia": tr("resistencia"), "pesca": tr("pesca")}


def configurar(d):
    _DATOS["oficios"] = [o for o in d.get("oficios_jugados", []) if isinstance(o, dict) and o.get("id") and o.get("casos")]


def oficios():
    return _DATOS["oficios"]


def oficio(ident):
    return next((o for o in oficios() if o["id"] == ident), None)


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


@registrar
class OficiosJugados(Subsistema):
    nombre = "oficios"

    def conectar(self, eventos):
        pass

    def activo(self):
        return _cfg(self.p, "oficios_jugados", True) is not False and contenido.permite(self.p, "oficios_jugados")

    def st(self):
        return self.j.oficios_jugados

    def nombre_de(self, o):
        return o.get("nombre_f") or o["nombre"] if self.p.j.genero == "m" else o["nombre"]

    def registro(self, o):
        return self.st().oficios.setdefault(o["id"], {"jornadas": 0, "bien": 0, "categoria": 1, "ultima": -1})

    def opciones_movil(self, Opcion_):
        """«Trabajos turbios» en el móvil, con los que no tienen sitio fijo."""
        if not self.turbios_activos():
            return contenido.opciones_fuera(self.p, "trabajos_turbios", Opcion_, tr("Trabajos turbios"))      # en un servidor que no los tiene, dice por qué
        return opciones_movil(self.p, Opcion_)

    # ------------------------------------------------------------------ dónde y quién
    def turbios_activos(self):
        return _cfg(self.p, "trabajos_turbios", True) is not False and contenido.permite(self.p, "trabajos_turbios")

    def vale(self, o):
        """Si este oficio sale con las opciones de ahora: los turbios, con su opción."""
        if o.get("adultos") and not adultos_ciudad.activo(self.p):      # los oficios de la noche, con el contenido para adultos (adultos_ciudad.py)
            return False
        return self.turbios_activos() if o.get("turbio") else self.activo()

    def del_lugar(self, l):
        if l is None:
            return []
        return [o for o in oficios() if self.vale(o) and (l.id in (o.get("lugares") or []) or getattr(l, "tipo", "") in (o.get("tipos") or []))]

    def motivo(self, o):
        """Lo que falta para poder trabajar de esto, o vacío."""
        p = self.p
        nombre = self.nombre_de(o)
        herida = cruces.herida_impide(p, o)                      # las heridas y el trabajo (cruces.py)
        if herida:
            return herida
        titulos = [t for t in (o.get("requisito_titulos") or []) if t]
        if titulos:
            tengo = set(p.hon_titulos()) if hasattr(p, "hon_titulos") else set()
            if not tengo & set(titulos):
                lista = ", ".join(p.hon_titulo_nombre(t) if hasattr(p, "hon_titulo_nombre") else t for t in titulos[:4])
                return AJ.frase("frases_requisito_titulo", oficio=nombre, lista=lista)
        hab, nivel = o.get("requisito_habilidad"), int(o.get("requisito_nivel", 1) or 1)
        if hab and p.nivel(hab) < nivel:
            return AJ.frase("frases_requisito_habilidad", oficio=nombre, hab=HABILIDAD_TXT.get(hab, hab), n=nivel)
        obj = o.get("requiere_objeto")
        if obj and int(p.j.objetos.get(obj, 0) or 0) <= 0 and not (obj == "portatil" and portatil.tiene(p)):
            return AJ.frase("frases_requisito_objeto", oficio=nombre, objeto=o.get("objeto_txt") or obj)
        if o.get("hora_desde") is not None and o.get("hora_hasta") is not None and o.get("hora_desde") != o.get("hora_hasta"):
            h, a, b = int(p.reloj // 60) % 24, int(o["hora_desde"]), int(o["hora_hasta"])
            if not (a <= h < b if a <= b else (h >= a or h < b)):
                return AJ.frase("frases_requisito_hora", oficio=nombre, a=a, b=b)
        if o.get("requisito_oficio"):
            otro = oficio(o["requisito_oficio"])
            n = int(o.get("requisito_jornadas", 1) or 1)
            if otro is not None and self.registro(otro)["bien"] < n:
                return AJ.frase("frases_requisito_oficio", oficio=nombre, n=n, otro=self.nombre_de(otro))
        return ""

    def opciones_lugar(self, l):
        p, ops = self.p, []
        for o in self.del_lugar(l):
            reg = self.registro(o)
            motivo = self.motivo(o)
            texto = tr("Trabajar de {oficio}: una jornada de unas {h} horas").format(oficio=self.nombre_de(o), h=int(o.get("horas", 6)))
            if reg["jornadas"]:
                texto += tr(". Nivel {n}, {j} jornadas").format(n=reg["categoria"], j=reg["jornadas"])
            ops.append(Opcion(texto + ((". " + motivo) if motivo else ""), (lambda o=o: self.jornada(o)),
                              ayuda=p.sis.turnos.ayuda_cocina() if p.sis.turnos.de_cocina(o) else tr("Unos cuantos casos de este oficio: en cada uno eliges qué haces, y sale bien, regular o mal. Cobras según cómo te vaya, "
                                       "y con las jornadas bien hechas subes de nivel y cobras más. Una al día.")))
        return ops

    # ------------------------------------------------------------------ la jornada
    def jornada(self, o, azar=_AZAR):
        p = self.p
        motivo = self.motivo(o)
        if motivo:
            p.app.son("error")
            return p.app.decir(motivo, True)
        reg = self.registro(o)
        if reg["ultima"] == p.dia:
            return p.app.decir(AJ.frase("frases_hoy", oficio=self.nombre_de(o)), True)
        reg["ultima"] = p.dia
        if o.get("turbio"):
            p.sis.contenido.instancia_abrir("turbio", str(o.get("id", "")))      # en un servidor, una escena privada (contenido_red.py)
        casos = list(o.get("casos") or [])
        azar.shuffle(casos)
        casos = casos[:max(1, int(o.get("casos_jornada", 4)))]
        if o.get("sonido"):
            p.son(o["sonido"], cat="interfaz", vol=0.6)
        if p.sis.turnos.de_cocina(o):                            # el turno entero, en la cocina (turno_cocina.py)
            return p.sis.turnos.cocina(o, azar)
        if o.get("intro"):
            p.decir(o["intro"])
        self._caso(o, casos, {"bien": 0, "regular": 0, "mal": 0}, azar)

    def _caso(self, o, casos, cuenta, azar):
        p = self.p
        if not casos:
            return self.cerrar_jornada(o, cuenta)
        c = casos[0]
        opciones = list(c.get("opciones") or [])
        azar.shuffle(opciones)

        def elegir(x):
            def f():
                p.app.cerrar(m)
                nota = x.get("nota") if x.get("nota") in cuenta else "regular"
                cuenta[nota] += 1
                p.son({"bien": "nivel", "regular": "menu_mover", "mal": "error"}[nota], cat="interfaz", vol=0.6)
                p.app.decir(str(x.get("r", "")), True)
                aplicar_efectos(p, x.get("efectos"))                # lo que trae esta respuesta: búsqueda, fama, antecedentes...
                self._caso(o, casos[1:], cuenta, azar)
            return f
        if c.get("sonido"):
            p.son(c["sonido"], cat="interfaz", vol=0.5)
        m = Menu(p.app, str(c.get("texto", "")), [Opcion(str(x.get("t", "")), elegir(x), ayuda=tr("Lo que haces.")) for x in opciones], escapable=False)
        p.app.abrir(m)

    def paga(self, o, cuenta):
        reg = self.registro(o)
        base = int(o.get("paga", 30))
        f = 1.0 + AJ("categoria_pct") / 100.0 * (int(reg["categoria"]) - 1)
        return int((cuenta["bien"] * base + cuenta["regular"] * base * AJ("regular_pct") / 100.0) * f)

    def cerrar_jornada(self, o, cuenta):
        p = self.p
        reg = self.registro(o)
        n = int(self.paga(o, cuenta) * cruces.factor_paga(p))      # con una herida o malo, rindes menos (cruces.py)
        p.pasar_horas(int(o.get("horas", 6)))
        if n and o.get("turbio"):
            parte = p.sis.contenido.instancia_cerrar(n)          # en un servidor: su escena privada, o un ingreso que se justifica
            if parte is None:
                contenido.ingreso(p, "trabajos_turbios", n)
            else:
                n = parte
            p.j.dinero += n                                      # en negro, sin factura (honrado.py)
            if hasattr(p, "hon_negro"):
                p.hon_negro(n)
            p.son("dinero", cat="interfaz", vol=0.5)
        elif n:
            contenido.ingreso(p, "oficios", n)                   # en un servidor que lo tiene en privado, se justifica (contenido.py)
            p.dar_dinero(n, tr("Tu jornada de {oficio}").format(oficio=self.nombre_de(o)))
        reg["jornadas"] += 1
        buena = cuenta["bien"] > cuenta["mal"]
        if buena:
            reg["bien"] += 1
            if o.get("turbio") and hasattr(p, "cambiar_reputacion"):
                p.cambiar_reputacion(AJ("prestigio_bien"))       # lo turbio da fama en la calle, no prestigio
            elif hasattr(p, "cambiar_ciudadania"):
                p.cambiar_ciudadania(AJ("prestigio_bien"))
        p.j.stats["jornadas_oficio"] = p.j.stats.get("jornadas_oficio", 0) + 1
        prueba = p.sis.informante.al_oficio(o, buena)            # a veces, algo para tu contacto de la redacción (informante.py)
        texto = AJ.frase("frases_fin", oficio=self.nombre_de(o), bien=cuenta["bien"], regular=cuenta["regular"], mal=cuenta["mal"], euros=euros(n))
        nueva = min(AJ.entero("categorias"), 1 + reg["bien"] // max(1, AJ.entero("categoria_jornadas")))
        if nueva > reg["categoria"]:
            reg["categoria"] = nueva
            p.son("nivel", cat="interfaz")
            texto += " " + AJ.frase("frases_sube", oficio=self.nombre_de(o), n=nueva)
        p.app.decir(texto + ((" " + prueba) if prueba else ""), True)


def aplicar_efectos(p, ef):
    """Lo que trae una respuesta de un caso: {"busqueda": n, "fama": n, "prestigio": n, "animo": n, "salud": n, "antecedente": texto}."""
    if not isinstance(ef, dict):
        return
    j = p.j
    try:
        if ef.get("busqueda"):
            j.estrellas = max(0, min(5, int(j.estrellas or 0) + int(ef["busqueda"])))
        if ef.get("fama") and hasattr(p, "cambiar_reputacion"):
            p.cambiar_reputacion(float(ef["fama"]))
        if ef.get("prestigio") and hasattr(p, "cambiar_ciudadania"):
            p.cambiar_ciudadania(float(ef["prestigio"]))
        if ef.get("animo") and hasattr(p, "cambiar_animo"):
            p.cambiar_animo(float(ef["animo"]))
        if ef.get("salud"):
            j.salud = max(1.0, min(float(j.salud_max), float(j.salud) + float(ef["salud"])))
        if ef.get("antecedente") and hasattr(p, "hon_antecedente"):
            p.hon_antecedente(int(ef.get("gravedad", 1) or 1), str(ef["antecedente"]))
    except (TypeError, ValueError, AttributeError):
        pass


def extras(p, l):
    """Lo que ponen los subsistemas en el menú de un sitio: los oficios, los deportes, los alquileres, la familia...
    Llega también a los menús propios de un sitio (el museo, el hotel, el golf) y, si hay algo, un sitio sin menú abre uno
    (menus_lugar.lugar): por eso la persona que no se deja conquistar va aquí, para que se llegue a ella en todos sus sitios."""
    if l is None or not hasattr(p, "sis"):
        return []
    return (p.sis.acciones_lugar.opciones_lugar(l)               # las acciones escritas en los datos y en los mods (acciones_lugar.py)
            + p.sis.oficios.opciones_lugar(l) + p.sis.deportes.opciones_lugar(l) + p.sis.alquileres.opciones_lugar(l)
            + p.sis.conservera.opciones_lugar(l)                 # el ahumadero, en la pescadería y en tu local con cocina (conservera.py)
            + p.sis.bosque.opciones_lugar(l)                     # tu parcela forestal, en la cooperativa del campo (bosque.py)
            + p.sis.agua_campo.opciones_lugar(l) + p.sis.certificacion_campo.opciones_lugar(l)   # el agua, el tiempo y los sellos, en la cooperativa del campo
            + p.sis.criptas.opciones_lugar(l)                    # bajar a las criptas, en el cementerio; entregar lo hallado, en un museo (criptas.py)
            + p.sis.ring_calle.opciones_lugar(l)                 # el ring clandestino de noche, y denunciarlo en la comisaría (ring_calle.py)
            + p.sis.familia_prota.opciones_lugar(l) + p.sis.vehiculos_mas.opciones_lugar(l) + p.sis.negocios_vivos.opciones_lugar(l) + p.sis.afluencia.opciones_lugar(l) + p.sis.ciudad_mas.opciones_lugar(l) + p.sis.vida_mas.opciones_lugar(l) + p.sis.mundo_vida.opciones_lugar(l) + p.sis.adultos_ciudad.opciones_lugar(l) + p.sis.clasif.opciones_lugar(l) + p.sis.tratos_hampa.opciones_lugar(l) + p.sis.naturaleza.opciones_lugar(l) + p.sis.asociacion.opciones_lugar(l)
            + p.sis.esquiva.opciones_lugar(l)
            + p.sis.piratas.opciones_lugar(l)                    # los piratas: la ronda en la taberna, el patio de Isla Ceniza y entregarlos en la comisaría (piratas.py)
            + p.sis.banda_ajena.opciones_lugar(l)                # el cuartel de una banda: presentarte, o ver a los tuyos (banda_ajena.py)
            + p.sis.oficios_oido.opciones_lugar(l)               # los oficios de oído, tu cerradura y los encargos de tu empresa (oficios_oido.py)
            + p.sis.turnos.opciones_lugar(l)                     # el turno de camarero, en bares, tabernas, pizzerías y restaurantes (turnos_hosteleria.py)
            + p.sis.vida_en_casa.opciones_lugar(l)               # el antojo del embarazo, donde se vende (vida_en_casa.py)
            + p.sis.peinado.opciones_lugar(l) + p.sis.ropa_usada.opciones_lugar(l)      # peinarte en el hotel y el gimnasio; donar o arreglar ropa (peinado.py, ropa_usada.py)
            + p.sis.clientela.opciones_lugar(l)                  # la avería del local que dejaste para otro día (clientela.py)
            + p.sis.campo_conflictos.opciones_lugar(l)           # denunciar el robo de tu ganado en el cuartel (campo_conflictos.py)
            + menus_cocina_negocios.opciones_lugar(p, l) + p.sis.encargos_comida.opciones_lugar(l)      # la cocina de tu negocio, y entregar o cocinar un encargo de comida
            + p.sis.venta_patio.opciones_lugar(l)               # vender lo de tu casa en los mercados y las tiendas, y sus encargos (venta_patio.py)
            + p.sis.despensa_campo.opciones_lugar(l)            # vender lo de tu granja a bares, mesones y restaurantes (despensa_campo.py)
            + p.sis.servicios_rurales.opciones_lugar(l)      # el voluntariado del pueblo, en la cooperativa (servicios_rurales.py)
            + p.sis.campo_crimen.opciones_lugar(l)      # los golpes del campo por tu cuenta, en la cooperativa (campo_crimen.py)
            + p.sis.emergencias_campo.opciones_lugar(l))      # acudir a la emergencia del campo, en la cooperativa (emergencias_campo.py)


def con_lugar(p, l, ops):
    """Las opciones de un sitio con las de extras() delante de la de volver. Se rehacen cada vez que el menú se refresca
    (al comprar el caballo deja de salir «Comprar un caballo»), y lo que el sitio ya tenía no se repite."""
    if getattr(ops, "con_extras", None) is l:
        return ops

    def todas():
        base = list(ops() if callable(ops) else ops)
        ya = {o.texto for o in base}
        mas = [o for o in extras(p, l) if o.texto not in ya]
        if not mas:
            return base
        if base and str(base[-1].texto or "").startswith(SALIDAS):
            return base[:-1] + mas + base[-1:]
        return base + mas
    todas.con_extras = l
    return todas


def en_menu(p, l, m):
    """Pone las opciones de extras() en el menú que ha abierto un sitio por su cuenta, sin pasar por menus_lugar._menu_lugar
    ni menus_lugares._menu (menus_lugar.lugar lo llama con el menú que haya quedado arriba). Un menú que ya las tiene, o del
    que no se puede salir, se queda como está."""
    if not isinstance(m, Menu) or m is p or not m.escapable or getattr(m._fuente, "con_extras", None) is l:
        return
    m._fuente = con_lugar(p, l, m._fuente)
    m.refrescar(False)


def opciones_movil(p, Opcion_):
    """Los trabajos turbios que no tienen sitio: se hacen desde el móvil, en «Trabajos turbios»."""
    of = p.sis.oficios
    lista = [o for o in oficios() if o.get("movil") and of.vale(o)]
    if not lista:
        return []

    def menu():
        def ops():
            out = []
            for o in lista:
                motivo = of.motivo(o)
                out.append(Opcion(tr("{oficio}{m}").format(oficio=of.nombre_de(o).capitalize(), m=(". " + motivo) if motivo else ""), (lambda o=o: (p.app.cerrar(m), of.jornada(o))),
                                  ayuda=o.get("intro") or tr("Unos cuantos casos: eliges qué haces, y cada cosa tiene sus consecuencias.")))
            out.append(Opcion(tr("Volver"), lambda: p.app.cerrar(m)))
            return out
        m = Menu(p.app, tr("Trabajos turbios"), ops)
        p.app.abrir(m)
    return [Opcion_(tr("Trabajos turbios"), menu, ayuda=tr("Estafas por teléfono, pirateo con el portátil, chantajes y otros trabajos que no tienen sitio fijo. Cada uno con su riesgo."))]


def opciones(si_no):
    return [si_no("trabajos_turbios", tr("Trabajos turbios"),
                  tr("Con sí, que es lo de serie, además de los oficios honrados salen trabajos turbios: carterismo, pirateo con el portátil, estafas, secuestros, "
                     "falsificaciones, furgones blindados, chantajes, trampas en el casino, arte falso y más, cada uno en su sitio o desde el móvil. Cada respuesta tiene "
                     "sus consecuencias: búsqueda de la policía, fama en la calle, antecedentes. Se cobra en negro. Con no, no salen.")),
            si_no("oficios_jugados", tr("Oficios que se juegan"),
                  tr("Con sí, que es lo de serie, en el hospital, la comisaría, la redacción de El Faro, la playa, el restaurante, la discoteca, el cuartel y otros "
                     "sitios puedes trabajar una jornada de enfermero, médico, abogado, periodista, fotógrafo, profesor, socorrista, cocinero, DJ, cartero, guía, "
                     "guardacostas o soldado: casos en los que decides qué haces, y cobras según cómo te vaya. Algunos piden un título o estar en forma. Con no, no salen."))]
