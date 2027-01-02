"""El establo de tus casas: un par de vacas y tus caballos (opción «establo_casa»; solo sin conexión).

Solo en casas con terreno: las que dicen los datos («casas_terreno»), las de un barrio o un lugar de naturaleza, las que
llevan «terreno_animales» y las que has construido en suelo de campo. Si la casa construida ya tiene cuadra en su plano, se
aprovecha y cuesta menos. En una casa de ciudad se levanta con una obra (establo_obra.py), que lleva también las mejoras. El ganado en grande está en la granja (ganaderia.py).

- Las vacas comen de la paja, igual que los caballos, y cada día dan leche. Al ordeñarlas, va a la nevera de la casa. Con
  hambre o sin ordeñar dan menos, y al cuidarlas se recuperan. No se mueren.
- Los caballos son los de deportes.py: cada uno vive en la cuadra del hipódromo, pagando cada día, o en un establo tuyo
  (su clave «casa»), comiendo de la paja. Con un establo puedes tener más de uno. Se cepillan y se monta desde casa.

Con la opción en «fácil» comen solos y no pierden nada. Con «no», o con la casa alquilada, todo se queda como está. Si la
casa deja de ser tuya, el establo se queda con ella y los caballos vuelven al hipódromo.

Los números y las frases, en tiendas_casa.json (establo_casa) y en el editor. Lo que se guarda, en j.establo_casa
(estado_tiendas_casa.py)."""
from . import constructor, naturaleza
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

MODOS = ("no", "facil", "normal")
AJ = Ajustes("establo_casa", {
    "precio": 2500, "precio_cuadra": 300, "desmontar_pct": 40, "vacas_max": 2, "vaca_precio": 1400, "vaca_pct": 60, "caballos_max": 2,
    "saco_precio": 14, "saco_raciones": 20, "leche_dia": 3, "leche_max": 9, "descuido": 15, "mejora": 5, "ordenar_horas": 0.5,
    "cepillar_horas": 0.5, "cepillar_forma": 3, "cepillar_carino": 4, "hambre_forma": 5,
}, {
    "casas_terreno": ["vs_granja", "ff_cabana", "mf_casa", "mf_chale"],
    "sonidos_vaca": ["vaca"], "sonidos_caballo": ["caballo_relincho"], "sonidos_ordenar": ["ordenar_vaca"],
    "sonidos_cepillar": ["cepillar_caballo"], "sonidos_paja": ["paja_comedero"], "sonidos_montar": ["caballos_galope"],
    "frases_construir": [tr("Levantan el establo detrás de la casa: vigas, tejado, comederos y suelo de paja. Ya puedes traer animales.")],
    "frases_cuadra": [tr("Arreglas la cuadra de la casa: comederos nuevos y paja limpia. Ya puedes traer animales.")],
    "frases_vaca": [tr("Baja una vaca del camión, olfatea el establo y se pone a comer. Ya son {n}.")],
    "frases_vender_vaca": [tr("Un vecino se lleva una vaca. Te da {euros} por ella.")],
    "frases_paja": [tr("Llenas los comederos. Hay comida para unos {dias} días.")],
    "frases_sin_comida": [tr("En el establo de {casa} se han quedado sin comida.")],
    "frases_ordenar": [tr("Ordeñas a mano, con el cubo entre las rodillas. Litros para la nevera: {n}.")],
    "frases_queda_leche": [tr("En la nevera no cabe más: quedan litros por guardar, {n}.")],
    "frases_traer": [tr("Traes a {n} a casa. Da una vuelta por el establo y mete el morro en la paja.")],
    "frases_devolver": [tr("Llevas a {n} a la cuadra del hipódromo.")],
    "frases_cepillar": [tr("Cepillas a {n} despacio, del cuello a la grupa. Resopla, a gusto.")],
    "frases_descuidado": [tr("{n} lleva días sin salir del establo: pierde forma. Sácale a pasear.")],
    "frases_casa_perdida": [tr("Ya no tienes el establo. {n} vuelve a la cuadra del hipódromo.")],
    "frases_desmontar": [tr("Desmontas el establo. Por las vacas y los materiales te dan {euros}.")],
}, cero=("precio", "precio_cuadra", "desmontar_pct", "vacas_max", "vaca_precio", "vaca_pct", "saco_precio", "leche_dia", "descuido", "mejora", "ordenar_horas",
         "cepillar_horas", "cepillar_forma", "cepillar_carino", "hambre_forma"))


@registrar
class EstabloCasa(Subsistema):
    nombre = "establo_casa"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    # ------------------------------------------------------------------ el estado
    def modo(self):
        v = self.p.cfg["establo_casa"]
        return v if v in MODOS and not self.p.en_servidor else "no"

    def activa(self):
        return self.modo() != "no"

    def establo(self, l):
        """Lo que hay en el establo de esa casa, o None si no tiene."""
        return self.j.establo_casa.casas.get(l.id)

    def _proyecto(self, l):
        return constructor.proyecto(self.p, constructor.pid_de(l.id)) if constructor.es_edificio(l) else None

    def tiene_cuadra(self, l):
        """¿Hay una cuadra en el plano de esta casa, construida por ti?"""
        plano = ((self._proyecto(l) or {}).get("hecho") or {}).get("plano")
        return bool(plano) and any(h["est"].get("id") == "establo" for h in constructor.habitaciones(plano))

    def con_terreno(self, l):
        """¿Tiene esta casa sitio para animales grandes?"""
        if l.id in AJ.lista("casas_terreno") or l.get("terreno_animales") or naturaleza.entorno_de(l) is not None:
            return True
        pr = self._proyecto(l)
        if pr is not None:
            return (constructor.parcela(pr["parcela"]) or {}).get("suelo") == "rustico" or self.tiene_cuadra(l)
        mundo = self.p.mundo
        return self.p.lugares.get(l.id) is l and hasattr(mundo, "barrio") and naturaleza.entorno(mundo.barrio(l.x, l.y).get("naturaleza")) is not None

    def caballos_en(self, l):
        return [c for c in self.p.sis.deportes.caballos() if c.get("casa") == l.id]

    def max_caballos(self):
        """Los caballos que puedes tener: uno, en el hipódromo; con un establo tuyo, los que caben en él."""
        return max(1, AJ.entero("caballos_max")) if self.activa() and any(c in self.j.propiedades for c in self.j.establo_casa.casas) else 1

    def _decir(self, frase, sonido=None):
        if sonido:
            self.p.son(sonido, cat="interfaz", vol=0.6)
        self.p.app.decir(frase, True)

    def _error(self, frase):
        self.p.app.son("error")
        self.p.app.decir(frase, True)

    # ------------------------------------------------------------------ construirlo y desmontarlo
    def precio(self, l):
        return AJ.entero("precio_cuadra" if self.tiene_cuadra(l) else "precio")

    def construir(self, l):
        n = self.precio(l)
        if self.establo(l) is not None or not self.con_terreno(l) or (n and not self.p.pagar(n)):
            return
        self.j.establo_casa.casas[l.id] = {"vacas": 0, "leche": 0.0, "comida": 0, "cuidado": 100.0, "costo": n}
        self._decir(AJ.frase("frases_cuadra" if self.tiene_cuadra(l) else "frases_construir"), "martillo")

    def valor(self, l):
        e = self.establo(l) or {}
        return int(int(e.get("costo", 0) or 0) * AJ("desmontar_pct") / 100.0) + self.vacas(l) * self.valor_vaca()

    def desmontar(self, l):
        n = self.valor(l)
        self.j.establo_casa.casas.pop(l.id, None)
        frase = AJ.frase("frases_desmontar", euros=euros(n))
        for c in self.caballos_en(l):
            c.pop("casa", None)
            frase += " " + AJ.frase("frases_casa_perdida", n=c["n"])
        if n > 0:
            self.p.dar_dinero(n)
        self._decir(frase, "martillo")

    # ------------------------------------------------------------------ las vacas
    def vacas(self, l):
        return int((self.establo(l) or {}).get("vacas", 0) or 0)

    def valor_vaca(self):
        return int(AJ("vaca_precio") * AJ("vaca_pct") / 100.0)

    def litros(self, l):
        return int(float((self.establo(l) or {}).get("leche", 0) or 0) + 1e-6)

    def comprar_vaca(self, l):
        if self.vacas(l) >= AJ.entero("vacas_max"):
            return self._error(tr("En este establo no caben más vacas. Para tener más está la granja de Villaseca."))
        if self.p.pagar(AJ.entero("vaca_precio")):
            self.establo(l)["vacas"] = self.vacas(l) + 1
            self._decir(AJ.frase("frases_vaca", n=self.vacas(l)), AJ.sonido("sonidos_vaca"))

    def vender_vaca(self, l):
        if self.vacas(l):
            self.establo(l)["vacas"] = self.vacas(l) - 1
            n = self.valor_vaca()
            if n > 0:
                self.p.dar_dinero(n)
            self._decir(AJ.frase("frases_vender_vaca", euros=euros(n)), AJ.sonido("sonidos_vaca"))

    def ordenar(self, l):
        """La leche va a la nevera de la casa; la que no cabe espera en el establo."""
        p, e, hay = self.p, self.establo(l), self.litros(l)
        prod = p.producto("leche")
        if prod is None or hay <= 0:
            return self._error(tr("Todavía no hay leche que ordeñar."))
        n = min(hay, p.sitio_cabe(l, "nevera"))
        if n <= 0:
            return self._error(tr("La nevera de esta casa está llena. Haz sitio antes de ordeñar."))
        p._meter(p.despensa(l), p._lote_de(prod, n))
        e["leche"] = max(0.0, float(e["leche"]) - n)
        p.pasar_horas(p.sis.establo_obra.horas_ordenar(l, AJ("ordenar_horas")))
        self._decir(AJ.frase("frases_ordenar", n=n) + (" " + AJ.frase("frases_queda_leche", n=hay - n) if hay > n else ""), AJ.sonido("sonidos_ordenar"))

    # ------------------------------------------------------------------ la comida
    def bocas(self, l):
        return self.vacas(l) + len(self.caballos_en(l))

    def bocas_de_pagar(self, l):
        """Las que comen de la paja: las del pasto, si lo hay, no la gastan."""
        return max(0, self.bocas(l) - self.p.sis.establo_obra.bocas_del_pasto(l))

    def dias_de_comida(self, l):
        return int(self.establo(l).get("comida", 0) or 0) // max(1, self.bocas_de_pagar(l))

    def echar_comida(self, l):
        if self.p.pagar(AJ.entero("saco_precio")):
            e = self.establo(l)
            e["comida"] = int(e.get("comida", 0) or 0) + AJ.entero("saco_raciones")
            e["sin_comida_dicho"] = False
            self._decir(AJ.frase("frases_paja", dias=self.dias_de_comida(l)), AJ.sonido("sonidos_paja"))

    # ------------------------------------------------------------------ los caballos
    def traer(self, l, c):
        if len(self.caballos_en(l)) >= AJ.entero("caballos_max"):
            return self._error(tr("En este establo no caben más caballos."))
        c["casa"] = l.id
        self._decir(AJ.frase("frases_traer", n=c["n"]), AJ.sonido("sonidos_caballo"))

    def devolver(self, c):
        c.pop("casa", None)
        self._decir(AJ.frase("frases_devolver", n=c["n"]), AJ.sonido("sonidos_caballo"))

    def cepillar(self, c):
        if int(c.get("cepillo", -1)) == int(self.p.dia):
            return self._error(tr("Hoy ya has cepillado a {n}.").format(n=c["n"]))
        c["cepillo"] = int(self.p.dia)
        c["forma"] = min(100, int(c.get("forma", 0)) + AJ.entero("cepillar_forma"))
        c["carino"] = min(100, int(c.get("carino", 0)) + AJ.entero("cepillar_carino"))
        self.p.pasar_horas(AJ("cepillar_horas"))
        self._decir(AJ.frase("frases_cepillar", n=c["n"]), AJ.sonido("sonidos_cepillar"))

    def montar(self, c):
        self._decir(self.p.sis.deportes.montar(c), AJ.sonido("sonidos_montar"))

    # ------------------------------------------------------------------ el paso de los días
    def _al_dia(self, dia=None):
        casas = self.j.establo_casa.casas
        for cid in [c for c in casas if c not in self.j.propiedades]:
            casas.pop(cid)                                       # la casa ya no es tuya: el establo se queda con ella
        for c in self.p.sis.deportes.caballos():
            if c.get("casa") and c["casa"] not in casas:
                c.pop("casa")
                self.p.decir(AJ.frase("frases_casa_perdida", n=c["n"]))
        for cid in casas:
            l = self.p.lug(cid)
            if l is not None:
                self._dia(l, self.activa() and not self.p.alquilada(cid))

    def _dia(self, l, abierto):
        p, e, facil = self.p, self.establo(l), self.modo() == "facil"
        caballos = self.caballos_en(l)
        if not abierto or not p.sis.deportes.activo():
            for c in caballos:                                   # quietos hasta que vuelvas a tenerlos
                c["ultimo"] = int(c.get("ultimo", p.dia)) + 1
        if not abierto:
            return
        vacas, bocas = self.vacas(l), self.bocas(l)
        obra, paja = p.sis.establo_obra, 0 if facil else min(self.bocas_de_pagar(l), int(e.get("comida", 0) or 0))
        comen = bocas if facil else bocas - self.bocas_de_pagar(l) + paja
        e["comida"] = int(e.get("comida", 0) or 0) - paja
        tope = vacas * AJ("leche_max")
        bien = comen >= vacas and float(e.get("leche", 0) or 0) < max(tope, 0.1)      # comidas y ordeñadas
        cuidado = float(e.get("cuidado", 100) or 0) + (AJ("mejora") + obra.mejora_de_mas(l) if bien or facil else -obra.descuido(l, AJ("descuido")))
        e["cuidado"] = max(0.0, min(100.0, cuidado))
        nueva = min(vacas, comen) * (AJ("leche_dia") + obra.leche_de_mas(l)) * e["cuidado"] / 100.0
        e["leche"] = round(max(float(e.get("leche", 0) or 0), min(tope, float(e.get("leche", 0) or 0) + nueva)), 2)
        if comen < bocas and not e.get("sin_comida_dicho"):
            e["sin_comida_dicho"] = True
            p.decir(AJ.frase("frases_sin_comida", casa=p.nombre_lugar(l)))
        if not p.sis.deportes.activo():
            return
        if facil:
            for c in caballos:
                c["ultimo"] = max(int(c.get("ultimo", p.dia)), int(p.dia) - 1)
            return
        for k, c in enumerate(caballos):
            if vacas + k >= comen:
                c["forma"] = max(0, int(c.get("forma", 0)) - AJ.entero("hambre_forma"))
            if p.sis.deportes.desatendido(c, p.dia):
                p.decir(AJ.frase("frases_descuidado", n=c["n"]))

    # ------------------------------------------------------------------ los menús
    def _confirmar(self, titulo, si_txt, hacer):
        app = self.p.app
        m = Menu(app, titulo, [Opcion(tr("No, déjalo como está"), lambda: app.cerrar(m)),
                               Opcion(si_txt, lambda: (app.cerrar(m), hacer()), callado=True, ayuda=tr("Se hace en el momento, sin volver a preguntar."))])
        app.abrir(m)

    def opciones_casa(self, l):
        """En el menú de una casa tuya."""
        if not self.activa() or l.tipo != "casa" or l.id not in self.j.propiedades:
            return []
        if self.establo(l) is not None:
            return [Opcion(lambda: tr("El establo: vacas, {v}; caballos, {c}").format(v=self.vacas(l), c=len(self.caballos_en(l))), lambda: self.menu(l),
                           ayuda=tr("Ordeñar las vacas, dar de comer, cepillar y montar a tus caballos, traer más animales o desmontarlo."))]
        ciudad = self.p.sis.establo_obra.opciones_casa(l)
        if ciudad:
            return ciudad
        if not self.con_terreno(l):
            return [Opcion(tr("Construir un establo: esta casa no tiene terreno"), lambda: self._error(tr("Aquí no hay sitio para vacas ni caballos. Hace falta una casa de campo o con terreno.")),
                           callado=True, ayuda=tr("El establo necesita una casa con terreno, como la Granja Los Olivos de Villaseca, la Cabaña del bosque de Fuentefría, "
                                                  "las casas de Monteferro o una que construyas en suelo de campo."))]
        texto = tr("Arreglar la cuadra para tener animales: {e}") if self.tiene_cuadra(l) else tr("Construir un establo: {e}")
        return [Opcion(texto.format(e=euros(self.precio(l))), lambda: (self.construir(l), self.establo(l) is not None and self.menu(l)), callado=True,
                       ayuda=tr("Caben {v} vacas, que dan leche para tu nevera, y {c} caballos. Comen de la paja que les eches. Para el ganado en grande está la granja de Villaseca.").format(
                           v=AJ.entero("vacas_max"), c=AJ.entero("caballos_max")))]

    def menu(self, l):
        app = self.p.app

        def hacer(fn):
            return lambda: (fn(), m.refrescar(False))

        def fuera():
            self.desmontar(l)
            app.cerrar(m)

        def ops():
            if self.establo(l) is None:
                return [Opcion(tr("Volver"), lambda: app.cerrar(m))]
            lista = self._ops_vacas(l, hacer)
            for c in self.caballos_en(l) if self.p.sis.deportes.activo() else ():
                lista.append(Opcion(tr("{n}. Forma {f} de 100, cariño {c} de 100").format(n=c["n"], f=int(c.get("forma", 0)), c=int(c.get("carino", 0))), lambda c=c: self.menu_caballo(l, c, hacer),
                                    ayuda=tr("Montar, cepillar o llevarlo a la cuadra del hipódromo.")))
            if self.p.sis.deportes.activo() and len(self.caballos_en(l)) < AJ.entero("caballos_max"):
                for c in self.p.sis.deportes.caballos():
                    if c.get("casa") != l.id:
                        lista.append(Opcion(tr("Traerte aquí a {n}").format(n=c["n"]), hacer(lambda c=c: self.traer(l, c)), callado=True,
                                            ayuda=tr("Vivirá en este establo y dejas de pagar su cuadra cada día. Come de la paja, como las vacas.")))
                if len(self.p.sis.deportes.caballos()) < self.max_caballos():
                    lista.append(Opcion(tr("Cómo tener otro caballo"), lambda: app.decir(
                        tr("Los caballos se compran en el hipódromo, con tres clases de equitación dadas. Luego te lo traes desde aquí."), True), callado=True,
                        ayuda=tr("Con un establo puedes tener hasta {n} caballos.").format(n=self.max_caballos())))
            if self.bocas_de_pagar(l) and self.modo() != "facil":
                lista.append(Opcion(tr("Echar comida: {e}. Les queda para {d} días").format(e=euros(AJ.entero("saco_precio")), d=self.dias_de_comida(l)), hacer(lambda: self.echar_comida(l)), callado=True,
                                    ayuda=tr("Paja y pienso, para las vacas y los caballos. Sin comida, las vacas dan menos leche y los caballos pierden forma, pero no se mueren.")))
            lista += self.p.sis.establo_obra.op_mejoras(l)
            lista.append(Opcion(tr("Desmontar el establo: te dan {e}").format(e=euros(self.valor(l))),
                                lambda: self._confirmar(tr("¿Desmontas el establo? Las vacas se venden, y los caballos vuelven al hipódromo"), tr("Sí, desmontarlo"), fuera),
                                ayuda=tr("Recuperas una parte de lo que costó y lo que valen las vacas. Antes te pide que lo confirmes.")))
            return lista + [Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás. También sirve Escape."))]
        m = Menu(app, tr("El establo de {casa}").format(casa=self.p.nombre_lugar(l)), ops)
        app.abrir(m)
        return m

    def _ops_vacas(self, l, hacer):
        out = []
        if self.vacas(l) or self.litros(l):
            out.append(Opcion(tr("Ordeñar: hay {n} litros. Cuidado de las vacas, {c} de 100").format(n=self.litros(l), c=int(self.establo(l).get("cuidado", 100))), hacer(lambda: self.ordenar(l)), callado=True,
                              ayuda=tr("La leche va a la nevera de esta casa, hasta donde quepa. Si pasan hambre o no las ordeñas, dan menos; cuidándolas se recuperan.")))
        if self.vacas(l) < AJ.entero("vacas_max"):
            out.append(Opcion(tr("Comprar una vaca: {e}. Tienes {n}").format(e=euros(AJ.entero("vaca_precio")), n=self.vacas(l)), hacer(lambda: self.comprar_vaca(l)), callado=True,
                              ayuda=tr("Da leche cada día. Aquí caben {n}.").format(n=AJ.entero("vacas_max"))))
        if self.vacas(l):
            out.append(Opcion(tr("Venderle una vaca a un vecino: {e}").format(e=euros(self.valor_vaca())),
                              lambda: self._confirmar(tr("¿Vendes una vaca?"), tr("Sí, venderla"), hacer(lambda: self.vender_vaca(l))), ayuda=tr("Antes te pide que lo confirmes.")))
        return out

    def menu_caballo(self, l, c, hacer_fuera):
        app = self.p.app
        m = Menu(app, lambda: tr("{n}. Forma {f} de 100, cariño {c} de 100").format(n=c["n"], f=int(c.get("forma", 0)), c=int(c.get("carino", 0))), lambda: [
            Opcion(tr("Salir a montar"), lambda: (self.montar(c), m.refrescar(False)), callado=True, ayuda=tr("Un paseo a caballo desde casa: sube tu ánimo y su forma. Si lo dejas días sin salir, la pierde.")),
            Opcion(tr("Cepillarlo"), lambda: (self.cepillar(c), m.refrescar(False)), callado=True, ayuda=tr("Una vez al día: le sienta bien y te coge cariño.")),
            Opcion(tr("Llevarlo a la cuadra del hipódromo"), lambda: (app.cerrar(m), hacer_fuera(lambda: self.devolver(c))()), callado=True,
                   ayuda=tr("Vivirá allí, pagando su cuadra cada día. Puedes volver a traerlo cuando quieras.")),
            Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás. También sirve Escape."))])
        app.abrir(m)


def opciones(si_no, lista_p, D):
    return [lista_p("establo_casa", tr("El establo de tus casas"), {"no": tr("no"), "facil": tr("fácil"), "normal": tr("normal")},
                    tr("Con normal, que es lo de serie, en una casa tuya de campo o con terreno puedes construir un establo para un par de vacas, que dan leche, y para tus caballos: "
                       "hay que echarles comida, ordeñar y sacarlos a pasear. Con un establo puedes tener dos caballos. Con fácil, comen solos y no pierden nada. "
                       "Con no, no hay establo, y el que tuvieras se queda como está hasta que vuelvas a ponerlo. Solo sin conexión."))]
