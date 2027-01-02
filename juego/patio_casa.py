"""El patio de tus casas (opción «patio_casa»; solo sin conexión).

Cada casa tuya puede tener su patio, que se prepara desde el menú de la casa. Es lo pequeño, de andar por casa; lo grande
(la parcela, el huerto con invernadero, los frutales y el ganado) está en el campo y en la granja (huerto.py, ganaderia.py).

- Unos bancales de hortalizas, las mismas de los datos (trabajos_mundo.json, hortalizas) que tienen su producto en la
  despensa (cesta_granja). Crecen con las reglas comunes (cultivo.py) y dan una parte de lo que da un bancal de la granja.
  Lo que coges va a la bolsa de la compra, y en la cocina se guarda y se cocina.
- Unas gallinas en su gallinero, que se amplía pagando: comen de un saco de grano y ponen huevos. Sin comida no ponen, y
  nada peor: ni se mueren ni se escapan.
- Gallos, y con ellos pollitos (opción «patio_cria»): en primavera y en verano una gallina se pone clueca, los pollitos
  salen a los días y crecen hasta ser gallinas o gallos. El gallo canta de madrugada si estás cerca, y a veces se queja un
  vecino (opción «patio_gallo»).
- Las flores y un rato sentado al fresco, que sube el ánimo una vez al día.

Con la opción en «fácil» se riega solo y las gallinas se buscan la comida. Con «no», o con la casa alquilada, todo se queda
como está hasta que vuelva. Si la casa deja de ser tuya, el patio se queda con ella.

Los números y las frases, en tiendas_casa.json (patio_casa) y en el editor. Lo que se guarda, en j.patio_casa
(estado_tiendas_casa.py)."""
import random

from . import cultivo, despensa_campo, huerto
from . import trabajos_mundo as TM
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

MODOS = ("no", "facil", "normal")
_AZAR = random.Random()                                         # sus tiradas no tocan el azar del resto del juego
AJ = Ajustes("patio_casa", {
    "precio": 400, "bancales": 2, "bancales_max": 4, "bancal_precio": 80, "cosecha_pct": 25, "sembrar_horas": 0.25, "cuidar_horas": 0.5,
    "coger_horas": 0.25, "agua_dia": 20, "agua_verano": 30, "lluvia": 40, "hierba_dia": 8, "dano_seca": 10, "dano_hierba": 5, "dano_fuera": 10,
    "mejora": 5, "pasada_dias": 5, "dano_pasada": 15,
    "gallinero_precio": 120, "gallina_precio": 15, "gallinas_max": 6, "huevos_dia": 1, "huevos_max": 36, "huevos_unidad": 6,
    "aves_max_1": 12, "aves_max_2": 20, "ampliar_precio_1": 150, "ampliar_precio_2": 300, "gallo_precio": 20,
    "clueca_pct": 20, "incubar_dias": 3, "pollitos_min": 2, "pollitos_max": 4, "crecer_dias": 8, "gallo_pct": 40,
    "canto_hora": 6, "canto_metros": 80, "queja_pct": 6, "queja_animo": 1,
    "saco_precio": 12, "saco_raciones": 40, "flores_precio": 25, "descanso_horas": 0.5, "animo_patio": 3, "animo_flores": 2, "desmontar_pct": 40,
}, {
    "sonidos_gallinas": ["gallina"], "sonidos_gallo": ["gallo"], "sonidos_pollitos": ["pollitos"],
    "frases_preparar": [tr("Limpias el patio, pones tierra buena y levantas {n} bancales con tablas. Ya tienes dónde plantar.")],
    "frases_bancal": [tr("Haces sitio para un bancal más. Ya son {n}.")],
    "frases_sembrar": [tr("Siembras {cultivo} en el bancal {n}. En unos {dias} días estarán para coger, si los cuidas.")],
    "frases_cuidar": [tr("Riegas los bancales y arrancas las malas hierbas. Huele a tierra mojada.")],
    "frases_coger": [tr("Coges {cultivo} del patio y lo echas a la bolsa de la compra: {n}.")],
    "frases_quedan": [tr("No te cabe todo: en el bancal quedan {n}.")],
    "frases_lista": [tr("En el patio de {casa} hay {cultivo} para coger.")],
    "frases_perdida": [tr("En el patio de {casa} se ha secado un bancal: {cultivo}.")],
    "frases_gallinero": [tr("Montas un gallinero pequeño, con su palo para dormir y su nido de paja.")],
    "frases_gallina": [tr("Sueltas una gallina en el patio y se pone a escarbar. Ya son {n}.")],
    "frases_ampliar": [tr("Alargas el gallinero con más palos y más nidos. Ahora caben {n} aves.")],
    "frases_gallo": [tr("Sueltas un gallo en el patio. Estira el cuello, mira a las gallinas y se sube a lo más alto.")],
    "frases_clueca": [tr("En el patio de {casa}, una gallina se ha puesto clueca. Los pollitos saldrán en {dias} días.")],
    "frases_nacen": [tr("Han roto el cascarón en el patio de {casa}. Pollitos nuevos: {n}.")],
    "frases_crecen": [tr("Los pollitos del patio de {casa} ya han crecido. Gallinas nuevas: {gallinas}. Gallos nuevos: {gallos}.")],
    "frases_canto": [tr("Tu gallo canta. Todavía no ha salido el sol.")],
    "frases_queja": [tr("Un vecino de {casa} se queja del gallo: dice que no hay quien duerma."), tr("Te dejan una nota en la puerta de {casa}: «Ese gallo, a las seis de la mañana, no».")],
    "frases_dar_gallo": [tr("Un vecino con corral se lleva un gallo. Te da {euros}.")],
    "frases_dar_pollitos": [tr("Una vecina se lleva los pollitos en una caja con paja. Te da {euros}.")],
    "frases_saco": [tr("Llenas el comedero. Hay grano para unos {dias} días.")],
    "frases_sin_grano": [tr("Las gallinas de {casa} se han quedado sin grano: no pondrán hasta que les eches de comer.")],
    "frases_huevos": [tr("Metes la mano en el nido y sacas los huevos, todavía calientes: {n} para la bolsa de la compra.")],
    "frases_vecino": [tr("Un vecino se lleva las gallinas, contento. Te da {euros} por ellas.")],
    "frases_flores": [tr("Plantas flores a lo largo de la pared. El patio parece otro.")],
    "frases_descanso": [tr("Te sientas un rato en el patio, al fresco, sin hacer nada.")],
    "frases_descanso_flores": [tr("Te sientas un rato en el patio, entre las flores. Huele de maravilla.")],
    "frases_desmontar": [tr("Quitas los bancales y dejas el patio como estaba. Por las tablas y lo demás te dan {euros}.")],
}, cero=("cosecha_pct", "sembrar_horas", "cuidar_horas", "coger_horas", "lluvia", "hierba_dia", "dano_seca", "dano_hierba", "dano_fuera", "mejora", "dano_pasada",
         "descanso_horas", "animo_patio", "animo_flores", "desmontar_pct", "precio", "bancal_precio", "gallinero_precio", "gallina_precio", "saco_precio", "flores_precio",
         "ampliar_precio_1", "ampliar_precio_2", "gallo_precio", "clueca_pct", "gallo_pct", "queja_pct", "queja_animo", "canto_hora"))


@registrar
class PatioCasa(Subsistema):
    nombre = "patio_casa"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)
        eventos.escuchar("hora", self._a_la_hora)

    # ------------------------------------------------------------------ el estado
    def modo(self):
        v = self.p.cfg["patio_casa"]
        return v if v in MODOS and not self.p.en_servidor else "no"

    def activa(self):
        return self.modo() != "no"

    def patio(self, l):
        """Lo que hay en el patio de esa casa, o None si no está preparado."""
        return self.j.patio_casa.casas.get(l.id)

    def bancales(self, l):
        pt = self.patio(l) or {}
        return pt.setdefault("bancales", [])

    def gallinas(self, l):
        return int((self.patio(l) or {}).get("gallinas", 0) or 0)

    def gallos(self, l):
        return int((self.patio(l) or {}).get("gallos", 0) or 0)

    def pollitos(self, l):
        """Los días que le faltan a cada pollito para ser mayor."""
        return (self.patio(l) or {}).get("pollitos") or []

    def aves(self, l):
        return self.gallinas(l) + self.gallos(l) + len(self.pollitos(l))

    def caben(self, l, ampliado=None):
        """Las aves que caben en el gallinero, según las veces que lo has ampliado."""
        n = int((self.patio(l) or {}).get("ampliado", 0) or 0) if ampliado is None else ampliado
        return max([AJ.entero("gallinas_max")] + [AJ.entero(f"aves_max_{k}") for k in range(1, min(n, 2) + 1)])

    def cultivos(self):
        """[(hortaliza, producto de la despensa)] de lo que se puede plantar en un patio."""
        out = []
        for e in despensa_campo.CESTA:
            h = huerto.hortaliza(e["clave"]) if e["origen"] == "huerto" else None
            prod = self.p.producto(str(e.get("producto") or e["id"]))
            if h is not None and prod is not None:
                out.append((h, prod))
        return out

    def _producto_de(self, ident):
        return next((prod for h, prod in self.cultivos() if h["id"] == ident), None)

    def _decir(self, frase, sonido=None):
        if sonido:
            self.p.son(sonido, cat="interfaz", vol=0.6)
        self.p.app.decir(frase, True)

    def _error(self, frase):
        self.p.app.son("error")
        self.p.app.decir(frase, True)

    def _a_la_bolsa(self, prod, n):
        """Mete en la bolsa de la compra las unidades que quepan. Devuelve cuántas."""
        n = min(int(n), int(self.p.encima_cabe()))
        if n > 0:
            self.p._meter(self.p.j.encima, self.p._lote_de(prod, n))
        return max(0, n)

    # ------------------------------------------------------------------ preparar y desmontar
    def preparar(self, l):
        if self.patio(l) is not None or not self.p.pagar(AJ.entero("precio")):
            return
        n = AJ.entero("bancales")
        self.j.patio_casa.casas[l.id] = {"bancales": [{"cultivo": None} for _ in range(n)], "gallinero": False, "gallinas": 0, "huevos": 0, "grano": 0, "flores": False}
        self._decir(AJ.frase("frases_preparar", n=n), "martillo")

    def valor(self, l):
        """Lo que te dan al desmontarlo, con las gallinas."""
        pt = self.patio(l) or {}
        costo = AJ("precio") + max(0, len(self.bancales(l)) - AJ.entero("bancales")) * AJ("bancal_precio") + (AJ("gallinero_precio") if pt.get("gallinero") else 0)
        costo += sum(AJ(f"ampliar_precio_{k}") for k in range(1, int(pt.get("ampliado", 0) or 0) + 1))
        return int((costo + self.gallinas(l) * AJ("gallina_precio") + self.gallos(l) * AJ("gallo_precio")) * AJ("desmontar_pct") / 100.0)

    def desmontar(self, l):
        n = self.valor(l)
        self.j.patio_casa.casas.pop(l.id, None)
        if n > 0:
            self.p.dar_dinero(n)
        self._decir(AJ.frase("frases_desmontar", euros=euros(n)), "martillo")

    def mas_bancal(self, l):
        if len(self.bancales(l)) >= AJ.entero("bancales_max"):
            return self._error(tr("En el patio no caben más bancales."))
        if self.p.pagar(AJ.entero("bancal_precio")):
            self.bancales(l).append({"cultivo": None})
            self._decir(AJ.frase("frases_bancal", n=len(self.bancales(l))), "martillo")

    # ------------------------------------------------------------------ los bancales
    def sembrar(self, l, i, h):
        b = self.bancales(l)[i]
        if b.get("cultivo") or TM.estacion(self.p) not in (h.get("siembra") or []):
            return self._error(tr("Ahora no se puede sembrar eso ahí."))
        if not self.p.pagar(int(cultivo.num(h, "semilla", 5))):
            return
        b.clear()
        b.update(cultivo=h["id"], siembra=int(self.p.dia), agua=100.0, hierba=0.0, salud=100.0, lista_dicha=False)
        self.p.pasar_horas(AJ("sembrar_horas"))
        self._decir(AJ.frase("frases_sembrar", cultivo=h["nombre"], n=i + 1, dias=cultivo.dias(h)), "hojas_rama")

    def cuidar(self, l):
        sembrados = [b for b in self.bancales(l) if b.get("cultivo")]
        if not sembrados:
            return self._error(tr("No hay nada plantado en el patio."))
        for b in sembrados:
            b["agua"], b["hierba"] = 100.0, 0.0
        self.p.pasar_horas(AJ("cuidar_horas"))
        self._decir(AJ.frase("frases_cuidar"), "riego")

    def coger(self, l, i):
        b = self.bancales(l)[i]
        h = huerto.hortaliza(b.get("cultivo"))
        prod = self._producto_de(b.get("cultivo"))
        if h is None or prod is None or not cultivo.lista(b, h, self.p.dia):
            return self._error(tr("Ese bancal todavía no tiene nada que coger."))
        if self.p.encima_cabe() <= 0:
            return self._error(tr("No te cabe nada más en la bolsa de la compra. Guárdala antes en la cocina."))
        hay = int(b["quedan"]) if b.get("quedan") else max(1, cultivo.kilos(h, b.get("salud", 100), AJ("cosecha_pct") / 100.0, tope=100.0))
        n = self._a_la_bolsa(prod, hay)
        frase = AJ.frase("frases_coger", cultivo=h["nombre"], n=n)
        if n < hay:
            b["quedan"] = hay - n
            frase += " " + AJ.frase("frases_quedan", n=hay - n)
        else:
            b.clear()
            b["cultivo"] = None
        self.p.pasar_horas(AJ("coger_horas"))
        self._decir(frase, "cesta")

    # ------------------------------------------------------------------ las gallinas
    def poner_gallinero(self, l):
        pt = self.patio(l)
        if not pt.get("gallinero") and self.p.pagar(AJ.entero("gallinero_precio")):
            pt["gallinero"] = True
            self._decir(AJ.frase("frases_gallinero"), "martillo")

    def comprar_gallina(self, l):
        if self.aves(l) >= self.caben(l):
            return self._error(tr("En el gallinero no caben más gallinas."))
        if self.p.pagar(AJ.entero("gallina_precio")):
            self.patio(l)["gallinas"] = self.gallinas(l) + 1
            self._decir(AJ.frase("frases_gallina", n=self.gallinas(l)), AJ.sonido("sonidos_gallinas"))

    def dias_de_grano(self, l):
        return int(self.patio(l).get("grano", 0) or 0) // max(1, self.gallinas(l) + self.gallos(l))

    def ampliar(self, l):
        pt = self.patio(l)
        n = int(pt.get("ampliado", 0) or 0) + 1
        if n <= 2 and self.p.pagar(AJ.entero(f"ampliar_precio_{n}")):
            pt["ampliado"] = n
            self._decir(AJ.frase("frases_ampliar", n=self.caben(l)), "martillo")

    def comprar_gallo(self, l):
        if self.aves(l) >= self.caben(l):
            return self._error(tr("En el gallinero no caben más aves."))
        if self.p.pagar(AJ.entero("gallo_precio")):
            self.patio(l)["gallos"] = self.gallos(l) + 1
            self._decir(AJ.frase("frases_gallo"), AJ.sonido("sonidos_gallo"))

    def _vecino(self, n, frase, sonido):
        if n > 0:
            self.p.dar_dinero(n)
        self._decir(AJ.frase(frase, euros=euros(n)), AJ.sonido(sonido))

    def dar_gallo(self, l):
        if self.gallos(l):
            self.patio(l)["gallos"] = self.gallos(l) - 1
            self._vecino(int(AJ("gallo_precio") * AJ("desmontar_pct") / 100.0), "frases_dar_gallo", "sonidos_gallo")

    def dar_pollitos(self, l):
        n = len(self.pollitos(l))
        if n:
            self.patio(l)["pollitos"] = []
            self._vecino(int(n * AJ("gallina_precio") * AJ("desmontar_pct") / 200.0), "frases_dar_pollitos", "sonidos_pollitos")

    def echar_grano(self, l):
        if self.p.pagar(AJ.entero("saco_precio")):
            pt = self.patio(l)
            pt["grano"] = int(pt.get("grano", 0) or 0) + AJ.entero("saco_raciones")
            pt["sin_grano_dicho"] = False
            self._decir(AJ.frase("frases_saco", dias=self.dias_de_grano(l)), AJ.sonido("sonidos_gallinas"))

    def coger_huevos(self, l):
        pt, por = self.patio(l), max(1, AJ.entero("huevos_unidad"))
        prod = self.p.producto("huevos")
        lotes = int(pt.get("huevos", 0) or 0) // por
        if prod is None or lotes <= 0:
            return self._error(tr("Todavía no hay bastantes huevos: hacen falta {n}.").format(n=por))
        n = self._a_la_bolsa(prod, lotes)
        if n <= 0:
            return self._error(tr("No te cabe nada más en la bolsa de la compra. Guárdala antes en la cocina."))
        pt["huevos"] = int(pt["huevos"]) - n * por
        self._decir(AJ.frase("frases_huevos", n=n * por), "cesta")

    def dar_gallinas(self, l):
        n = int(self.gallinas(l) * AJ("gallina_precio") * AJ("desmontar_pct") / 100.0)
        self.patio(l)["gallinas"] = 0
        if n > 0:
            self.p.dar_dinero(n)
        self._decir(AJ.frase("frases_vecino", euros=euros(n)), AJ.sonido("sonidos_gallinas"))

    # ------------------------------------------------------------------ las flores y el fresco
    def poner_flores(self, l):
        pt = self.patio(l)
        if not pt.get("flores") and self.p.pagar(AJ.entero("flores_precio")):
            pt["flores"] = True
            self._decir(AJ.frase("frases_flores"), "hojas_rama")

    def descansar(self, l):
        """Un rato al fresco. El ánimo sube una vez al día, tengas los patios que tengas."""
        st, flores = self.j.patio_casa, bool(self.patio(l).get("flores"))
        if int(st.descanso) != int(self.p.dia):
            st.descanso = int(self.p.dia)
            self.p.cambiar_animo(AJ.entero("animo_patio") + (AJ.entero("animo_flores") if flores else 0))
        self.p.pasar_horas(AJ("descanso_horas"))
        self._decir(AJ.frase("frases_descanso_flores" if flores else "frases_descanso") + " " + tr("Son las {h}.").format(h=self.p.hora_txt()), "pajaro")

    # ------------------------------------------------------------------ el paso de los días
    def _al_dia(self, dia=None):
        for cid in list(self.j.patio_casa.casas):
            l = self.p.lug(cid)
            if l is None or cid not in self.j.propiedades:
                self.j.patio_casa.casas.pop(cid)                # la casa ya no es tuya: el patio se queda con ella
            elif not self.activa() or self.p.alquilada(cid):
                for b in self.bancales(l):                       # todo quieto hasta que vuelvas a tenerlo
                    if b.get("cultivo"):
                        b["siembra"] = int(b.get("siembra", self.p.dia)) + 1
            else:
                self._dia_bancales(l)
                self._dia_gallinas(l)

    def _dia_bancales(self, l):
        p, casa = self.p, self.p.nombre_lugar(l)
        numeros = {k: AJ(k) for k in ("agua_dia", "agua_verano", "lluvia", "hierba_dia", "dano_seca", "dano_hierba", "dano_fuera", "mejora", "pasada_dias", "dano_pasada")}
        listos, secos = [], []
        for b in self.bancales(l):
            h = huerto.hortaliza(b.get("cultivo"))
            if h is None:
                continue
            if self.modo() == "facil":
                b["agua"], b["hierba"] = 100.0, 0.0
            pasa = cultivo.crecer(b, h, TM.estacion(p), p.lluvia, p.dia, numeros)
            if "perdida" in pasa:
                secos.append(h["nombre"])
                b.clear()
                b["cultivo"] = None
            elif "lista" in pasa:
                listos.append(h["nombre"])
        if secos:
            p.decir(AJ.frase("frases_perdida", casa=casa, cultivo=", ".join(dict.fromkeys(secos))))
        if listos:
            p.decir(AJ.frase("frases_lista", casa=casa, cultivo=", ".join(dict.fromkeys(listos))))

    def _dia_gallinas(self, l):
        pt, n = self.patio(l), self.gallinas(l) + self.gallos(l)
        if not n:
            return self._dia_cria(l, True)
        comen = n if self.modo() == "facil" else min(n, int(pt.get("grano", 0) or 0))
        if self.modo() != "facil":
            pt["grano"] = int(pt.get("grano", 0) or 0) - comen
        pt["huevos"] = max(int(pt.get("huevos", 0) or 0), min(AJ.entero("huevos_max"), int(pt.get("huevos", 0) or 0) + min(comen, self.gallinas(l)) * AJ.entero("huevos_dia")))
        if comen < n and not pt.get("sin_grano_dicho"):
            pt["sin_grano_dicho"] = True
            self.p.decir(AJ.frase("frases_sin_grano", casa=self.p.nombre_lugar(l)))
        self._dia_cria(l, comen >= n)
        if self.gallos(l) and self.p.cfg["patio_gallo"] == "normal" and _AZAR.random() * 100 < AJ("queja_pct"):
            self.p.cambiar_animo(-AJ.entero("queja_animo"))
            self.p.decir(AJ.frase("frases_queja", casa=self.p.nombre_lugar(l)))

    def _dia_cria(self, l, comidas, azar=_AZAR):
        """Los pollitos crecen cada día. La clueca empolla si hay grano, y otra se pone clueca si hay gallo, sitio y buen tiempo."""
        p, pt, modo, casa = self.p, self.patio(l), self.p.cfg["patio_cria"], self.p.nombre_lugar(l)
        if self.pollitos(l):
            quedan = [int(d) - 1 for d in self.pollitos(l)]
            crecidos = sum(1 for d in quedan if d <= 0)
            pt["pollitos"] = [d for d in quedan if d > 0]
            if crecidos:
                gallos = sum(1 for _ in range(crecidos) if azar.random() * 100 < AJ("gallo_pct"))
                pt["gallos"], pt["gallinas"] = self.gallos(l) + gallos, self.gallinas(l) + crecidos - gallos
                p.decir(AJ.frase("frases_crecen", casa=casa, gallinas=crecidos - gallos, gallos=gallos))
        if modo == "no" or not self.gallinas(l):
            pt["clueca"] = 0
            return
        hueco, clueca = self.caben(l) - self.aves(l), int(pt.get("clueca", 0) or 0)
        if clueca > 0:
            if comidas:
                pt["clueca"] = clueca - 1
            if pt["clueca"] <= 0 and hueco > 0:
                n = min(hueco, azar.randint(AJ.entero("pollitos_min"), max(AJ.entero("pollitos_min"), AJ.entero("pollitos_max"))))
                pt["pollitos"] = list(self.pollitos(l)) + [AJ.entero("crecer_dias")] * n
                p.son(AJ.sonido("sonidos_pollitos"), cat="interfaz", vol=0.6)
                p.decir(AJ.frase("frases_nacen", casa=casa, n=n))
        elif (self.gallos(l) and comidas and hueco > 0 and (modo == "facil" or TM.estacion(p) in ("primavera", "verano"))
              and azar.random() * 100 < AJ("clueca_pct") * (2 if modo == "facil" else 1)):
            pt["clueca"] = AJ.entero("incubar_dias")
            p.decir(AJ.frase("frases_clueca", casa=casa, dias=pt["clueca"]))

    def _a_la_hora(self, hora=None):
        """De madrugada canta el gallo, si estás cerca de su casa."""
        p = self.p
        if hora != AJ.entero("canto_hora") or not self.activa() or p.cfg["patio_gallo"] == "no":
            return
        x, y = p.pos()
        for cid in self.j.patio_casa.casas:
            l = p.lugares.get(cid)                               # solo las de la localidad en la que estás
            if l is not None and self.gallos(l) and not p.alquilada(cid) and abs(l.x - x) + abs(l.y - y) <= AJ("canto_metros"):
                p.son(AJ.sonido("sonidos_gallo"), xy=(l.x, l.y), cat="ambiente", vol=0.8)
                p.decir(AJ.frase("frases_canto"), prioridad="secundario")
                return

    # ------------------------------------------------------------------ los menús
    def bancal_txt(self, l, i):
        b = self.bancales(l)[i]
        h = huerto.hortaliza(b.get("cultivo"))
        if h is None:
            return tr("Bancal {n}: vacío").format(n=i + 1)
        falta = cultivo.faltan(b, h, self.p.dia)
        return tr("Bancal {n}: {cultivo}, {cuando}. Salud {s} de 100, agua {a}").format(
            n=i + 1, cultivo=h["nombre"], cuando=tr("para coger") if falta <= 0 else tr("días que faltan: {n}").format(n=falta), s=int(b.get("salud", 100)), a=int(b.get("agua", 0)))

    def _confirmar(self, titulo, si_txt, hacer):
        app = self.p.app
        m = Menu(app, titulo, [Opcion(tr("No, déjalo como está"), lambda: app.cerrar(m)),
                               Opcion(si_txt, lambda: (app.cerrar(m), hacer()), callado=True, ayuda=tr("Se hace en el momento, sin volver a preguntar."))])
        app.abrir(m)

    def opciones_casa(self, l):
        """En el menú de una casa tuya."""
        if not self.activa() or l.tipo != "casa" or l.id not in self.j.propiedades:
            return []
        if self.patio(l) is None:
            return [Opcion(tr("Preparar el patio de la casa: {e}").format(e=euros(AJ.entero("precio"))), lambda: (self.preparar(l), self.patio(l) is not None and self.menu(l)), callado=True,
                           ayuda=tr("Un patio pequeño para plantar hortalizas, tener unas gallinas, poner flores y sentarte al fresco. Lo que da va a tu cocina. "
                                    "Para cultivar y criar en grande está la granja de Villaseca."))]
        return [Opcion(lambda: (tr("El patio: bancales plantados, {o} de {n}; gallinas, {g}") + (tr("; gallos, {n}").format(n=self.gallos(l)) if self.gallos(l) else "")
                                + (tr("; pollitos, {n}").format(n=len(self.pollitos(l))) if self.pollitos(l) else "")).format(
            o=sum(1 for b in self.bancales(l) if b.get("cultivo")), n=len(self.bancales(l)), g=self.gallinas(l)), lambda: self.menu(l),
            ayuda=tr("Plantar, regar y coger las hortalizas, cuidar las gallinas, poner flores, sentarte un rato o desmontarlo."))]

    def _elegir_cultivo(self, l, i, refrescar):
        app = self.p.app
        ops = [Opcion(tr("{cultivo}: semilla {e}, listos en {d} días").format(cultivo=h["nombre"], e=euros(int(cultivo.num(h, "semilla", 5))), d=cultivo.dias(h)),
                      (lambda h=h: (app.cerrar(ms), self.sembrar(l, i, h), refrescar())), callado=True,
                      ayuda=tr("Crecen bien {est}.").format(est=", ".join(TM.en_estacion(e) for e in cultivo.estaciones_crece(h))))
               for h, _ in self.cultivos() if TM.estacion(self.p) in (h.get("siembra") or [])]
        if not ops:
            return self._error(tr("En esta estación no se planta nada en el patio."))
        ms = Menu(app, tr("¿Qué plantas en el bancal {n}?").format(n=i + 1), ops + [Opcion(tr("Volver"), lambda: app.cerrar(ms))])
        app.abrir(ms)

    def menu(self, l):
        app = self.p.app

        def refrescar():
            m.refrescar(False)

        def hacer(fn):
            return lambda: (fn(l), refrescar())

        def bancal(i):
            def f():
                b = self.bancales(l)[i]
                h = huerto.hortaliza(b.get("cultivo"))
                if h is None:
                    return self._elegir_cultivo(l, i, refrescar)
                if cultivo.lista(b, h, self.p.dia):
                    self.coger(l, i)
                    return refrescar()
                app.decir(self.bancal_txt(l, i), True)
            return f

        def fuera():
            self.desmontar(l)
            app.cerrar(m)

        def ops():
            pt = self.patio(l)
            if pt is None:
                return [Opcion(tr("Volver"), lambda: app.cerrar(m))]
            lista = [Opcion((lambda i=i: self.bancal_txt(l, i)), bancal(i), callado=True,
                            ayuda=tr("Intro: si está vacío, eliges qué plantar; si está para coger, lo coges; si no, te dice cómo va.")) for i in range(len(self.bancales(l)))]
            if self.modo() != "facil":
                lista.append(Opcion(tr("Regar y quitar las malas hierbas"), hacer(self.cuidar), callado=True,
                                    ayuda=tr("Todos los bancales a la vez. La tierra se seca con los días, más en verano; la lluvia también riega.")))
            if len(self.bancales(l)) < AJ.entero("bancales_max"):
                lista.append(Opcion(tr("Hacer un bancal más: {e}").format(e=euros(AJ.entero("bancal_precio"))), hacer(self.mas_bancal), callado=True,
                                    ayuda=tr("Para plantar otra cosa a la vez.")))
            lista += self._ops_gallinas(l, hacer, refrescar)
            if not pt.get("flores"):
                lista.append(Opcion(tr("Plantar flores: {e}").format(e=euros(AJ.entero("flores_precio"))), hacer(self.poner_flores), callado=True,
                                    ayuda=tr("Con flores, sentarte en el patio sube más el ánimo. No hay que cuidarlas.")))
            lista.append(Opcion(tr("Sentarte un rato al fresco"), hacer(self.descansar), callado=True, ayuda=tr("Sube el ánimo, una vez al día.")))
            lista.append(Opcion(tr("Desmontar el patio: te dan {e}").format(e=euros(self.valor(l))),
                                lambda: self._confirmar(tr("¿Desmontas el patio? Se pierde lo que haya plantado, y las gallinas se van"), tr("Sí, desmontarlo"), fuera),
                                ayuda=tr("Deja la casa sin patio y recuperas una parte de lo que costó. Puedes volver a prepararlo cuando quieras. Antes te pide que lo confirmes.")))
            return lista + [Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás. También sirve Escape."))]
        m = Menu(app, tr("El patio de {casa}").format(casa=self.p.nombre_lugar(l)), ops)
        app.abrir(m)
        return m

    def _ops_gallinas(self, l, hacer, refrescar):
        pt = self.patio(l)
        if not pt.get("gallinero"):
            return [Opcion(tr("Montar un gallinero: {e}").format(e=euros(AJ.entero("gallinero_precio"))), hacer(self.poner_gallinero), callado=True,
                           ayuda=tr("Para tener hasta {n} gallinas, que ponen huevos para tu cocina. Luego lo puedes ampliar y comprar un gallo.").format(n=AJ.entero("gallinas_max")))]
        out = []
        if self.aves(l) < self.caben(l):
            out.append(Opcion(tr("Comprar una gallina: {e}. Tienes {n}").format(e=euros(AJ.entero("gallina_precio")), n=self.gallinas(l)), hacer(self.comprar_gallina), callado=True,
                              ayuda=tr("Cada gallina que come pone cada día. Más gallinas, más huevos y más grano.")))
            out.append(Opcion(tr("Comprar un gallo: {e}. Tienes {n}").format(e=euros(AJ.entero("gallo_precio")), n=self.gallos(l)), hacer(self.comprar_gallo), callado=True,
                              ayuda=tr("Con un gallo y alguna gallina, en primavera y en verano puede haber pollitos. También come grano, y canta de madrugada.")))
        ampliado = int(pt.get("ampliado", 0) or 0)
        if ampliado < 2:
            out.append(Opcion(tr("Ampliar el gallinero: {e}. Hay {n} aves de {max}").format(e=euros(AJ.entero(f"ampliar_precio_{ampliado + 1}")), n=self.aves(l), max=self.caben(l)),
                              hacer(self.ampliar), callado=True, ayuda=tr("Después cabrán {n} aves, contando gallinas, gallos y pollitos.").format(n=self.caben(l, ampliado + 1))))
        if int(pt.get("clueca", 0) or 0) > 0:
            out.append(Opcion(tr("Una gallina clueca. Días que faltan: {n}").format(n=pt["clueca"]), lambda: self.p.app.decir(tr("No se mueve del nido. Mejor no molestarla."), True), callado=True,
                              ayuda=tr("Está empollando. Si falta grano, tarda más.")))
        if self.pollitos(l):
            out.append(Opcion(tr("Pollitos: {n}. El primero será mayor en {d} días").format(n=len(self.pollitos(l)), d=min(self.pollitos(l))),
                              lambda: self._confirmar(tr("¿Le das todos los pollitos a una vecina?"), tr("Sí, que se los lleve"), lambda: (self.dar_pollitos(l), refrescar())),
                              ayuda=tr("No gastan grano. Al crecer, unos salen gallinas y otros gallos. Con Intro puedes dárselos a una vecina.")))
        if self.gallos(l):
            out.append(Opcion(tr("Darle un gallo a un vecino. Tienes {n}").format(n=self.gallos(l)), hacer(self.dar_gallo), callado=True,
                              ayuda=tr("Te da algo por él. Sin ninguno no hay pollitos, pero tampoco canta nadie de madrugada.")))
        if self.gallinas(l) or int(pt.get("huevos", 0) or 0):
            out.append(Opcion(tr("Coger los huevos: hay {n}").format(n=int(pt.get("huevos", 0) or 0)), hacer(self.coger_huevos), callado=True,
                              ayuda=tr("Se cogen de {n} en {n} y van a la bolsa de la compra. En la cocina los guardas y los cocinas.").format(n=max(1, AJ.entero("huevos_unidad")))))
        if self.gallinas(l) or self.gallos(l):
            if self.modo() != "facil":
                out.append(Opcion(tr("Echar grano a las gallinas: {e}. Les queda para {d} días").format(e=euros(AJ.entero("saco_precio")), d=self.dias_de_grano(l)), hacer(self.echar_grano), callado=True,
                                  ayuda=tr("Un saco. Sin grano no ponen huevos, pero no les pasa nada peor.")))
        if self.gallinas(l):
            out.append(Opcion(tr("Darle las gallinas a un vecino"),
                              lambda: self._confirmar(tr("¿Le das todas las gallinas a un vecino?"), tr("Sí, que se las lleve"), lambda: (self.dar_gallinas(l), refrescar())),
                              ayuda=tr("Te da algo por ellas. El gallinero se queda, por si quieres otras.")))
        return out + self.p.sis.venta_patio.opciones_patio(l, hacer)


def opciones(si_no, lista_p, D):
    return [lista_p("patio_casa", tr("El patio de tus casas"), {"no": tr("no"), "facil": tr("fácil"), "normal": tr("normal")},
                    tr("Con normal, que es lo de serie, en el menú de cada casa tuya puedes preparar un patio pequeño para plantar hortalizas, tener gallinas, poner flores y "
                       "sentarte al fresco: hay que regar y echar grano. Con fácil, se riega solo y las gallinas se buscan la comida: tú solo plantas y coges. Con no, no hay patio, "
                       "y el que tuvieras se queda como está hasta que vuelvas a ponerlo. Solo sin conexión.")),
            lista_p("patio_cria", tr("Pollitos en el patio"), {"no": tr("no"), "facil": tr("fácil"), "normal": tr("normal")},
                    tr("Con normal, que es lo de serie, si en el patio de una casa tienes un gallo y alguna gallina, en primavera y en verano alguna se pone clueca y salen pollitos. "
                       "Necesitan grano y sitio en el gallinero, y al crecer son gallinas o gallos. Con fácil, crían todo el año y más a menudo. "
                       "Con no, no nacen pollitos; los que ya hubiera crecen igual."), depende=D("patio_casa", cuando=lambda c: c["patio_casa"] != "no")),
            lista_p("patio_gallo", tr("El canto de tu gallo"), {"no": tr("no canta"), "sin_quejas": tr("canta sin quejas"), "normal": tr("canta, y a veces se queja un vecino")},
                    tr("Con lo de serie, tu gallo canta de madrugada si estás cerca de su casa, y de vez en cuando se queja un vecino, que te baja un poco el ánimo. "
                       "Puedes dejar solo el canto, o quitar las dos cosas."), depende=D("patio_casa", cuando=lambda c: c["patio_casa"] != "no"))]
