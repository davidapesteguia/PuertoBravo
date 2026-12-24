"""Que conduzca uno de los tuyos (1.8.6, issue 139).

Desde la ficha de alguien de tu banda, «Que te lleve en coche»: viene a por ti como el chófer de siempre (misvehiculos.py),
pero es él, con su conducción. Vas de copiloto y con Mayúsculas J le das órdenes:

- Llévame a un sitio: la lista de lugares, como con la L.
- Sigue a ese coche: el vehículo que va más cerca delante de vosotros; le sigue hasta que le digas otra cosa.
- Pierde a la policía: si os buscan, pisa a fondo y, cuanto mejor conduce, antes les da esquinazo.
- Despacio o date prisa: cómo conduce, mientras esté él al volante.
- Para aquí: se para y espera.

Desde el asiento de al lado disparas como siempre, con Q y Control, en cualquier persecución, guerra o reparto. Lo que
sabe hacer cuenta: el bueno despista antes a la policía y el malo da algún susto; conduciendo contigo, mejora. Se queda
contigo el resto del día y a medianoche se va a casa.

Opción «Que conduzca uno de los tuyos» (Opciones, Tu banda, tu armero y tu taller de armas): sí o no. Solo sin conexión.
Subsistema p.sis.banda_chofer; quién conduce hoy, en j.banda_viva.chofer.
"""
import math
import random

from . import contenido
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Opcion
from . import menus_juego

AJ = Ajustes("banda_chofer", {"despiste_cada": 12, "despiste_pct": 30, "susto_cada": 40, "susto_pct": 25, "practica_cada": 180, "practica_tope": 95,
                              "seguir_metros": 120},
             {"frases_viene": [tr("{n}: «Voy para allá, jefe. Ahora te recojo»."), tr("{n}: «Dame un momento y estoy ahí»."), tr("{n}: «Voy para allá, jefa»."),],
              "frases_sigue": [tr("{n}: «Lo tengo. No lo pierdo de vista»."), tr("{n}: «Ese, ¿no? Vamos detrás»."),],
              "frases_sin_coche": [tr("{n}: «No veo ningún coche delante»."),],
              "frases_perdido": [tr("{n}: «Lo he perdido. Lo siento»."),],
              "frases_pierde": [tr("{n} pisa a fondo: «¡Agárrate!»."), tr("{n}: «Déjamelos a mí»."),],
              "frases_despistados": [tr("{n} se mete por un callejón y sale por otro: «Creo que los hemos perdido»."), tr("{n}: «Uno menos detrás»."),],
              "frases_no_buscan": [tr("{n}: «Nadie nos sigue, tranquilo»."),],
              "frases_despacio": [tr("{n}: «Vale, con calma»."),], "frases_prisa": [tr("{n}: «Agárrate»."),],
              "frases_para": [tr("{n} para el coche: «Aquí te espero»."),],
              "frases_susto": [tr("{n} frena de golpe: casi os la pegáis."), tr("{n} roza a un coche aparcado al girar. «Perdón, perdón»."),],
              "frases_mejora": [tr("{n} conduce cada día mejor."),],
              "frases_a_casa": [tr("{n} te deja: «Me voy a casa, que es tarde. Mañana más»."),]},
             cero=("despiste_pct", "susto_pct"))


_AZAR = random.Random()                                         # lo de cada rato no toca el azar del resto del juego


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


@registrar
class BandaChofer(Subsistema):
    nombre = "banda_chofer"

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)
        eventos.escuchar("dia_nuevo", self._al_dia)
        self._t_despiste = self._t_susto = self._t_seguir = 0.0
        self._t_practica = 0.0
        self._sigue = None

    def activo(self):
        p = self.p
        return _cfg(p, "banda_chofer", True) is not False and contenido.permite(p, "banda_chofer") and hasattr(p, "bp_activa") and p.bp_activa() and bool(p.j.banda)

    def ficha(self):
        """La ficha de quien conduce por ti, si es de tu banda y es el chófer de ahora."""
        p = self.p
        c = getattr(p, "chofer", None)
        fid = (self.j.banda_viva.chofer or {}).get("id")
        if not c or fid is None or c.get("fid") != fid:
            return None
        return next((f for f in p.banda_fichas() if f.get("id") == fid), None)

    def conduce(self):
        return self.ficha() is not None and self.p.chofer_conduce()

    # ------------------------------------------------------------------ pedirlo
    def opciones_ficha(self, f, hablar):
        if not self.activo():
            return []
        return [Opcion(tr("Que te lleve en coche"), lambda: hablar(self.pedir(f)),
                       ayuda=tr("Viene a recogerte con un coche de la banda y conduce él, con lo que sabe. Vas de copiloto: con Mayúsculas J le dices adónde ir, "
                                "que siga a un coche, que pierda a la policía, que vaya despacio o deprisa, o que pare. Se queda contigo hasta medianoche."))]

    def pedir(self, f):
        p = self.p
        if int(f.get("baja", 0) or 0) >= p.dia or f.get("detenido"):
            return tr("{n} no puede ahora.").format(n=f["n"])
        if not p.pedir_chofer():
            return ""
        p.chofer["nombre"] = f["n"]
        p.chofer["fid"] = f["id"]
        self.j.banda_viva.chofer = {"id": f["id"], "dia": p.dia}
        jefa = p.j.genero == "m"
        lista = [x for x in AJ.lista("frases_viene") if ("jefa" in x) == jefa] or AJ.lista("frases_viene")
        return random.choice(lista).format(n=f["n"]) if lista else ""

    # ------------------------------------------------------------------ las órdenes
    def opciones_viaje(self, cerrar_y):
        """Para el menú «Quién va contigo» (foro_183c.menu_viaje), mientras conduce uno de los tuyos."""
        if not self.activo() or not self.conduce():
            return []
        f = self.ficha()
        n = f["n"]
        return [Opcion(tr("Decirle a {n} adónde ir").format(n=n), cerrar_y(self.llevar), ayuda=tr("La lista de lugares, como con la L.")),
                Opcion(tr("Que siga a ese coche"), cerrar_y(self.seguir), ayuda=tr("El vehículo que va más cerca delante de vosotros. Le sigue hasta que le digas otra cosa.")),
                Opcion(tr("Que pierda a la policía"), cerrar_y(self.perder), ayuda=tr("Si os buscan, pisa a fondo. Cuanto mejor conduce, antes les da esquinazo.")),
                Opcion(tr("Que vaya despacio"), cerrar_y(lambda: self.estilo("normal")), ayuda=tr("Sin prisa y respetando el tráfico.")),
                Opcion(tr("Que se dé prisa"), cerrar_y(lambda: self.estilo("mucha_prisa")), ayuda=tr("Más deprisa, con más riesgo.")),
                Opcion(tr("Que pare aquí"), cerrar_y(self.parar), ayuda=tr("Se para y te espera."))]

    def _dice(self, clave):
        f = self.ficha()
        if f is not None:
            self.p.decir(AJ.frase(clave, n=f["n"]))

    def llevar(self):
        self._sigue = None
        menus_juego.lista_lugares(self.p)

    def seguir(self):
        p = self.p
        v = p.j.veh
        if v is None:
            return
        dx, dy = math.cos(math.radians(getattr(v, "rumbo", 0.0))), math.sin(math.radians(getattr(v, "rumbo", 0.0)))
        delante = [o for o in p.vehiculos if o is not v and not getattr(o, "muerto", False)
                   and math.hypot(o.x - v.x, o.y - v.y) < AJ("seguir_metros") and (o.x - v.x) * dx + (o.y - v.y) * dy > 0]
        if not delante:
            return self._dice("frases_sin_coche")
        self._sigue = min(delante, key=lambda o: math.hypot(o.x - v.x, o.y - v.y))
        p.fijar_gps(self._sigue.x, self._sigue.y, getattr(self._sigue, "nombre", tr("el coche")), sigue=self._sigue, callar=True, cosa=self._sigue)
        self._dice("frases_sigue")

    def perder(self):
        if not self.p.j.estrellas:
            return self._dice("frases_no_buscan")
        self._t_despiste = AJ("despiste_cada")
        self.estilo("temerario", callar=True)
        self._dice("frases_pierde")

    def estilo(self, e, callar=False):
        self.p.chofer["estilo"] = e                              # el suyo: tu modo del piloto no se toca (1.8.9)
        if not callar:
            self._dice("frases_despacio" if e == "normal" else "frases_prisa")

    def parar(self):
        p = self.p
        self._sigue = None
        if p.gps is not None:
            p.gps = None
        self._dice("frases_para")

    def _restaurar_estilo(self):
        """De una partida de antes de la 1.8.9, que cambiaba tu modo del piloto mientras te llevaban: vuelve a ser el tuyo."""
        c = self.j.banda_viva.chofer
        if c and "estilo_antes" in c:
            self.p.cfg["piloto_estilo"] = c.pop("estilo_antes")

    # ------------------------------------------------------------------ mientras conduce
    def _al_tiempo(self, minutos, dt=0.0):
        if not dt:
            return
        p = self.p
        c = self.j.banda_viva.chofer
        if c and not getattr(p, "chofer", None):
            self._restaurar_estilo()                             # le has despedido: tu forma de conducir vuelve a ser la tuya
            self.j.banda_viva.chofer = {}
            self._sigue = None
            return
        if not self.conduce():
            return
        f = self.ficha()
        if self._sigue is not None:
            self._t_seguir -= dt
            if self._t_seguir <= 0:
                self._t_seguir = 1.0
                o = self._sigue
                if getattr(o, "muerto", False) or o not in p.vehiculos or math.hypot(o.x - p.j.veh.x, o.y - p.j.veh.y) > AJ("seguir_metros") * 3:
                    self._sigue = None
                    self._dice("frases_perdido")
        if self._t_despiste > 0 and p.j.estrellas:
            self._t_despiste -= dt
            if self._t_despiste <= 0:
                self._t_despiste = AJ("despiste_cada")
                if _AZAR.random() * 100 < AJ("despiste_pct") * (0.4 + f.get("conduccion", 50) / 100.0):
                    p.j.estrellas = max(0, int(p.j.estrellas) - 1)
                    p.son("frenazo", cat="ambiente", vol=0.5)
                    self._dice("frases_despistados")
                    if not p.j.estrellas:
                        self._restaurar_estilo()
                        p.chofer["estilo"] = "normal"            # despistada la policía, deja de correr
        self._t_susto -= dt
        if self._t_susto <= 0:
            self._t_susto = AJ("susto_cada")
            if abs(getattr(p.j.veh, "vel", 0.0)) > 8 and _AZAR.random() * 100 < AJ("susto_pct") * (1.0 - f.get("conduccion", 50) / 100.0):
                p.son("frenazo", cat="ambiente", vol=0.6)
                self._dice("frases_susto")
        self._t_practica += dt
        if self._t_practica >= AJ("practica_cada"):
            self._t_practica = 0.0
            if int(f.get("conduccion", 50)) < AJ.entero("practica_tope"):
                f["conduccion"] = int(f.get("conduccion", 50)) + 1
                if f["conduccion"] % 10 == 0:
                    self._dice("frases_mejora")

    def _al_dia(self, dia):
        """A medianoche, quien te llevaba se va a casa."""
        p = self.p
        if self.ficha() is None:
            return
        f = self.ficha()
        self._restaurar_estilo()
        self._sigue = None
        if p.despedir_chofer(callar=True):
            p.decir(AJ.frase("frases_a_casa", n=f["n"]))
        self.j.banda_viva.chofer = {}


def opciones(si_no):
    return [si_no("banda_chofer", tr("Que conduzca uno de los tuyos"),
                  tr("Con sí, que es lo de serie, en la ficha de cada uno de tu banda sale Que te lleve en coche: viene a por ti y conduce él, con lo que sabe. Con "
                     "Mayúsculas J le dices adónde ir, que siga a un coche, que pierda a la policía, que vaya despacio o deprisa, o que pare; tú disparas desde el "
                     "asiento de al lado con Q y Control. Conduciendo contigo mejora, y se queda hasta medianoche. Con no, el chófer es el de siempre, desde el móvil."))]
