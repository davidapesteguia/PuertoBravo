"""Licitaciones y contratos grandes (opción «licitaciones»: normal, limpias, duras o no).

Con una empresa asentada (un negocio tuyo de cierto nivel, con buen nombre entre la clientela, y el aprecio de los
vecinos), de vez en cuando sale a concurso un contrato grande: el hospital, una flota, unas fiestas. Compiten contigo
varias empresas de la ciudad (empresas_rivales): unas juegan limpio, otras bajan precios, sobornan o presentan papeles
falsos. Tú eliges el precio (ajustado gana más fácil y deja menos margen) y cómo juegas: limpio, sobornando a quien decide
o consiguiendo las ofertas de los demás. Lo sucio da puntos, pero si te pillan te quedas sin la empresa: te precintan el
negocio, multa, antecedentes y unos meses sin poder presentarte. Con varios negocios asentados eliges cuál se presenta, y
puedes meter más de uno en el mismo concurso (hasta max_candidaturas): solo uno va por las buenas, los demás sobornando.
Cada soborno tiene su riesgo, y si pillan uno caen todos: pierdes los que sobornaron y el que fue limpio queda precintado
unos días (precinto_dias), sin dar dinero, con su multa. Un dato oído trabajando (charla_pasajeros.py) sirve para
denunciar la trampa de un rival o para afinar tu oferta. Si ganas, hay que hacer las entregas a tiempo, una al día, en el
negocio o mandando a tu plantilla: el plazo es estricto y romperlo cuesta una penalización.

El estado, en j.licitaciones (estado_vida_honrada.py). Los números y las frases, los concursos y las empresas, en
data/datos/vida_honrada.json (ajuste_licitaciones, licitaciones y empresas_rivales) y en el editor."""
import random

from . import vida_honrada as VH
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("ajuste_licitaciones", {
    "nivel_min": 2, "rep_min": 55, "prestigio_min": 30, "anuncio_pct": 20, "plazo_oferta": 3, "rivales": 3,
    "puntos_base": 35, "puntos_nivel": 8, "puntos_rep": 20, "puntos_prestigio": 10, "ajustado_puntos": 15, "alto_puntos": -15,
    "ajustado_margen": 85, "alto_margen": 120, "soborno_precio_pct": 10, "soborno_puntos": 30, "soborno_pillado_pct": 30,
    "espiar_precio_pct": 4, "espiar_puntos": 12, "espiar_pillado_pct": 15, "duras_mult": 1.6, "multa_pct": 50, "inhabilitado_dias": 60,
    "prestigio_pillado": 25, "denunciar_prestigio": 5, "rival_pillado_pct": 15, "pista_puntos": 8, "penal_pct": 20, "penal_rep": 15,
    "ganar_rep": 10, "ganar_prestigio": 4, "entrega_horas": 4, "entrega_plantilla_coste": 80, "aviso_dias": 1, "historial_max": 10,
    "max_candidaturas": 3, "precinto_dias": 15,
}, {
    "frases_anuncio": [tr("Sale a concurso {concurso}, para {cliente}: {euros}. Tienes hasta el día {dia} para presentar tu oferta, en el móvil, Vida honrada, Licitaciones.")],
    "frases_presentada": [tr("Presentas la oferta de {lugar} para {concurso}. El sobre queda sellado; se abre el día {dia}.")],
    "frases_ganas": [tr("¡{concurso} es tuyo! {lugar} se queda el contrato: {entregas} entregas en {plazo} días, por {euros}. El plazo es estricto.")],
    "frases_pierdes": [tr("{concurso} se lo lleva {rival}. {motivo}")],
    "frases_pillado": [tr("Ha saltado todo: se sabe lo que hiciste para {concurso}. Te precintan {lugar}, te quedas sin la empresa, te multan con {euros} y no podrás presentarte a nada en {dias} días.")],
    "frases_precinto": [tr("{lugar} se presentó por las buenas, pero va en el mismo saco: lo precintan {dias} días, sin abrir ni dar dinero hasta el día {dia}, y te multan con {euros}.")],
    "frases_rival_cae": [tr("Escándalo: a {rival} le han pillado haciendo trampas en {concurso}. Queda fuera.")],
    "frases_denuncias": [tr("Llevas lo que sabes a quien corresponde. Investigan a {rival} y queda fuera del concurso. Se habla bien de ti.")],
    "frases_afinas": [tr("Con lo que sabes afinas la oferta: esta vez los rivales juegan limpio, y tú sabes lo que se valora.")],
    "frases_entrega": [tr("Entrega {n} de {entregas} para {cliente}, hecha a tiempo.")],
    "frases_entrega_ya": [tr("Hoy ya has hecho una entrega. La siguiente, mañana.")],
    "frases_completado": [tr("Contrato cumplido: {cliente} queda contento con {lugar}. Cobras {euros} y la empresa gana nombre.")],
    "frases_plazo_aviso": [tr("Ojo: el contrato con {cliente} acaba mañana y te faltan {faltan} entregas.")],
    "frases_plazo_perdido": [tr("Se acaba el plazo con {cliente} y faltan entregas. Rompen el contrato: te cobran {euros} de penalización y {lugar} pierde nombre.")],
    "frases_sin_empresa": [tr("Para presentarte a un concurso hace falta una empresa asentada: un negocio de nivel {nivel} o más, con buen nombre entre la clientela, y que los vecinos te aprecien.")],
    "frases_inhabilitado": [tr("No puedes presentarte a ningún concurso hasta el día {dia}.")],
}, cero=("anuncio_pct", "soborno_pillado_pct", "espiar_pillado_pct", "rival_pillado_pct", "denunciar_prestigio", "pista_puntos", "penal_pct", "penal_rep",
         "ganar_rep", "ganar_prestigio", "entrega_plantilla_coste", "aviso_dias", "puntos_prestigio", "prestigio_pillado", "multa_pct", "inhabilitado_dias", "precinto_dias"),
   negativos=("alto_puntos", "ajustado_puntos"))

PRECIOS = ("ajustado", "normal", "alto")
JUEGOS = ("limpio", "soborno", "espiar")
TRAMPOSOS = ("soborno", "trampa")


def nivel(p):
    return VH.nivel(p, "licitaciones")


@registrar
class Licitaciones(Subsistema):
    nombre = "licitaciones"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    @property
    def st(self):
        return self.j.licitaciones

    def activo(self):
        return nivel(self.p) != "no"

    # ------------------------------------------------------------------ la empresa
    def empresas(self):
        """Tus negocios asentados, el mejor primero. Uno precintado no cuenta."""
        p = self.p
        ok = [l for l in p.negocios_tuyos() if int(p.hon_emp(l)["nivel"]) >= AJ("nivel_min") and float(p.hon_emp(l)["rep"]) >= AJ("rep_min") and not self.precintado(l)]
        return sorted(ok, key=lambda l: (-int(p.hon_emp(l)["nivel"]), -float(p.hon_emp(l)["rep"])))

    def precintado(self, l):
        """El día hasta el que está precintado un negocio tuyo, o 0 si no lo está: ese tiempo no abre ni da dinero (honrado.py)."""
        fin = int(self.st.precintos.get(l.id, -1)) if isinstance(self.st.precintos, dict) else -1
        return fin if fin >= self.p.dia else 0

    def ofertas(self, a=None):
        """Las candidaturas presentadas al concurso abierto. Una partida de antes guardaba una sola, en «oferta»."""
        a = (self.st.abierta if a is None else a) or {}
        return list(a.get("ofertas") or ([a["oferta"]] if a.get("oferta") else []))

    def libres(self):
        """Tus negocios asentados que aún no se han presentado al concurso abierto."""
        dentro = {o.get("lid") for o in self.ofertas()}
        return [l for l in self.empresas() if l.id not in dentro]

    def puede_limpia(self):
        """Solo una candidatura va por las buenas (limpia o con las ofertas rivales); las demás, sobornando."""
        return all(o.get("juego") == "soborno" for o in self.ofertas())

    def puede_otra(self):
        return bool(self.concurso() and not self.motivo() and len(self.ofertas()) < max(1, AJ.entero("max_candidaturas")) and self.libres())

    def motivo(self):
        p = self.p
        if self.st.inhabilitado >= p.dia:
            return AJ.frase("frases_inhabilitado", dia=self.st.inhabilitado + 1)
        if not self.empresas() or p.j.ciudadania < AJ("prestigio_min"):
            return AJ.frase("frases_sin_empresa", nivel=AJ.entero("nivel_min"))
        return ""

    def concurso(self):
        return VH.ficha("concursos", (self.st.abierta or {}).get("id"))

    def _apuntar(self, texto):
        self.st.historial = (self.st.historial + [texto])[-AJ.entero("historial_max"):]

    def _rival(self, r):
        return VH.ficha("rivales", r.get("id")) or {"nombre": r.get("id", "?"), "motivo": ""}

    # ------------------------------------------------------------------ el concurso
    def anunciar(self, rng=random):
        p = self.p
        mejor = max((int(p.hon_emp(l)["nivel"]) for l in self.empresas()), default=0)
        ops = [c for c in VH.tabla("concursos") if VH.num(c, "nivel_min", 1) <= mejor]
        rivales = VH.tabla("rivales")
        if not ops:
            return None
        c = rng.choice(ops)
        trampa_pct = {"limpias": 0.0, "duras": 60.0 * AJ("duras_mult")}.get(nivel(p), 60.0)
        elegidos = rng.sample(rivales, min(AJ.entero("rivales"), len(rivales)))
        self.st.abierta = {"id": c["id"], "cierre": p.dia + AJ.entero("plazo_oferta"), "ofertas": [], "denunciado": "", "pista": False,
                           "rivales": [{"id": r["id"], "trampa": r.get("estilo") in TRAMPOSOS and rng.random() * 100 < trampa_pct} for r in elegidos]}
        p.son("notificacion", cat="interfaz")
        texto = AJ.frase("frases_anuncio", concurso=c.get("nombre", ""), cliente=c.get("cliente", ""), euros=euros(int(VH.num(c, "valor"))), dia=self.st.abierta["cierre"])
        self._apuntar(texto)
        p.decir(texto)
        return c

    def coste(self, juego):
        c = self.concurso() or {}
        pct = {"soborno": AJ("soborno_precio_pct"), "espiar": AJ("espiar_precio_pct")}.get(juego, 0.0)
        return int(VH.num(c, "valor") * pct / 100.0)

    def presentar(self, l, precio, juego):
        p, a = self.p, self.st.abierta
        c = self.concurso()
        if not c or precio not in PRECIOS or juego not in JUEGOS:
            return None
        motivo = self.motivo()
        if motivo:
            p.app.son("error")
            return p.app.decir(motivo, True)
        if not self.puede_otra() or l not in self.libres() or (juego != "soborno" and not self.puede_limpia()):
            p.app.son("error")
            return None
        coste = self.coste(juego)
        if coste and not p.pagar(coste):
            return None
        oferta = {"lid": l.id, "precio": precio, "juego": juego}
        a["ofertas"] = self.ofertas() + [oferta]
        a.pop("oferta", None)
        p.son("sello_documentos", cat="interfaz")
        texto = AJ.frase("frases_presentada", lugar=l.nombre, concurso=c.get("nombre", ""), dia=a["cierre"])
        self._apuntar(texto)
        p.app.decir(texto, True)
        return oferta

    def usar_pista(self, ident):
        """Lo que oíste trabajando: si un rival hace trampas, lo denuncias y queda fuera; si no, afinas tu oferta."""
        p, a = self.p, self.st.abierta
        if not a or not p.sis.charla_pasajeros.gastar(ident):
            return None
        tramposo = next((r for r in a["rivales"] if r.get("trampa") and r["id"] != a.get("denunciado")), None)
        if tramposo:
            a["denunciado"] = tramposo["id"]
            p.cambiar_ciudadania(AJ("denunciar_prestigio"))
            texto = AJ.frase("frases_denuncias", rival=self._rival(tramposo)["nombre"])
        else:
            a["pista"] = True
            texto = AJ.frase("frases_afinas")
        p.son("mision_ok", cat="interfaz")
        self._apuntar(texto)
        p.app.decir(texto, True)
        return texto

    def puntos(self, l, oferta, rng=random):
        p = self.p
        e = p.hon_emp(l)
        pts = (AJ("puntos_base") + int(e["nivel"]) * AJ("puntos_nivel") + float(e["rep"]) / 100.0 * AJ("puntos_rep")
               + p.j.ciudadania / 100.0 * AJ("puntos_prestigio") + rng.uniform(-8, 8))
        pts += {"ajustado": AJ("ajustado_puntos"), "alto": AJ("alto_puntos")}.get(oferta.get("precio"), 0.0)
        pts += {"soborno": AJ("soborno_puntos"), "espiar": AJ("espiar_puntos")}.get(oferta.get("juego"), 0.0)
        if self.st.abierta.get("pista"):
            pts += AJ("pista_puntos")
        return pts + p.sis.estilos.suma("licitacion_puntos") + p.sis.estilos.amano((self.concurso() or {}).get("id"))      # tu estilo, y lo pagado por debajo de la mesa (estilos.py)

    def resolver(self, rng=random):
        p = self.p
        a, c = self.st.abierta, self.concurso()
        self.st.abierta = {}
        if not c:
            return None
        nombre = c.get("nombre", "")
        rivales = []
        for r in a.get("rivales", []):
            rv = self._rival(r)
            pts = rng.uniform(VH.num(rv, "fuerza_min", 40), VH.num(rv, "fuerza_max", 70)) + (10 if rv.get("estilo") == "precios" else 0)
            if r.get("trampa"):
                if r["id"] == a.get("denunciado"):
                    continue
                if rng.random() * 100 < AJ("rival_pillado_pct"):
                    texto = AJ.frase("frases_rival_cae", rival=rv["nombre"], concurso=nombre)
                    self._apuntar(texto)
                    p.decir(texto)
                    continue
                pts += AJ("soborno_puntos")
            rivales.append((pts, rv))
        mias = [(p.lugares.get(o.get("lid")), o) for o in self.ofertas(a)]
        mias = [(l, o) for l, o in mias if l is not None and l.id in self.j.propiedades]
        if not mias:
            return None
        mult = AJ("duras_mult") if nivel(p) == "duras" else 1.0
        for l, o in mias:                                        # cada candidatura sucia, su tirada; si cae una, caen todas
            if o.get("juego") != "limpio" and rng.random() * 100 < AJ("soborno_pillado_pct" if o["juego"] == "soborno" else "espiar_pillado_pct") * mult:
                return self.pillado(mias, c)
        mio, l, of = max(((self.puntos(l, o, rng), l, o) for l, o in mias), key=lambda x: x[0])
        mejor = max(rivales, key=lambda x: x[0], default=None)
        if mejor is not None and mejor[0] >= mio:
            self.st.perdidas += 1
            texto = AJ.frase("frases_pierdes", concurso=nombre, rival=mejor[1]["nombre"], motivo=mejor[1].get("motivo", ""))
            p.son("error", cat="interfaz")
        else:
            margen = {"ajustado": AJ("ajustado_margen"), "alto": AJ("alto_margen")}.get(of["precio"], 100.0) / 100.0
            valor = int(VH.num(c, "valor") * margen)
            self.st.contrato = {"id": c["id"], "lid": l.id, "hechas": 0, "entregas": int(VH.num(c, "entregas", 1)), "fin": p.dia + int(VH.num(c, "plazo_dias", 5)),
                                "valor": valor, "ultima": -1}
            texto = AJ.frase("frases_ganas", concurso=nombre, lugar=l.nombre, entregas=self.st.contrato["entregas"], plazo=int(VH.num(c, "plazo_dias", 5)), euros=euros(valor))
            p.son("aplausos", cat="interfaz")
        self._apuntar(texto)
        p.decir(texto)
        return texto

    def _multar(self, multa):
        j = self.j
        de_mano = min(j.dinero, multa)
        j.dinero -= de_mano
        j.banco = max(0, j.banco - (multa - de_mano))

    def pillado(self, mias, c):
        """Te pillan jugando sucio: cada candidatura paga su multa, pierdes los negocios que hicieron trampa y el que fue
        por las buenas queda precintado unos días."""
        p, j = self.p, self.j
        multa = int(VH.num(c, "valor") * AJ("multa_pct") / 100.0)
        sucios = [l for l, o in mias if o.get("juego") != "limpio"]
        limpios = [l for l, o in mias if o.get("juego") == "limpio"]
        for l in sucios:
            self._multar(multa)
            if l.id in j.propiedades:
                j.propiedades.remove(l.id)
            j.empresa.pop(l.id, None)
        self.st.inhabilitado = p.dia + AJ.entero("inhabilitado_dias")
        self.st.contrato = {}
        p.cambiar_ciudadania(-AJ("prestigio_pillado"))
        p.son("multa", cat="interfaz")
        nombres = [l.nombre for l in sucios]
        lugar = tr(" y ").join([", ".join(nombres[:-1]), nombres[-1]]) if len(nombres) > 1 else nombres[0]
        textos = [AJ.frase("frases_pillado", concurso=c.get("nombre", ""), lugar=lugar, euros=euros(multa * len(sucios)), dias=AJ.entero("inhabilitado_dias"))]
        dias = AJ.entero("precinto_dias")
        for l in limpios:
            self._multar(multa)
            if dias > 0:
                self.st.precintos = {k: v for k, v in dict(self.st.precintos or {}).items() if int(v) >= p.dia}
                self.st.precintos[l.id] = p.dia + dias - 1
                textos.append(AJ.frase("frases_precinto", lugar=l.nombre, dias=dias, dia=p.dia + dias, euros=euros(multa)))
        texto = " ".join(textos)
        self._apuntar(texto)
        p.decir(texto)
        p.hon_antecedente(3, tr("amañar un concurso público"))
        return texto

    # ------------------------------------------------------------------ el contrato
    def entregar(self, plantilla=False):
        p, ct = self.p, self.st.contrato
        c = VH.ficha("concursos", ct.get("id")) if ct else None
        l = p.lugares.get(ct.get("lid")) if ct else None
        if not c or l is None:
            return None
        if ct.get("ultima") == p.dia:
            p.app.son("menu_borde")
            return p.app.decir(AJ.frase("frases_entrega_ya"), True)
        if plantilla:
            if not p.pagar(AJ.entero("entrega_plantilla_coste")):
                return None
        else:
            p.pasar_horas(AJ.entero("entrega_horas"))
            if not self.st.contrato:                             # el plazo se ha acabado mientras tanto
                return None
        ct["hechas"] += 1
        ct["ultima"] = p.dia
        p.son("carga_cajas", cat="interfaz")
        texto = AJ.frase("frases_entrega", n=ct["hechas"], entregas=ct["entregas"], cliente=c.get("cliente", ""))
        if ct["hechas"] >= ct["entregas"]:
            e = p.hon_emp(l)
            e["rep"] = min(100.0, float(e["rep"]) + AJ("ganar_rep"))
            p.cambiar_ciudadania(AJ("ganar_prestigio"))
            self.st.ganadas += 1
            self.st.contrato = {}
            p.dar_dinero(ct["valor"])
            texto += " " + AJ.frase("frases_completado", cliente=c.get("cliente", ""), lugar=l.nombre, euros=euros(ct["valor"]))
        self._apuntar(texto)
        p.app.decir(texto, True)
        return texto

    def _al_dia(self, dia, rng=random):
        p, st = self.p, self.st
        if not self.activo():
            return
        ct = st.contrato
        if ct:
            c = VH.ficha("concursos", ct.get("id")) or {}
            l = p.lugares.get(ct.get("lid"))
            faltan = int(ct["entregas"]) - int(ct["hechas"])
            if dia > int(ct["fin"]):
                multa = int(ct["valor"] * AJ("penal_pct") / 100.0)
                p.j.dinero = max(0, p.j.dinero - multa)
                if l is not None and l.id in p.j.empresa:
                    e = p.hon_emp(l)
                    e["rep"] = max(0.0, float(e["rep"]) - AJ("penal_rep") * p.sis.estilos.factor("plazo_penal"))
                st.contrato = {}
                st.perdidas += 1
                p.son("multa", cat="interfaz")
                texto = AJ.frase("frases_plazo_perdido", cliente=c.get("cliente", ""), euros=euros(multa), lugar=l.nombre if l is not None else "")
                self._apuntar(texto)
                p.decir(texto)
            elif faltan > 0 and int(ct["fin"]) - dia == AJ.entero("aviso_dias"):
                p.son("reloj", cat="interfaz")
                p.decir(AJ.frase("frases_plazo_aviso", cliente=c.get("cliente", ""), faltan=faltan))
        if st.abierta and dia >= int(st.abierta.get("cierre", dia)):
            self.resolver(rng)
        elif not st.abierta and not st.contrato and not self.motivo() and rng.random() * 100 < AJ("anuncio_pct"):
            self.anunciar(rng)

    # ------------------------------------------------------------------ los menús
    def estado_txt(self):
        p, st = self.p, self.st
        c = self.concurso()
        if c:
            mias = [p.lugares.get(o.get("lid")) for o in self.ofertas()]
            rivales = ", ".join(self._rival(r)["nombre"] for r in st.abierta.get("rivales", []))
            t = tr("A concurso: {c}, para {cl}, por {e}. Se abre el día {d}. Compiten: {r}.").format(
                c=c.get("nombre", ""), cl=c.get("cliente", ""), e=euros(int(VH.num(c, "valor"))), d=st.abierta.get("cierre"), r=rivales)
            if not mias:
                return t + " " + tr("Aún no has presentado oferta.")
            return t + " " + tr("Te presentas con: {l}.").format(l=", ".join(l.nombre for l in mias if l is not None))
        if st.contrato:
            ct = st.contrato
            cc = VH.ficha("concursos", ct.get("id")) or {}
            return tr("Contrato con {cl}: {h} de {n} entregas, hasta el día {f}.").format(cl=cc.get("cliente", ""), h=ct["hechas"], n=ct["entregas"], f=ct["fin"])
        return self.motivo() or tr("Ahora no hay ningún concurso abierto. Salen de vez en cuando; te avisan.")

    _AYUDA_PRECIO = {"ajustado": tr("Ganas más fácil, pero cobras menos por el contrato."), "normal": tr("Lo de siempre."),
                     "alto": tr("Cuesta más ganar, pero si ganas cobras más.")}

    def menu_oferta(self, refrescar):
        """Con qué negocio (si hay más de uno libre), el precio y cómo juegas. Si ya hay una candidatura por las buenas, la
        siguiente solo puede ir sobornando."""
        p, app = self.p, self.p.app
        libres = self.libres()
        if not libres or not self.puede_otra():
            return app.decir(self.motivo() or tr("No puedes presentar más candidaturas a este concurso."), True)
        abiertos = []

        def cerrar_todo():
            for m in reversed(abiertos):
                app.cerrar(m)

        def juego(l, precio):
            def abrir():
                def hacer(j_):
                    def f():
                        cerrar_todo()
                        self.presentar(l, precio, j_)
                        refrescar()
                    return f
                ops = []
                if self.puede_limpia():
                    ops.append(Opcion(tr("Jugar limpio"), hacer("limpio"), callado=True, ayuda=tr("Tu oferta y tu nombre, nada más. Sin riesgo.")))
                ops.append(Opcion(tr("Sobornar a quien decide: {e}").format(e=euros(self.coste("soborno"))), hacer("soborno"), callado=True,
                                  ayuda=tr("Muchos puntos más, pero si te pillan te quedas sin la empresa: te precintan el negocio, multa, antecedentes y meses sin concursos.")))
                if self.puede_limpia():
                    ops.append(Opcion(tr("Conseguir las ofertas de los rivales: {e}").format(e=euros(self.coste("espiar"))), hacer("espiar"), callado=True,
                                      ayuda=tr("Algunos puntos más y algo menos de riesgo que el soborno, pero si te pillan pasa lo mismo: pierdes la empresa.")))
                ops.append(Opcion(tr("Volver"), lambda: (app.cerrar(m2), abiertos.remove(m2)), ayuda=tr("Elegir otro precio.")))
                m2 = Menu(app, tr("Cómo juegas"), ops)
                abiertos.append(m2)
                app.abrir(m2)
            return abrir

        def precio(l):
            def abrir():
                ops = [Opcion({"ajustado": tr("Precio ajustado"), "normal": tr("Precio normal"), "alto": tr("Precio alto")}[x], juego(l, x), ayuda=self._AYUDA_PRECIO[x]) for x in PRECIOS]
                ops.append(Opcion(tr("Volver"), lambda: (app.cerrar(m1), abiertos.remove(m1)), ayuda=tr("Sin presentar nada.")))
                m1 = Menu(app, tr("Oferta de {l}: el precio").format(l=l.nombre), ops)
                abiertos.append(m1)
                app.abrir(m1)
            return abrir
        if len(libres) == 1:
            return precio(libres[0])()
        ops = [Opcion(tr("{l}: {n}, nombre {r} de 100").format(l=l.nombre, n=p.hon_nivel_txt(int(p.hon_emp(l)["nivel"])), r=int(float(p.hon_emp(l)["rep"]))), precio(l),
                      ayuda=tr("Cuanto más nivel y mejor nombre tenga el negocio, más puntos tiene su oferta.")) for l in libres]
        ops.append(Opcion(tr("Volver"), lambda: (app.cerrar(m0), abiertos.remove(m0)), ayuda=tr("Sin presentar nada.")))
        m0 = Menu(app, tr("Con qué negocio te presentas"), ops)
        abiertos.append(m0)
        app.abrir(m0)

    def opciones_concurso(self, refrescar, en_lugar=None):
        p, st = self.p, self.st
        out = [Opcion(self.estado_txt, ayuda=tr("Cómo va lo de tu empresa con los concursos."))]
        if self.puede_otra():
            n, tope = len(self.ofertas()), max(1, AJ.entero("max_candidaturas"))
            if not n:
                out.append(Opcion(tr("Presentar la oferta"), lambda: self.menu_oferta(refrescar),
                                  ayuda=tr("Eliges con qué negocio te presentas, el precio y cómo juegas.")))
            else:
                out.append(Opcion(tr("Presentar otro negocio: candidatura {n} de {t}").format(n=n + 1, t=tope), lambda: self.menu_oferta(refrescar),
                                  ayuda=tr("Solo una candidatura puede ir por las buenas; las demás, sobornando. Cada soborno puede salir mal, y si pillan uno caen todos: pierdes los que sobornaron y el otro queda precintado unos días.")))
        if self.concurso():
            for pista in p.sis.charla_pasajeros.pistas("licitacion"):
                out.append(Opcion(tr("Usar lo que oíste: {r}").format(r=pista.get("resumen", "")), (lambda i=pista["id"]: (self.usar_pista(i), refrescar())), callado=True,
                                  ayuda=tr("Si algún rival hace trampas, lo denuncias y queda fuera; si no, afinas tu oferta.")))
        ct = st.contrato
        if ct:
            if en_lugar is not None and en_lugar.id == ct.get("lid"):
                out.append(Opcion(tr("Hacer tú la entrega de hoy: {h} horas").format(h=AJ.entero("entrega_horas")), lambda: (self.entregar(), refrescar()), callado=True,
                                  ayuda=tr("Una entrega al día. El plazo es estricto: si se acaba sin hacerlas todas, penalización.")))
            l = p.lugares.get(ct.get("lid"))
            if l is not None and p.sis.negocios.plantilla(l):
                out.append(Opcion(tr("Mandar a tu plantilla a hacer la entrega de hoy: {e}").format(e=euros(AJ.entero("entrega_plantilla_coste"))), lambda: (self.entregar(True), refrescar()),
                                  callado=True, ayuda=tr("La hace tu gente y tú no pierdes las horas. Una entrega al día.")))
        out += [Opcion(t, ayuda=tr("Lo último que ha pasado con los concursos.")) for t in reversed(st.historial[-4:])]
        out.append(Opcion(lambda: tr("Concursos ganados: {g}. Perdidos: {p}").format(g=st.ganadas, p=st.perdidas), ayuda=tr("Tu historial con los concursos.")))
        return out

    def menu(self, en_lugar=None):
        app = self.p.app

        def ops():
            return self.opciones_concurso(lambda: m.refrescar(False), en_lugar) + [Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás."))]
        m = Menu(app, tr("Licitaciones y contratos grandes"), ops)
        app.abrir(m)

    def opciones_lugar(self, l):
        p, st = self.p, self.st
        if not self.activo() or l.tipo != "negocio" or l.id not in p.j.propiedades:
            return []
        if self.precintado(l):
            return [Opcion(tr("Precintado hasta el día {d}: no abre ni da dinero").format(d=self.precintado(l) + 1),
                           ayuda=tr("Lo precintaron cuando te pillaron amañando un concurso con otro negocio tuyo."))]
        if not (st.contrato.get("lid") == l.id or (self.concurso() and l in self.empresas())):
            return []
        return [Opcion(lambda: tr("Licitaciones: ") + self.estado_txt(), lambda: self.menu(l), ayuda=tr("El concurso abierto, tu oferta y las entregas del contrato que hace este negocio."))]

    def hay_movil(self):
        return self.activo() and bool(self.empresas() or self.st.abierta or self.st.contrato or self.st.historial)

    def opciones_movil(self):
        if not self.hay_movil():
            return []
        return [Opcion(lambda: tr("Licitaciones: ") + self.estado_txt(), self.menu,
                       ayuda=tr("Los concursos grandes de tu empresa: presentar la oferta, usar lo que sabes y hacer las entregas del contrato."))]
