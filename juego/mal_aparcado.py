"""Multas por dejar tu vehículo en mitad de la calzada, y la grúa si reincides. Subsistema p.sis.mal_aparcado.

Opción «Multas por dejar el vehículo en la calzada» (multas_aparcar, Movimiento y conducción), activada de serie:

- Un vehículo tuyo que dejas en el carril de una calle, sin aparcarlo junto a la acera (Mayúsculas F), puede llevarse una
  multa: pasado un rato de gracia, de vez en cuando pasa una patrulla y, si lo ve, te multa. Lo que esté aparcado junto al
  bordillo, en un garaje, en un aparcamiento o fuera de la calle no cuenta. Tampoco el que llevas, el de tu chófer, lo que
  vuela ni los barcos, ni con la opción «Sin policía».
- Si reincides, viene la grúa: el mismo vehículo sigue en la calzada unas horas después de su multa, o ya llevas varias
  multas en los últimos días. La grúa se lo lleva al depósito municipal y desaparece de la calle.
- El depósito cobra cada día que pasa el vehículo allí, contando el primero. Se recupera pidiendo que te lo traigan desde
  el móvil (Servicios), pagando el depósito y lo de traerlo, o recogiéndolo en cualquier comisaría, pagando solo el depósito.

La multa se cobra como las demás (a_deber.py). Solo jugando en solitario. Los números y las frases, en policia_golpes.json
(sección mal_aparcado) y en el editor.
"""
import random

from . import a_deber
from . import golpes_comun as C
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .subsistemas import Estado, Subsistema, registrar

AJ = Ajustes("mal_aparcado", {
    "multa": 70, "dia_deposito": 100,
    "calzada_metros": 5.0, "cada_minutos": 30, "gracia_minutos": 60, "patrulla_pct": 20,
    "reincide_minutos": 180, "reincide_multas": 3, "reincide_dias": 7,
}, {
    "frases_multa": [tr("Multa de {euros} por dejar {vehiculo} en mitad de la calzada, en {donde}. La próxima vez, aparca junto a la acera con Mayúsculas F."),
                     tr("Una patrulla ha visto {vehiculo} en mitad de la calzada, en {donde}: {euros} de multa.")],
    "frases_grua": [tr("La grúa se lleva {vehiculo} al depósito municipal: no es la primera vez que dejas un vehículo en mitad de la calzada. Son {euros} por cada "
                       "día allí, contando hoy. Pide que te lo traigan desde el móvil, en Servicios, o recógelo en cualquier comisaría.")],
}, cero=("patrulla_pct", "gracia_minutos"))


class EstadoMalAparcado(Estado):
    """j.mal_aparcado: cuándo te han multado (minutos de la partida), la última multa de cada vehículo tuyo que sigue en la
    calzada ({número del vehículo: minuto}) y tus vehículos en el depósito municipal ([{"ficha", "nombre", "dia"}])."""
    CAMPOS = (("multas", "ma_multas", []), ("multados", "ma_multados", {}), ("deposito", "ma_deposito", []))


@registrar
class MalAparcado(Subsistema):
    nombre = "mal_aparcado"

    def __init__(self, p):
        super().__init__(p)
        self._visto = {}                                         # {número del vehículo: desde cuándo está en la calzada}
        self._falta = 0.0                                        # minutos hasta mirar otra vez

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)

    # ------------------------------------------------------------------ cuándo cuenta
    def activo(self):
        p = self.p
        return bool(p.cfg["multas_aparcar"]) and not getattr(p, "en_servidor", False) and not p.cfg["sin_policia"] and not p.truco_sin_busqueda()

    def en_calzada(self, v):
        """¿Está en el carril de una calle, y no junto al bordillo ni fuera de la calle?"""
        m = self.p.mundo
        if getattr(m, "tipo", "") in ("mar", "recinto") or not hasattr(m, "plaza_en"):
            return False
        return m.via_cercana(v.x, v.y)[2] < AJ("calzada_metros")

    def _vigilables(self):
        p = self.p
        return [v for v in p.mis_vivos() if v is not p.j.veh and v.ardiendo < 0 and not v.tag and not getattr(v, "con_chofer", False)
                and not v.modelo.get("vuela") and not v.modelo.get("barco")]

    # ------------------------------------------------------------------ la patrulla que pasa
    def _al_tiempo(self, minutos, dt=0.0):
        self._falta -= minutos
        if self._falta > 0:
            return
        self._falta = AJ("cada_minutos")
        self.revisar()

    def revisar(self, rng=random):
        """Mira tus vehículos en la calzada: el que lleva ahí más que la gracia puede llevarse la multa, o la grúa."""
        if not self.activo():
            self._visto.clear()
            return
        p, st, ahora = self.p, self.j.mal_aparcado, C.ahora(self.p)
        en_calle = {}
        for v in self._vigilables():
            n = str(getattr(v, "mio_n", 0))
            if self.en_calzada(v):
                en_calle[n] = v
        for n in list(st.multados):                              # el que se ha movido deja de contar como multado
            if n not in en_calle:
                st.multados.pop(n, None)
        self._visto = {n: self._visto.get(n, ahora) for n in en_calle}
        for n, v in en_calle.items():
            if ahora - self._visto[n] < AJ("gracia_minutos"):
                continue
            multa = st.multados.get(n)
            if multa is not None and ahora - multa < AJ("reincide_minutos"):
                continue                                         # ya lo multaron hace poco
            if rng.random() * 100 >= AJ("patrulla_pct"):
                continue
            self.multar(v, grua=multa is not None or self._multas_recientes(ahora) + 1 >= AJ.entero("reincide_multas"))
            return                                               # una cosa cada vez

    def _multas_recientes(self, ahora):
        st = self.j.mal_aparcado
        st.multas = [t for t in st.multas if ahora - t <= AJ("reincide_dias") * 1440]
        return len(st.multas)

    def multar(self, v, grua=False):
        p, st, ahora = self.p, self.j.mal_aparcado, C.ahora(self.p)
        n, nombre, donde = str(getattr(v, "mio_n", 0)), v.nombre, p.mundo.describir(v.x, v.y)
        self._multas_recientes(ahora)
        st.multas.append(ahora)
        importe = AJ.entero("multa")
        falta = p.hon_cobrar_de_cuentas(importe)
        p.son("multa", cat="interfaz")
        if not grua:
            st.multados[n] = ahora
            p.decir(AJ.frase("frases_multa", vehiculo=nombre, donde=donde, euros=euros(importe)) + a_deber.apuntar(p, falta))
            return
        st.multados.pop(n, None)
        self._visto.pop(n, None)
        st.deposito.append({"ficha": p._ficha_garaje(v), "nombre": nombre, "dia": p.dia})
        if getattr(p, "ultimo_veh", None) is v:
            p.ultimo_veh = None
        p.quitar_vehiculo(v)
        p.son("cadenas_grua", cat="interfaz")
        p.decir(AJ.frase("frases_multa", vehiculo=nombre, donde=donde, euros=euros(importe)) + a_deber.apuntar(p, falta) + " "
                + AJ.frase("frases_grua", vehiculo=nombre, euros=euros(AJ.entero("dia_deposito"))))

    # ------------------------------------------------------------------ el depósito
    def deposito(self):
        return [x for x in self.j.mal_aparcado.deposito if isinstance(x, dict) and isinstance(x.get("ficha"), dict)]

    def coste(self, x):
        """Lo que se debe del depósito: cada día allí, contando el primero."""
        return AJ.entero("dia_deposito") * max(1, self.p.dia - int(x.get("dia", self.p.dia)) + 1)

    def traer(self, x):
        """Tu mecánico lo saca del depósito y te lo deja al lado: pagas el depósito y lo de traerlo. Devuelve el vehículo."""
        p = self.p
        if x not in self.j.mal_aparcado.deposito:
            return None
        coste, traer = self.coste(x), p.precio("traer_vehiculo", 150)
        if p.j.dinero < coste + traer:
            p.app.son("error")
            p.decir(tr("No llevas suficiente dinero encima: el depósito son {deposito} y traerlo, {traer}. Llevas {dinero}.").format(
                deposito=euros(coste), traer=euros(traer), dinero=euros(p.j.dinero)), True)
            return None
        p.mio_sec += 1
        d = dict(x["ficha"], mapa=p.mundo.id, n=p.mio_sec)
        p.mis_lejos.append(d)                                    # lo trae como a uno tuyo de la calle (misvehiculos.traer_mi_vehiculo)
        p.j.dinero -= coste
        v = p.traer_mi_vehiculo(d)
        if v is None:
            p.j.dinero += coste
            if d in p.mis_lejos:
                p.mis_lejos.remove(d)
            return None
        self.j.mal_aparcado.deposito.remove(x)
        return v

    def recoger(self, x, l):
        """En una comisaría: pagas el depósito y te lo dejan delante."""
        p = self.p
        if x not in self.j.mal_aparcado.deposito or not p.pagar(self.coste(x)):
            return False
        self.j.mal_aparcado.deposito.remove(x)
        v = p.ficha_a_la_calle(x["ficha"], casa=l)
        p.son("cadenas_grua", cat="interfaz")
        if v is not None:
            p.ultimo_veh = v
            p.decir(tr("Pagas y te devuelven {v}: está aparcado delante de la comisaría. {situar}.").format(v=x["nombre"], situar=p.situar(v.x, v.y, tr("Está"))), True)
        else:
            p.decir(tr("Pagas y te devuelven {v}: te espera delante de esa comisaría.").format(v=x["nombre"]), True)
        return True

    # ------------------------------------------------------------------ los menús
    def opciones_movil(self, Menu, Opcion, volver):
        """En Servicios del móvil, si tienes algo en el depósito: que te lo traigan."""
        p = self.p
        if not self.deposito():
            return []

        def lista():
            ops = []
            for x in self.deposito():
                def f(x=x):
                    if self.traer(x) is not None:
                        volver()
                ops.append(Opcion(tr("{v}: {deposito} de depósito y {traer} por traerlo").format(v=x["nombre"], deposito=euros(self.coste(x)), traer=euros(p.precio("traer_vehiculo", 150))), f,
                                  ayuda=tr("Se lo llevó la grúa por dejarlo en mitad de la calzada. Pagas los días de depósito y tu mecánico te lo deja en la calle, a tu lado.")))
            p.app.abrir(Menu(p.app, tr("El depósito municipal"), ops))
        return [Opcion(lambda: tr("Que te traigan un vehículo del depósito municipal: tienes {n}").format(n=len(self.deposito())), lista,
                       ayuda=tr("Los vehículos que se llevó la grúa por dejarlos en mitad de la calzada. Cada día allí cuesta {euros}, contando el primero.").format(euros=euros(AJ.entero("dia_deposito"))))]

    def opciones_comisaria(self, l, Opcion, refrescar=None):
        """En una comisaría: recoger lo que se llevó la grúa."""
        out = []
        for x in self.deposito():
            def f(x=x):
                if self.recoger(x, l) and refrescar:
                    refrescar()
            out.append(Opcion(tr("Recoger {v} del depósito municipal: {precio}").format(v=x["nombre"], precio=euros(self.coste(x))), f,
                              ayuda=tr("Se lo llevó la grúa por dejarlo en mitad de la calzada. Pagas los días de depósito y te lo dejan delante de esta comisaría.")))
        return out


def opciones(si_no, lista_p, D):
    """La opción, en Movimiento y conducción (opciones_mas.py)."""
    return [si_no("multas_aparcar", tr("Multas por dejar el vehículo en la calzada"),
                  tr("Con sí, que es lo de serie, si dejas un vehículo tuyo en mitad de la calzada, sin aparcarlo junto a la acera con Mayúsculas F, una patrulla puede "
                     "multarte. Si reincides, con el mismo vehículo unas horas después o con varias multas en pocos días, la grúa se lo lleva al depósito municipal: "
                     "cada día allí cuesta, contando el primero, hasta que pides que te lo traigan desde el móvil, en Servicios, o lo recoges en una comisaría. "
                     "Con no, nadie te multa por eso."))]
