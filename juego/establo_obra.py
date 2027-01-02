"""El establo en una casa de ciudad y las mejoras de cualquier establo (opción «establo_ciudad»; solo sin conexión).

Sin comprar terreno: detrás de la casa se levanta un cobertizo de ladrillo, cemento y tejas. Hay dos maneras:

- Con tus manos: pagas los materiales y trabajas unas jornadas, una al día.
- Con una cuadrilla, de tres calidades: cada una con su precio y sus días. Cuanto mejor, menos se resienten las vacas un
  mal día, y la mejor deja puestos el bebedero y las ventanas.

Acabada la obra, es un establo como los demás (establo_casa.py). Las mejoras valen para todos: el bebedero, la ordeñadora,
las ventanas y el pasto. En una casa con terreno el establo se construye como siempre, en el momento.

Con «fácil», la cuadrilla acaba al momento y a mano basta una jornada. Con «no», la obra a medias espera y el establo que ya
tuvieras sigue igual. Los números y las frases, en tiendas_casa.json (establo_obra) y en el editor. La obra se guarda en
j.establo_casa.obras, y la calidad y las mejoras, en el propio establo (estado_tiendas_casa.py)."""
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

MODOS = ("no", "facil", "normal")
CALIDADES = ("sencillo", "bueno", "mejor")
MEJORAS = ("bebedero", "ordenadora", "ventanas", "pasto")
AJ = Ajustes("establo_obra", {
    "manos_precio": 1600, "manos_jornadas": 4, "manos_horas": 4,
    "sencillo_precio": 2800, "sencillo_dias": 3, "bueno_precio": 3800, "bueno_dias": 4, "mejor_precio": 5500, "mejor_dias": 5,
    "sencillo_descuido": 100, "bueno_descuido": 75, "mejor_descuido": 50, "dejar_pct": 40,
    "bebedero_precio": 150, "bebedero_mejora": 3, "ordenadora_precio": 600, "ordenadora_horas": 0.1, "ordenadora_leche": 1,
    "ventanas_precio": 200, "ventanas_descuido": 5, "pasto_precio": 180, "pasto_bocas": 1,
}, {
    "casas_sin_sitio": ["atico"],
    "sonidos_manos": ["ladrillo_paleta"], "sonidos_cuadrilla": ["lugar_obra"], "sonidos_acabado": ["martillo"],
    "sonidos_bebedero": ["agua_limpia"], "sonidos_ordenadora": ["ordenar_vaca"], "sonidos_ventanas": ["martillo"], "sonidos_pasto": ["paso_hierba0"],
    "frases_manos": [tr("Descargan detrás de tu casa los ladrillos, los sacos de cemento y las tejas. Te esperan unas jornadas de trabajo: {n}.")],
    "frases_cuadrilla": [tr("La cuadrilla marca el suelo detrás de la casa y empieza con los cimientos. Días de obra: {n}.")],
    "frases_jornada": [tr("Mezclas cemento y subes una hilada de ladrillos tras otra. Jornadas que quedan: {n}.")],
    "frases_acabado": [tr("Colocas la última teja y das un paso atrás. El establo está en pie. Ya puedes traer animales.")],
    "frases_cuadrilla_acaba": [tr("La cuadrilla ha terminado el establo de {casa}. Ya puedes traer animales.")],
    "frases_dejar": [tr("Dejas la obra y devuelves el material que queda. Te dan {euros}.")],
    "frases_bebedero": [tr("Pones un bebedero que se llena solo. Las vacas beben agua limpia siempre que quieren.")],
    "frases_ordenadora": [tr("Instalas la ordeñadora, con su motor y sus tubos. Ordeñar es ahora cosa de minutos.")],
    "frases_ventanas": [tr("Abres ventanas en las paredes y entra aire fresco. Se respira mucho mejor.")],
    "frases_pasto": [tr("Siembras hierba junto al establo. Cada día da de comer a los animales.")],
}, cero=("manos_precio", "manos_horas", "sencillo_precio", "bueno_precio", "mejor_precio", "sencillo_descuido", "bueno_descuido", "mejor_descuido", "dejar_pct",
         "bebedero_precio", "bebedero_mejora", "ordenadora_precio", "ordenadora_horas", "ordenadora_leche", "ventanas_precio", "ventanas_descuido",
         "pasto_precio", "pasto_bocas"))


def nombre_calidad(k):
    return {"sencillo": tr("establo sencillo"), "bueno": tr("establo bueno"), "mejor": tr("el mejor establo")}.get(k, tr("establo sencillo"))


@registrar
class EstabloObra(Subsistema):
    nombre = "establo_obra"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    # ------------------------------------------------------------------ el estado
    def modo(self):
        v = self.p.cfg["establo_ciudad"]
        return v if v in MODOS and self.p.sis.establo_casa.activa() else "no"

    def activa(self):
        return self.modo() != "no"

    def obra(self, l):
        return self.j.establo_casa.obras.get(l.id)

    def se_puede(self, l):
        """¿Cabe aquí un establo de ciudad? En las casas con terreno se construye como siempre."""
        return self.activa() and l.id not in AJ.lista("casas_sin_sitio") and not self.p.sis.establo_casa.con_terreno(l)

    # ------------------------------------------------------------------ la obra
    def empezar(self, l, como):
        """como: «manos» o una de las calidades de la cuadrilla."""
        es, manos = self.p.sis.establo_casa, como == "manos"
        n = AJ.entero(como + "_precio")
        if es.establo(l) is not None or self.obra(l) or not self.se_puede(l) or (n and not self.p.pagar(n)):
            return
        quedan = 1 if self.modo() == "facil" else AJ.entero("manos_jornadas" if manos else como + "_dias")
        self.j.establo_casa.obras[l.id] = {"como": como, "costo": n, "quedan": quedan, "ultimo": -1}
        if not manos and self.modo() == "facil":
            return self._acabar(l)
        es._decir(AJ.frase("frases_manos" if manos else "frases_cuadrilla", n=quedan), AJ.sonido("sonidos_manos" if manos else "sonidos_cuadrilla"))

    def trabajar(self, l):
        o, es = self.obra(l), self.p.sis.establo_casa
        if int(o.get("ultimo", -1)) == int(self.p.dia):
            return es._error(tr("Por hoy ya has hecho bastante. Mañana sigues."))
        o["ultimo"] = int(self.p.dia)
        o["quedan"] = int(o.get("quedan", 1)) - 1
        queda = o["quedan"]
        if queda <= 0:
            self._acabar(l)
        else:
            es._decir(AJ.frase("frases_jornada", n=queda), AJ.sonido("sonidos_manos"))
        self.p.pasar_horas(AJ("manos_horas"))

    def _acabar(self, l):
        o, es = self.j.establo_casa.obras.pop(l.id), self.p.sis.establo_casa
        manos = o.get("como") == "manos"
        calidad = o.get("como") if o.get("como") in CALIDADES else "bueno"
        self.j.establo_casa.casas[l.id] = {"vacas": 0, "leche": 0.0, "comida": 0, "cuidado": 100.0, "costo": int(o.get("costo", 0) or 0), "calidad": calidad,
                                           "mejoras": ["bebedero", "ventanas"] if calidad == "mejor" else []}
        es._decir(AJ.frase("frases_acabado") if manos else AJ.frase("frases_cuadrilla_acaba", casa=self.p.nombre_lugar(l)), AJ.sonido("sonidos_acabado"))

    def valor_obra(self, l):
        return int(int((self.obra(l) or {}).get("costo", 0) or 0) * AJ("dejar_pct") / 100.0)

    def dejar(self, l):
        n = self.valor_obra(l)
        self.j.establo_casa.obras.pop(l.id, None)
        if n > 0:
            self.p.dar_dinero(n)
        self.p.sis.establo_casa._decir(AJ.frase("frases_dejar", euros=euros(n)), AJ.sonido("sonidos_acabado"))

    def _al_dia(self, dia=None):
        obras = self.j.establo_casa.obras
        for cid in list(obras):
            l, o = self.p.lug(cid), obras[cid]
            if cid not in self.j.propiedades or cid in self.j.establo_casa.casas:
                obras.pop(cid)                                   # la casa ya no es tuya, o ya tiene establo
            elif l is not None and o.get("como") != "manos" and self.activa() and not self.p.alquilada(cid):
                o["quedan"] = int(o.get("quedan", 1)) - 1
                if o["quedan"] <= 0:
                    self._acabar(l)

    # ------------------------------------------------------------------ las mejoras, y lo que cambian
    def tiene(self, l, k):
        return k in ((self.p.sis.establo_casa.establo(l) or {}).get("mejoras") or ())

    def mejorar(self, l, k):
        es = self.p.sis.establo_casa
        n = AJ.entero(k + "_precio")
        if es.establo(l) is None or self.tiene(l, k) or (n and not self.p.pagar(n)):
            return
        e = es.establo(l)
        e["mejoras"] = list(e.get("mejoras") or []) + [k]
        e["costo"] = int(e.get("costo", 0) or 0) + n
        es._decir(AJ.frase("frases_" + k), AJ.sonido("sonidos_" + k))

    def horas_ordenar(self, l, serie):
        return min(serie, AJ("ordenadora_horas")) if self.tiene(l, "ordenadora") else serie

    def leche_de_mas(self, l):
        return AJ("ordenadora_leche") if self.tiene(l, "ordenadora") else 0

    def bocas_del_pasto(self, l):
        return AJ.entero("pasto_bocas") if self.tiene(l, "pasto") else 0

    def mejora_de_mas(self, l):
        return AJ("bebedero_mejora") if self.tiene(l, "bebedero") else 0

    def descuido(self, l, serie):
        """Lo que se resienten las vacas un mal día, según la calidad del establo y las ventanas."""
        calidad = (self.p.sis.establo_casa.establo(l) or {}).get("calidad")
        pct = AJ(calidad + "_descuido") if calidad in CALIDADES else 100
        return max(0.0, serie * pct / 100.0 - (AJ("ventanas_descuido") if self.tiene(l, "ventanas") else 0))

    # ------------------------------------------------------------------ los menús
    def opciones_casa(self, l):
        """En el menú de una casa tuya sin establo."""
        if self.obra(l) and self.activa():
            return [Opcion(lambda: self._estado_txt(l), lambda: self.menu_obra(l), ayuda=tr("Trabajar en la obra, si la haces tú, o dejarla."))]
        if not self.se_puede(l):
            return []
        return [Opcion(tr("Construir un establo detrás de la casa: desde {e}").format(e=euros(min(AJ.entero(k + "_precio") for k in ("manos",) + CALIDADES))), lambda: self.menu_empezar(l),
                       ayuda=tr("De ladrillo, cemento y tejas, sin comprar terreno. Lo haces tú o lo encargas a una cuadrilla. Caben las vacas y los caballos de cualquier establo."))]

    def _estado_txt(self, l):
        o = self.obra(l)
        if o is None:
            return tr("La obra del establo ha terminado")
        return (tr("El establo, en obras: jornadas tuyas que quedan, {n}") if o.get("como") == "manos" else tr("El establo, en obras: días que quedan, {n}")).format(n=o.get("quedan", 1))

    def menu_empezar(self, l):
        app = self.p.app

        def hacer(como):
            def f():
                self.empezar(l, como)
                if self.obra(l) or self.p.sis.establo_casa.establo(l) is not None:
                    app.cerrar(m)
            return f
        ops = [Opcion(tr("Con tus manos: {e} de materiales y {n} jornadas").format(e=euros(AJ.entero("manos_precio")), n=1 if self.modo() == "facil" else AJ.entero("manos_jornadas")), hacer("manos"), callado=True,
                      ayuda=tr("Una jornada al día, de {h} horas. Queda un establo bueno.").format(h=int(AJ("manos_horas"))))]
        ayudas = {"sencillo": tr("Cumple y poco más: las vacas se resienten lo normal si pasas un mal día."),
                  "bueno": tr("Paredes gruesas y buen tejado: las vacas se resienten menos si pasas un mal día."),
                  "mejor": tr("Lo mejor que hacen: las vacas casi no notan un mal día, y trae puestos el bebedero y las ventanas.")}
        for k in CALIDADES:
            texto = tr("Con una cuadrilla, {c}: {e}. En el momento") if self.modo() == "facil" else tr("Con una cuadrilla, {c}: {e}. Días de obra, {n}")
            ops.append(Opcion(texto.format(c=nombre_calidad(k), e=euros(AJ.entero(k + "_precio")), n=AJ.entero(k + "_dias")), hacer(k), callado=True, ayuda=ayudas[k]))
        m = Menu(app, tr("Construir un establo detrás de la casa"), ops + [Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás. También sirve Escape."))])
        app.abrir(m)
        return m

    def menu_obra(self, l):
        app, es = self.p.app, self.p.sis.establo_casa

        def trabajar():
            self.trabajar(l)
            m.refrescar(False) if self.obra(l) else app.cerrar(m)

        def ops():
            lista = []
            if self.obra(l) and self.obra(l).get("como") == "manos":
                lista.append(Opcion(tr("Trabajar una jornada: {h} horas").format(h=int(AJ("manos_horas"))), trabajar, callado=True, ayuda=tr("Una al día. Al acabar la última, el establo queda listo.")))
            if self.obra(l):
                lista.append(Opcion(tr("Dejar la obra: te dan {e}").format(e=euros(self.valor_obra(l))),
                                    lambda: es._confirmar(tr("¿Dejas la obra del establo?"), tr("Sí, dejarla"), lambda: (self.dejar(l), app.cerrar(m))),
                                    ayuda=tr("Recuperas una parte de lo que has pagado. Antes te pide que lo confirmes.")))
            return lista + [Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás. También sirve Escape."))]
        m = Menu(app, lambda: self._estado_txt(l), ops)
        app.abrir(m)
        return m

    def op_mejoras(self, l):
        """En el menú de un establo: lo que le falta por poner."""
        if not self.activa():
            return []
        faltan = [k for k in MEJORAS if not self.tiene(l, k)]
        return [Opcion(tr("Mejorar el establo: puestas, {n} de {t}").format(n=len(MEJORAS) - len(faltan), t=len(MEJORAS)), lambda: self.menu_mejoras(l),
                       ayuda=tr("Un bebedero, una ordeñadora, ventanas y un trozo de pasto."))]

    def menu_mejoras(self, l):
        app = self.p.app
        nombres = {"bebedero": tr("Bebedero"), "ordenadora": tr("Ordeñadora"), "ventanas": tr("Ventanas"), "pasto": tr("Pasto")}
        ayudas = {"bebedero": tr("Agua limpia a todas horas: las vacas se recuperan antes."), "ordenadora": tr("Ordeñas en unos minutos y cada vaca da algo más de leche."),
                  "ventanas": tr("Entra aire de la calle: las vacas se resienten menos si pasas un mal día."),
                  "pasto": tr("Hierba para las vacas y los caballos. Animales que comen de ella sin gastar comida cada día: {n}.").format(n=AJ.entero("pasto_bocas"))}

        def poner(k):
            return lambda: (self.mejorar(l, k), m.refrescar(False))

        def ops():
            out = []
            for k in MEJORAS:
                if self.tiene(l, k):
                    out.append(Opcion(tr("{n}: ya está").format(n=nombres[k]), lambda k=k: app.decir(ayudas[k], True), callado=True, ayuda=ayudas[k]))
                else:
                    out.append(Opcion(tr("{n}: {e}").format(n=nombres[k], e=euros(AJ.entero(k + "_precio"))), poner(k), callado=True, ayuda=ayudas[k]))
            return out + [Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás. También sirve Escape."))]
        m = Menu(app, tr("Mejorar el establo"), ops)
        app.abrir(m)
        return m


def opciones(si_no, lista_p, D):
    return [lista_p("establo_ciudad", tr("Establo en casas de ciudad"), {"no": tr("no"), "facil": tr("fácil"), "normal": tr("normal")},
                    tr("Con normal, que es lo de serie, en una casa tuya de ciudad puedes levantar un establo detrás, sin comprar terreno: con tus manos, en unas jornadas, "
                       "o con una cuadrilla, que tarda unos días y cobra según la calidad. Y a cualquier establo le puedes poner bebedero, ordeñadora, ventanas y pasto. "
                       "Con fácil, la cuadrilla acaba al momento y a mano basta una jornada. Con no, solo hay establos en casas con terreno, y los que ya tengas siguen igual. Solo sin conexión."),
                    depende=D("establo_casa", cuando=lambda c: c["establo_casa"] != "no"))]
