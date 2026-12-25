"""La clientela de tus negocios, el género que se gasta, los repartidores y las llamadas de tu plantilla (1.8.6, issue 134).

Antes, un negocio tuyo era sobre todo lo que llegaba a medianoche, y los estantes solo bajaban cuando atendías tú. Ahora:

- Clientes de verdad, hora a hora, en tus negocios con mostrador (los comprados y los locales que llevas tú): vienen más o
  menos según la hora, el fin de semana, la lluvia, tus precios, el horario y lo que piensan de él. Cada venta gasta género
  de su sección, también cuando atienden tu encargado o tus empleados. Lo que no hay no se vende: el cliente lo pide, se va
  sin ello y a veces se queja, y ese día el negocio da menos (lo que da a medianoche se multiplica por lo vendido frente a
  lo pedido, con un suelo).
- Si estás dentro con el negocio abierto, se oye: la campanilla de la puerta, la caja, el murmullo y algún cliente que se va
  sin lo suyo. Puedes atender tú (lo de siempre, en el mostrador) o solo escuchar.
- El parte de cada día: clientes, ventas, lo que se ha acabado, quejas y elogios, junto al de la noche, y en el móvil.
- Los repartidores: el género que encargas ya no aparece al momento; lo trae una empresa de reparto en unas horas, o en
  menos de una con el pedido urgente, que cuesta más. Si estás allí, oyes la furgoneta y las cajas. Con una mensajería tuya
  en la localidad (almacenes_locales.mensajeria_propia), a veces la lleva ella (reparto_propio_pct): su porte
  (reparto_propio_porte_pct del pedido) se apunta con sus fletes y vuelve a ti a medianoche.
- Las llamadas de tu plantilla, a horas razonables: falta género (¿pido?), un ladrón pillado, un cliente que da guerra, un
  inspector en la puerta, una avería, alguien que se pone malo, un incendio, una banda que viene a por el local, un rival
  que abre cerca, y también las buenas noticias (un día récord, un pedido grande, un cliente famoso). Lo que piden se decide
  en el móvil, en «Avisos de tus negocios», antes de que pase el plazo; si no, pasa lo que tenga que pasar.

Cuatro opciones, en Opciones, Vida, reputación y consecuencias: «La clientela de tus negocios» (viva, sencilla sin los
sonidos, o no, como antes), «El género que encargas» (con repartidor o al momento), «Llamadas de tu plantilla» (todas, solo
las urgentes, o no) y «Cuando se acaba el género» (te llaman para preguntarte, tu encargado repone solo, o nadie repone).
Cuánta gente entra en cada clase de negocio, lo que puede atender la plantilla y los eventos: afluencia.py, con la escala
realista. Solo jugando sin conexión, como los negocios. Subsistema p.sis.clientela; el estado en j.clientela (estado_evolucion.py).
Los números, las frases y las empresas de reparto, en los datos (evolucion.json, sección clientela) y en el editor.
"""
import random

from . import contenido
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion
from .formato import euros
from . import almacenes_locales, dependiente, locales, a_deber
from .encuentros import dia_semana

AJ = Ajustes("clientela", {
    "abre": 9, "cierra": 21, "cierra_ampliado": 23, "clientes_dia": 14, "compra_pct": 75, "finde_pct": 30, "lluvia_pct": -20,
    "precios_bajos_pct": 20, "precios_altos_pct": -20, "ampliado_pct": 10, "suelo_pct": 35, "queja_pct": 40, "elogio_pct": 6,
    "sonido_cada": 9,
    "reparto_min": 120, "reparto_max": 300, "urgente_min": 30, "urgente_max": 60, "urgente_pct": 40, "reparto_propio_pct": 35,
    "reparto_propio_porte_pct": 15,
    "llamada_pct": 4, "llamadas_dia": 2, "plazo_horas": 4, "llamada_desde": 9, "llamada_hasta": 22,
    "banda_paga": 800, "banda_exito_pct": 70, "policia_exito_pct": 50, "policia_sospecha": 6,
    "inspector_multa": 300, "inspector_soborno": 150, "inspector_pillado_pct": 25, "averia_precio": 250, "averia_resta": 15,
    "incendio_resta": 50, "bomberos_precio": 600, "rival_resta": 15, "rival_dias": 7, "rival_publicidad": 400,
    "record_bono": 200, "pedido_bono": 350, "famoso_prestigio": 2, "ladron_prestigio": 1, "susto_fama": 2, "taller_piezas_mecanico": 2,
}, {
    "repartidores": [tr("Repartos La Marina"), tr("Transportes Hermanos Cuesta"), tr("Mensajería El Faro"), tr("Distribuciones Costa Brava")],
    "frases_parte": [tr("En {local}: {c} clientes y {v} ventas.")],
    "frases_parte_agotado": [tr("Se ha acabado: {lista}.")],
    "frases_parte_quejas": [tr("{q} quejas por lo que faltaba.")],
    "frases_parte_elogios": [tr("{e} clientes salen encantados.")],
    "frases_parte_cerrado": [tr("{local} cerró ayer a las {hora} por orden tuya: desde entonces no entró nadie ni se gastó género.")],
    "frases_sin_genero": [tr("Un cliente pide {seccion} y se va sin nada: no queda."), tr("«¿No os queda {seccion}?». Se va refunfuñando.")],
    "frases_encargo": [tr("Encargas género por {euros}. Lo trae {empresa} en unas {horas} horas.")],
    "frases_encargo_urgente": [tr("Encargas género urgente por {euros}. {empresa} lo trae en menos de una hora.")],
    "frases_reparto_propio": [tr("Esta vez lo lleva tu {empresa}: el porte, {euros}, se queda en casa y entra a medianoche con lo que dan tus negocios.")],
    "frases_reparto_llega": [tr("Llega la furgoneta de {empresa}: descargan las cajas y los estantes de {local} quedan llenos.")],
    "frases_reparto_lejos": [tr("{empresa} ha dejado el género en {local}: los estantes vuelven a estar llenos.")],
    "frases_repone_solo": [tr("En {local} se acababa {seccion}: tu encargado ha pedido más con el dinero de la caja, {euros}.")],
    "frases_repone_solo_tuyo": [tr("En {local} se acababa {seccion}: en la caja no había bastante y tu encargado ha pedido más con tu dinero, {euros}.")],
    "frases_genero_sin_dinero": [tr("«Jefe, se nos ha acabado {seccion}. Iba a pedir más, pero cuesta {euros} y no llega ni con la caja ni con tu dinero. ¿Lo pido cuando lo haya?»")],
    "frases_aviso_sin_dinero": [tr("No llega para pedirlo: cuesta {euros}, y en la caja de {local} hay {caja}, encima llevas {dinero} y en el banco tienes {banco}. "
                                   "El aviso sigue en el móvil hasta que caduque.")],
    "frases_aviso_en_camino": [tr("Ya viene de camino género de {seccion} para {local}: no hace falta pedir más.")],
    "frases_aviso_lleno": [tr("En {local} ya hay {seccion} de sobra: no hace falta pedir más.")],
    "frases_llama": [tr("Te llama {quien}, de {local}:")],
    "frases_decide": [tr("En el móvil, Avisos de tus negocios, para decidir.")],
    "frases_genero": [tr("«Jefe, se nos ha acabado {seccion} y la gente se va sin ello. ¿Pido más?»")],
    "frases_ladron": [tr("«Hemos pillado a alguien llevándose cosas sin pagar. ¿Qué hacemos con él?»")],
    "frases_bronca": [tr("«Hay un cliente montando un escándalo en la caja y no hay quien lo calme.»")],
    "frases_inspector": [tr("«Ha venido un inspector de consumo y dice que algo no está en regla.»")],
    "frases_averia": [tr("«Se ha estropeado la cámara frigorífica y hay que arreglarla.»"), tr("«La persiana no baja y la caja registradora hace cosas raras.»")],
    "frases_enfermo": [tr("«Me he puesto malo y hoy no puedo ir. Lo siento mucho.»")],
    "frases_incendio": [tr("«¡Ha prendido algo en el almacén! ¡Sale humo por todas partes!»")],
    "frases_banda": [tr("«Hay unos tipos de {banda} en la puerta preguntando por el dueño, y no vienen de buenas. ¡Ven rápido o manda a alguien!»")],
    "frases_rival": [tr("«Han abierto otro igual a dos calles y nos están quitando clientes.»")],
    "frases_record": [tr("«¡Día récord! No hemos parado ni un minuto.» Te ingresan {euros} de más.")],
    "frases_pedido": [tr("«Nos han hecho un pedido grande para una celebración.» Son {euros} de más.")],
    "frases_famoso": [tr("«¡Ha entrado alguien famoso y se ha hecho una foto en la puerta!» Se habla bien de {local}.")],
    "frases_resuelto_banda": [tr("Los tuyos se plantan en {local} y los de {banda} se van por donde han venido.")],
    "frases_fallo_banda": [tr("Los tuyos llegan tarde a {local}: los de {banda} siguen rondando.")],
    "frases_pagado_banda": [tr("Pagas {euros} y los de {banda} dejan en paz {local}. Por ahora.")],
    "frases_policia_bien": [tr("Una patrulla pasa por {local} y los de {banda} se esfuman.")],
    "frases_policia_mal": [tr("La policía llega a {local}, no ve a nadie y se queda mirando más de la cuenta.")],
    "frases_caduca": [tr("Nadie ha decidido a tiempo en {local}: {que}.")],
}, cero=("finde_pct", "precios_bajos_pct", "ampliado_pct", "queja_pct", "elogio_pct", "urgente_pct", "llamada_pct", "llamadas_dia", "banda_paga",
         "inspector_multa", "inspector_soborno", "inspector_pillado_pct", "averia_precio", "averia_resta", "incendio_resta", "bomberos_precio",
         "rival_resta", "rival_publicidad", "record_bono", "pedido_bono", "famoso_prestigio", "ladron_prestigio", "susto_fama", "taller_piezas_mecanico",
         "policia_sospecha", "reparto_propio_pct", "reparto_propio_porte_pct"), negativos=("lluvia_pct", "precios_altos_pct"))

MODOS = ("viva", "sencilla", "no")
REPARTO = ("repartidor", "al_momento")
LLAMADAS = ("todas", "urgentes", "no")
REPONE = ("pregunta", "solo", "nadie")
URGENTES = ("incendio", "banda", "ladron")
SUCESOS = [("ladron", 18), ("bronca", 14), ("inspector", 10), ("averia", 12), ("enfermo", 12), ("incendio", 3), ("rival", 6), ("record", 10),
           ("pedido", 9), ("famoso", 6)]


def _cfg(p, k, serie):
    try:
        v = p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie
    return v


def _minuto(p):
    """Los minutos del juego desde el principio: el día y la hora juntos."""
    return int(p.dia) * 1440 + int(p.reloj % 1440)


@registrar
class Clientela(Subsistema):
    nombre = "clientela"

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)
        eventos.escuchar("dia_nuevo", self._al_dia)

    # ------------------------------------------------------------------ qué cuenta
    def modo(self):
        v = _cfg(self.p, "clientela_negocios", "viva")
        return v if v in MODOS else "viva"

    def activa(self):
        return self.modo() != "no" and contenido.permite(self.p, "clientela")

    def negocios(self):
        """Tus negocios con mostrador, abiertos al público: [(lugar, estado con su género)]."""
        p = self.p
        out = []
        for lid in list(p.j.propiedades) + [k for k, e in (p.j.locales or {}).items() if isinstance(e, dict) and e.get("modo") == "propio"]:
            l = p.lugares.get(lid)
            if l is None or any(l is x for x, _ in out):
                continue
            if lid in p.j.propiedades and getattr(l, "tipo", "") != "negocio":
                continue
            if not locales.mostrador_local(p, l):
                continue
            e = locales.estado(p, l) if lid in (p.j.locales or {}) else None
            if e is None or e.get("modo") not in ("comprado", "propio"):
                e = locales.estado_comprado(p, l)
            if e.get("modo") == "propio" or lid in p.j.propiedades:
                out.append((l, e))
        return out

    def _empresa(self, l):
        """Precios, horario y lo que piensan del negocio, del que lo lleva: tomado o comprado."""
        p = self.p
        e = (p.j.locales or {}).get(l.id)
        if isinstance(e, dict) and e.get("modo") == "propio":
            return e.get("precios", "normales"), e.get("horario", "normal"), 50.0, bool(e.get("encargado")) or int(e.get("emp", 0) or 0) > 0
        x = p.hon_emp(l)
        plantilla = bool(x.get("encargado")) or int(x.get("emp", 0) or 0) > 0 or p.sis.banda_negocios.lleva(l)      # los tuyos también (issue 140)
        return x.get("precios", "normales"), x.get("horario", "normal"), float(x.get("rep", 50)), plantilla

    def atendido(self, l):
        """¿Hay quien atienda el negocio sin ti: encargado, empleados o los tuyos de la banda?"""
        return self._empresa(l)[3]

    def abierto(self, l, hora):
        if self.cerrado_hoy(l):
            return False                                       # lo has mandado cerrar hoy (llamar_encargado.py)
        if self.p.sis.afluencia.realista():
            return self.p.sis.afluencia.abierto(l, hora) or self.p.sis.banda_negocios.abierto_noche(l)     # el horario de su clase (afluencia.py)
        _, horario, _, _ = self._empresa(l)
        cierra = AJ("cierra_ampliado") if horario == "ampliado" else AJ("cierra")
        return AJ("abre") <= hora < cierra or self.p.sis.banda_negocios.abierto_noche(l)     # con los tuyos de noche, no cierra (issue 140)

    def _hoy(self, l):
        return self.j.clientela.hoy.setdefault(l.id, {"c": 0, "v": 0, "p": 0, "agot": [], "q": 0, "e": 0})

    # ------------------------------------------------------------------ cerrar hoy
    def cerrado_hoy(self, l):
        """¿Lo has mandado cerrar hoy? Se apunta en el día de hoy, así que mañana vuelve a abrir solo."""
        d = self.j.clientela.hoy.get(getattr(l, "id", l))
        return bool(d) and d.get("cerrado") is not None

    def cerrar_hoy(self, l):
        """Bajar la persiana hasta mañana: no entra nadie, no se gasta género y lo de hoy se queda en lo vendido hasta ahora."""
        self._hoy(l)["cerrado"] = int(self.p.reloj // 60) % 24

    def abrir_hoy(self, l):
        d = self.j.clientela.hoy.get(l.id)
        if d:
            d.pop("cerrado", None)

    def factor_cierre(self, l):
        """Lo que da un negocio que has mandado cerrar hoy: la parte del día que estuvo abierto antes de cerrarlo."""
        d = self.j.clientela.hoy.get(l.id)
        if not d or d.get("cerrado") is None:
            return 1.0
        if self.p.sis.afluencia.realista():
            return self.p.sis.afluencia.parte_abierta(l, int(d["cerrado"]))
        _, horario, _, _ = self._empresa(l)
        cierra = AJ("cierra_ampliado") if horario == "ampliado" else AJ("cierra")
        horas = max(1.0, cierra - AJ("abre"))
        return max(0.0, min(1.0, (int(d["cerrado"]) - AJ("abre")) / horas))

    # ------------------------------------------------------------------ lo que da
    def factor(self, l):
        """Lo que multiplica lo que da un negocio esta medianoche (partida._cobrar_negocios y locales.dia): lo vendido frente
        a lo pedido, con su suelo, las averías sin arreglar, un incendio, un rival que abre cerca y si lo has mandado cerrar."""
        cierre = self.factor_cierre(l)
        if not self.activa():
            return cierre
        st = self.j.clientela
        f = cierre
        d = st.hoy.get(l.id)
        if d and d["v"] + d["p"] > 0:
            suelo = AJ("suelo_pct") / 100.0
            f = suelo + (1 - suelo) * d["v"] / float(d["v"] + d["p"])
        if d and self.p.sis.afluencia.realista():
            f *= self.p.sis.afluencia.factor(l, d)                # la gente atendida frente a un día corriente, con su margen
        if l.id in st.averias:
            f *= 1 - AJ("averia_resta") / 100.0
        if l.id in st.incendio:
            f *= 1 - AJ("incendio_resta") / 100.0
        r = st.rival.get(l.id)
        if r and int(r) >= self.p.dia:
            f *= 1 - AJ("rival_resta") / 100.0
        return max(0.0, f * self.p.sis.negocios_vivos.factor(l, r) * self.p.sis.estilos.factor("negocios"))      # la nota, el espionaje y la guerra de precios; y tu estilo (estilos.py)

    def factor_taller(self, l, e, mecanicos):
        """Tus mecánicos contratados gastan piezas de tu estantería: sin piezas, arreglan menos (talleres.dia_talleres)."""
        if not self.activa() or mecanicos <= 0:
            return 1.0
        piezas = e.get("piezas") or {}
        quiere = int(round(mecanicos * AJ("taller_piezas_mecanico")))
        hay = [k for k, v in piezas.items() if int(v or 0) > 0]
        gastadas = 0
        for _ in range(quiere):
            hay = [k for k in hay if int(piezas.get(k, 0)) > 0]
            if not hay:
                break
            k = random.choice(hay)
            piezas[k] = int(piezas[k]) - 1
            gastadas += 1
        if quiere <= 0:
            return 1.0
        suelo = AJ("suelo_pct") / 100.0
        return suelo + (1 - suelo) * gastadas / float(quiere)

    # ------------------------------------------------------------------ cada hora
    def _al_tiempo(self, minutos, dt=0.0):
        if not self.activa():
            return
        p, st = self.p, self.j.clientela
        ahora = _minuto(p)
        if not isinstance(st.ultima, (int, float)) or st.ultima > ahora:
            st.ultima = ahora
        while st.ultima + 60 <= ahora:
            st.ultima += 60
            if st.ultima < ahora - 2 * 1440:
                continue                                       # mucho tiempo de golpe: solo los dos últimos días
            hora = (st.ultima // 60) % 24
            self._repartos(st.ultima)
            self._hora(hora)
        self._repartos(ahora)
        self._caducar(ahora)
        if dt and self.modo() == "viva":
            self._sonar(dt)

    def _demanda(self, l, hora):
        p = self.p
        if p.sis.afluencia.realista():
            return p.sis.afluencia.demanda(l, hora)
        precios, horario, rep, _ = self._empresa(l)
        cierra = AJ("cierra_ampliado") if horario == "ampliado" else AJ("cierra")
        horas = max(1, cierra - AJ("abre"))
        m = 1.0
        try:
            if dia_semana(p) in (5, 6):
                m *= 1 + AJ("finde_pct") / 100.0
        except (TypeError, ValueError, AttributeError):
            pass
        if getattr(p, "lluvia", False):
            m *= 1 + AJ("lluvia_pct") / 100.0
        m *= 1 + {"bajos": AJ("precios_bajos_pct"), "altos": AJ("precios_altos_pct")}.get(precios, 0) / 100.0
        if horario == "ampliado":
            m *= 1 + AJ("ampliado_pct") / 100.0
        m *= 0.6 + rep / 125.0                                  # lo que piensan de él: de 0,6 a 1,4
        if 12 <= hora < 14 or 18 <= hora < 20:
            m *= 1.5                                           # las horas fuertes
        if not AJ("abre") <= hora < cierra:
            m *= self.p.sis.banda_negocios.clientes_noche(l)   # de madrugada, con los tuyos en el turno de noche (issue 140)
        return max(0.0, AJ("clientes_dia") * m / horas)

    def _hora(self, hora):
        p, st = self.p, self.j.clientela
        for l, e in self.negocios():
            if not self.abierto(l, hora):
                continue
            if getattr(p, "_local", None) is l and len(p.app.pila) > 1:
                continue                                       # le atiendes tú: el mostrador ya gasta lo suyo
            mo = locales.mostrador_local(p, l)
            secs = [s for s, _ in dependiente.catalogo(p, l, mo) if e.get("vendes") is None or s["id"] in e["vendes"]]
            if not secs:
                continue
            p.sis.almacenes.revisar(l, e, st.ultima)        # la política de reposición del local, si la tiene (gestion_locales.py)
            g = e.setdefault("genero", {})
            if p.sis.afluencia.realista():
                p.sis.afluencia.hora(l, e, hora, secs)            # cada clase con su gente y su límite de atender (afluencia.py)
                self._suceso(l, hora)
                continue
            d = self._hoy(l)
            lam = self._demanda(l, hora)
            n = int(lam) + (1 if random.random() < lam - int(lam) else 0)
            for _ in range(n):
                d["c"] += 1
                if random.random() * 100 >= AJ("compra_pct"):
                    continue
                s = random.choice(secs)
                if int(g.get(s["id"], 0)) > 0:
                    g[s["id"]] = int(g[s["id"]]) - 1
                    d["v"] += 1
                    if random.random() * 100 < AJ("elogio_pct"):
                        d["e"] += 1
                    if int(g[s["id"]]) == 0:
                        self._agotado(l, e, s)
                else:
                    d["p"] += 1
                    if s["nombre"] not in d["agot"]:
                        d["agot"].append(s["nombre"])
                    if random.random() * 100 < AJ("queja_pct"):
                        d["q"] += 1
                    if getattr(p, "_local", None) is l and self.modo() == "viva" and random.random() < 0.3:
                        p.son("cliente_enfadado", cat="ambiente", vol=0.3)
                        p.decir(AJ.frase("frases_sin_genero", seccion=s["nombre"].lower()))
            self._suceso(l, hora)

    # ------------------------------------------------------------------ el género que se acaba
    def _agotado(self, l, e, s):
        p = self.p
        repone = _cfg(p, "clientela_repone", "pregunta")
        _, _, _, plantilla = self._empresa(l)
        if p.sis.almacenes.gestionado(l.id) or not plantilla or repone == "nadie" or self._viene(l, s["id"]):
            return
        if repone == "solo":
            coste = self._coste_seccion(l, s)
            de = self._pagar_genero(l, coste)
            if de:
                self._pedir(l, {s["id"]: dependiente.AJ.entero("genero_tope")}, urgente=False, callado=True)
                p.decir(AJ.frase("frases_repone_solo" if de == "caja" else "frases_repone_solo_tuyo", local=l.nombre, seccion=s["nombre"].lower(), euros=euros(coste)))
                return
            self._llamada(l, "genero", seccion=s["nombre"].lower(), sid=s["id"],
                          texto=AJ.frase("frases_genero_sin_dinero", seccion=s["nombre"].lower(), euros=euros(coste)))
            return
        self._llamada(l, "genero", seccion=s["nombre"].lower(), sid=s["id"])

    def _viene(self, l, sid):
        """¿Hay ya un reparto de camino con género de esa sección?"""
        return any(sid in (r.get("llenar") or {}) or sid in (r.get("sumar") or {}) for r in self.en_camino(l))

    def _pagar_genero(self, l, coste):
        """Paga un pedido de género sin estar allí: primero con la caja del local y, si no llega, con tu dinero (lo que
        llevas encima y, si no, el banco). Devuelve de dónde ha salido, «caja» o «tuyo», o "" si no llega por ningún lado."""
        j = self.p.j
        caja = int(j.cajas.get(l.id, 0) or 0)
        if caja >= coste:
            j.cajas[l.id] = caja - coste
            return "caja"
        if j.dinero >= coste:
            j.dinero -= coste
            return "tuyo"
        if j.banco >= coste:
            j.banco -= coste
            return "tuyo"
        return ""

    def _coste_seccion(self, l, s):
        e = locales.estado(self.p, l) or {}
        falta = max(0, dependiente.AJ.entero("genero_tope") - int((e.get("genero") or {}).get(s["id"], 0)))
        return locales.coste_unidades(self.p, l, s["id"], falta)

    # ------------------------------------------------------------------ los repartidores
    def con_repartidor(self):
        return self.activa() and _cfg(self.p, "reparto_negocios", "repartidor") == "repartidor"

    def precio_urgente(self, coste):
        return int(round(coste * (1 + AJ("urgente_pct") / 100.0)))

    def encargar_unidades(self, l, sid, n, urgente=False, coste=0, callado=False, ahora=None):
        """Un pedido de n unidades de una sección, ya pagado (el móvil, llamar_encargado.py, y la política de reposición de
        gestion_locales.py, callado): lo trae el repartidor."""
        self._pedir(l, {}, urgente=urgente, coste=coste, sumar={sid: int(n)}, callado=callado, ahora=ahora)

    def reparto_almacen(self, l, sumar, llega, empresa, vehiculo, origen):
        """Un reparto desde el almacén de la localidad (almacenes_locales.py): ya pagado, llega a esa hora."""
        self.j.clientela.repartos.append({"local": l.id, "llenar": {}, "sumar": dict(sumar), "llega": int(llega), "empresa": empresa,
                                          "vehiculo": vehiculo, "origen": origen})

    def repartos(self):
        """Todos los repartos de camino, a cualquier negocio tuyo."""
        return list(self.j.clientela.repartos)

    def encargar(self, l, e, coste, llenar):
        """locales.encargar_genero: con repartidor, se elige normal o urgente y el género llega después. True si lo lleva."""
        if not self.con_repartidor():
            return False
        p = self.p
        urgente_coste = self.precio_urgente(coste)

        def pedir(urgente):
            def f():
                p.app.cerrar(m)
                if any(not locales.se_puede_pedir(p, l, sid) for sid in llenar):
                    return p.app.decir(tr("Ya hay un reparto en camino. Revisa el pedido."), True)
                total = urgente_coste if urgente else coste
                if not p.pagar_sin_fiar(total):
                    return
                self._pedir(l, llenar, urgente=urgente, coste=total)
            return f
        m = Menu(p.app, tr("Encargar género para {local}").format(local=l.nombre), [
            Opcion(tr("Pedido normal: {euros}, llega en unas horas").format(euros=euros(coste)), pedir(False),
                   ayuda=tr("Lo trae una empresa de reparto entre {a} y {b} horas después. Mientras, lo que se acabe no se vende.").format(
                       a=AJ.entero("reparto_min") // 60, b=max(1, AJ.entero("reparto_max") // 60))),
            Opcion(tr("Pedido urgente: {euros}, llega en menos de una hora").format(euros=euros(urgente_coste)), pedir(True),
                   ayuda=tr("Cuesta más, pero lo traen enseguida.")),
            Opcion(tr("Volver"), lambda: p.app.cerrar(m))])
        p.app.abrir(m)
        return True

    def _pedir(self, l, llenar, urgente=False, callado=False, coste=0, sumar=None, ahora=None):
        """Un pedido al repartidor: «llenar» deja cada sección en esas unidades; «sumar» añade esas unidades a lo que haya."""
        p, st = self.p, self.j.clientela
        a, b = (AJ.entero("urgente_min"), AJ.entero("urgente_max")) if urgente else (AJ.entero("reparto_min"), AJ.entero("reparto_max"))
        llega = (_minuto(p) if ahora is None else ahora) + random.randint(min(a, b), max(a, b))
        empresa = random.choice(AJ.lista("repartidores") or [tr("una empresa de reparto")])
        propia = self.reparto_propio(l, coste)                   # a veces lo lleva tu mensajería, y el porte vuelve a ti
        if propia:
            empresa = propia[0]
        st.repartos.append({"local": l.id, "llenar": dict(llenar), "llega": llega, "empresa": empresa, **({"sumar": dict(sumar)} if sumar else {})})
        if callado:
            return
        p.son("reponer", cat="interfaz", vol=0.5)
        if urgente:
            texto = AJ.frase("frases_encargo_urgente", euros=euros(coste), empresa=empresa)
        else:
            texto = AJ.frase("frases_encargo", euros=euros(coste), empresa=empresa, horas=max(1, round((llega - _minuto(p)) / 60.0)))
        if propia and propia[1]:
            texto += " " + AJ.frase("frases_reparto_propio", empresa=empresa, euros=euros(propia[1]))
        p.decir(texto, True)

    def reparto_propio(self, l, coste, rng=random):
        """¿Lleva este pedido tu mensajería? Solo si tienes una en la localidad del negocio (y la opción la deja repartir), y
        no siempre: las empresas de fuera siguen trabajando. Su porte se apunta con sus fletes (almacenes_locales.py) y entra a
        medianoche como ingreso suyo. Devuelve (su nombre, el porte) o None."""
        m = almacenes_locales.mensajeria_propia(self.p, getattr(l, "mapa", None))
        if m is None or rng.random() * 100 >= AJ("reparto_propio_pct"):
            return None
        porte = int(max(0, coste) * AJ("reparto_propio_porte_pct") / 100.0)
        if porte:
            fletes = self.j.almacenes.fletes
            fletes[m.id] = int(fletes.get(m.id, 0)) + porte
        return m.nombre, porte

    def en_camino(self, l):
        return [r for r in self.j.clientela.repartos if r["local"] == l.id]

    def en_camino_de(self, l, sid):
        """Las unidades de una sección que ya vienen de camino en pedidos que suman (los del móvil)."""
        return sum(int((r.get("sumar") or {}).get(sid, 0)) for r in self.en_camino(l))

    def _repartos(self, ahora):
        p, st = self.p, self.j.clientela
        for r in [r for r in st.repartos if r["llega"] <= ahora]:
            st.repartos.remove(r)
            l = p.lugares.get(r["local"])
            if l is None or not any(l is x for x, _ in self.negocios()):
                self._reparto_perdido(r, l)
                continue
            e = locales.estado(p, l) or locales.estado_comprado(p, l)
            g = e.setdefault("genero", {})
            for k, v in r["llenar"].items():
                g[k] = max(int(g.get(k, 0)), int(v))
            sobra = {}
            for k, v in (r.get("sumar") or {}).items():
                tope = dependiente.AJ.entero("genero_tope")
                entra = max(0, min(int(v), tope - int(g.get(k, 0))))
                g[k] = int(g.get(k, 0)) + entra
                if int(v) > entra:
                    sobra[k] = int(v) - entra
            if sobra and r.get("origen"):
                p.sis.almacenes.devolver(r, sobra)                 # lo que no cabe en los estantes vuelve al almacén (almacenes_locales.py)
            if getattr(p, "_local", None) is l:
                p.son("motor_furgoneta", cat="ambiente", vol=0.5)
                p.son("carga_cajas", cat="ambiente", vol=0.6)
                p.decir(AJ.frase("frases_reparto_llega", empresa=r["empresa"], local=l.nombre))
            else:
                p.decir(AJ.frase("frases_reparto_lejos", empresa=r["empresa"], local=l.nombre))

    def _reparto_perdido(self, r, l):
        """Un reparto que llega a un local que ya no es tuyo: lo del almacén vuelve allí; lo del proveedor se queda en la puerta."""
        p = self.p
        nombre = l.nombre if l is not None else tr("un local")
        p.son("notificacion", cat="interfaz", vol=0.6)
        if r.get("origen") and p.sis.almacenes.devolver(r, r.get("sumar") or {}):
            p.decir(tr("El reparto de {empresa} para {local} vuelve al almacén: el local ya no es tuyo.").format(empresa=r["empresa"], local=nombre))
        else:
            p.decir(tr("El reparto de {empresa} llega a {local}, que ya no es tuyo: el género se queda allí.").format(empresa=r["empresa"], local=nombre))

    # ------------------------------------------------------------------ las llamadas de tu plantilla
    def _quien(self, l):
        p = self.p
        f = p.sis.banda_negocios.ahora(l)
        if f is not None:
            return f["n"]                                      # quien de los tuyos lleva ahora el turno (issue 140)
        enc = p.sis.llamar_encargado.encargado(l)
        if enc is not None:
            return enc["n"]                                    # tu encargado, el mismo que contesta cuando le llamas tú
        try:
            gente = p.sis.negocios.plantilla(l)
        except (AttributeError, KeyError, TypeError):
            gente = []
        return gente[0]["n"] if gente else tr("tu encargado")

    def _puede_llamar(self, tipo, hora=None):
        modo = _cfg(self.p, "llamadas_plantilla", "todas")
        if modo == "no":
            return False
        if modo == "urgentes" and tipo not in URGENTES and tipo != "genero":
            return False
        if tipo not in URGENTES and hora is not None and not (AJ("llamada_desde") <= hora < AJ("llamada_hasta")):
            return False
        return True

    def _suceso(self, l, hora):
        p, st = self.p, self.j.clientela
        _, _, _, plantilla = self._empresa(l)
        if not plantilla or st.llamadas_hoy >= AJ.entero("llamadas_dia") or random.random() * 100 >= AJ("llamada_pct"):
            return
        tipo = random.choices([t for t, _ in SUCESOS], weights=[w for _, w in SUCESOS])[0]
        if not self._puede_llamar(tipo, hora):
            return
        self._llamada(l, tipo)

    def _llamada(self, l, tipo, **kw):
        p, st = self.p, self.j.clientela
        if not self._puede_llamar(tipo) or any(a["local"] == l.id and a["tipo"] == tipo for a in st.avisos):
            return
        st.llamadas_hoy += 1
        p.son("movil", cat="interfaz", vol=0.7)
        quien = self._quien(l)
        cab = AJ.frase("frases_llama", quien=quien, local=l.nombre)
        if tipo in ("record", "pedido", "famoso", "enfermo"):
            return p.decir(cab + " " + self._noticia(l, tipo))
        texto = kw.pop("texto", None) or AJ.frase("frases_" + tipo, local=l.nombre, **kw)
        ref = "{m}.{l}.{t}".format(m=_minuto(p), l=l.id, t=tipo)
        st.avisos.append({"local": l.id, "tipo": tipo, "hasta": _minuto(p) + AJ.entero("plazo_horas") * 60, "texto": texto, "uid": ref, **kw})
        p.decir(cab + " " + texto + " " + AJ.frase("frases_decide"))
        p.sis.movil.peticion(cab + " " + texto + " " + AJ.frase("frases_decide"), self.nombre, ref)      # Intro en Notificaciones lo contesta

    def _noticia(self, l, tipo):
        """Lo que solo se cuenta, sin nada que decidir: pasa al momento."""
        p, st = self.p, self.j.clientela
        if tipo == "record":
            n = AJ.entero("record_bono")
            contenido.ingreso(p, "clientela", n)      # en un servidor que lo tiene en privado, se justifica (contenido.py)
            p.j.banco += n
            return AJ.frase("frases_record", euros=euros(n))
        if tipo == "pedido":
            n = AJ.entero("pedido_bono")
            contenido.ingreso(p, "clientela", n)      # en un servidor que lo tiene en privado, se justifica (contenido.py)
            p.j.banco += n
            return AJ.frase("frases_pedido", euros=euros(n))
        if tipo == "famoso":
            p.cambiar_ciudadania(AJ("famoso_prestigio"))
            return AJ.frase("frases_famoso", local=l.nombre)
        try:
            p.j.negocios_vida.faltan[l.id] = p.j.negocios_vida.faltan.get(l.id, 0) + 1
        except (AttributeError, TypeError):
            pass
        return AJ.frase("frases_enfermo")

    def llamada_banda(self, l, banda):
        """locales._represalia: una banda viene a por el local. Si te llama tu plantilla, decides qué hacer."""
        if not self.activa() or not self._puede_llamar("banda"):
            return False
        before = len(self.j.clientela.avisos)
        self._llamada(l, "banda", banda=banda)
        return len(self.j.clientela.avisos) > before

    def opciones_aviso(self, a):
        """Lo que se puede hacer con un aviso: [(texto, ayuda, función que devuelve la frase)]."""
        p = self.p
        l = p.lugares.get(a["local"])
        t = a["tipo"]
        ir = (tr("Voy yo"), tr("Te lo marca en el GPS. Lo que pase allí, lo arreglas en persona."), lambda: self._ir(a, l))
        if t == "genero":
            sec = {"id": a.get("sid"), "nombre": a.get("seccion", "")}
            coste = self._coste_seccion(l, sec) if l else 0
            return [(tr("Sí, pide más: {euros}").format(euros=euros(coste)),
                     tr("Se paga con la caja del local y, si no llega, con tu dinero, el que llevas encima o el del banco. Si no llega por ningún lado, te dice cuánto hay."),
                     lambda: self._pedir_desde_aviso(a, l, coste, {sec["id"]: dependiente.AJ.entero("genero_tope")})),
                    (tr("No, de momento no"), tr("Seguirá sin haber, y los clientes que lo pidan se irán."), lambda: tr("Lo dejas como está.")), ir]
        if t == "banda":
            ops = []
            if int(getattr(p.j, "banda", 0) or 0) > 0:
                ops.append((tr("Mandar a los de tu banda"), tr("Sale bien casi siempre; si no, siguen rondando."), lambda: self._banda(a, l, "mandar")))
            ops += [(tr("Pagarles: {euros}").format(euros=euros(AJ.entero("banda_paga"))), tr("Se van, por ahora."), lambda: self._banda(a, l, "pagar")),
                    (tr("Llamar a la policía"), tr("Puede que se vayan; si el local esconde algo, la policía se fija."), lambda: self._banda(a, l, "policia")), ir]
            return ops
        if t == "ladron":
            return [(tr("Llamar a la policía"), tr("Se lo llevan detenido. Lo de siempre."), lambda: self._cerrar(a, tr("La policía se lo lleva."))),
                    (tr("Dejarle ir con un aviso"), tr("El barrio lo ve con buenos ojos."), lambda: self._ladron(a, "perdonar")),
                    (tr("Que le den un susto"), tr("En la calle se sabe que contigo no se juega, pero la gente de bien lo ve mal."), lambda: self._ladron(a, "susto")), ir]
        if t == "bronca":
            return [(tr("Que le echen"), tr("Tu plantilla le acompaña a la puerta."), lambda: self._cerrar(a, tr("Le acompañan a la puerta y vuelve la calma."))), ir]
        if t == "inspector":
            return [(tr("Pagar la multa: {euros}").format(euros=euros(AJ.entero("inspector_multa"))), "", lambda: self._inspector(a, "multa")),
                    (tr("Ofrecerle {euros} para que mire a otro lado").format(euros=euros(AJ.entero("inspector_soborno"))), tr("Más barato, pero puede salir mal."),
                     lambda: self._inspector(a, "soborno")), ir]
        if t == "averia":
            return [(tr("Que lo arreglen: {euros}").format(euros=euros(AJ.entero("averia_precio"))), "", lambda: self._averia(a)),
                    (tr("Dejarlo para otro día"), tr("Mientras, el negocio da algo menos."), lambda: self._dejar_averia(a))]
        if t == "incendio":
            return [(tr("Llamar a los bomberos: {euros} de daños").format(euros=euros(AJ.entero("bomberos_precio"))), "", lambda: self._incendio(a, True)), ir]
        if t == "rival":
            return [(tr("Hacer publicidad: {euros}").format(euros=euros(AJ.entero("rival_publicidad"))), tr("La gente se acuerda de ti y no se te van."), lambda: self._rival(a, True)),
                    (tr("Aguantar"), tr("Unos días darás algo menos."), lambda: self._rival(a, False))]
        return [(tr("Entendido"), "", lambda: self._cerrar(a, ""))]

    def _quitar(self, a, estado=""):
        if a in self.j.clientela.avisos:
            self.j.clientela.avisos.remove(a)
        if a.get("uid"):
            self.p.sis.movil.resuelta(self.nombre, a["uid"], estado or tr("Ya está decidido."))

    def abrir_peticion(self, ref, al_resolver=None):
        """Desde una notificación del móvil; devuelve False si ya no espera respuesta."""
        a = next((x for x in self.j.clientela.avisos if x.get("uid") == str(ref)), None)
        return self.abrir_aviso(a, al_resolver)

    def abrir_aviso(self, a, al_resolver=None):
        """El menú original de un aviso, desde notificaciones o desde decisiones pendientes."""
        if a is None or not any(x is a for x in self.j.clientela.avisos) or a["hasta"] <= _minuto(self.p):
            return False
        app = self.p.app

        def hacer(fn):
            def g():
                app.cerrar(sub)
                texto = fn()
                if texto:
                    app.decir(texto, True)
                if a.get("uid"):
                    self.p.sis.movil.resuelta(self.nombre, a["uid"], texto or tr("Ya está decidido."))
                if al_resolver:
                    al_resolver()
            return g
        sub = Menu(app, a["texto"], [Opcion(t, hacer(fn), ayuda=ay or None, callado=True) for t, ay, fn in self.opciones_aviso(a)] + [Opcion(tr("Volver"), lambda: app.cerrar(sub))])
        app.abrir(sub)
        return True

    def _cerrar(self, a, texto):
        self._quitar(a)
        return texto

    def _ir(self, a, l):
        self._quitar(a)
        if l is not None:
            try:
                self.p.gps_a_lugar(l)
            except (AttributeError, TypeError, ValueError):
                pass
            if a["tipo"] == "incendio":
                self.j.clientela.incendio.append(l.id)
        return tr("Vas para allá.")

    def _pedir_desde_aviso(self, a, l, coste, llenar):
        """Sí, pide más: se paga como lo pagaría tu encargado. Si no se puede, dice por qué; sin dinero, el aviso se queda."""
        p = self.p
        if l is None:
            return self._cerrar(a, tr("Ese negocio ya no es tuyo: no hay nada que pedir."))
        sid, seccion = a.get("sid"), a.get("seccion", "")
        if self._viene(l, sid):
            return self._cerrar(a, AJ.frase("frases_aviso_en_camino", seccion=seccion, local=l.nombre))
        if coste <= 0:
            return self._cerrar(a, AJ.frase("frases_aviso_lleno", seccion=seccion, local=l.nombre))
        if not self._pagar_genero(l, coste):
            p.app.son("error")
            return AJ.frase("frases_aviso_sin_dinero", euros=euros(coste), local=l.nombre, caja=euros(int(p.j.cajas.get(l.id, 0) or 0)),
                            dinero=euros(p.j.dinero), banco=euros(p.j.banco))
        self._quitar(a)
        p.son("caja", cat="interfaz", vol=0.6)
        if self.con_repartidor():
            self._pedir(l, llenar, callado=True)
            return tr("Pides más. Lo trae el repartidor en unas horas.")
        e = locales.estado(self.p, l) or {}
        e.setdefault("genero", {}).update(llenar)
        return tr("Pides más y llega al momento.")

    def _banda(self, a, l, como):
        p = self.p
        self._quitar(a)
        e = locales.estado(p, l) if l is not None else None
        banda = a.get("banda", "")
        nombre = l.nombre if l else ""
        ok = False
        if como == "mandar":
            ok = random.random() * 100 < AJ("banda_exito_pct")
            texto = AJ.frase("frases_resuelto_banda" if ok else "frases_fallo_banda", local=nombre, banda=banda)
        elif como == "pagar":
            ok = p.pagar_sin_fiar(AJ.entero("banda_paga"))
            texto = AJ.frase("frases_pagado_banda", euros=euros(AJ.entero("banda_paga")), banda=banda, local=nombre) if ok else tr("No te llega para pagarles.")
        else:
            ok = random.random() * 100 < AJ("policia_exito_pct")
            texto = AJ.frase("frases_policia_bien" if ok else "frases_policia_mal", local=nombre, banda=banda)
            if isinstance(e, dict) and (e.get("tapadera") or e.get("alijo")):
                p.hon_sospechar(AJ("policia_sospecha"))         # el local esconde algo: la policía se fija
        if ok and isinstance(e, dict):
            e["amenaza"] = None
        return texto

    def _ladron(self, a, como):
        p = self.p
        self._quitar(a)
        if como == "perdonar":
            p.cambiar_ciudadania(AJ("ladron_prestigio"))
            return tr("Le dejas ir con un buen susto en el cuerpo y una advertencia. En el barrio se comenta bien.")
        p.cambiar_ciudadania(-AJ("ladron_prestigio"))
        p.cambiar_reputacion(AJ("susto_fama"))                 # en la calle se sabe
        return tr("Le dan un susto que no olvidará. Se corre la voz.")

    def _inspector(self, a, como):
        p = self.p
        self._quitar(a)
        if como == "multa":
            if p.pagar_sin_fiar(AJ.entero("inspector_multa")):
                return tr("Pagas la multa.")
            return tr("El inspector te la deja puesta.") + a_deber.apuntar(p, p.hon_cobrar_de_cuentas(AJ.entero("inspector_multa")))
        if not p.pagar_sin_fiar(AJ.entero("inspector_soborno")):
            return tr("No te llega para eso.")
        if random.random() * 100 < AJ("inspector_pillado_pct"):
            return tr("El inspector se guarda el sobre y además te pone la multa doble. Mal negocio.") + a_deber.apuntar(p, p.hon_cobrar_de_cuentas(AJ.entero("inspector_multa") * 2))
        return tr("El inspector se guarda el sobre y se va silbando.")

    def _averia(self, a):
        self._quitar(a)
        if self.p.pagar_sin_fiar(AJ.entero("averia_precio")):
            if a["local"] in self.j.clientela.averias:
                self.j.clientela.averias.remove(a["local"])
            return tr("Viene un técnico y lo deja como nuevo.")
        return self._dejar_averia(a)

    def _dejar_averia(self, a):
        self._quitar(a)
        if a["local"] not in self.j.clientela.averias:
            self.j.clientela.averias.append(a["local"])
        return tr("Se queda así hasta que lo arregles desde el menú del local. Mientras, da algo menos.")

    def opciones_lugar(self, l):
        """En el menú de un local tuyo con la avería sin arreglar (la que dejaste para otro día): que la arreglen."""
        st = self.j.clientela
        if getattr(l, "id", None) not in st.averias:
            return []
        p = self.p

        def arreglar():
            if l.id not in st.averias:
                p.app.son("menu_borde")
                return p.app.decir(tr("Ya está arreglado."), True)
            if p.pagar_sin_fiar(AJ.entero("averia_precio")):
                st.averias.remove(l.id)
                p.son("taller_golpe", cat="interfaz")
                p.app.decir(tr("Viene un técnico y lo deja como nuevo."), True)
        return [Opcion(tr("Arreglar la avería del local: {euros}").format(euros=euros(AJ.entero("averia_precio"))), arreglar,
                       ayuda=tr("Mientras no se arregle, el negocio vende algo menos."))]

    def _incendio(self, a, bomberos):
        self._quitar(a)
        self.p.pagar_sin_fiar(AJ.entero("bomberos_precio"))
        if a["local"] not in self.j.clientela.incendio:
            self.j.clientela.incendio.append(a["local"])
        return tr("Los bomberos lo apagan enseguida. Hoy apenas se vende, pero mañana se abre.")

    def _rival(self, a, publicidad):
        self._quitar(a)
        if publicidad and self.p.pagar_sin_fiar(AJ.entero("rival_publicidad")):
            return tr("Haces publicidad por el barrio y la clientela se queda contigo.")
        self.j.clientela.rival[a["local"]] = self.p.dia + AJ.entero("rival_dias")
        return tr("Unos días darás algo menos, hasta que la novedad pase.")

    def _caducar(self, ahora):
        p, st = self.p, self.j.clientela
        for a in [a for a in st.avisos if a["hasta"] <= ahora]:
            st.avisos.remove(a)
            l = p.lugares.get(a["local"])
            falta = 0
            que = {"averia": tr("la avería sigue ahí; se arregla desde el menú del local"), "incendio": tr("los daños son mayores"), "rival": tr("el rival se queda con parte de tu clientela"),
                   "inspector": tr("llega la multa por correo")}.get(a["tipo"], tr("se ha quedado como estaba"))
            if a["tipo"] == "averia" and a["local"] not in st.averias:
                st.averias.append(a["local"])
            elif a["tipo"] == "incendio" and a["local"] not in st.incendio:
                st.incendio.append(a["local"])
                falta = p.hon_cobrar_de_cuentas(AJ.entero("bomberos_precio"))      # sin dejar el banco en negativo: lo que falta, a deber (a_deber.py)
            elif a["tipo"] == "rival":
                st.rival[a["local"]] = p.dia + AJ.entero("rival_dias")
            elif a["tipo"] == "inspector":
                falta = p.hon_cobrar_de_cuentas(AJ.entero("inspector_multa"))
            p.decir(AJ.frase("frases_caduca", local=l.nombre if l else "", que=que) + a_deber.apuntar(p, falta))
            if a.get("uid"):
                p.sis.movil.resuelta(self.nombre, a["uid"], AJ.frase("frases_caduca", local=l.nombre if l else "", que=que))

    # ------------------------------------------------------------------ se oye
    def _sonar(self, dt):
        p, st = self.p, self.j.clientela
        l = getattr(p, "_local", None)
        if l is None or not any(l is x for x, _ in self.negocios()) or not self.abierto(l, int(p.reloj // 60) % 24):
            return
        st.t_sonido -= dt
        if st.t_sonido > 0:
            return
        hora = int(p.reloj // 60) % 24
        ritmo = max(0.3, self._demanda(l, hora) / max(0.1, AJ("clientes_dia") / 12.0))
        if p.sis.afluencia.realista():
            ritmo = min(ritmo, p.sis.afluencia.ritmo_max())
        st.t_sonido = random.uniform(0.5, 1.5) * AJ("sonido_cada") / ritmo
        nombre = random.choices(["campanilla_tienda", "escaner_caja", "murmullo", "caja", "cliente_contento", "cliente_enfadado"],
                                weights=p.sis.negocios_vivos.pesos_sonido(l, [30, 25, 20, 15, 10, 0]))[0]      # cómo va el negocio se oye (negocios_vivos.py)
        p.son(nombre, cat="ambiente", vol=0.35)

    # ------------------------------------------------------------------ cada día
    def _al_dia(self, dia):
        p, st = self.p, self.j.clientela
        partes = []
        if self.activa():
            for lid, d in st.hoy.items():
                l = p.lugares.get(lid)
                if l is not None and d.get("cerrado") is not None:
                    partes.append(AJ.frase("frases_parte_cerrado", local=l.nombre, hora=int(d["cerrado"])))
                if l is None or not d["c"]:
                    continue
                if p.sis.afluencia.realista():
                    partes.append(p.sis.afluencia.parte(l, d))      # con los que se fueron sin que los atendieran y los gastos
                    p.sis.afluencia.cobrar_gastos(l, d)
                    continue
                t = AJ.frase("frases_parte", local=l.nombre, c=d["c"], v=d["v"])
                if d["agot"]:
                    t += " " + AJ.frase("frases_parte_agotado", lista=", ".join(x.lower() for x in d["agot"]))
                if d["q"]:
                    t += " " + AJ.frase("frases_parte_quejas", q=d["q"])
                if d["e"]:
                    t += " " + AJ.frase("frases_parte_elogios", e=d["e"])
                partes.append(t)
        st.parte = partes
        if p.sis.afluencia.realista():
            p.sis.afluencia.pesos(st.hoy)                         # con cientos de clientes, cada queja pesa lo que pesaba
        p.sis.negocios_vivos.al_cerrar_dia(st.hoy)              # reseñas, inspecciones, críticos, la plantilla (negocios_vivos.py)
        st.hoy = {}
        st.incendio = []
        st.llamadas_hoy = 0
        st.rival = {k: v for k, v in st.rival.items() if int(v) >= dia}
        if partes:
            try:
                p.sis.avisos.agrupar(lambda: [p.decir(t) for t in partes])
            except (AttributeError, TypeError):
                for t in partes:
                    p.decir(t)

    # ------------------------------------------------------------------ el móvil
    def opciones_movil(self, Opcion_):
        p, st = self.p, self.j.clientela
        if not self.activa() or not (st.avisos or st.parte or st.repartos):
            return []
        ops = []
        if st.avisos:
            ops.append(Opcion_(lambda: tr("Avisos de tus negocios: {n}").format(n=len(st.avisos)), self.menu_avisos,
                               ayuda=tr("Lo que te ha pedido tu plantilla por teléfono y espera respuesta. Si no decides a tiempo, pasa lo que tenga que pasar.")))
        if st.parte or st.repartos:
            ops.append(Opcion_(tr("Cómo fue ayer en tus negocios"), lambda: p.app.decir(self.parte_txt(), True),
                               ayuda=tr("Clientes, ventas, lo que se acabó, las quejas y los elogios de cada negocio, y los repartos en camino.")))
        return ops

    def parte_txt(self):
        st = self.j.clientela
        t = " ".join(st.parte) or tr("Ayer no hubo clientes en tus negocios.")
        for r in st.repartos:
            l = self.p.lugares.get(r["local"])
            t += " " + tr("{empresa} lleva género a {local}: llega en {m} minutos.").format(empresa=r["empresa"], local=l.nombre if l else "", m=max(1, r["llega"] - _minuto(self.p)))
        return t

    def avisos_de(self, l):
        """Los avisos de tu plantilla que esperan respuesta en un negocio."""
        return [a for a in self.j.clientela.avisos if a["local"] == l.id]

    def menu_avisos(self, local=None):
        """Los avisos que esperan tu respuesta: todos, o los de un negocio (desde la llamada a su encargado)."""
        p = self.p
        app = p.app

        def abrir_aviso(a):
            def f():
                def hacer(fn):
                    def g():
                        app.cerrar(sub)
                        texto = fn()
                        app.cerrar(m)
                        if texto:
                            app.decir(texto, True)
                    return g
                sub = Menu(app, a["texto"], [Opcion(t, hacer(fn), ayuda=ay or None, callado=True) for t, ay, fn in self.opciones_aviso(a)] + [Opcion(tr("Volver"), lambda: app.cerrar(sub))])
                app.abrir(sub)
            return f
        ops = []
        for a in (self.avisos_de(local) if local is not None else list(self.j.clientela.avisos)):
            l = p.lugares.get(a["local"])
            ops.append(Opcion(tr("{local}: {texto}").format(local=l.nombre if l else "", texto=a["texto"]), abrir_aviso(a), ayuda=tr("Intro para decidir qué hacer.")))
        ops.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        m = Menu(app, tr("Avisos de tus negocios") if local is None else tr("Avisos de {local}").format(local=local.nombre), ops)
        app.abrir(m)


def opciones(lista_p, depende=None):
    """Las cuatro opciones, para Opciones, Vida, reputación y consecuencias."""
    return [
        lista_p("clientela_negocios", tr("La clientela de tus negocios"),
                {"viva": tr("viva"), "sencilla": tr("sencilla, sin sonidos"), "no": tr("no, como antes")},
                tr("Con viva, que es lo de serie, en tus negocios con mostrador entran clientes de la ciudad hora a hora, según la hora, el fin de semana, la lluvia, "
                   "tus precios, el horario y lo que piensan del negocio. Cada venta gasta género, también cuando atienden tu encargado o tus empleados; lo que se acaba "
                   "no se vende, y ese día el negocio da menos. Si estás dentro con el negocio abierto, se oye: la puerta, la caja, el murmullo. Cada mañana tienes el parte "
                   "de cada negocio. Con sencilla, igual pero sin los sonidos; con no, como antes: los estantes solo bajan cuando atiendes tú.")),
        lista_p("reparto_negocios", tr("El género que encargas"),
                {"repartidor": tr("lo trae un repartidor"), "al_momento": tr("llega al momento")},
                tr("Con lo trae un repartidor, que es lo de serie, el género que encargas para tus negocios llega en unas horas en la furgoneta de una empresa de reparto, "
                   "o en menos de una con el pedido urgente, que cuesta más; si estás allí, la oyes llegar. Con llega al momento, como antes."),
                depende=depende),
        lista_p("llamadas_plantilla", tr("Llamadas de tu plantilla"),
                {"todas": tr("todas"), "urgentes": tr("solo las urgentes"), "no": tr("ninguna")},
                tr("Tu encargado o tus empleados te llaman cuando pasa algo en un negocio: falta género, un ladrón pillado, un cliente que da guerra, un inspector, una "
                   "avería, alguien malo, un incendio, una banda que viene a por el local, un rival que abre cerca, o una buena noticia. Lo que piden se decide en el móvil, "
                   "en Avisos de tus negocios, antes de que pase el plazo. Llaman a horas razonables y pocas veces al día. Con solo las urgentes, el incendio, la banda, "
                   "el ladrón y el género que se acaba; con ninguna, no llaman."),
                depende=depende),
        lista_p("clientela_repone", tr("Cuando se acaba el género"),
                {"pregunta": tr("te llaman para preguntarte"), "solo": tr("tu encargado repone solo"), "nadie": tr("nadie repone")},
                tr("Con te llaman para preguntarte, que es lo de serie, quien lleva el negocio te llama cuando se acaba algo y tú decides si se pide. Con tu encargado repone "
                   "solo, lo pide sin preguntar con la caja del local o, si no llega, con tu dinero; solo te llama si no llega por ningún lado. "
                   "Con nadie repone, lo encargas tú cuando vas. Sin encargado ni empleados, nadie llama."),
                depende=depende),
    ]
