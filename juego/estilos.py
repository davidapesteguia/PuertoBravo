"""Estilos de juego: una especialización en cada camino, para que dos partidas no se parezcan (propuesta de un jugador).

Hay tres caminos, y en cada uno se elige un estilo, con ventajas, costes y una consecuencia propia:

- Tu banda (Territorios, Tu banda, «Tu estilo de banda»; el juego lo recuerda al tener banda): con código, control
  territorial, contrabando y logística, o golpe y fuga. Cambiarlo cuesta dinero de la caja y la banda lo nota.
- La vida honrada (el móvil, «Tu estilo», y los menús Vida honrada y Vida cívica): comerciante y empresario, trabajo
  comunitario, investigación y periodismo, o la ley (juez, abogado o fiscal). Se elige sin que te busque la policía.
- La policía (en la comisaría, de agente con rango): patrulla y respuesta, investigación y anticorrupción, jefe o comisario
  (con rango alto) o policía comunitario.

Los estilos no son mecánicas sueltas: cambian lo que ya hay. Cada estilo trae sus efectos en los datos (una clave y un
valor; CLAVES dice qué es cada una), y cada sistema pregunta aquí con una línea, donde decide:

    p.sis.estilos.factor("proteccion_dinero")     # por cuánto se multiplica (1 sin estilo)
    p.sis.estilos.suma("golpe_busqueda")          # cuánto se suma (0 sin estilo)
    p.sis.estilos.es("banda", "codigo")           # si es ese el estilo de ese camino ahora

(o estilos.factor(p, ...), estilos.suma(p, ...) y estilos.es(p, ...), lo mismo). Sin estilo elegido, con la opción
«Estilos de juego» apagada o en un servidor, factor da 1 y suma 0: el juego de siempre. La intensidad (suaves, normales o
marcados) acerca o aleja cada efecto de lo de siempre.

Lo propio de cada estilo, que no cabe en un número, vive aquí: el código que se rompe (atacar a civiles o cobrar a los
puestos pequeños) y la banda que se impacienta; los comerciantes hartos; el cargamento perdido y el contacto que delata;
el escondite y la banda que se desarma tras un golpe fallido; los sobornos que salen a la luz (el concurso amañado, el
expediente enterrado, el juicio perdido a propósito); la comunidad que se enfría si no ayudas y las peticiones de ayuda;
las amenazas al periodista; las trabas desde dentro al investigar; los barrios reforzados, la delincuencia y la presión de
los superiores del comisario; y el barrio descuidado del policía comunitario.

Subsistema p.sis.estilos; lo que guarda, en j.estilos (estado_estilos.py). Los estilos, sus efectos y sus textos, y los
números y las frases (ajuste_estilos), en data/datos/estilos.json y en el editor de mods. Los menús, en estilos_menus.py.
Solo sin conexión, como los sistemas que modula.
"""
import random

from . import banda_encargos as BE, genero, proteccion_barrios as PBR, proteccion_vecinos as PVE
from .agente import AJ as AG
from .ajustes import Ajustes
from .combate import UMBRAL
from .formato import euros
from .i18n import tr
from .subsistemas import Subsistema, registrar

CAMINOS = ("banda", "honrada", "policia")
INTENSIDADES = ("normales", "suaves", "marcados")

# Las claves de los efectos: (lo que cambian, «x» si multiplican o «+» si suman). Las de los encargos de tu banda son
# encargo_<id del encargo>, con lo que traen.
CLAVES = {
    "ayuda_barrio": (tr("lo que te ayudan los barrios que no pagan protección"), "x"),
    "esconde_barrio": (tr("las veces que un vecino te esconde de la policía"), "x"),
    "proteccion_dinero": (tr("lo que te paga cada barrio por la protección"), "x"),
    "alianza_barrio": (tr("lo fácil que otra banda se alía con tus vecinos"), "x"),
    "contrabando_paga": (tr("lo que te pagan por la mercancía escondida en el tráiler"), "x"),
    "contrabando_venta": (tr("lo que te pagan por las cajas de contrabando de tu almacén"), "x"),
    "reten": (tr("los retenes que te salen en la carretera con algo escondido"), "x"),
    "riesgo_avion": (tr("el riesgo de los cargamentos por avión"), "x"),
    "inspeccion": (tr("las inspecciones de aduanas de los coches que exportas"), "x"),
    "golpe_botin": (tr("el botín de los golpes preparados"), "x"),
    "golpe_busqueda": (tr("el nivel de búsqueda con el que llega la policía a un golpe"), "+"),
    "golpe_policia": (tr("las posibilidades de los golpes contra la policía, en puntos"), "+"),
    "topo_sospecha": (tr("lo que sospechan de tu infiltrado en la comisaría"), "x"),
    "negocios": (tr("lo que dan tus negocios cada noche"), "x"),
    "licitacion_puntos": (tr("los puntos de tus ofertas en los concursos"), "+"),
    "plazo_penal": (tr("el nombre que pierde tu empresa si rompes un plazo"), "x"),
    "venta_puesto": (tr("lo que vendes en tu puesto del mercado"), "x"),
    "confianza_ayuda": (tr("la confianza que ganas al echar una mano en el mercado"), "x"),
    "charla": (tr("lo que oyes trabajando de taxista o de repartidor"), "x"),
    "confianza_barrio": (tr("la confianza de un barrio cuando sacas a alguien de un rescate"), "x"),
    "avisos_vecinos": (tr("los avisos de los vecinos que te conocen"), "x"),
    "buscar_pruebas": (tr("las posibilidades de encontrar pruebas en el archivo, en puntos"), "+"),
    "oficio_pruebas": (tr("las posibilidades de que una jornada de oficio traiga una prueba, en puntos"), "+"),
    "prestigio_publicar": (tr("el prestigio que te da cada portada"), "x"),
    "represalia": (tr("las represalias y amenazas de los corruptos"), "x"),
    "juicio_prestigio": (tr("el prestigio que ganas o pierdes en los juicios"), "x"),
    "juicio_paga": (tr("lo que cobras por cada vista"), "x"),
    "juicio_experiencia": (tr("lo que cuenta cada juicio ganado para fiscalía y juzgado"), "x"),
    "vivos_paga": (tr("lo que te pagan por cada detenido que traes vivo"), "x"),
    "denuncias": (tr("las denuncias y chantajes tras un aviso"), "x"),
    "sobornos_policia": (tr("los sobornos que te ofrecen las bandas"), "x"),
    "corrupto_policia": (tr("lo fácil que descubres a un compañero corrupto"), "x"),
    "corrupto_denuncia": (tr("las posibilidades de que prospere tu denuncia contra un compañero corrupto, en puntos"), "+"),
    "intel": (tr("la información que sacas al infiltrarte en una banda"), "x"),
    "descubierto": (tr("lo fácil que te descubren infiltrado en una banda"), "x"),
    "redada_presion": (tr("la presión de cada redada sobre una banda"), "x"),
    "ascenso": (tr("lo que cuenta cada aviso para ascender"), "x"),
    "ciudadania_aviso": (tr("el aprecio de los vecinos por cada aviso resuelto"), "x"),
    "asociacion_cuota": (tr("la cuota de la asociación de bandas"), "x"),
    "asociacion_acuerdos": (tr("las posibilidades de tus propuestas en los congresos de la asociación de bandas, en puntos"), "+"),
    "asociacion_escandalo": (tr("lo fácil que sale a la luz el fondo de la asociación de bandas para la policía"), "x"),
}

AJ = Ajustes("ajuste_estilos", {
    "suaves_pct": 50, "marcados_pct": 150, "cambio_dias": 7, "banda_cambio_euros": 2000, "banda_cambio_lealtad": 8, "policia_rango": 1,
    "codigo_pct_max": 45, "codigo_paciencia": 4, "codigo_impaciencia": 2, "codigo_roto_lealtad": 10, "codigo_roto_barrio": 10,
    "codigo_roto_dias": 5, "codigo_roto_fama": 3,
    "hartazgo_max": 6, "hartazgo_caro": 40, "hartazgo_sin_cargo": 1, "hartazgo_baja": 1, "cargo_lealtad": 1, "hartazgo_busqueda": 1,
    "perdido_lealtad": 6, "red_precio": 1500, "red_dias": 7, "red_reten_pct": 50, "delata_pct": 6, "delata_red_pct": 30, "delata_cajas_pct": 50,
    "escondite_dia": 150, "escondite_lealtad": 3, "fallo_lealtad": 8, "desarma_pct": 35, "desarma_max": 2,
    "amano_pct": 30, "amano_precio_pct": 8, "amano_puntos": 25, "luz_pct": 8, "luz_dias": 30,
    "luz_empresa_prestigio": 20, "luz_periodista_prestigio": 25, "luz_juicio_prestigio": 30, "inhabilitado_dias": 30, "rechazo_prestigio": 2,
    "comunidad_dias": 3, "comunidad_enfria": 6, "comunidad_ayuda": 10, "comunidad_minimo": 25, "comunidad_esconde": 40, "esconde_pct": 30,
    "esconde_cada": 90, "peticion_pct": 35, "peticion_horas": 2, "peticion_prestigio": 1,
    "amenaza_pct": 35, "amenaza_animo": 6, "soborno_prensa_pct": 30, "soborno_prensa_euros": 3000, "soborno_prensa_rep": 30,
    "soborno_juicio_pct": 25, "soborno_juicio_euros": 2500,
    "merito_vivo": 0.5, "denuncia_merito": 2, "denuncia_ciudadania": 2,
    "revisar_horas": 3, "revisar_prueba_pct": 45, "revisar_intel": 15, "revisar_merito": 0.5, "trabas_pct": 40, "trabas_dias": 3,
    "trabas_animo": 5, "poderoso_rep": 60, "topo_sospecha": 10,
    "jefe_refuerzos": 3, "jefe_patrullas": 2, "jefe_robo_pct": 50, "jefe_sube": 6, "jefe_sube_banda": 4, "jefe_baja": 10,
    "jefe_inicial": 30, "jefe_umbral": 55, "jefe_presion_dias": 3, "jefe_paga": 120, "jefe_presion_banda": 6, "jefe_tranquilo": 15,
    "fuente_dias": 3, "fuente_robo_pct": 60,
}, {
    "nombre_banda": [tr("tu banda")], "nombre_honrada": [tr("la vida honrada")], "nombre_policia": [tr("la policía")],
    "frases_elegir": [tr("Desde hoy, el estilo de {camino} es: {nombre}. {ventajas}")],
    "frases_cambiar_banda": [tr("Cambias el estilo de la banda a {nombre}. Cuesta {euros} reorganizarlo todo, y a los tuyos no les gusta: pierden confianza.")],
    "frases_dejar": [tr("Dejas el estilo de {camino}: vuelves a hacer las cosas como siempre.")],
    "frases_espera": [tr("Acabas de cambiar de estilo. Hasta el día {dia} no se puede volver a cambiar.")],
    "frases_aviso_banda": [tr("Ya tienes banda. Puedes darle un estilo: con código, control territorial, contrabando o golpes. En el móvil, Territorios, Tu banda, Tu estilo de banda.")],
    "frases_impaciencia": [tr("Los tuyos se impacientan: con el código no se gana lo que se ganaba, y hace días que no les das un trabajo grande contra otra banda.")],
    "frases_rival_hecho": [tr("Un golpe a otra banda: los tuyos recuerdan por qué tienen código.")],
    "frases_codigo_roto": [tr("Se ha roto el código: {motivo}. Los tuyos te miran distinto, y el barrio deja de protegerte unos días.")],
    "motivo_civil": [tr("has atacado a gente de la calle")],
    "motivo_cobro": [tr("cobras a los puestos pequeños de {barrio}")],
    "frases_codigo_vuelve": [tr("El barrio vuelve a fiarse de ti: tu banda tiene código otra vez.")],
    "frases_hartazgo_cierra": [tr("Los comerciantes de {barrio} están hartos de pagar sin que nadie los proteja: uno baja la persiana para siempre.")],
    "frases_hartazgo_policia": [tr("Un comerciante de {barrio}, harto, ha hablado con la policía. Ya saben quién cobra allí.")],
    "frases_hartazgo_prensa": [tr("Los comerciantes de {barrio} cuentan en el periódico lo que pagan y lo poco que se les protege.")],
    "frases_hartazgo_periodista": [tr("La denuncia de los comerciantes de {barrio} llega a tu mesa de la redacción: es contra tu banda. La guardas en un cajón, y te pesa.")],
    "frases_cargamento_perdido": [tr("Se ha perdido un cargamento: los tuyos, que viven de las rutas, pierden confianza en ti.")],
    "frases_red_pagada": [tr("Pagas la red: sobornos, rutas alternas y gente de confianza, hasta el día {dia}. Menos retenes y nadie se va de la lengua.")],
    "frases_delata": [tr("Un contacto de las rutas se ha ido de la lengua: la policía se lleva {n} cajas de tu almacén y los tuyos desconfían.")],
    "frases_sin_escondite": [tr("No llega para el escondite: los tuyos duermen donde pueden y se les acaba la paciencia.")],
    "frases_escondite_enfria": [tr("Tras el golpe os metéis en el escondite y dejáis pasar unas horas: la búsqueda baja.")],
    "frases_desarma": [tr("El golpe ha salido mal y la banda se desarma: {lista} se van.")],
    "frases_amano_oferta": [tr("Alguien de la mesa del concurso {concurso} te llama: por {euros} tu oferta saldría mejor parada. Lo decides en el móvil, en Tu estilo.")],
    "frases_amano_si": [tr("Pagas {euros} por debajo de la mesa. Tu oferta para {concurso} tiene padrino.")],
    "frases_amano_no": [tr("Cuelgas. Tu empresa gana lo que gana limpiamente.")],
    "frases_luz_empresa": [tr("Ha salido a la luz: pagaste para amañar un concurso. Tu nombre de empresario queda por los suelos.")],
    "frases_peticion": [tr("Dos personas te piden ayuda hoy y no llegas a las dos: {a}, o {b}. Lo decides en el móvil, en Tu estilo.")],
    "peticiones": [tr("una vecina mayor que no puede subir la compra"), tr("el comedor social, que necesita manos para repartir"),
                   tr("un chaval al que le cuesta el colegio"), tr("una familia a la que van a desahuciar y no sabe qué papeles mover"),
                   tr("el club del barrio, que se queda sin entrenador"), tr("un señor que se ha quedado solo y necesita compañía")],
    "frases_ayudas": [tr("Echas una mano a {quien}. La gente lo ve, y lo cuenta.")],
    "frases_sin_ayuda": [tr("Nadie se ha ocupado de {quien}. En el barrio se nota.")],
    "frases_comunidad_fria": [tr("Hace días que nadie te ve echar una mano: la comunidad deja de contar contigo.")],
    "frases_comunidad_vuelve": [tr("La comunidad vuelve a contar contigo.")],
    "frases_comunidad_esconde": [tr("Una vecina a la que ayudaste te abre la puerta y la cierra detrás de ti: la policía pasa de largo. Eres de los que ayudan.")],
    "frases_amenaza": [tr("Una llamada de número oculto: «Deja de meter la nariz donde no te llaman». Es por lo de {nombre}.")],
    "frases_soborno_prensa": [tr("Alguien de parte de {nombre} te ofrece {euros} por olvidar lo que llevas. Lo decides en el móvil, en Tu estilo.")],
    "frases_soborno_prensa_si": [tr("Aceptas el dinero de {nombre}. El expediente se queda en un cajón.")],
    "frases_soborno_prensa_no": [tr("Le dices que no. Lo de {nombre} sale igual, y la redacción lo sabe.")],
    "frases_luz_periodista": [tr("Ha salido a la luz que aceptaste dinero de {nombre} para callar. Nadie se fía ya de lo que destapas.")],
    "frases_soborno_juicio": [tr("Antes de entrar, alguien te deja un sobre con {euros}: quieren que pierdas este caso. ¿Qué haces?")],
    "frases_soborno_juicio_si": [tr("Te guardas el sobre. En la sala no te esfuerzas: el caso se pierde.")],
    "frases_soborno_juicio_no": [tr("Devuelves el sobre sin abrirlo y entras en la sala con la cabeza alta.")],
    "frases_luz_juicio": [tr("Ha salido a la luz que perdiste un juicio a cambio de dinero. Te inhabilitan para la sala hasta el día {dia}, y queda en tus antecedentes.")],
    "frases_inhabilitado": [tr("Estás inhabilitad[o|a] para trabajar en la sala hasta el día {dia}.")],
    "frases_denuncia_patrulla": [tr("Otra denuncia que prospera: en la calle eres la cara de la policía, y te pasa factura en el ascenso.")],
    "frases_revisar_prueba": [tr("Entre informes y grabaciones encuentras algo contra {nombre}.")],
    "frases_revisar_intel": [tr("En los audios de las escuchas aparece gente de {banda}: sabes un poco más de cómo se mueven.")],
    "frases_revisar_nada": [tr("Horas de informes y grabaciones, y nada que sirva.")],
    "frases_revisar_hoy": [tr("Hoy ya has revisado informes y audios.")],
    "frases_trabas": [tr("Has tocado a alguien con poder: te cambian de despacho, te pierden los expedientes y alguien te dice que tengas cuidado.")],
    "frases_topo_cerca": [tr("Entre los audios hay una voz que conoces: la de tu propio contacto en la comisaría. Tu unidad tira del hilo.")],
    "frases_refuerzo": [tr("Mandas refuerzos a {barrio}.")],
    "frases_quitar_refuerzo": [tr("Retiras los refuerzos de {barrio}.")],
    "frases_refuerzos_max": [tr("No tienes más agentes para reforzar: quita antes los de otro barrio.")],
    "frases_paga_mando": [tr("El complemento de mando: {euros}.")],
    "frases_presion": [tr("Te llaman de arriba: la delincuencia sube en tu zona y quieren resultados.")],
    "frases_desmotiva": [tr("La plantilla protesta: patrullan calles tranquilas mientras otras arden. Hoy no hay complemento de mando.")],
    "frases_mando_quitado": [tr("Los superiores pierden la paciencia: te quitan el mando de la zona.")],
    "frases_fuente_perdida": [tr("Hace días que no pasas por {barrio}: los vecinos ya no te cuentan nada.")],
    "frases_fuente_vuelve": [tr("Vuelves a {barrio} y la gente te saluda: te vuelven a contar lo que pasa.")],
}, cero=("banda_cambio_euros", "banda_cambio_lealtad", "cambio_dias", "codigo_impaciencia", "codigo_roto_lealtad", "codigo_roto_barrio", "codigo_roto_dias",
         "codigo_roto_fama", "hartazgo_sin_cargo", "hartazgo_baja", "cargo_lealtad", "hartazgo_busqueda", "perdido_lealtad", "delata_pct", "delata_red_pct",
         "delata_cajas_pct", "escondite_dia", "escondite_lealtad", "fallo_lealtad", "desarma_pct", "amano_pct", "amano_puntos", "luz_pct",
         "luz_empresa_prestigio", "luz_periodista_prestigio", "luz_juicio_prestigio", "inhabilitado_dias", "rechazo_prestigio", "comunidad_enfria",
         "esconde_pct", "peticion_pct", "peticion_horas", "peticion_prestigio", "amenaza_pct", "amenaza_animo", "soborno_prensa_pct", "soborno_prensa_rep",
         "soborno_juicio_pct", "merito_vivo", "denuncia_merito", "denuncia_ciudadania", "revisar_prueba_pct", "revisar_intel", "revisar_merito", "trabas_pct",
         "trabas_animo", "topo_sospecha", "jefe_patrullas", "jefe_sube_banda", "jefe_paga", "jefe_presion_banda", "jefe_tranquilo", "policia_rango"))


def _may(t):
    t = genero.resolver(str(t)).strip()
    return t[:1].upper() + t[1:]


def _num(x, serie=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return serie


def estilos_datos(p):
    """Los estilos de los datos (y de los mods), los que valen: con identificador y un camino conocido."""
    v = (getattr(p, "datos", None) or {}).get("estilos")
    return [x for x in v if isinstance(x, dict) and x.get("id") and x.get("camino") in CAMINOS] if isinstance(v, list) else []


def efectos_de(e):
    """Los efectos de un estilo de los datos: [(clave, valor, ventaja, frase)]."""
    out = []
    for x in e.get("efectos") or []:
        if isinstance(x, dict) and x.get("clave"):
            out.append((str(x["clave"]), _num(x.get("valor"), 1.0), bool(x.get("ventaja", True)), str(x.get("frase") or "")))
    return out


def tipo_clave(clave):
    return CLAVES.get(clave, ("", "x"))[1]


def que_es(clave):
    if clave.startswith("encargo_"):
        e = BE.encargo(clave[len("encargo_"):])
        return tr("lo que traen los encargos de tu banda de {encargo}").format(encargo=e["nombre"] if e else clave[len("encargo_"):])
    return CLAVES.get(clave, (clave, "x"))[0]


# Para quien prefiera llamarlo como función: estilos.factor(p, "clave"), estilos.suma(p, "clave"), estilos.es(p, camino, id).
def factor(p, clave):
    return p.sis.estilos.factor(clave)


def suma(p, clave):
    return p.sis.estilos.suma(clave)


def es(p, camino, ident):
    return p.sis.estilos.es(camino, ident)


@registrar
class Estilos(Subsistema):
    nombre = "estilos"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)
        eventos.escuchar("tiempo", self._al_tiempo)
        self.azar = random.Random()                              # sus tiradas no tocan el azar del resto del juego
        self._t = 0.0

    @property
    def st(self):
        return self.j.estilos

    # ================================================================== lo que preguntan los demás
    def activo(self):
        p = self.p
        return bool(p.cfg["estilos_juego"]) and not getattr(p, "en_servidor", False)

    def k(self):
        v = self.p.cfg["estilos_intensidad"]
        return AJ("suaves_pct") / 100.0 if v == "suaves" else AJ("marcados_pct") / 100.0 if v == "marcados" else 1.0

    def vigente(self, camino):
        """¿Cuenta ahora ese camino? La banda, si tienes banda o barrios; la policía, si eres agente; la vida honrada, siempre."""
        j = self.j
        if camino == "banda":
            return bool(j.banda or j.territorios)
        if camino == "policia":
            return self.p.es_agente()
        return True

    def ficha(self, ident):
        return next((e for e in estilos_datos(self.p) if e["id"] == ident), None)

    def de_camino(self, camino):
        return [e for e in estilos_datos(self.p) if e["camino"] == camino]

    def elegido(self, camino):
        """El estilo de ese camino (su ficha de los datos), aunque no cuente ahora, o None."""
        e = self.ficha(self.st.elegidos.get(camino))
        return e if e is not None and e["camino"] == camino else None

    def actual(self, camino):
        """El estilo de ese camino si cuenta ahora (la opción encendida, sin conexión, y el camino vigente), o None."""
        if not self.activo() or not self.vigente(camino):
            return None
        return self.elegido(camino)

    def es(self, camino, ident):
        e = self.actual(camino)
        return e is not None and e["id"] == ident

    def suspendido(self, camino):
        """Las ventajas de ese estilo, apagadas por lo que has hecho: el código roto, la comunidad que te da la espalda o el
        barrio que has descuidado."""
        st, p = self.st, self.p
        e = self.actual(camino)
        if e is None:
            return False
        if e["id"] == "codigo":
            return int(st.roto) >= p.dia
        if e["id"] == "comunitario":
            return float(st.comunidad) < AJ("comunidad_minimo")
        if e["id"] == "proximidad":
            return not st.fuente
        return False

    def _efectos(self, clave):
        for camino in CAMINOS:
            e = self.actual(camino)
            if e is None:
                continue
            fuera = self.suspendido(camino)
            for c, v, ventaja, frase in efectos_de(e):
                if c == clave and not (ventaja and fuera):
                    yield v, frase

    def factor(self, clave):
        f = 1.0
        k = self.k()
        for v, _ in self._efectos(clave):
            f *= max(0.0, 1.0 + (v - 1.0) * k)
        return f

    def suma(self, clave):
        k = self.k()
        return sum(v * k for v, _ in self._efectos(clave))

    def nota(self, clave):
        """Lo que se dice cuando se nota un efecto de tu estilo (« El barrio te esconde: tu banda tiene código»), o vacío."""
        for _, frase in self._efectos(clave):
            if frase.strip():
                return " " + _may(frase)
        return ""

    # ================================================================== elegir y cambiar
    def nombre_camino(self, camino):
        return AJ.frase("nombre_" + camino)

    def nombre_de(self, e):
        if e is None:
            return tr("ninguno")
        return str((e.get("nombre_f") if self.j.genero == "m" else None) or e.get("nombre") or e["id"])

    def espera(self, camino):
        """El día hasta el que no se puede cambiar el estilo de ese camino, o -1."""
        if camino not in self.st.elegidos:
            return -1
        hasta = int(self.st.desde.get(camino, -99)) + AJ.entero("cambio_dias")
        return hasta if hasta > self.p.dia else -1

    def motivo(self, camino, e=None):
        """Por qué no se puede elegir ahora (ese estilo, o cualquiera de ese camino), o vacío."""
        p, j = self.p, self.j
        if not self.activo():
            return tr("Los estilos de juego están apagados en Opciones, o juegas en un servidor.")
        if self.espera(camino) >= 0:
            return AJ.frase("frases_espera", dia=self.espera(camino))
        if camino == "banda" and not (j.banda or j.territorios):
            return tr("Para darle un estilo a tu banda, primero hace falta tener banda.")
        if camino == "honrada" and j.estrellas:
            return tr("Para asentarte en una vida honrada, que no te busque la policía.")
        if camino == "policia":
            if not p.es_agente():
                return tr("Para elegir especialidad en la policía hace falta ser agente.")
            rango = int(_num((e or {}).get("rango_min"), AJ("policia_rango")))
            if p.rango_policia() < rango:
                return tr("Para esta especialidad hace falta el rango de {rango}.").format(rango=self.rango_txt(rango))
        return ""

    def rango_txt(self, n):
        lista = AG.lista("rangos")
        return genero.resolver(lista[max(0, min(len(lista) - 1, int(n)))])

    def elegir(self, camino, ident):
        """Elige ese estilo (o ninguno, con ident vacío). Devuelve lo que se dice."""
        p, st, j = self.p, self.st, self.j
        e = self.ficha(ident) if ident else None
        if ident and (e is None or e["camino"] != camino):
            return ""
        motivo = self.motivo(camino, e)
        if motivo:
            p.app.son("error")
            return motivo
        antes = st.elegidos.get(camino)
        if antes == ident:
            return tr("Ya es tu estilo.")
        partes = []
        if camino == "banda" and antes:                      # cambiar el de la banda cuesta, y los tuyos lo notan
            n = AJ.entero("banda_cambio_euros")
            if not self._cobrar(n, caja=True):
                p.app.son("error")
                return tr("Reorganizar la banda cuesta {euros}, entre la caja, el bolsillo y el banco.").format(euros=euros(n))
            for f in p.banda_fichas() if j.banda else []:
                f["lealtad"] = max(0, int(f.get("lealtad", 50)) - AJ.entero("banda_cambio_lealtad"))
            partes.append(AJ.frase("frases_cambiar_banda", nombre=self.nombre_de(e) if e else tr("ninguno"), euros=euros(n)))
        if antes:
            st.cambios = int(st.cambios) + 1
        self._salir(camino, antes)
        if e is None:
            st.elegidos.pop(camino, None)
            st.desde[camino] = p.dia
            partes.append(AJ.frase("frases_dejar", camino=self.nombre_camino(camino)))
            p.son("menu_ok", cat="interfaz")
        else:
            st.elegidos[camino] = ident
            st.desde[camino] = p.dia
            self._entrar(camino, e)
            if not (camino == "banda" and antes):
                partes.append(AJ.frase("frases_elegir", camino=self.nombre_camino(camino), nombre=self.nombre_de(e), ventajas=str(e.get("ventajas") or "")))
            p.son(str(e.get("sonido") or "fama"), cat="interfaz")
        p.j.stats["estilos_elegidos"] = p.j.stats.get("estilos_elegidos", 0) + 1
        return _may(" ".join(x for x in partes if x))

    def _entrar(self, camino, e):
        st, p = self.st, self.p
        if e["id"] == "codigo":
            st.rival, st.roto = p.dia, -1
        elif e["id"] == "comunitario":
            st.ayuda = p.dia
            st.fria = False
        elif e["id"] == "proximidad":
            b = p.mundo.barrio(*p.pos()) if p.mundo.tipo not in ("mar", "recinto") else None
            st.barrio = {"mapa": p.mundo.id, "id": b["id"], "nombre": b.get("nombre", "")} if b else {}
            st.visita, st.fuente = p.dia, True
        elif e["id"] == "jefe":
            st.refuerzos, st.presion = [], 0
            if p.mundo.tipo not in ("mar", "recinto"):
                st.delincuencia = {str(b["id"]): {"n": str(b.get("nombre", b["id"])), "d": AJ("jefe_inicial")} for b in p.mundo.barrios if b.get("id")}

    def _salir(self, camino, antes):
        st = self.st
        if antes == "jefe":
            st.refuerzos, st.delincuencia, st.presion = [], {}, 0
        if antes == "control":
            st.hartazgo = {}

    def _cobrar(self, n, caja=False):
        """De la caja de la banda (si se pide), del bolsillo y del banco. True si se ha podido."""
        p, j = self.p, self.j
        n = int(n)
        bp = p.bp() if caja and hasattr(p, "bp") and j.banda else None
        hay = j.dinero + j.banco + (int(bp["caja"]) if bp else 0)
        if hay < n:
            return False
        if bp:
            de_caja = min(int(bp["caja"]), n)
            bp["caja"] -= de_caja
            n -= de_caja
        de_mano = min(j.dinero, n)
        j.dinero -= de_mano
        j.banco -= n - de_mano
        return True

    # ================================================================== tu banda
    def _fichas(self):
        p = self.p
        return p.banda_fichas() if self.j.banda and hasattr(p, "banda_fichas") else []

    def _lealtad_todos(self, n):
        for f in self._fichas():
            f["lealtad"] = max(0, min(100, int(f.get("lealtad", 50)) + int(n)))

    def romper_codigo(self, motivo):
        """Con código: atacar a civiles o cobrar a los puestos pequeños lo rompe. La banda y el barrio lo notan."""
        p, st = self.p, self.st
        if not self.es("banda", "codigo") or int(st.roto_dia) == p.dia:
            return ""
        st.roto_dia = p.dia
        st.roto = p.dia + AJ.entero("codigo_roto_dias")
        st.rupturas = int(st.rupturas) + 1
        self._lealtad_todos(-AJ("codigo_roto_lealtad"))
        for bid in list(self.j.territorios or []):
            if hasattr(p, "prot_lealtad"):
                rb = p.prot_lealtad(bid)
                rb["lealtad"] = max(0.0, float(rb["lealtad"]) - AJ("codigo_roto_barrio"))
        if AJ("codigo_roto_fama"):
            p.cambiar_reputacion(-AJ("codigo_roto_fama"))
        p.son("go_sospecha", cat="interfaz", vol=0.7)
        t = _may(AJ.frase("frases_codigo_roto", motivo=motivo))
        p.decir(t)
        return t

    def al_civil(self):
        """combate.danar_persona: has atacado a alguien de la calle."""
        return self.romper_codigo(AJ.frase("motivo_civil"))

    def al_encargo(self, e, exito):
        """banda_encargos.volver: un trabajo grande contra otra banda (o un furgón de recaudación) calma a una banda con código."""
        if exito and (e.get("rival") or e.get("id") == "furgon") and self.es("banda", "codigo"):
            self.st.rival = self.p.dia
            return " " + _may(AJ.frase("frases_rival_hecho"))
        return ""

    def al_dia_barrio(self, bid, barrio, st_barrio, azar=None):
        """proteccion_barrios.dia_proteccion, en cada barrio tuyo: el código y los comerciantes. Devuelve las frases."""
        p = self.p
        azar = azar or self.azar
        out = []
        if self.es("banda", "codigo") and p.prot_pct(bid) > AJ("codigo_pct_max"):
            t = self.romper_codigo(AJ.frase("motivo_cobro", barrio=barrio))
            if t:
                p.son("prot_queja", cat="interfaz", vol=0.6)
        if not self.es("banda", "control"):
            return out
        h = self.st.hartazgo
        cargo = any(str(f.get("tarea", "")).partition(":")[2] == bid and str(f.get("tarea", "")).partition(":")[0] in ("proteccion", "vigilar", "defender")
                    for f in self._fichas())
        pct = p.prot_pct(bid)
        n = float(h.get(bid, 0) or 0)
        if pct > 100:
            n += (pct - 100) / max(1.0, AJ("hartazgo_caro"))
        if not cargo:
            n += AJ("hartazgo_sin_cargo")
        else:
            rb = p.prot_lealtad(bid)                             # alguien a cargo protege de verdad: el barrio lo agradece
            rb["lealtad"] = min(100.0, float(rb["lealtad"]) + AJ("cargo_lealtad"))
        if pct <= 100 and cargo:
            n -= AJ("hartazgo_baja")
        n = max(0.0, n)
        if n >= AJ("hartazgo_max"):
            n = n / 2.0
            out.append(self._hartos(bid, barrio, st_barrio, azar))
        h[bid] = round(n, 2)
        return [x for x in out if x]

    def _hartos(self, bid, barrio, st_barrio, azar):
        """Los comerciantes se cansan: cierran, hablan con la policía o con la prensa."""
        p = self.p
        que = azar.choice(("cierra", "policia", "prensa"))
        p.son("prot_cierre" if que == "cierra" else "prot_queja", cat="interfaz", vol=0.6)
        if que == "cierra":
            st_barrio["cerrados"] = int(st_barrio.get("cerrados", 0) or 0) + 1
            st_barrio["reabre"] = p.dia + PBR.AJ.entero("reabre_dias")
            return AJ.frase("frases_hartazgo_cierra", barrio=barrio)
        if que == "policia":
            if AJ.entero("hartazgo_busqueda") >= 1:
                p.poner_busqueda(min(5, AJ.entero("hartazgo_busqueda")))
            p.hon_antecedente(1, tr("extorsión a comerciantes"))
            return AJ.frase("frases_hartazgo_policia", barrio=barrio)
        if self.es("honrada", "investigador"):                   # la denuncia llega a tu propia mesa de la redacción
            p.cambiar_ciudadania(-AJ("rechazo_prestigio"))
            p.cambiar_animo(-AJ("amenaza_animo"))
            return AJ.frase("frases_hartazgo_periodista", barrio=barrio)
        self.j.proteccion_vecinos.prensa[str(bid)] = p.dia + PVE.AJ.entero("prensa_dias")      # el barrio vende menos unos días (proteccion_vecinos.factor)
        p.cambiar_reputacion(-PVE.AJ("prensa_rep"))
        return AJ.frase("frases_hartazgo_prensa", barrio=barrio)

    def al_cargamento_perdido(self):
        """contrabando_pesado.perder: con el contrabando como estilo, los tuyos pierden confianza."""
        if not self.es("banda", "contrabando"):
            return ""
        self._lealtad_todos(-AJ("perdido_lealtad"))
        return " " + _may(AJ.frase("frases_cargamento_perdido"))

    def red_pagada(self):
        return int(self.st.red) >= self.p.dia

    def pagar_red(self):
        p = self.p
        n = AJ.entero("red_precio")
        if not self._cobrar(n, caja=True):
            p.app.son("error")
            return tr("La red cuesta {euros}, entre la caja, el bolsillo y el banco.").format(euros=euros(n))
        self.st.red = p.dia + AJ.entero("red_dias")
        p.son("social_trato", cat="interfaz", vol=0.6)
        return AJ.frase("frases_red_pagada", dia=self.st.red)

    def factor_reten(self):
        """Lo que multiplica los retenes: el del estilo y, con la red pagada, menos aún."""
        f = self.factor("reten")
        if self.es("banda", "contrabando") and self.red_pagada():
            f *= AJ("red_reten_pct") / 100.0
        return f

    def al_golpe(self, exito, fichas):
        """golpes.golpe_fin: con golpe y fuga, el escondite enfría la búsqueda; un golpe fallido puede desarmar la banda."""
        p, j = self.p, self.j
        if not self.es("banda", "golpe"):
            return ""
        if exito:
            texto = self.nota("golpe_botin")
            if int(self.st.escondite) >= p.dia and j.estrellas:
                j.estrellas -= 1
                j.puntos_busqueda = float(UMBRAL[j.estrellas - 1]) if j.estrellas else 0.0
                p.sv_busqueda(j.estrellas)
                p.son("estrella_baja", cat="interfaz")
                texto += " " + _may(AJ.frase("frases_escondite_enfria"))
            if texto.strip():
                p.decir(texto.strip())
            return texto
        vivas = [f for f in fichas if p.banda_ficha(f["id"]) is not None]
        for f in vivas:
            f["lealtad"] = max(0, int(f.get("lealtad", 50)) - AJ.entero("fallo_lealtad"))
        if not vivas or self.azar.random() * 100 >= AJ("desarma_pct"):
            return ""
        se_van = sorted(vivas, key=lambda f: int(f.get("lealtad", 50)))[:max(1, AJ.entero("desarma_max"))]
        for f in se_van:
            p.banda_echar(f["id"], callar=True)
        p.son("mision_fallo", cat="interfaz")
        t = _may(AJ.frase("frases_desarma", lista=", ".join(f["n"] for f in se_van)))
        p.decir(t)
        return t

    # ================================================================== la vida honrada
    def al_ayudar(self):
        """Echar una mano (el puesto del mercado, el banco de alimentos, un rescate, una petición) acerca a la comunidad."""
        st, p = self.st, self.p
        if not self.es("honrada", "comunitario"):
            return
        st.ayuda = p.dia
        st.comunidad = min(100.0, float(st.comunidad) + AJ("comunidad_ayuda"))
        if st.fria and float(st.comunidad) >= AJ("comunidad_minimo"):
            st.fria = False
            p.decir(_may(AJ.frase("frases_comunidad_vuelve")))

    def amano(self, cid):
        """Los puntos de más de un concurso que has pagado por amañar (licitaciones.puntos)."""
        a = self.st.amano
        return _num(a.get("puntos")) if a and a.get("c") == cid else 0.0

    def al_publicar(self, c):
        """informante._al_dia: tras una portada tuya, el corrupto te amenaza o intenta comprarte."""
        p, st = self.p, self.st
        if not self.es("honrada", "investigador"):
            return
        nombre = str(c.get("nombre") or c.get("id"))
        if self.azar.random() * 100 < AJ("amenaza_pct") * self.factor("represalia"):
            frases = [str(r) for r in c.get("represalias") or [] if str(r).strip()]
            p.son("movil", cat="interfaz", vol=0.6)
            p.decir(_may(self.azar.choice(frases) if frases else AJ.frase("frases_amenaza", nombre=nombre)).replace("{nombre}", nombre))
            p.cambiar_animo(-AJ("amenaza_animo"))
        if not any(x.get("tipo") == "prensa" for x in st.pendientes) and self.azar.random() * 100 < AJ("soborno_prensa_pct"):
            n = AJ.entero("soborno_prensa_euros")
            self._pendiente({"tipo": "prensa", "c": c["id"], "nombre": nombre, "euros": n}, AJ.frase("frases_soborno_prensa", nombre=nombre, euros=euros(n)))

    def motivo_juicio(self):
        """juicios_orales.motivo: inhabilitado por un soborno que salió a la luz."""
        if int(self.st.inhabilitado) >= self.p.dia:
            return _may(AJ.frase("frases_inhabilitado", dia=self.st.inhabilitado))
        return ""

    def al_empezar_vista(self, v):
        """juicios_orales.empezar: con la ley como estilo, a veces alguien quiere que pierdas el caso."""
        p = self.p
        if not self.es("honrada", "legal") or v.caso.get("revision") or self.azar.random() * 100 >= AJ("soborno_juicio_pct"):
            return False
        self.st.pendientes = [x for x in self.st.pendientes if x.get("tipo") != "juicio"]
        n = AJ.entero("soborno_juicio_euros")
        self._pendiente({"tipo": "juicio", "euros": n}, "", avisar=False)
        self._vista = v
        p.son("fp_sobre", cat="interfaz", vol=0.6)
        estilos_menus.decidir(self, self.st.pendientes[-1], AJ.frase("frases_soborno_juicio", euros=euros(n)))
        return True

    # ================================================================== la policía
    def meritos(self):
        return float(self.st.meritos) if self.activo() else 0.0

    def rango_de(self, servicios, cada):
        """agente.rango_policia: los avisos resueltos, con los méritos de más o de menos de tu especialidad."""
        return int(max(0.0, float(servicios) + self.meritos())) // max(1, cada)

    def _sumar_meritos(self, n, tope=True):
        """Suma méritos; los que se restan como castigo frenan el ascenso, pero no te bajan del rango que ya tienes."""
        st = self.st
        if n < 0 and tope:
            total = int(self.j.stats.get("serv_policia", 0)) + float(st.meritos)
            cada = max(1, AG.entero("ascenso_cada"))
            n = -min(-n, max(0.0, total - (total // cada) * cada))
        st.meritos = round(float(st.meritos) + n, 3)

    def al_aviso(self, a):
        """agente._aviso_fin: de patrulla, cada detenido vivo cuenta para ascender; de comunitario, cada aviso cuenta menos."""
        if self.es("policia", "patrulla") and int(a.get("vivos", 0)) > 0:
            self._sumar_meritos(AJ("merito_vivo") * int(a["vivos"]) * self.k())
        f = self.factor("ascenso")
        if f != 1.0:                                             # se suma justo antes de contar el aviso: no baja de rango
            self._sumar_meritos(f - 1.0, tope=False)

    def al_denuncia(self, prospera):
        """policia_equipo._denuncia: de patrulla, la denuncia que prospera te frena el ascenso y el aprecio de la calle."""
        p = self.p
        if not prospera or not self.es("policia", "patrulla"):
            return
        self._sumar_meritos(-AJ("denuncia_merito"))
        p.cambiar_ciudadania(-AJ("denuncia_ciudadania"))
        p.decir(_may(AJ.frase("frases_denuncia_patrulla")))

    def reforzado(self, mapa, bid):
        return self.es("policia", "jefe") and f"{mapa}:{bid}" in self.st.refuerzos

    def patrullas_aqui(self):
        """calle._poner_patrullas: patrullas de más en un barrio que has reforzado."""
        p = self.p
        if not self.es("policia", "jefe") or p.mundo.tipo in ("mar", "recinto"):
            return 0
        b = p.mundo.barrio(*p.pos())
        return AJ.entero("jefe_patrullas") if b and self.reforzado(p.mundo.id, b.get("id")) else 0

    def robo_barrio(self, mapa, b):
        """robo_vehiculos.rb_riesgo: en un barrio reforzado, o en el tuyo de policía comunitario, se roban menos coches."""
        if not b:
            return 1.0
        mapa = getattr(mapa, "id", mapa)                         # rb_riesgo pasa el mapa entero
        if self.reforzado(mapa, b.get("id")):
            return AJ("jefe_robo_pct") / 100.0
        st = self.st
        if self.es("policia", "proximidad") and st.fuente and st.barrio.get("mapa") == mapa and st.barrio.get("id") == b.get("id"):
            return AJ("fuente_robo_pct") / 100.0
        return 1.0

    def poner_refuerzo(self, bid):
        p, st = self.p, self.st
        clave = f"{p.mundo.id}:{bid}"
        b = next((x for x in p.mundo.barrios if x.get("id") == bid), {})
        if clave in st.refuerzos:
            st.refuerzos = [x for x in st.refuerzos if x != clave]
            p.son("menu_ok", cat="interfaz")
            return AJ.frase("frases_quitar_refuerzo", barrio=b.get("nombre", bid))
        if len(st.refuerzos) >= AJ.entero("jefe_refuerzos"):
            p.app.son("error")
            return AJ.frase("frases_refuerzos_max")
        st.refuerzos = list(st.refuerzos) + [clave]
        st.delincuencia.setdefault(str(bid), {"n": b.get("nombre", bid), "d": AJ("jefe_inicial")})
        p.son("emisora", cat="interfaz", vol=0.6)
        return AJ.frase("frases_refuerzo", barrio=b.get("nombre", bid))

    def revisar(self, azar=None):
        """Investigación y anticorrupción: revisar informes y audios en la comisaría, una vez al día."""
        p, st = self.p, self.st
        azar = azar or self.azar
        if int(st.revisado) == p.dia:
            p.app.son("menu_borde")
            return AJ.frase("frases_revisar_hoy")
        st.revisado = p.dia
        p.son("sello_documentos", cat="interfaz", vol=0.6)
        p.pasar_horas(AJ("revisar_horas"))
        trabas = int(st.trabas) >= p.dia                         # con trabas, se pierden expedientes y no cuenta para ascender
        if not trabas:
            self._sumar_meritos(AJ("revisar_merito"))
        partes = []
        t = p.sis.tratos_hampa.topo() if hasattr(p.sis, "tratos_hampa") else None
        if t:                                                    # tu propio infiltrado: tu unidad tira del hilo
            t["sospecha"] = round(min(100.0, float(t.get("sospecha", 0)) + AJ("topo_sospecha")), 1)
            partes.append(AJ.frase("frases_topo_cerca"))
        inf = p.sis.informante
        hallada = poderoso = False
        if azar.random() * 100 < AJ("revisar_prueba_pct") * (0.5 if trabas else 1.0) and inf.puede_recibir():     # algo contra un corrupto, para la redacción (informante.py)
            antes = len(inf.st.pruebas)
            inf.dar_prueba("buscar", decir=False, azar=azar)
            if len(inf.st.pruebas) > antes:
                hallada = True
                c = inf.corrupto(inf.st.pruebas[-1]["c"])
                partes.append(AJ.frase("frases_revisar_prueba", nombre=inf.nombre_de(c) if c else ""))
                poderoso = c is not None and float(inf.exp(c)["rep"]) >= AJ("poderoso_rep")
        if not hallada and p.pb_bandas() and AJ("revisar_intel"):
            n = azar.choice(p.pb_bandas())                       # o algo de una banda, en las escuchas (policia_bandas.py)
            b = p.pb_banda(n)
            b["intel"] = min(100.0, float(b["intel"]) + AJ("revisar_intel") * self.factor("intel"))
            partes.append(AJ.frase("frases_revisar_intel", banda=n))
        if not hallada and len(partes) == (1 if t else 0):
            partes.append(AJ.frase("frases_revisar_nada"))
        if poderoso and azar.random() * 100 < AJ("trabas_pct"):
            st.trabas = p.dia + AJ.entero("trabas_dias")
            self._sumar_meritos(-AJ("revisar_merito") * 2)
            p.cambiar_animo(-AJ("trabas_animo"))
            p.son("go_sospecha", cat="interfaz", vol=0.6)
            partes.append(AJ.frase("frases_trabas"))
        return _may(" ".join(partes))

    # ================================================================== lo que se decide (en el móvil, en Tu estilo)
    def _pendiente(self, d, texto, avisar=True):
        self.st.pendientes = list(self.st.pendientes) + [dict(d, dia=self.p.dia)]
        if avisar and texto:
            self.p.sis.avisador.avisar(_may(texto), "contestar")
            self.p.sis.movil.peticion(_may(texto), self.nombre, d["tipo"])

    def abrir_peticion(self, ref, al_resolver=None):
        """Desde el móvil, sobre algo que te pide tu estilo. False si ya no espera respuesta."""
        x = next((x for x in self.st.pendientes if x.get("tipo") == ref), None)
        if x is None:
            return False
        estilos_menus.decidir(self, x, al_resolver=al_resolver)
        return True

    def resolver(self, x, si):
        """Lo que decides de algo pendiente: si, que sí (aceptar el soborno, ayudar a la primera persona...), o no."""
        p, st = self.p, self.st
        if x in st.pendientes:
            st.pendientes = [y for y in st.pendientes if y is not x]
        p.sis.movil.resuelta(self.nombre, x.get("tipo", ""), tr("decidido"))
        tipo = x.get("tipo")
        if tipo == "amano":
            if si == "si":
                n = int(x.get("euros", 0))
                if not self._cobrar(n):
                    p.app.son("error")
                    return tr("No te llega: hacen falta {euros}.").format(euros=euros(n))
                st.amano = {"c": x.get("c"), "puntos": AJ("amano_puntos")}
                self._soborno("empresa", tr("el concurso {concurso}").format(concurso=x.get("concurso", "")))
                p.son("social_trato", cat="interfaz", vol=0.6)
                return AJ.frase("frases_amano_si", euros=euros(n), concurso=x.get("concurso", ""))
            p.cambiar_ciudadania(AJ("rechazo_prestigio"))
            return AJ.frase("frases_amano_no")
        if tipo == "prensa":
            c = p.sis.informante.corrupto(x.get("c"))
            if si == "si":
                n = int(x.get("euros", 0))
                p.dar_dinero(n)
                p.hon_negro(n)
                if c is not None:
                    e = p.sis.informante.exp(c)
                    e["entregadas"] = 0
                    e["rep"] = min(100.0, float(e["rep"]) + AJ("soborno_prensa_rep"))
                self._soborno("periodista", x.get("nombre", ""))
                return AJ.frase("frases_soborno_prensa_si", nombre=x.get("nombre", ""))
            p.cambiar_ciudadania(AJ("rechazo_prestigio"))
            return AJ.frase("frases_soborno_prensa_no", nombre=x.get("nombre", ""))
        if tipo == "juicio":
            v = getattr(self, "_vista", None)
            self._vista = None
            if si == "si":
                n = int(x.get("euros", 0))
                p.dar_dinero(n)
                p.hon_negro(n)
                self._soborno("juicio", v.acusado() if v is not None else "")
                if v is not None:                                # pierdes a propósito: lo contrario de lo que querías
                    condena = v.rol == "defensa"
                    v.resolver(condena, str(v.caso.get("pena_justa") or "media") if condena else "")
                return AJ.frase("frases_soborno_juicio_si")
            p.cambiar_ciudadania(AJ("rechazo_prestigio"))
            return AJ.frase("frases_soborno_juicio_no")
        if tipo == "peticion":
            quien, otro = (x.get("a"), x.get("b")) if si == "si" else (x.get("b"), x.get("a"))
            p.pasar_horas(AJ("peticion_horas"))
            p.cambiar_ciudadania(AJ("peticion_prestigio"))
            self.al_ayudar()
            p.son("jornada", cat="interfaz")
            return AJ.frase("frases_ayudas", quien=quien) + " " + AJ.frase("frases_sin_ayuda", quien=otro)
        return ""

    def _soborno(self, tipo, texto):
        self.st.sobornos = list(self.st.sobornos) + [{"tipo": tipo, "texto": str(texto), "hasta": self.p.dia + AJ.entero("luz_dias")}]

    def _luz(self, s):
        """Un soborno que sale a la luz: lo que pasa depende de qué fue."""
        p, st = self.p, self.st
        tipo = s.get("tipo")
        p.son("go_descubierto", cat="interfaz", vol=0.7)
        if tipo == "empresa":
            p.cambiar_ciudadania(-AJ("luz_empresa_prestigio"))
            for lid in list(self.j.empresa or {}):
                e = self.j.empresa[lid]
                if isinstance(e, dict) and "rep" in e:
                    e["rep"] = max(0.0, float(e["rep"]) - AJ("luz_empresa_prestigio"))
            p.hon_antecedente(2, tr("sobornar a quien decide un concurso público"))
            return AJ.frase("frases_luz_empresa")
        if tipo == "periodista":
            p.cambiar_ciudadania(-AJ("luz_periodista_prestigio"))
            return AJ.frase("frases_luz_periodista", nombre=s.get("texto", ""))
        st.inhabilitado = p.dia + AJ.entero("inhabilitado_dias")
        p.cambiar_ciudadania(-AJ("luz_juicio_prestigio"))
        p.hon_antecedente(3, tr("cobrar por perder un juicio"))
        return AJ.frase("frases_luz_juicio", dia=st.inhabilitado)

    # ================================================================== cada medianoche
    def _al_dia(self, dia):
        p, st = self.p, self.st
        if not self.activo():
            return
        avisos = []
        for s in list(st.sobornos):                              # lo que aceptaste puede salir a la luz
            if int(s.get("hasta", -1)) < dia:
                st.sobornos = [x for x in st.sobornos if x is not s]
            elif self.azar.random() * 100 < AJ("luz_pct"):
                st.sobornos = [x for x in st.sobornos if x is not s]
                avisos.append(self._luz(s))
        avisos += self._dia_banda(dia) + self._dia_honrada(dia) + self._dia_policia(dia)
        for t in avisos:
            if t:
                p.decir(_may(t))

    def _dia_banda(self, dia):
        p, st, j = self.p, self.st, self.j
        out = []
        e = self.actual("banda")
        if e is None:
            return out
        if e["id"] == "codigo":
            if int(st.roto) == dia - 1:
                out.append(AJ.frase("frases_codigo_vuelve"))
            if dia - int(st.rival) > AJ("codigo_paciencia") and self._fichas():
                self._lealtad_todos(-AJ("codigo_impaciencia"))
                p.son("prot_queja", cat="interfaz", vol=0.5)
                out.append(AJ.frase("frases_impaciencia"))
        elif e["id"] == "contrabando":
            c = p.con()                                          # las cajas de tu almacén de contrabando (imperio.py)
            cajas = int(c.get("cajas", 0) or 0)
            pct = AJ("delata_pct") * (AJ("delata_red_pct") / 100.0 if self.red_pagada() else 1.0)
            if cajas > 0 and self.azar.random() * 100 < pct:
                n = max(1, int(cajas * AJ("delata_cajas_pct") / 100.0))
                c["cajas"] = cajas - n
                self._lealtad_todos(-AJ("perdido_lealtad"))
                p.son("sirena", cat="interfaz", vol=0.6)
                out.append(AJ.frase("frases_delata", n=n))
        elif e["id"] == "golpe":
            n = AJ.entero("escondite_dia")
            if self._cobrar(n, caja=True):
                st.escondite = dia
            else:
                self._lealtad_todos(-AJ("escondite_lealtad"))
                out.append(AJ.frase("frases_sin_escondite"))
        return out

    def _dia_honrada(self, dia):
        p, st = self.p, self.st
        out = []
        e = self.actual("honrada")
        if e is None:
            return out
        if e["id"] == "comunitario":
            if dia - int(st.ayuda) > AJ("comunidad_dias"):
                st.comunidad = max(0.0, float(st.comunidad) - AJ("comunidad_enfria"))
                if float(st.comunidad) < AJ("comunidad_minimo") and not st.fria:
                    st.fria = True
                    out.append(AJ.frase("frases_comunidad_fria"))
            viejas = [x for x in st.pendientes if x.get("tipo") == "peticion"]
            if viejas:                                           # nadie ayudó a ninguno de los dos
                st.pendientes = [x for x in st.pendientes if x.get("tipo") != "peticion"]
                p.sis.movil.resuelta(self.nombre, "peticion", tr("sin respuesta"))
                st.comunidad = max(0.0, float(st.comunidad) - AJ("comunidad_enfria"))
                out.append(AJ.frase("frases_sin_ayuda", quien=viejas[0].get("a", "")))
            elif self.azar.random() * 100 < AJ("peticion_pct") and len(AJ.lista("peticiones")) >= 2:
                a, b = self.azar.sample(AJ.lista("peticiones"), 2)
                self._pendiente({"tipo": "peticion", "a": a, "b": b}, AJ.frase("frases_peticion", a=a, b=b))
        elif e["id"] == "empresario":
            lic = p.sis.licitaciones
            a = lic.st.abierta
            c = lic.concurso() if a else None
            if (c and not lic.ofertas() and st.amano.get("c") != c["id"] and not any(x.get("tipo") == "amano" for x in st.pendientes)
                    and self.azar.random() * 100 < AJ("amano_pct")):
                n = int(_num(c.get("valor")) * AJ("amano_precio_pct") / 100.0)
                st.amano = {"c": c["id"], "puntos": 0}           # ya te lo han ofrecido para este concurso
                self._pendiente({"tipo": "amano", "c": c["id"], "concurso": c.get("nombre", ""), "euros": n},
                                AJ.frase("frases_amano_oferta", concurso=c.get("nombre", ""), euros=euros(n)))
        return out

    def _dia_policia(self, dia):
        p, st = self.p, self.st
        out = []
        e = self.actual("policia")
        if e is None:
            return out
        if e["id"] == "proximidad" and st.barrio:
            dias = AJ("fuente_dias") * (2 if self._barrio_te_conoce() else 1)
            if st.fuente and dia - int(st.visita) > dias:
                st.fuente = False
                p.son("rechazo", cat="interfaz", vol=0.5)
                out.append(AJ.frase("frases_fuente_perdida", barrio=st.barrio.get("nombre", "")))
        elif e["id"] == "jefe":
            out += self._dia_jefe(dia)
        return out

    def _barrio_te_conoce(self):
        """Cruce: los vecinos de tu barrio de policía comunitario te conocen por un rescate o porque ayudas en la comunidad."""
        st, p = self.st, self.p
        r = (p.j.emergencias.barrios or {}).get(f"{st.barrio.get('mapa', '')}:{st.barrio.get('id', '')}") or {}
        return _num(r.get("confianza")) >= 20 or (self.es("honrada", "comunitario") and not self.suspendido("honrada"))

    def _dia_jefe(self, dia):
        p, st = self.p, self.st
        out = []
        if not st.delincuencia:
            return out
        mapa = (st.refuerzos[0].split(":")[0]) if st.refuerzos else p.mundo.id
        bandas = {}
        for bid, r in st.delincuencia.items():
            reforzado = f"{mapa}:{bid}" in st.refuerzos
            banda = ""
            if hasattr(p, "banda_de_barrio") and p.mundo.id == mapa:
                b = next((x for x in p.mundo.barrios if str(x.get("id")) == bid), None)
                banda = p.banda_de_barrio(b) if b else ""
            d = float(r.get("d", 0))
            d += -AJ("jefe_baja") if reforzado else AJ("jefe_sube") * 0.5 + (AJ("jefe_sube_banda") if banda else 0)
            r["d"] = round(max(0.0, min(100.0, d)), 1)
            if reforzado and banda and hasattr(p, "pb_banda"):
                bandas[banda] = True
        for n in bandas:                                         # cruce: los barrios reforzados aprietan a la banda que los tiene
            b = p.pb_banda(n)
            b["presion"] = min(100.0, float(b.get("presion", 0)) + AJ("jefe_presion_banda"))
        media = sum(float(r["d"]) for r in st.delincuencia.values()) / len(st.delincuencia)
        mal_usados = any(float(st.delincuencia.get(x.split(":")[1], {}).get("d", 100)) < AJ("jefe_tranquilo") for x in st.refuerzos) and \
            any(float(r["d"]) > AJ("jefe_umbral") for k, r in st.delincuencia.items() if f"{mapa}:{k}" not in st.refuerzos)
        if mal_usados:
            p.cambiar_animo(-2)
            out.append(AJ.frase("frases_desmotiva"))
        elif AJ("jefe_paga"):
            n = AJ.entero("jefe_paga")
            p.dar_dinero(n)
            out.append(AJ.frase("frases_paga_mando", euros=euros(n)))
        if media > AJ("jefe_umbral"):
            st.presion = int(st.presion) + 1
            p.cambiar_ciudadania(-1)
            p.son("emisora", cat="interfaz", vol=0.6)
            if st.presion >= AJ("jefe_presion_dias"):
                st.elegidos.pop("policia", None)
                st.desde["policia"] = dia
                self._sumar_meritos(-AJ("denuncia_merito"))
                self._salir("policia", "jefe")
                out.append(AJ.frase("frases_mando_quitado"))
            else:
                out.append(AJ.frase("frases_presion"))
        else:
            st.presion = max(0, int(st.presion) - 1)
        return out

    # ================================================================== cada rato
    def _al_tiempo(self, minutos, dt=0.0):
        if not dt:
            return
        self._t -= dt
        if self._t > 0:
            return
        self._t = 2.0
        p, st, j = self.p, self.st, self.j
        if not self.activo():
            return
        if not st.avisado and j.banda and self.elegido("banda") is None and p.app.pila and p.app.pila[-1] is p:
            st.avisado = True
            p.son("notificacion", cat="interfaz", vol=0.5)
            p.decir(_may(AJ.frase("frases_aviso_banda")))
        if p.mundo.tipo in ("mar", "recinto"):
            return
        if self.es("policia", "proximidad") and st.barrio and p.mundo.id == st.barrio.get("mapa"):
            b = p.mundo.barrio(*p.pos())
            if b and b.get("id") == st.barrio.get("id"):
                st.visita = p.dia
                if not st.fuente:
                    st.fuente = True
                    p.son("murmullo", cat="ambiente", vol=0.5)
                    p.decir(_may(AJ.frase("frases_fuente_vuelve", barrio=st.barrio.get("nombre", ""))))
        if (j.estrellas and not j.veh and self.es("honrada", "comunitario") and not self.suspendido("honrada")
                and float(st.comunidad) >= AJ("comunidad_esconde")):
            ahora = int(p.dia) * 1440 + int(p.reloj % 1440)
            ultimo = int(getattr(self, "_escondido", -10 ** 9))
            if ahora - ultimo < AJ("esconde_cada"):
                return
            self._escondido = ahora
            if self.azar.random() * 100 < AJ("esconde_pct"):
                self.esconder(AJ.frase("frases_comunidad_esconde"))

    def esconder(self, texto):
        """La comunidad te esconde: baja un nivel de búsqueda, o la policía te pierde si solo era uno."""
        p, j = self.p, self.j
        p.son("puerta_entrar", cat="interfaz", vol=0.6)
        if j.estrellas > 1:
            j.puntos_busqueda = float(UMBRAL[j.estrellas - 2])
            j.estrellas -= 1
            p.sv_busqueda(j.estrellas)
            p.son("estrella_baja", cat="interfaz")
            p.decir(_may(texto) + " " + tr("Nivel de búsqueda {n}.").format(n=j.estrellas))
        else:
            p.decir(_may(texto))
            p.limpiar_busqueda()

    # ================================================================== los menús (estilos_menus.py)
    def opciones_movil(self, Opcion_):
        return estilos_menus.opciones_movil(self, Opcion_)

    def opciones_banda(self, Opcion_):
        return estilos_menus.opciones_camino(self, "banda", Opcion_)

    def opciones_honrada(self, Opcion_):
        return estilos_menus.opciones_camino(self, "honrada", Opcion_)

    def opciones_comisaria(self, Opcion_):
        return estilos_menus.opciones_comisaria(self, Opcion_)


def opciones(lista_p, si_no, D):
    """Las opciones, en Vida, reputación y consecuencias (menus_opciones.py)."""
    return [
        si_no("estilos_juego", tr("Estilos de juego"),
              tr("Con sí, que es lo de serie, en cada camino eliges un estilo que cambia cómo te trata la ciudad y tu propia gente. Tu banda: con código "
                 "(no toca a civiles ni a los puestos pequeños; el barrio te protege y te esconde, pero se gana menos y la banda se impacienta), control "
                 "territorial (más dinero de la protección, si alguien protege cada zona; si no, los comerciantes se hartan), contrabando y logística (más "
                 "dinero en las rutas y menos retenes; un cargamento perdido cuesta la confianza de los tuyos) o golpe y fuga (más botín y más búsqueda, "
                 "un escondite que pagar y una banda que se desarma si falla un golpe); se elige en el móvil, Territorios, Tu banda. La vida honrada: "
                 "comerciante y empresario, trabajo comunitario, investigación y periodismo, o la ley; en el móvil, en Tu estilo. La policía, al ascender, "
                 "en la comisaría: patrulla, investigación y anticorrupción, jefe de zona o policía comunitario. Cada estilo dice con F1 qué te da y qué te "
                 "cuesta. Con no, nada de esto: todo como siempre. Solo sin conexión.")),
        lista_p("estilos_intensidad", tr("Intensidad de los estilos"),
                {"normales": tr("normales"), "suaves": tr("suaves"), "marcados": tr("marcados")},
                tr("Cuánto se notan las ventajas y los costes de tu estilo en lo que ya hay: lo que se gana, los riesgos, la búsqueda, la ayuda del barrio... "
                   "Con normales, que es lo de serie, lo que dicen los datos; con suaves, la mitad; con marcados, la mitad más. Las consecuencias propias "
                   "de cada estilo (el código roto, los comerciantes hartos, los sobornos que salen a la luz) pasan igual."),
                depende=D("estilos_juego")),
    ]


from . import estilos_menus  # noqa: E402  (los menús usan lo de aquí: van al final para que ya esté todo definido)
