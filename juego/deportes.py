"""Deportes que juegas tú (1.8.6, issue 141): fútbol con amigos y la liga del barrio, surf y montar a caballo.

- Fútbol, en el Club Deportivo La Alameda o en el polideportivo de San Lucero: un partido con amigos, jugada a jugada
  (pasar, regatear o chutar), que sale mejor cuanto más en forma estás. Y la liga del barrio: te apuntas, y cada sábado
  por la mañana hay partido; se lleva la clasificación, y el que la gana al final de la estación, se lleva el trofeo.
- Surf, en las playas con chiringuito: alquilas una tabla y vas ola a ola (remar, ponerte de pie, girar o esperar la
  siguiente). Con la práctica coges más olas; en verano y con levante hay más.
- Caballo: clases en el hipódromo, comprar uno propio y montarlo por el campo, en los cotos de Villaseca y Fuentefría.
  Un lugar de los datos o de un mod también puede ser cuadra («cuadra_caballos») o camino para montar («montar_caballo»).
  Hay que pagar su cuadra y su comida cada día; si lo descuidas, pierde forma y te quiere menos. Con un establo en una
  casa tuya puedes tener más de uno, y los que viven allí no pagan cuadra (establo_casa.py).
- Y lo de antes: el gimnasio, las pruebas deportivas (carreras, bici, travesía y triatlón) y el ring.

Todo sube tu forma y tu ánimo. Opción «Deportes que juegas tú» (Opciones, Vida, reputación y consecuencias): sí o no.
Subsistema p.sis.deportes; el estado en j.deportes (estado_evolucion.py).
"""
import random

from . import contenido
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion
from .formato import euros
from . import ocio
from .encuentros import dia_semana

AJ = Ajustes("deportes", {
    "jugadas": 5, "futbol_animo": 6, "futbol_horas": 2, "liga_inscripcion": 40, "liga_equipos": 6, "liga_premio": 500,
    "tabla_precio": 15, "olas": 5, "surf_horas": 2, "surf_animo": 6, "clase_caballo": 50, "caballo_precio": 6000, "cuadra_dia": 25,
    "paseo_animo": 8, "paseo_horas": 2, "forma_caballo_baja": 4, "xp_resistencia": 25,
}, {
    "jugadas": [tr("Te llega el balón en el centro del campo; un rival viene a por ti."), tr("Robas un balón cerca de tu área."),
                tr("Te la ponen al hueco, cerca de la frontal."), tr("Un córner a tu favor: el balón cae a tu zona."),
                tr("Estás solo en la banda y el portero está adelantado.")],
    "frases_gol": [tr("¡Gol! La clavas por la escuadra."), tr("¡Gol! Raso y por bajo de las piernas del portero.")],
    "frases_fallo": [tr("Se te va alta."), tr("El portero la para sin problemas.")],
    "frases_pase_bien": [tr("Buen pase: tu compañero la mete. ¡Gol!"), tr("Pase al hueco perfecto, y gol de tu equipo.")],
    "frases_pase_mal": [tr("El pase se queda corto y te la roban.")],
    "frases_regate_bien": [tr("Te lo quitas de encima con un amago y sigues."), tr("Un caño precioso. La grada, que son cuatro, aplaude.")],
    "frases_regate_mal": [tr("Te la quitan limpiamente.")],
    "frases_final_futbol": [tr("Final del partido: {a} a {b}. {como}")],
    "rivales_liga": [tr("Los del Barrio Viejo"), tr("Peña El Ancla"), tr("Deportivo Las Torres"), tr("Atlético La Colina"), tr("Polígono Hierro")],
    "frases_ola_bien": [tr("Coges la ola y te deslizas hasta la orilla."), tr("Te pones de pie a la primera y la ola te lleva.")],
    "frases_ola_mal": [tr("Te revuelca la espuma: tragas agua."), tr("Te caes al ponerte de pie.")],
    "frases_ola_espera": [tr("Dejas pasar la ola. Viene otra."),],
    "frases_final_surf": [tr("Sales del agua con {n} olas cogidas de {t}. Agotad[o|a] y feliz.")],
    "frases_campeon": [tr("¡Tu equipo gana la liga del barrio! Os dan el trofeo y {premio} para celebrarlo.")],
    "frases_liga_fin": [tr("Se acaba la liga del barrio: tu equipo suma {p} puntos. La próxima estación, más.")],
    "frases_paseo": [tr("Paseas a caballo con {n} entre olivos y encinas. El aire huele a tierra mojada."),
                     tr("{n} galopa por el camino del coto y tú te agarras riendo.")],
    "frases_caballo_descuidado": [tr("{n} está desatendido: ha perdido forma. Llévale a pasear."),],
    "frases_caballo_impago": [tr("No te llega para la cuadra de {n}: lo cuidan unos días a cuenta, pero se resiente."),],
}, cero=("liga_premio", "forma_caballo_baja", "cuadra_dia"))

_AZAR = random.Random()                                         # sus tiradas no tocan el azar del resto del juego
FUTBOL = ("club_deportivo_pb", "sl_gimnasio")
SURF = ("chiringuito", "cb_chiringuito", "it_chiringuito")
CABALLO_COMPRA = ("hipodromo",)
CABALLO_MONTAR = ("vs_coto", "ff_coto", "vs_granja")


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


@registrar
class Deportes(Subsistema):
    nombre = "deportes"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def activo(self):
        return _cfg(self.p, "deportes", True) is not False and contenido.permite(self.p, "deportes")

    def st(self):
        return self.j.deportes

    def forma(self):
        """De 0 a 100: tu resistencia y cómo estás de ánimo."""
        p = self.p
        return max(5.0, min(95.0, 30 + p.nivel("resistencia") * 6 + (p.j.animo - 50) / 5.0))

    def _ganar(self, animo, horas):
        p = self.p
        p.cambiar_animo(animo)
        p.pasar_horas(horas)
        if hasattr(p, "ganar_xp"):
            p.ganar_xp("resistencia", AJ("xp_resistencia"))

    # ------------------------------------------------------------------ fútbol
    def partido(self, liga=False, azar=_AZAR):
        p = self.p
        jugadas = list(AJ.lista("jugadas"))
        azar.shuffle(jugadas)
        marcador = [0, 0]
        rival = azar.choice(AJ.lista("rivales_liga")) if liga and AJ.lista("rivales_liga") else tr("los de la otra pachanga")
        for _ in range(azar.randint(1, 3)):                     # lo que marcan sin ti
            if azar.random() < 0.5:
                marcador[1] += 1
        self._jugada(jugadas[:AJ.entero("jugadas")], marcador, liga, rival, azar)

    def _jugada(self, jugadas, marcador, liga, rival, azar):
        p = self.p
        if not jugadas:
            return self._fin_partido(marcador, liga, rival)
        f = self.forma()

        def accion(que):
            def g():
                p.app.cerrar(m)
                t = azar.random() * 100
                if que == "chutar":
                    ok = t < f * 0.6
                    p.son("balon_poste" if not ok else "estadio_gol", cat="interfaz", vol=0.6)
                    marcador[0] += ok
                    p.app.decir(AJ.frase("frases_gol" if ok else "frases_fallo"), True)
                elif que == "pasar":
                    ok = t < 40 + f * 0.3
                    marcador[0] += ok
                    p.son("silbato_arbitro" if not ok else "estadio_gol", cat="interfaz", vol=0.5)
                    p.app.decir(AJ.frase("frases_pase_bien" if ok else "frases_pase_mal"), True)
                else:
                    ok = t < f * 0.8
                    p.app.decir(AJ.frase("frases_regate_bien" if ok else "frases_regate_mal"), True)
                    if ok and azar.random() < 0.5:
                        marcador[0] += 1
                        p.son("estadio_gol", cat="interfaz", vol=0.6)
                        p.decir(AJ.frase("frases_gol"))
                if azar.random() < 0.25:
                    marcador[1] += 1
                self._jugada(jugadas[1:], marcador, liga, rival, azar)
            return g
        m = Menu(p.app, jugadas[0], [Opcion(tr("Chutar a puerta"), accion("chutar"), ayuda=tr("Si sale, es gol. Sale mejor cuanto más en forma estás.")),
                                     Opcion(tr("Pasar a un compañero"), accion("pasar"), ayuda=tr("Lo más seguro.")),
                                     Opcion(tr("Regatear"), accion("regatear"), ayuda=tr("Arriesgado: si sale, a veces acaba en gol."))], escapable=False)
        p.app.abrir(m)

    def _fin_partido(self, marcador, liga, rival):
        p, st = self.p, self.st()
        a, b = marcador
        como = tr("Ganáis.") if a > b else tr("Empate.") if a == b else tr("Perdéis.")
        p.son("silbato_arbitro", cat="interfaz")
        self._ganar(AJ.entero("futbol_animo") if a >= b else AJ.entero("futbol_animo") // 3, AJ.entero("futbol_horas"))
        if liga:
            st.liga["puntos"] = int(st.liga.get("puntos", 0)) + (3 if a > b else 1 if a == b else 0)
            st.liga["jugados"] = int(st.liga.get("jugados", 0)) + 1
            st.liga["ultimo"] = p.dia
        p.j.stats["partidos_futbol"] = p.j.stats.get("partidos_futbol", 0) + 1
        p.app.decir(AJ.frase("frases_final_futbol", a=a, b=b, como=como), True)

    def liga_txt(self):
        lg = self.st().liga
        if not lg:
            return tr("No estás apuntad[o|a] a la liga del barrio.")
        return tr("Liga del barrio: {j} partidos, {p} puntos.").format(j=int(lg.get("jugados", 0)), p=int(lg.get("puntos", 0)))

    def apuntarse(self):
        p, st = self.p, self.st()
        if st.liga:
            return self.liga_txt()
        if not p.pagar(AJ.entero("liga_inscripcion")):
            return ""
        st.liga = {"puntos": 0, "jugados": 0, "ultimo": -1, "estacion": ocio.estacion(p)[0]}
        return tr("Te apuntas a la liga del barrio. Hay partido cada sábado por la mañana, aquí mismo.")

    def hay_partido_liga(self):
        p, lg = self.p, self.st().liga
        if not lg or int(lg.get("ultimo", -1)) == p.dia:
            return False
        try:
            sabado = dia_semana(p) == 5
        except (AttributeError, TypeError, ValueError):
            sabado = False
        return sabado and 9 <= int(p.reloj // 60) % 24 < 14

    # ------------------------------------------------------------------ surf
    def surf(self, azar=_AZAR):
        p = self.p
        if not p.pagar(AJ.entero("tabla_precio")):
            return
        st = self.st()
        est = ocio.estacion(p)[0]
        olas = AJ.entero("olas") + (2 if est == "verano" else 0) + (2 if getattr(p, "viento", "") == "levante" else 0)
        self._ola(olas, olas, 0, azar)

    def _ola(self, quedan, total, cogidas, azar):
        p, st = self.p, self.st()
        if quedan <= 0:
            st.surf = int(st.surf) + cogidas
            self._ganar(AJ.entero("surf_animo") + cogidas, AJ.entero("surf_horas"))
            return p.app.decir(AJ.frase("frases_final_surf", n=cogidas, t=total), True)
        p.son("olas_casco", cat="ambiente", vol=0.6)
        habil = min(40, int(st.surf)) + self.forma() * 0.5

        def hacer(que):
            def g():
                p.app.cerrar(m)
                n = cogidas
                if que == "esperar":
                    p.app.decir(AJ.frase("frases_ola_espera"), True)
                else:
                    ok = azar.random() * 100 < habil + (10 if que == "remar" else 0)
                    n += ok
                    p.app.decir(AJ.frase("frases_ola_bien" if ok else "frases_ola_mal"), True)
                self._ola(quedan - 1, total, n, azar)
            return g
        m = Menu(p.app, tr("Viene una ola. Te quedan {n}.").format(n=quedan),
                 [Opcion(tr("Remar fuerte y ponerte de pie"), hacer("remar"), ayuda=tr("Lo de siempre: con práctica, sale.")),
                  Opcion(tr("Girar en la cresta"), hacer("girar"), ayuda=tr("Más difícil, para quien ya sabe.")),
                  Opcion(tr("Esperar la siguiente"), hacer("esperar"), ayuda=tr("No cuenta, pero no te caes."))], escapable=False)
        p.app.abrir(m)

    # ------------------------------------------------------------------ caballos
    def caballos(self):
        """Todos tus caballos: el primero, que es el de siempre, y los demás."""
        st = self.st()
        return [c for c in [st.caballo] + list(st.mas_caballos or []) if isinstance(c, dict) and c.get("n")]

    def clase_caballo(self):
        p, st = self.p, self.st()
        if not p.pagar(AJ.entero("clase_caballo")):
            return ""
        st.equitacion = int(st.equitacion) + 1
        self._ganar(4, 1)
        return tr("Una clase de equitación: cada vez te sientes más segur[o|a] encima del caballo. Llevas {n}.").format(n=st.equitacion)

    def comprar_caballo(self, nombre=None):
        p, st = self.p, self.st()
        suyos = self.caballos()
        if len(suyos) >= p.sis.establo_casa.max_caballos():
            return tr("Ya tienes a {n}.").format(n=tr(" y a ").join(c["n"] for c in suyos)) + (
                " " + tr("Para tener otro hace falta un establo en una casa tuya.") if len(suyos) == 1 and p.sis.establo_casa.activa() else "")
        if int(st.equitacion) < 3:
            return tr("Antes de tener un caballo, unas clases: llevas {n} de 3.").format(n=st.equitacion)
        if not p.pagar(AJ.entero("caballo_precio")):
            return ""
        nombre = nombre or _AZAR.choice([n for n in (tr("Lucero"), tr("Canela"), tr("Brisa"), tr("Tornado"), tr("Morena"), tr("Rayo")) if n not in [c["n"] for c in suyos]])
        nuevo = {"n": nombre, "forma": 80, "carino": 50, "ultimo": p.dia}
        if suyos:
            st.mas_caballos = list(st.mas_caballos or []) + [nuevo]
        else:
            st.caballo = nuevo
        p.son("aplausos", cat="interfaz", vol=0.6)
        return tr("Ya tienes caballo: {n}. Vive en la cuadra del hipódromo; se le monta por el campo. La cuadra y la comida, {e} al día.").format(n=nombre, e=euros(AJ.entero("cuadra_dia")))

    def montar(self, c=None):
        p = self.p
        c = c or next(iter(self.caballos()), None)
        if not c:
            return tr("No tienes caballo.")
        c["forma"] = min(100, int(c["forma"]) + 10)
        c["carino"] = min(100, int(c.get("carino", 50)) + 5)
        c["ultimo"] = p.dia
        self._ganar(AJ.entero("paseo_animo"), AJ.entero("paseo_horas"))
        return AJ.frase("frases_paseo", n=c["n"])

    def desatendido(self, c, dia):
        """Un día más sin sacar a ese caballo: desde el cuarto pierde forma y cariño. Devuelve si hay que avisar."""
        if dia - int(c.get("ultimo", dia)) <= 3:
            return False
        c["forma"] = max(0, int(c["forma"]) - AJ.entero("forma_caballo_baja"))
        c["carino"] = max(0, int(c.get("carino", 50)) - 2)
        return c["forma"] < 40 and dia % 3 == 0

    def _al_dia(self, dia):
        p, st = self.p, self.st()
        if not self.activo():
            return
        lg = st.liga
        if lg and lg.get("estacion") != ocio.estacion(p, dia)[0]:      # acaba la estación: se cierra la liga
            jugados, puntos = int(lg.get("jugados", 0)), int(lg.get("puntos", 0))
            if jugados >= 2 and puntos >= 2 * jugados:
                contenido.ingreso(p, "deportes", AJ.entero("liga_premio"))      # en un servidor que lo tiene en privado, se justifica (contenido.py)
                p.j.banco += AJ.entero("liga_premio")
                p.j.stats["ligas_ganadas"] = p.j.stats.get("ligas_ganadas", 0) + 1
                p.son("aplausos", cat="interfaz")
                p.decir(AJ.frase("frases_campeon", premio=euros(AJ.entero("liga_premio"))))
            elif jugados:
                p.decir(AJ.frase("frases_liga_fin", p=puntos))
            st.liga = {"puntos": 0, "jugados": 0, "ultimo": -1, "estacion": ocio.estacion(p, dia)[0]}
        for c in self.caballos():
            if not c.get("casa"):                                # los de un establo tuyo comen de allí (establo_casa.py)
                self._dia_cuadra(c, dia)

    def _dia_cuadra(self, c, dia):
        p, n = self.p, AJ.entero("cuadra_dia")
        if p.j.dinero + p.j.banco >= n:
            quita = min(p.j.dinero, n)
            p.j.dinero -= quita
            p.j.banco -= n - quita
        else:
            c["forma"] = max(0, int(c["forma"]) - 10)
            p.decir(AJ.frase("frases_caballo_impago", n=c["n"]))
        if self.desatendido(c, dia):
            p.decir(AJ.frase("frases_caballo_descuidado", n=c["n"]))

    # ------------------------------------------------------------------ en cada sitio
    def opciones_lugar(self, l):
        if not self.activo() or l is None:
            return []
        p = self.p
        ops = []

        def decir(fn):
            def g():
                t = fn()
                if t:
                    p.app.decir(t, True)
            return g
        if l.id in FUTBOL:
            ops.append(Opcion(tr("Jugar un partido de fútbol con amigos"), lambda: self.partido(), ayuda=tr("Jugada a jugada: chutar, pasar o regatear. Sale mejor cuanto más en forma estás.")))
            if self.hay_partido_liga():
                ops.append(Opcion(tr("Jugar el partido de la liga del barrio"), lambda: self.partido(liga=True), ayuda=tr("Hoy es sábado: hay partido. Cuenta para la clasificación.")))
            ops.append(Opcion(lambda: self.liga_txt() if self.st().liga else tr("Apuntarte a la liga del barrio: {e}").format(e=euros(AJ.entero("liga_inscripcion"))),
                              decir(self.apuntarse), ayuda=tr("Un partido cada sábado por la mañana, aquí. Se lleva la cuenta de los puntos.")))
        if l.id in SURF:
            ops.append(Opcion(tr("Alquilar una tabla de surf: {e}").format(e=euros(AJ.entero("tabla_precio"))), lambda: self.surf(),
                              ayuda=tr("Ola a ola: remar y ponerte de pie, girar o esperar. En verano y con levante hay más olas.")))
        if l.id in CABALLO_COMPRA or l.get("cuadra_caballos"):           # el hipódromo, o una cuadra de los datos o de un mod
            ops.append(Opcion(tr("Una clase de equitación: {e}").format(e=euros(AJ.entero("clase_caballo"))), decir(self.clase_caballo),
                              ayuda=tr("Con tres clases ya puedes tener caballo propio.")))
            if len(self.caballos()) < p.sis.establo_casa.max_caballos():
                ops.append(Opcion(tr("Comprar un caballo: {e}").format(e=euros(AJ.entero("caballo_precio"))), decir(self.comprar_caballo),
                                  ayuda=tr("Vive en la cuadra de aquí, se le monta por el campo y hay que pagar su cuadra cada día. Si tienes un establo en una casa tuya, puedes llevártelo allí.")))
        for c in self.caballos() if l.id in CABALLO_MONTAR or l.get("montar_caballo") else ():
            ops.append(Opcion(tr("Montar a {n} por el campo. Forma {f}").format(n=c["n"], f=c["forma"]), decir(lambda c=c: self.montar(c)),
                              ayuda=tr("Un paseo a caballo: sube tu ánimo y su forma. Si lo dejas días sin salir, la pierde.")))
        return ops


def opciones(si_no):
    return [si_no("deportes", tr("Deportes que juegas tú"),
                  tr("Con sí, que es lo de serie, en el Club Deportivo La Alameda y en el polideportivo de San Lucero juegas al fútbol con amigos y en la liga del barrio; "
                     "en las playas con chiringuito alquilas una tabla de surf; y en el hipódromo das clases de equitación y compras tu caballo, que montas por el "
                     "campo y cuidas cada día. Todo sube tu forma y tu ánimo. Con no, no salen."))]
