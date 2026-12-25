"""Más negocios que comprar, cada uno con su forma de llevarse (1.8.6, issue 135).

Los negocios nuevos son lugares del mapa de tipo «negocio» con una marca «especial» que dice qué clase son. Se compran y
se llevan como los demás (precio, lo que dan cada medianoche, empleados, precios, horario, tapadera) y, además, cada clase
trae lo suyo, descrito en los datos (evolucion.json, sección tipos_negocio_mas) con piezas que entiende este módulo:

- flota: unidades que compras (taxis, grúas, amarres, avionetas, furgonetas, vigilantes...); cada una suma a lo que da el
  negocio cada día, hasta un tope.
- programas: la forma de llevarlo (la cartelera del cine, la carta del restaurante, las tarifas, lo que se emite...), con
  lo que da de más o de menos, el prestigio de cada día y el riesgo de una multa.
- producción: lo ilegal que se hace de noche (billetes falsos, papeles, piezas de coches robados, la carga especial): da
  dinero negro cada noche, con su riesgo de redada. Puede gastar material (lo que se compra al por mayor, «material»,
  «material_noche», «material_precio», «material_tope») y costar algo cada noche («coste_noche»: sueldos, luz, alquiler):
  sin material no se produce, y lo que se gana es lo que da menos lo que cuesta, que puede ser una pérdida (issue 187).
  Sin esos campos, como las de serie, da lo que dice cada noche.
- servicios: lo que se compra como cliente (lavar el coche, ver una película, cenar, una ronda de golf, un vuelo por la
  costa, un helado, papeles nuevos...), gratis si el negocio es tuyo; algunos abren el menú de otro sitio del juego (el
  desguace, el taxi) o te dan un vehículo de trabajo.
- juegos: las mesas y las máquinas del sitio (tragaperras.py, la ruleta, el blackjack, el póquer).
- sucesos: lo que pasa algún día (la noche de estreno, un torneo, una crítica en El Muelle), con su premio o su golpe.
- blanqueo: cuánto lava más este negocio cuando hace de tapadera (honrado.py).
- verano: lo que da de más en verano (la heladería).

Con la grúa (trabajos.py), un coche mal aparcado se puede llevar a tu depósito (clase «gruas»: cobras el servicio y la tasa
que paga su dueño) o a tu chatarrería (clase «desguace_robados»: lo despiezas en negro, y su dueño puede denunciar) en vez
de al desguace, si son tuyos y están en la misma localidad. Los números y las frases, con los demás (grua_...).

Opción «Los negocios nuevos» (Opciones, Vida, reputación y consecuencias): sí, lo de serie, o no (los sitios siguen en el
mapa, pero solo se compran y dan lo de cualquier negocio). Solo jugando sin conexión: no entran en la huella del mundo ni
en lo que se manda al servidor (marca «solo_sin_conexion» de cada lugar). Subsistema p.sis.negocios_mas; lo de cada
negocio tuyo, en j.negocios_mas (estado_evolucion.py).
"""
import random

from . import contenido
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion
from .formato import euros
from . import desguace, menus_extra, menus_lugar, ocio, ocio_poquer, taxi_alquilado, tragaperras

AJ = Ajustes("negocios_mas", {"suceso_pct": 6, "redada_multa_pct": 100, "redada_sospecha": 12, "venta_flota_pct": 50,
                              "grua_tasa_deposito": 150, "grua_despiece_pct": 50, "grua_despiece_min": 200, "grua_denuncia_pct": 20,
                              "grua_denuncia_multa": 1500, "grua_sospecha": 4}, {
    "frases_redada": [tr("La policía entra de madrugada en {local}: se lleva lo que había, para la producción y te pone una multa de {euros}.")],
    "frases_produccion": [tr("{local} deja esta noche {euros} en negro.")],
    "frases_multa": [tr("{local}: una multa de {euros} por {programa}.")],
    "frases_sin_material": [tr("{local} no produce esta noche: no queda {material}.")],
    "frases_produccion_perdida": [tr("{local} pierde esta noche {euros}: lo que se saca no llega para pagar lo que cuesta hacerlo.")],
    "frases_grua_deposito": [tr("Dejas el {coche} en {local}. Su dueño pasa a recogerlo y paga {euros} de tasa del depósito, que son para ti.")],
    "frases_grua_despiece": [tr("En {local} despiezan el {coche} en un rato, sin preguntas: {euros} en negro por las piezas.")],
    "frases_grua_denuncia": [tr("El dueño del {coche} ha denunciado que se lo robaron, y la policía ha encontrado los restos en {local}: multa de {euros}.")],
}, cero=("suceso_pct", "redada_multa_pct", "redada_sospecha", "venta_flota_pct", "grua_tasa_deposito", "grua_despiece_pct", "grua_despiece_min",
         "grua_denuncia_pct", "grua_denuncia_multa", "grua_sospecha"))


def _t(**kw):
    return kw


TIPOS_SERIE = [
    _t(id="lavado", nombre=tr("Lavado de coches"), blanqueo=3, desc=tr("Túneles de lavado, mangueras a presión y aspiradoras. Da poco, pero lava muy bien el dinero sucio cuando hace de tapadera."),
       servicios=[_t(id="lavar", nombre=tr("Lavar tu vehículo"), precio=8, animo=2, prestigio=0.2, sonido="lavado_coches",
                     texto=tr("Agua a presión, los cepillos que giran, cera y secado: tu vehículo sale reluciente."))],
       programas=[_t(id="normal", nombre=tr("lavado normal"), desc=tr("Lo de siempre.")),
                  _t(id="mano", nombre=tr("a mano, con cera"), ingreso_pct=15, prestigio_dia=0.1, desc=tr("Da más y gusta a la clientela fina.")),
                  _t(id="noche", nombre=tr("abierto toda la noche"), ingreso_pct=25, riesgo_pct=5, multa=400, desc=tr("Da más, pero de noche hay jaleo y a veces multa."))]),
    _t(id="taxis", nombre=tr("Empresa de taxis"), desc=tr("Tu flota, tus conductores y la emisora de la centralita."),
       flota=_t(unidad=tr("taxi"), unidades=tr("taxis"), precio=9000, rinde=110, max=10, sonido="arranque"),
       servicios=[_t(id="conducir", nombre=tr("Coger un taxi de la empresa y hacer un turno"), precio=0, solo_dueno=True, crea="taxi",
                     texto=tr("Te dan las llaves de un taxi de la flota. Sube con F y pulsa J para empezar las carreras."))],
       programas=[_t(id="normales", nombre=tr("tarifas normales"), desc=tr("Lo de siempre.")),
                  _t(id="nocturna", nombre=tr("tarifa nocturna alta"), ingreso_pct=20, prestigio_dia=-0.1, desc=tr("Da más, pero la gente se queja de los precios.")),
                  _t(id="baratas", nombre=tr("tarifas baratas"), ingreso_pct=10, prestigio_dia=0.15, desc=tr("Más carreras y el barrio te lo agradece."))],
       sucesos=[_t(texto=tr("La competencia te ha quitado clientes con una aplicación nueva."), ingreso=-200), _t(texto=tr("Un congreso en la ciudad: los taxis no dan abasto."), ingreso=500)]),
    _t(id="gruas", nombre=tr("Grúas y depósito municipal"), desc=tr("Las grúas retiran los coches mal aparcados y averiados por encargo del ayuntamiento, y los dueños pagan por recuperarlos."),
       flota=_t(unidad=tr("grúa"), unidades=tr("grúas"), precio=15000, rinde=160, max=6, sonido="grua_cabrestante"),
       servicios=[_t(id="grua", nombre=tr("Sacar una grúa y trabajar"), precio=0, solo_dueno=True, crea="grua",
                     texto=tr("Te dan una grúa de la empresa. Con la X engancha el coche de al lado."))],
       programas=[_t(id="contrato", nombre=tr("contrato con el ayuntamiento"), desc=tr("Lo de siempre: coches mal aparcados y averiados.")),
                  _t(id="caza", nombre=tr("a la caza de multas"), ingreso_pct=30, prestigio_dia=-0.3, riesgo_pct=4, multa=800,
                     desc=tr("Se llevan todo lo que pueden: da mucho más, el barrio te odia y alguna vez te denuncian."))]),
    _t(id="cine", nombre=tr("Cine"), desc=tr("Sus salas, su cartelera y el olor a palomitas."),
       servicios=[_t(id="pelicula", nombre=tr("Ver una película"), precio=8, horas=2, animo=10, sonido="proyector_cine",
                     texto=tr("Se apagan las luces, suena el proyector y durante dos horas no existe nada más."))],
       programas=[_t(id="estrenos", nombre=tr("estrenos"), ingreso_pct=20, desc=tr("Lo que todo el mundo quiere ver: da más.")),
                  _t(id="clasicos", nombre=tr("clásicos y cine de autor"), ingreso_pct=-10, prestigio_dia=0.2, desc=tr("Da menos, pero da prestigio.")),
                  _t(id="golfa", nombre=tr("sesión golfa de madrugada"), ingreso_pct=25, riesgo_pct=4, multa=500, desc=tr("Da más, con algún jaleo y multa."))],
       sucesos=[_t(texto=tr("Noche de estreno: cola hasta la esquina y fotógrafos en la puerta."), ingreso=600, prestigio=1)]),
    _t(id="golf", nombre=tr("Club de golf"), desc=tr("Césped perfecto, cuotas altas y socios con mucho poder: aquí se hacen contactos y se oyen secretos."),
       servicios=[_t(id="ronda", nombre=tr("Jugar una ronda"), precio=60, horas=3, animo=8, prestigio=1, sonido="golf_golpe", soplo_pct=25,
                     texto=tr("Dieciocho hoyos al sol. Entre golpe y golpe, se habla de negocios."))],
       programas=[_t(id="exclusivo", nombre=tr("cuotas altas, muy exclusivo"), ingreso_pct=20, prestigio_dia=0.2, desc=tr("Pocos socios, que pagan mucho.")),
                  _t(id="abierto", nombre=tr("abierto a todo el mundo"), ingreso_pct=5, prestigio_dia=0.1, desc=tr("Más socios, menos cuota."))],
       sucesos=[_t(texto=tr("Torneo benéfico en tu club: se habla de ti en las páginas de sociedad."), ingreso=400, prestigio=2)]),
    _t(id="restaurante", nombre=tr("Restaurante"), desc=tr("Cocina, sala, reservas y la crítica de El Muelle, que lo lee toda la ciudad."),
       servicios=[_t(id="cenar", nombre=tr("Cenar"), precio=35, hambre=70, animo=8, horas=1.5, sonido="cocina_freir", texto=tr("Te sientan junto a la ventana. La comida está a la altura."))],
       programas=[_t(id="casera", nombre=tr("cocina casera"), desc=tr("Lo de siempre.")), _t(id="autor", nombre=tr("cocina de autor"), ingreso_pct=25, prestigio_dia=0.2,
                                                                                         desc=tr("Da más y da prestigio, si la cocina está a la altura.")),
                  _t(id="menu", nombre=tr("menú del día barato"), ingreso_pct=10, prestigio_dia=0.1, desc=tr("Lleno a mediodía."))],
       sucesos=[_t(texto=tr("La crítica de El Muelle pone tu restaurante por las nubes."), ingreso=500, prestigio=2),
                _t(texto=tr("La crítica de El Muelle no ha tenido un buen día en tu restaurante."), ingreso=-300, prestigio=-1),
                _t(texto=tr("El alcalde ha cenado en tu restaurante y lo ha contado en la radio."), ingreso=300, prestigio=2)]),
    _t(id="recreativo", nombre=tr("Salón recreativo"), juegos=["tragaperras"], desc=tr("Máquinas que pitan, gente joven y una trastienda donde se hacen otros negocios."),
       servicios=[_t(id="partida", nombre=tr("Echar una partida a las máquinas"), precio=2, animo=4, sonido="recreativo_ambiente", texto=tr("Luces, pitidos y una partida que se alarga más de la cuenta."))],
       produccion=_t(nombre=tr("venta bajo mano en la trastienda"), por_noche=900, riesgo_pct=6, multa=3000)),
    _t(id="puerto_deportivo", nombre=tr("Puerto deportivo"), desc=tr("Pantalanes, amarres alquilados, un taller de barcos y un rincón tranquilo para lo que llega por mar."),
       flota=_t(unidad=tr("amarre"), unidades=tr("amarres"), precio=4000, rinde=60, max=20, sonido="lugar_embarcadero"),
       produccion=_t(nombre=tr("contrabando por mar"), por_noche=1600, riesgo_pct=7, multa=6000),
       sucesos=[_t(texto=tr("Regata en tu puerto: todos los amarres llenos."), ingreso=500, prestigio=1)]),
    _t(id="hangar", nombre=tr("Hangar de vuelos"), desc=tr("Vuelos turísticos por la costa, carga aérea y un hangar para tus aparatos."),
       flota=_t(unidad=tr("avioneta"), unidades=tr("avionetas"), precio=40000, rinde=420, max=4, sonido="motor_avioneta"),
       servicios=[_t(id="vuelo", nombre=tr("Vuelo turístico por la costa"), precio=120, horas=1, animo=15, sonido="motor_avioneta",
                     texto=tr("Despegáis y la costa entera se ve desde arriba: los acantilados, el puerto, las islas."))],
       produccion=_t(nombre=tr("carga especial"), por_noche=3000, riesgo_pct=9, multa=12000)),
    _t(id="heladeria", nombre=tr("Heladería con furgonetas"), verano=100, blanqueo=1.5,
       desc=tr("Helados artesanos y furgonetas con su musiquilla por las playas y las plazas. En verano no da abasto."),
       flota=_t(unidad=tr("furgoneta de helados"), unidades=tr("furgonetas de helados"), precio=6000, rinde=80, max=6, sonido="claxon_helados"),
       servicios=[_t(id="helado", nombre=tr("Tomar un helado"), precio=4, hambre=10, animo=4, sonido="claxon_helados", texto=tr("Dos bolas, una de cada. Se derrite antes de que te des cuenta.")),
                  _t(id="furgoneta", nombre=tr("Salir con una furgoneta de helados"), precio=0, solo_dueno=True, crea="heladero",
                     texto=tr("Te dan las llaves de una furgoneta. La musiquilla avisa a todo el barrio."))],
       produccion=_t(nombre=tr("venta bajo mano desde las furgonetas"), por_noche=900, riesgo_pct=6, multa=3000)),
    _t(id="emisora", nombre=tr("Emisora de radio"), desc=tr("Tu propia emisora: oyentes, anunciantes y el poder de hablar de quien quieras."),
       servicios=[_t(id="programa", nombre=tr("Hacer un programa tú"), precio=0, solo_dueno=True, horas=2, animo=6, prestigio=1, sonido="emisora_sintonia",
                     texto=tr("Te pones los cascos, suena la sintonía y durante dos horas la ciudad te escucha."))],
       programas=[_t(id="musica", nombre=tr("música"), desc=tr("Lo de siempre.")), _t(id="noticias", nombre=tr("noticias"), prestigio_dia=0.3, desc=tr("Da prestigio.")),
                  _t(id="tertulia", nombre=tr("tertulia política"), ingreso_pct=10, prestigio_dia=0.2, fama_dia=0.3, desc=tr("Da que hablar: tu nombre suena en la calle y en el ayuntamiento."))],
       sucesos=[_t(texto=tr("Un anunciante grande contrata una campaña en tu emisora."), ingreso=700)]),
    _t(id="seguridad", nombre=tr("Empresa de seguridad"), desc=tr("Vigilantes y escoltas para comercios, fiestas y gente importante. Y la excusa perfecta para tener gente armada."),
       flota=_t(unidad=tr("vigilante"), unidades=tr("vigilantes"), precio=3000, rinde=65, max=15),
       programas=[_t(id="comercios", nombre=tr("contratos con comercios"), desc=tr("Lo de siempre.")),
                  _t(id="vip", nombre=tr("escoltas de gente importante"), ingreso_pct=25, prestigio_dia=0.1, desc=tr("Da más y abre puertas."))]),
    _t(id="casino", nombre=tr("Gran casino"), juegos=["tragaperras", "ruleta", "blackjack", "poquer"],
       desc=tr("Ruleta, cartas, filas de máquinas y una sala para los que apuestan fuerte."),
       programas=[_t(id="limpio", nombre=tr("mesas limpias"), desc=tr("Lo de siempre.")),
                  _t(id="trampas", nombre=tr("la casa hace trampas"), ingreso_pct=35, prestigio_dia=-0.2, riesgo_pct=6, multa=10000, desc=tr("Da mucho más, hasta que te pillan."))],
       sucesos=[_t(texto=tr("Pillan a un tramposo contando cartas en tu casino."), ingreso=300), _t(texto=tr("Una mala noche: alguien ha hecho saltar la banca en la ruleta."), ingreso=-1500)]),
    _t(id="imprenta", nombre=tr("Imprenta"), ilegal=True, desc=tr("De día imprime carteles y folletos. De noche, otra cosa."),
       produccion=_t(nombre=tr("billetes falsos"), por_noche=2500, riesgo_pct=7, multa=8000, sonido="imprenta_billetes")),
    _t(id="falsificador", nombre=tr("Gestoría"), ilegal=True, desc=tr("Una gestoría de barrio con una trastienda donde se hacen papeles que no son lo que parecen."),
       servicios=[_t(id="papeles", nombre=tr("Papeles nuevos: que dejen de buscarte"), precio=3000, quita_busqueda=True, sonido="sello_documentos",
                     texto=tr("Una foto, un sello y otro nombre. La policía pierde tu pista.")),
                  _t(id="antecedentes", nombre=tr("Limpiar el antecedente más leve"), precio=6000, quita_antecedente=True, sonido="sello_documentos",
                     texto=tr("Un expediente que se pierde en un cajón. Uno menos."))],
       produccion=_t(nombre=tr("papeles para clientes"), por_noche=1200, riesgo_pct=5, multa=5000, sonido="sello_documentos")),
    _t(id="desguace_robados", nombre=tr("Desguace"), ilegal=True, desc=tr("Coches que entran enteros y salen en piezas, sin preguntas."),
       servicios=[_t(id="despiece", nombre=tr("Llevar un coche al desguace"), precio=0, menu="desguace", texto="")],
       produccion=_t(nombre=tr("piezas de coches robados por encargo"), por_noche=1100, riesgo_pct=6, multa=5000, sonido="chapa_martillo")),
]
_DATOS = {"tipos": [dict(t) for t in TIPOS_SERIE]}


def configurar(d):
    v = [x for x in d.get("tipos_negocio_mas", []) if isinstance(x, dict) and x.get("id")]
    _DATOS["tipos"] = v or [dict(t) for t in TIPOS_SERIE]


def tipos():
    return _DATOS["tipos"]


def tipo_de(l):
    especial = l.get("especial") if l is not None and hasattr(l, "get") else None
    return next((t for t in tipos() if t["id"] == especial), None) if especial else None


_FLOTA = ("unidad", "unidades", "precio", "rinde", "max", "sonido")
_PRODUCCION = ("nombre", "por_noche", "riesgo_pct", "multa", "sonido", "material", "material_noche", "material_precio", "material_tope", "coste_noche")


def _parte(t, clave, campos):
    """La flota o la producción de una clase de negocio: como objeto (los de serie) o con sus campos sueltos, «flota_precio»,
    «produccion_por_noche»... (como se escriben en el editor). None si no tiene."""
    if not t:
        return None
    if isinstance(t.get(clave), dict):
        return t[clave]
    d = {k: t[clave + "_" + k] for k in campos if t.get(clave + "_" + k) not in (None, "")}
    return d if d.get(campos[0]) else None


def plano(t):
    """Una clase de negocio con la flota y la producción en campos sueltos, como la guardan los datos y el editor."""
    out = {k: v for k, v in t.items() if k not in ("flota", "produccion")}
    for clave, campos in (("flota", _FLOTA), ("produccion", _PRODUCCION)):
        for k, v in (t.get(clave) or {}).items():
            if k in campos:
                out[clave + "_" + k] = v
    return out


def _n(d, k, serie=0.0):
    try:
        return float(d.get(k, serie))
    except (TypeError, ValueError, AttributeError):
        return float(serie)


def material(prod):
    """Lo que gasta una producción cada noche: (cómo se llama, unidades por noche, precio de cada una al por mayor, cuántas
    caben). None si no gasta nada, como las de serie."""
    n = int(_n(prod, "material_noche"))
    if not prod or n <= 0:
        return None
    return str(prod.get("material") or tr("material")), n, max(0, int(_n(prod, "material_precio"))), max(n, int(_n(prod, "material_tope")) or n * 10)


def neto(prod):
    """Lo que deja una noche de producción: lo que da menos lo que cuesta (coste_noche y el material que gasta). Puede ser
    negativo."""
    m = material(prod)
    return int(_n(prod, "por_noche")) - int(_n(prod, "coste_noche")) - (m[1] * m[2] if m else 0)


@registrar
class NegociosMas(Subsistema):
    nombre = "negocios_mas"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def activa(self):
        try:
            return bool(self.p.cfg["negocios_mas"]) and contenido.permite(self.p, "negocios_mas")
        except (KeyError, TypeError, AttributeError):
            return True

    def estado(self, l):
        st = self.j.negocios_mas.negocios
        e = st.get(l.id)
        if not isinstance(e, dict):
            e = st[l.id] = {}
        t = tipo_de(l) or {}
        e.setdefault("flota", 0)
        e.setdefault("programa", (t.get("programas") or [{}])[0].get("id"))
        e.setdefault("produce", False)
        return e

    def programa(self, l):
        t = tipo_de(l) or {}
        e = self.estado(l)
        return next((x for x in t.get("programas") or [] if x.get("id") == e.get("programa")), None)

    def mios(self):
        p = self.p
        return [l for l in (p.lugares.get(i) for i in p.j.propiedades) if l is not None and tipo_de(l)]

    # ------------------------------------------------------------------ la grúa: el coche mal aparcado, a lo tuyo
    def grua_destinos(self):
        """Tu depósito de grúas y tu chatarrería en esta localidad, si los tienes: adonde puede ir un coche mal aparcado."""
        if not self.activa():
            return []
        mapa = getattr(self.p.mundo, "id", None)
        return [l for l in self.mios() if l.get("especial") in ("gruas", "desguace_robados") and getattr(l, "mapa", mapa) == mapa]

    def grua_valor(self, v):
        """Lo que darían en negro las piezas de este coche en tu chatarrería."""
        if v is None or not getattr(v, "modelo", None):
            return AJ.entero("grua_despiece_min")
        return max(AJ.entero("grua_despiece_min"), int(desguace.valor(v) * AJ("grua_despiece_pct") / 100.0))

    def grua_elegir(self, t):
        """Al enganchar un coche mal aparcado con un depósito o una chatarrería tuya cerca: adónde lo llevas. Sin elegir,
        al desguace de siempre, que es adonde ya apunta el GPS."""
        p, app = self.p, self.p.app
        mios = self.grua_destinos()
        if not mios:
            return None
        des = t["lugar"]

        def ir(l, clase):
            def f():
                app.cerrar(m)
                if l is not des:
                    t.update(lugar=l, destino=clase, dist=p._dist(l), texto=tr("Grúa: lleva el coche enganchado a {nombre}.").format(nombre=l.nombre))
                    p.gps_a_lugar(l, auto=True)
                p.decir(tr("Llévalo a {nombre}.").format(nombre=l.nombre), True)
            return f
        ops = [Opcion(tr("{nombre}: cobras el servicio, como siempre").format(nombre=des.nombre), ir(des, ""), callado=True,
                      ayuda=tr("El desguace de siempre: la paga del servicio, sin más."))]
        for l in mios:
            if l.get("especial") == "gruas":
                ops.append(Opcion(tr("{nombre}, tu depósito: el servicio y {euros} de tasa").format(nombre=l.nombre, euros=euros(AJ.entero("grua_tasa_deposito"))),
                                  ir(l, "gruas"), callado=True, ayuda=tr("Cobras el servicio como siempre y, además, la tasa que paga su dueño al recogerlo. Todo legal.")))
            else:
                ops.append(Opcion(tr("{nombre}, tu chatarrería: unos {euros} en negro").format(nombre=l.nombre, euros=euros(t.get("despiece", 0))),
                                  ir(l, "desguace_robados"), callado=True,
                                  ayuda=tr("No cobras el servicio: lo despiezas y vendes las piezas en negro. Pero su dueño puede denunciar el robo, y entonces hay multa y la policía se fija en ti.")))
        m = Menu(app, tr("¿Adónde llevas el coche?"), ops)
        app.abrir(m)
        return m

    def grua_entregar(self, t, rng=random):
        """El coche ya está en tu depósito o en tu chatarrería: la tasa, o las piezas en negro con su riesgo. Devuelve
        True si lo cobra esto (en la chatarrería no hay paga del servicio)."""
        p, clase = self.p, t.get("destino")
        l, coche = t.get("lugar"), t.get("coche") or tr("coche")
        if clase == "gruas":
            n = AJ.entero("grua_tasa_deposito")
            t["ganado"] += n
            p.dar_dinero(n, tr("Tasa del depósito"))
            p.decir(AJ.frase("frases_grua_deposito", coche=coche, local=l.nombre, euros=euros(n)))
            return False
        if clase != "desguace_robados":
            return False
        n = int(t.get("despiece", 0))
        t["hechas"] += 1
        t["ganado"] += n
        p.hon_negro(n)
        p.j.dinero += n
        p.j.stats["dinero_ganado"] = p.j.stats.get("dinero_ganado", 0) + n
        p.j.stats["coches_despiezados"] = p.j.stats.get("coches_despiezados", 0) + 1
        p.son("chapa_martillo", cat="interfaz", vol=0.6)
        p.decir(AJ.frase("frases_grua_despiece", coche=coche, local=l.nombre, euros=euros(n)))
        if rng.random() * 100 < AJ("grua_denuncia_pct"):
            multa = AJ.entero("grua_denuncia_multa")
            p.j.banco -= multa
            p.hon_sospechar(AJ("grua_sospecha"))
            p.son("estrella_sube", cat="interfaz", vol=0.6)
            p.decir(AJ.frase("frases_grua_denuncia", coche=coche, local=l.nombre, euros=euros(multa)))
        return True

    # ------------------------------------------------------------------ lo que da
    def factor(self, l):
        """Lo que multiplica lo que da un negocio tuyo de estos esta medianoche (partida._cobrar_negocios): su programa, su
        flota y el verano."""
        t = tipo_de(l)
        if not t or not self.activa():
            return 1.0
        e = self.estado(l)
        f = 1.0 + _n(self.programa(l) or {}, "ingreso_pct") / 100.0
        fl = _parte(t, "flota", _FLOTA)
        if fl and e["flota"]:
            f += int(e["flota"]) * _n(fl, "rinde") / max(1.0, float(l.get("ingresos", 0) or 1))
        if t.get("verano"):
            if ocio.estacion(self.p)[0] == "verano":
                f *= 1 + _n(t, "verano") / 100.0
        return max(0.0, f)

    def blanqueo(self, l):
        """Cuántas veces más lava este negocio cuando hace de tapadera (honrado.py)."""
        t = tipo_de(l)
        return max(0.0, _n(t, "blanqueo", 1.0)) if t and self.activa() else 1.0

    # ------------------------------------------------------------------ cada noche
    def _al_dia(self, dia):
        if not self.activa():
            return
        p = self.p
        for l in self.mios():
            t = tipo_de(l)
            e = self.estado(l)
            pr = self.programa(l)
            if pr:
                if pr.get("prestigio_dia"):
                    p.cambiar_ciudadania(_n(pr, "prestigio_dia"))
                if pr.get("fama_dia"):
                    p.cambiar_reputacion(_n(pr, "fama_dia"))
                if pr.get("riesgo_pct") and random.random() * 100 < _n(pr, "riesgo_pct"):
                    multa = int(_n(pr, "multa"))
                    p.j.banco -= multa
                    p.decir(AJ.frase("frases_multa", local=l.nombre, euros=euros(multa), programa=pr.get("nombre", "")))
            prod = _parte(t, "produccion", _PRODUCCION)
            mat = material(prod) if prod else None
            if prod and e.get("produce") and mat and int(e.get("material", 0) or 0) < mat[1]:
                p.son("menu_borde", cat="interfaz", vol=0.5)
                p.decir(AJ.frase("frases_sin_material", local=l.nombre, material=mat[0]))
            elif prod and e.get("produce"):
                if random.random() * 100 < _n(prod, "riesgo_pct"):
                    multa = int(_n(prod, "multa") * AJ("redada_multa_pct") / 100.0)
                    p.j.banco -= multa
                    e["produce"] = False
                    if mat:
                        e["material"] = 0                   # la policía se lleva lo que había
                    p.hon_sospechar(AJ("redada_sospecha"))
                    p.son("estrella_sube", cat="interfaz", vol=0.6)
                    p.decir(AJ.frase("frases_redada", local=l.nombre, euros=euros(multa)))
                else:
                    if mat:
                        e["material"] = int(e.get("material", 0) or 0) - mat[1]
                    n = int(_n(prod, "por_noche")) - int(_n(prod, "coste_noche"))      # el material ya se pagó al comprarlo
                    if n >= 0:
                        p.hon_negro(n)
                        contenido.ingreso(p, "negocios", n)      # en un servidor que lo tiene en privado, se justifica (contenido.py)
                        p.j.dinero += n
                        p.j.stats["dinero_ganado"] += n
                        p.decir(AJ.frase("frases_produccion", local=l.nombre, euros=euros(n)))
                    else:
                        p.j.banco += n
                        p.decir(AJ.frase("frases_produccion_perdida", local=l.nombre, euros=euros(-n)))
            if t.get("sucesos") and random.random() * 100 < AJ("suceso_pct"):
                s = random.choice(t["sucesos"])
                n = int(_n(s, "ingreso"))
                contenido.ingreso(p, "negocios", n)      # en un servidor que lo tiene en privado, se justifica (contenido.py)
                p.j.banco += n
                if s.get("prestigio"):
                    p.cambiar_ciudadania(_n(s, "prestigio"))
                p.decir(tr("{local}: {texto}").format(local=l.nombre, texto=s.get("texto", "")) + (" " + tr("{euros} de más.").format(euros=euros(n)) if n > 0 else
                                                                                                     " " + tr("{euros} de menos.").format(euros=euros(-n)) if n < 0 else ""))

    # ------------------------------------------------------------------ como cliente y como dueño
    def _servicio(self, l, s, dueno):
        p = self.p
        app = p.app

        def f():
            if s.get("menu") == "desguace":
                return menus_lugar._desguace(p, l)
            precio = 0 if dueno else int(_n(s, "precio"))
            if precio and not p.pagar(precio):
                return None
            if s.get("sonido"):
                p.son(s["sonido"], cat="interfaz", vol=0.7)
            if s.get("crea"):
                x, y, d = p.mundo.plaza_junto_a(l)
                v = p.crear_vehiculo(s["crea"], x, y, d, None)
                v.propio = True
                v.alquilado = True
                return app.decir((s.get("texto") or "") + " " + p.situar(x, y, tr("Está")) + ".", True)
            if s.get("quita_busqueda") and p.j.estrellas:
                p.limpiar_busqueda(hablar=False)
            if s.get("quita_antecedente"):
                vigentes = p.hon_antecedentes()
                if vigentes:
                    p.j.antecedentes.remove(vigentes[-1])
            if s.get("hambre"):
                p.j.hambre = max(0.0, p.j.hambre - _n(s, "hambre"))
            if s.get("animo"):
                p.cambiar_animo(_n(s, "animo"))
            if s.get("prestigio"):
                p.cambiar_ciudadania(_n(s, "prestigio"))
            if s.get("horas"):
                p.pasar_horas(_n(s, "horas"))
            texto = s.get("texto") or ""
            if s.get("soplo_pct") and random.random() * 100 < _n(s, "soplo_pct"):
                ganas = random.choice((300, 500, 800))
                p.j.banco += ganas
                texto += " " + tr("Un socio te pasa un soplo de bolsa que sale bien: {euros} más en el banco.").format(euros=euros(ganas))
            app.decir(texto.strip() or tr("Hecho."), True)
        return f

    def _costes(self, prod):
        """Lo que cuesta producir, para decirlo junto a lo que da. Vacío si no cuesta nada, como las de serie."""
        mat, coste = material(prod), int(_n(prod, "coste_noche"))
        if not mat and not coste:
            return ""
        partes = ([tr("{n} de {material}").format(n=mat[1], material=mat[0])] if mat else []) + ([tr("{euros} de gastos").format(euros=euros(coste))] if coste else [])
        return " " + tr("Cada noche gasta {lista}: deja {euros}.").format(lista=tr(" y ").join(partes), euros=euros(neto(prod)))

    def _juego(self, l, g):
        p = self.p
        if g == "tragaperras":
            return Opcion(tr("Las tragaperras"), lambda: tragaperras.abrir(p, l), ayuda=tr("Las máquinas de este sitio, cada una con su forma de jugar."))
        if g == "ruleta":
            return Opcion(tr("Ruleta"), lambda: menus_extra.ruleta(p), ayuda=tr("Al rojo o al negro, par o impar, una docena o un número."))
        if g == "blackjack":
            return Opcion(tr("Mesa de blackjack"), lambda: menus_lugar._blackjack(p), ayuda=tr("Contra la banca, a acercarte a 21 sin pasarte."))
        if g == "poquer":
            return Opcion(tr("Mesas de póquer"), lambda: ocio_poquer.menu_mesas(p, l, None), ayuda=tr("Texas hold'em contra los jugadores del casino."))
        return None

    def opciones_cliente(self, l):
        """Lo que se puede hacer como cliente en uno de estos negocios que no es tuyo."""
        t = tipo_de(l)
        extra = self.p.sis.funeraria_propia.opciones_lugar(l, False)     # el taller de ataúdes y el coche fúnebre (funeraria_propia.py)
        extra = extra + taxi_alquilado.opciones_gruas(self.p, l, lambda: menus_extra._volver_al_juego(self.p))   # alquilar la grúa (issue 224)
        if not t or not self.activa():
            return extra
        ops = [Opcion(s["nombre"] + (": " + euros(int(_n(s, "precio"))) if _n(s, "precio") else ""), self._servicio(l, s, False), ayuda=s.get("texto") or None)
               for s in t.get("servicios") or [] if not s.get("solo_dueno")]
        ops += [o for o in (self._juego(l, g) for g in t.get("juegos") or []) if o is not None]
        return ops + extra

    def opciones_negocio(self, l, refrescar):
        """Lo propio de este negocio, para su dueño: la flota, el programa, la producción, los servicios y los juegos."""
        t = tipo_de(l)
        extra = self.p.sis.funeraria_propia.opciones_lugar(l, True)      # el almacén, las familias y el lado turbio de tu funeraria
        if not t or not self.activa():
            return extra
        p = self.p
        app = p.app
        e = self.estado(l)
        ops = [Opcion(tr("Qué es este negocio: {nombre}").format(nombre=t["nombre"]), lambda: app.decir(t.get("desc", ""), True), ayuda=t.get("desc") or None)]
        fl = _parte(t, "flota", _FLOTA)
        if fl:
            def comprar():
                if int(e["flota"]) >= int(_n(fl, "max")):
                    app.son("menu_borde")
                    return app.decir(tr("Ya tienes todos los que caben: {n}.").format(n=int(_n(fl, "max"))), True)
                if p.pagar(int(_n(fl, "precio"))):
                    e["flota"] = int(e["flota"]) + 1
                    if fl.get("sonido"):
                        p.son(fl["sonido"], cat="interfaz", vol=0.6)
                    app.decir(tr("Compras un {u}. Ya tienes {n}.").format(u=fl["unidad"], n=e["flota"]), True)
                    refrescar()

            def vender():
                if int(e["flota"]) <= 0:
                    app.son("menu_borde")
                    return app.decir(tr("No tienes ninguno."), True)
                e["flota"] = int(e["flota"]) - 1
                n = int(_n(fl, "precio") * AJ("venta_flota_pct") / 100.0)
                p.dar_dinero(n)
                app.decir(tr("Vendes un {u} por {euros}. Te quedan {n}.").format(u=fl["unidad"], euros=euros(n), n=e["flota"]), True)
                refrescar()
            ops += [Opcion(lambda: tr("Comprar un {u}: {euros}. Tienes {n} de {m}").format(u=fl["unidad"], euros=euros(int(_n(fl, "precio"))), n=e["flota"], m=int(_n(fl, "max"))), comprar,
                           callado=True, ayuda=tr("Cada {u} suma unos {euros} a lo que da el negocio cada día.").format(u=fl["unidad"], euros=euros(int(_n(fl, "rinde"))))),
                    Opcion(tr("Vender un {u}").format(u=fl["unidad"]), vender, callado=True, ayuda=tr("Te dan la mitad de lo que costó."))]
        progs = t.get("programas") or []
        if progs:
            def cambiar():
                ids = [x["id"] for x in progs]
                e["programa"] = ids[(ids.index(e["programa"]) + 1) % len(ids)] if e.get("programa") in ids else ids[0]
                pr = self.programa(l) or {}
                app.decir(tr("Ahora: {n}. {d}").format(n=pr.get("nombre", ""), d=pr.get("desc", "")), True)
                refrescar()
            ops.append(Opcion(lambda: tr("Cómo se lleva: {n}").format(n=(self.programa(l) or {}).get("nombre", "")), cambiar, callado=True,
                              ayuda=" ".join(tr("{n}: {d}").format(n=x.get("nombre", ""), d=x.get("desc", "")) for x in progs)))
        prod = _parte(t, "produccion", _PRODUCCION)
        mat = material(prod) if prod else None
        if mat:
            def comprar_material():
                tiene = int(e.get("material", 0) or 0)
                falta = mat[3] - tiene
                if falta <= 0:
                    app.son("menu_borde")
                    return app.decir(tr("El almacén está lleno: {n} de {m}.").format(n=tiene, m=mat[3]), True)
                if p.pagar_sin_fiar(falta * mat[2]):
                    e["material"] = mat[3]
                    p.son("reponer", cat="interfaz", vol=0.6)
                    app.decir(tr("Compras {n} de {material} por {euros}: el almacén queda lleno, para {noches} noches.").format(
                        n=falta, material=mat[0], euros=euros(falta * mat[2]), noches=mat[3] // mat[1]), True)
                    refrescar()
            ops.append(Opcion(lambda: tr("Comprar {material}: {euros}. Tienes {n} de {m}").format(
                material=mat[0], euros=euros(max(0, mat[3] - int(e.get("material", 0) or 0)) * mat[2]), n=int(e.get("material", 0) or 0), m=mat[3]),
                comprar_material, callado=True,
                ayuda=tr("Lo que gasta la producción, comprado al por mayor a {euros} cada unidad: cada noche se gastan {n}, y sin ello no se produce. "
                         "Se llena el almacén entero.").format(euros=euros(mat[2]), n=mat[1])))
        if prod:
            def alternar():
                e["produce"] = not e.get("produce")
                if e["produce"] and prod.get("sonido"):
                    p.son(prod["sonido"], cat="interfaz", vol=0.6)
                app.decir((tr("En marcha: {n}. Cada noche da {euros} en negro, con un riesgo de redada.") if e["produce"] else tr("Paras: {n}.")).format(
                    n=prod["nombre"], euros=euros(int(_n(prod, "por_noche")))) + (self._costes(prod) if e["produce"] else ""), True)
                refrescar()
            ops.append(Opcion(lambda: tr("{n}: {e}").format(n=prod["nombre"][:1].upper() + prod["nombre"][1:], e=tr("en marcha") if e.get("produce") else tr("parado")), alternar,
                              callado=True, ayuda=tr("Lo ilegal de este sitio: cada noche da {euros} en negro, y una de cada {r} noches, más o menos, hay redada, con multa de {m} y la policía fijándose en ti.").format(
                                  euros=euros(int(_n(prod, "por_noche"))), r=max(1, int(round(100 / max(1.0, _n(prod, "riesgo_pct"))))), m=euros(int(_n(prod, "multa")))) + self._costes(prod)))
        ops += [Opcion(s["nombre"], self._servicio(l, s, True), ayuda=s.get("texto") or None) for s in t.get("servicios") or []]
        ops += [o for o in (self._juego(l, g) for g in t.get("juegos") or []) if o is not None]
        return ops + extra


def opcion(si_no):
    return si_no("negocios_mas", tr("Los negocios nuevos: lavado de coches, taxis, grúas, cine, golf, restaurante, recreativo, puerto deportivo, hangar, heladería, emisora, "
                                    "seguridad, gran casino y los del lado oscuro"),
                 tr("Con sí, que es lo de serie, cada uno de estos negocios trae lo suyo: una flota que comprar (taxis, grúas, amarres, avionetas, furgonetas, vigilantes), "
                    "su forma de llevarlo (la cartelera, la carta, las tarifas, lo que se emite), lo que se hace de noche si es del lado oscuro (billetes falsos, papeles, "
                    "piezas, contrabando), lo que puedes comprar como cliente (lavar el coche, una película, cenar, golf, un vuelo, papeles nuevos) y sus juegos. Con no, "
                    "siguen en el mapa y se compran, pero dan lo de cualquier negocio. Solo jugando sin conexión."))
