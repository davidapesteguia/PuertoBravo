"""Vender en el mercado y en las tiendas lo que da tu casa (opción «venta_patio»; solo sin conexión).

- En los mercados y en las tiendas de alimentación de los datos vendes los huevos, la fruta y la verdura que llevas en la
  bolsa de la compra. El mercado paga algo más que una tienda, y los dos menos de lo que cuesta comprarlo. Cada sitio te
  compra unas cuantas unidades al día.
- Los pollitos y las gallinas del patio (patio_casa.py) se meten en una caja y se venden en el mercado. Si cambias de idea,
  se sueltan otra vez en un patio tuyo con sitio; en la caja no crecen.
- Cada sitio te va teniendo confianza: con ella paga mejor y quien atiende te cuenta cosas.
- De vez en cuando te hacen un encargo, uno a la vez: pollitos para el mercado, o una caja de fruta y verdura para una
  tienda. Hay unos días para llevarlo, y sale en la agenda cuando se acerca. El de pollitos,
  solo si ya tienes alguno o está en época de criar. Si no llegas, pierdes algo de confianza.

Los números, las frases y los sitios, en tiendas_casa.json (venta_patio) y en el editor. Lo que se guarda, en j.venta_patio
(estado_tiendas_casa.py)."""
import random

from . import despensa_campo
from . import patio_casa as PC
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Opcion
from .subsistemas import Subsistema, registrar

MODOS = ("no", "sin_encargos", "normal")
AJ = Ajustes("venta_patio", {
    "tienda_pct": 65, "mercado_pct": 80, "confianza_pct": 15, "tope_dia": 12, "vender_horas": 0.25, "pollito_precio": 5, "gallina_precio": 11,
    "caja_max": 12, "confianza_venta": 2, "confianza_encargo": 10, "confianza_falla": 8, "charla_desde": 20,
    "encargo_dias": 12, "encargo_cada": 3, "pollitos_min": 2, "pollitos_max": 4, "pollitos_pago": 15, "verdura_min": 6, "verdura_max": 12, "verdura_pago": 4,
    "encargo_extra": 20,
}, {
    "mercados": ["mercado_pb", "sl_mercado"],
    "tiendas": ["tienda_paco", "horno_santelmo", "tienda_centro", "tienda_playa"],
    "sonidos_pollitos": ["pollitos"], "sonidos_gallinas": ["gallina"],
    "frases_vender": [tr("En {lugar} miran lo que traes y se lo quedan: {detalle}. Te pagan {euros}."), tr("Dejas en el mostrador {detalle}. Te pagan {euros}.")],
    "frases_aves": [tr("Abres la caja y todo el puesto se asoma. Se quedan con {detalle} y te pagan {euros}.")],
    "frases_charla": [tr("«Lo de casa se nota», te dicen. «Trae más cuando tengas»."), tr("Te cuentan cómo va el día y quién ha preguntado por tus huevos."),
                      tr("Os quedáis charlando un rato de gallinas, de lluvia y de lo caro que está todo.")],
    "frases_caja_pollitos": [tr("Metes los pollitos en una caja con paja: {n}. Ya puedes llevarlos al mercado.")],
    "frases_caja_gallina": [tr("Metes una gallina en la caja, con protestas. Ya puedes llevarla al mercado.")],
    "frases_soltar": [tr("Abres la caja en el patio y salen corriendo cada cual por su lado.")],
    "frases_aceptar": [tr("Te comprometes a llevar a {lugar} {que}. Tienes {dias} días.")],
    "frases_entrega_pollitos": [tr("Entregas los pollitos en {lugar}. Ya tienen quien los críe. Te pagan {euros}.")],
    "frases_entrega_verdura": [tr("Vacías la caja en {lugar}, y huele a campo. Te pagan {euros}.")],
    "frases_falla": [tr("No llegaste a tiempo con el encargo de {lugar}: {que}. Han tenido que buscarlo en otro sitio.")],
}, cero=("vender_horas", "confianza_pct", "confianza_venta", "confianza_encargo", "confianza_falla", "charla_desde", "encargo_cada", "encargo_extra"))


@registrar
class VentaPatio(Subsistema):
    nombre = "venta_patio"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def st(self):
        return self.j.venta_patio

    def modo(self):
        v = self.p.cfg["venta_patio"]
        return v if v in MODOS and not self.p.en_servidor else "no"

    def activa(self):
        return self.modo() != "no"

    def es_mercado(self, l):
        return l.id in AJ.lista("mercados")

    def compra_aqui(self, l):
        return self.es_mercado(l) or l.id in AJ.lista("tiendas")

    def confianza(self, l):
        return int(self.st().confianza.get(l.id, 0))

    def _confiar(self, lugar, n):
        c = self.st().confianza
        c[lugar] = max(0, min(100, int(c.get(lugar, 0)) + int(n)))

    def _error(self, frase):
        self.p.app.son("error")
        self.p.app.decir(frase, True)

    # ------------------------------------------------------------------ lo que se vende
    def verduras(self):
        """Los productos de la despensa que salen de un huerto o de un frutal."""
        return {str(e.get("producto") or e["id"]) for e in despensa_campo.CESTA if e["origen"] == "huerto"}

    def _lotes(self, ids):
        """Lo que llevas encima de esos productos, sin caducar, primero lo que antes caduca."""
        buenos = [x for x in self.p.encima() if not x.get("plato") and x.get("id") in ids and not (int(x.get("cad") or 0) and self.p.dia > int(x["cad"]))]
        return sorted(buenos, key=lambda x: int(x.get("cad") or 0) or 10 ** 9)

    def _sacar(self, ids, n):
        """Quita de la bolsa hasta n unidades. Devuelve {producto: cuántas}."""
        fuera = {}
        for x in self._lotes(ids):
            k = min(int(x["n"]), n)
            if k <= 0:
                break
            x["n"] = int(x["n"]) - k
            n -= k
            fuera[x["id"]] = fuera.get(x["id"], 0) + k
        self.p.j.encima[:] = [x for x in self.p.j.encima if int(x.get("n", 0)) > 0]
        return fuera

    def _factor(self, l):
        return AJ("mercado_pct" if self.es_mercado(l) else "tienda_pct") / 100.0 * (1 + AJ("confianza_pct") / 100.0 * self.confianza(l) / 100.0)

    def quedan_hoy(self, l):
        hecho = self.st().vendido.get(l.id) or [-1, 0]
        return max(0, AJ.entero("tope_dia") - (int(hecho[1]) if int(hecho[0]) == int(self.p.dia) else 0))

    def _cuantas(self, l):
        """(unidades que te compran ahora, lo que te pagan por ellas)."""
        quedan, valor, n = self.quedan_hoy(l), 0.0, 0
        for x in self._lotes(self.verduras() | {"huevos"}):
            k = min(int(x["n"]), quedan - n)
            valor += k * float((self.p.producto(x["id"]) or {}).get("precio", 1) or 1)
            n += k
        return n, max(1, int(valor * self._factor(l))) if n else 0

    def _charla(self, l):
        return " " + AJ.frase("frases_charla") if self.confianza(l) >= AJ("charla_desde") else ""

    def _cobrar(self, l, n, frase, sonido):
        self.p.pasar_horas(AJ("vender_horas"))
        self.p.dar_dinero(n)
        self.p.son(sonido, cat="interfaz", vol=0.6)
        self.p.app.decir(frase, True)

    def vender(self, l):
        n, pago = self._cuantas(l)
        if n <= 0:
            return self._error(tr("Ahora no te compran nada más."))
        fuera = self._sacar(self.verduras() | {"huevos"}, n)
        self.st().vendido[l.id] = [int(self.p.dia), AJ.entero("tope_dia") - self.quedan_hoy(l) + n]
        detalle = ", ".join(tr("{cosa} ({n})").format(cosa=self.p.producto(i)["nombre"].lower(), n=k) for i, k in fuera.items())
        frase = AJ.frase("frases_vender", lugar=l.nombre, detalle=detalle, euros=euros(pago)) + self._charla(l)
        self._confiar(l.id, AJ("confianza_venta"))
        self._cobrar(l, pago, frase, "dinero")

    # ------------------------------------------------------------------ la caja de las aves
    def en_caja(self):
        return len(self.st().pollitos) + int(self.st().gallinas)

    def caja_txt(self):
        st, partes = self.st(), []
        if st.pollitos:
            partes.append(tr("pollitos, {n}").format(n=len(st.pollitos)))
        if st.gallinas:
            partes.append(tr("gallinas, {n}").format(n=int(st.gallinas)))
        return "; ".join(partes)

    def coger_pollitos(self, l):
        patio, st = self.p.sis.patio_casa, self.st()
        n = min(len(patio.pollitos(l)), AJ.entero("caja_max") - self.en_caja())
        if n <= 0:
            return self._error(tr("En la caja no caben más aves."))
        st.pollitos = list(st.pollitos) + list(patio.pollitos(l)[:n])
        patio.patio(l)["pollitos"] = list(patio.pollitos(l)[n:])
        self.p.son(AJ.sonido("sonidos_pollitos"), cat="interfaz", vol=0.6)
        self.p.app.decir(AJ.frase("frases_caja_pollitos", n=n), True)

    def coger_gallina(self, l):
        patio, st = self.p.sis.patio_casa, self.st()
        if self.en_caja() >= AJ.entero("caja_max"):
            return self._error(tr("En la caja no caben más aves."))
        if patio.gallinas(l) <= 0:
            return
        patio.patio(l)["gallinas"] = patio.gallinas(l) - 1
        st.gallinas = int(st.gallinas) + 1
        self.p.son(AJ.sonido("sonidos_gallinas"), cat="interfaz", vol=0.6)
        self.p.app.decir(AJ.frase("frases_caja_gallina"), True)

    def soltar(self, l):
        patio, st = self.p.sis.patio_casa, self.st()
        if patio.aves(l) + self.en_caja() > patio.caben(l):
            return self._error(tr("En el gallinero no caben más aves."))
        pt = patio.patio(l)
        pt["pollitos"] = list(patio.pollitos(l)) + list(st.pollitos)
        pt["gallinas"] = patio.gallinas(l) + int(st.gallinas)
        st.pollitos, st.gallinas = [], 0
        self.p.son(AJ.sonido("sonidos_gallinas"), cat="interfaz", vol=0.6)
        self.p.app.decir(AJ.frase("frases_soltar"), True)

    def _valor_aves(self, l):
        st = self.st()
        f = 1 + AJ("confianza_pct") / 100.0 * self.confianza(l) / 100.0
        return int(len(st.pollitos) * AJ("pollito_precio") * f + int(st.gallinas) * min(AJ("gallina_precio") * f, PC.AJ("gallina_precio")))

    def vender_aves(self, l):
        st = self.st()
        if not self.en_caja():
            return
        pago, sonido = self._valor_aves(l), AJ.sonido("sonidos_pollitos" if st.pollitos else "sonidos_gallinas")
        frase = AJ.frase("frases_aves", detalle=self.caja_txt(), euros=euros(pago)) + self._charla(l)
        st.pollitos, st.gallinas = [], 0
        self._confiar(l.id, AJ("confianza_venta"))
        self._cobrar(l, pago, frase, sonido)

    # ------------------------------------------------------------------ los encargos
    def oferta(self, l):
        """El encargo que te harían hoy en ese sitio, o None. El mismo durante todo el día."""
        st = self.st()
        if self.modo() != "normal" or st.encargo or int(self.p.dia) < int(st.libre):
            return None
        que = "pollitos" if self.es_mercado(l) and self.puede_haber_pollitos() else "verdura"
        if que == "verdura" and not self.verduras():
            return None
        azar = random.Random(f"{self.j.semilla}-{self.p.dia}-encargo-patio-{l.id}")
        a = max(1, AJ.entero(que + "_min"))
        n = azar.randint(a, max(a, AJ.entero(que + "_max")))
        return {"que": que, "lugar": l.id, "n": n, "pago": AJ.entero("encargo_extra") + n * AJ.entero(que + "_pago"), "hasta": int(self.p.dia) + max(1, AJ.entero("encargo_dias"))}

    def puede_haber_pollitos(self):
        """Ya tienes alguno, o está en época de criar: un encargo que no se puede cumplir no se hace."""
        p, patio = self.p, self.p.sis.patio_casa
        if self.st().pollitos or any(x.get("pollitos") for x in self.j.patio_casa.casas.values()):
            return True
        cria = p.cfg["patio_cria"]
        return patio.activa() and (cria == "facil" or (cria == "normal" and PC.TM.estacion(p) in ("primavera", "verano")))

    def que_txt(self, e):
        return (tr("pollitos, {n}") if e["que"] == "pollitos" else tr("fruta o verdura, {n} unidades")).format(n=e["n"])

    def llevas(self, e):
        return len(self.st().pollitos) if e["que"] == "pollitos" else sum(int(x["n"]) for x in self._lotes(self.verduras()))

    def aceptar(self, l):
        e = self.oferta(l)
        if e is None:
            return
        self.st().encargo = e
        self.p.son("papel", cat="interfaz", vol=0.6)
        self.p.app.decir(AJ.frase("frases_aceptar", lugar=l.nombre, que=self.que_txt(e), dias=e["hasta"] - int(self.p.dia)), True)

    def _fin(self):
        self.st().encargo = {}
        self.st().libre = int(self.p.dia) + AJ.entero("encargo_cada")

    def entregar(self, l):
        st, e = self.st(), self.st().encargo
        if not e or e["lugar"] != l.id:
            return
        if self.llevas(e) < e["n"]:
            return self._error(tr("Todavía no lo llevas todo: tienes {a} de {b}.").format(a=self.llevas(e), b=e["n"]))
        if e["que"] == "pollitos":
            st.pollitos = list(st.pollitos)[e["n"]:]
        else:
            self._sacar(self.verduras(), e["n"])
        self._fin()
        self._confiar(l.id, AJ("confianza_encargo"))
        self._cobrar(l, e["pago"], AJ.frase("frases_entrega_" + e["que"], lugar=l.nombre, euros=euros(e["pago"])),
                     AJ.sonido("sonidos_pollitos") if e["que"] == "pollitos" else "dinero")

    def dejar(self, l):
        self._confiar(l.id, -AJ("confianza_falla"))
        self._fin()
        self.p.app.decir(tr("Dices que al final no puedes. No les hace gracia, pero lo entienden."), True)

    def _al_dia(self, dia=None):
        e = self.st().encargo
        if not e or not self.activa():
            return
        l = self.p.lug(e["lugar"])
        if l is None:                                            # de un mod que ya no está
            self._fin()
        elif int(self.p.dia) > int(e["hasta"]):
            self._confiar(l.id, -AJ("confianza_falla"))
            self.p.decir(AJ.frase("frases_falla", lugar=l.nombre, que=self.que_txt(e)))
            self._fin()

    def agenda(self):
        """[(clave, día, texto, lugar)] para la agenda del móvil."""
        e = self.st().encargo
        l = self.p.lug(e["lugar"]) if e and self.activa() else None
        return [("venta_patio", int(e["hasta"]), tr("Último día para llevar a {lugar} {que}").format(lugar=l.nombre, que=self.que_txt(e)), l.id)] if l is not None else []

    # ------------------------------------------------------------------ los menús
    def opciones_patio(self, l, hacer):
        """En el menú del patio: meter aves en la caja, o soltarlas (también con la opción apagada, para no perderlas)."""
        patio, out = self.p.sis.patio_casa, []
        if self.activa():
            if patio.pollitos(l):
                out.append(Opcion(tr("Meter los pollitos en una caja para venderlos"), hacer(self.coger_pollitos), callado=True,
                                  ayuda=tr("Los llevas contigo y los vendes en un mercado, o los entregas si te los han encargado. En la caja no crecen.")))
            if patio.gallinas(l):
                out.append(Opcion(tr("Meter una gallina en una caja para venderla"), hacer(self.coger_gallina), callado=True,
                                  ayuda=tr("La llevas contigo y la vendes en un mercado. Cada vez, una.")))
        if self.en_caja():
            out.append(Opcion(tr("Soltar en el patio lo que llevas en la caja: {que}").format(que=self.caja_txt()), hacer(self.soltar), callado=True,
                              ayuda=tr("Vuelven al gallinero, si hay sitio.")))
        return out

    def opciones_lugar(self, l):
        """En un mercado o en una tienda de alimentación."""
        if not self.activa() or not self.compra_aqui(l):
            return []

        def hacer(fn):
            def f():
                fn(l)
                pila = self.p.app.pila
                if hasattr(pila[-1], "refrescar"):
                    pila[-1].refrescar(False)
            return f
        out, e = [], self.st().encargo
        n, pago = self._cuantas(l)
        if n:
            out.append(Opcion(tr("Vender huevos, fruta y verdura: {n} unidades, {e}. Confianza {c} de 100").format(n=n, e=euros(pago), c=self.confianza(l)), hacer(self.vender), callado=True,
                              ayuda=tr("De lo que llevas en la bolsa de la compra. Aquí te compran {t} unidades al día, y con confianza pagan mejor.").format(t=AJ.entero("tope_dia"))))
        elif not self.quedan_hoy(l) and self._lotes(self.verduras() | {"huevos"}):
            out.append(Opcion(tr("Hoy ya no te compran más huevos, fruta ni verdura"), ayuda=tr("Vuelve mañana, o prueba en otro sitio.")))
        if self.es_mercado(l) and self.en_caja():
            out.append(Opcion(tr("Vender las aves de la caja: {que}. {e}").format(que=self.caja_txt(), e=euros(self._valor_aves(l))), hacer(self.vender_aves), callado=True,
                              ayuda=tr("Las vendes todas. Si tienes un encargo de pollitos, entrégalo antes.")))
        if e and e["lugar"] == l.id:
            out.append(Opcion(tr("Entregar el encargo: {que}. Llevas {a}. Pagan {e}").format(que=self.que_txt(e), a=self.llevas(e), e=euros(e["pago"])), hacer(self.entregar), callado=True,
                              ayuda=tr("Días que quedan: {n}. Los pollitos se llevan en la caja, y la fruta y la verdura, en la bolsa de la compra.").format(n=max(0, e["hasta"] - int(self.p.dia)))))
            out.append(Opcion(tr("Decir que no puedes con el encargo"), hacer(self.dejar), callado=True, ayuda=tr("Pierdes algo de confianza aquí.")))
        o = self.oferta(l)
        if o:
            out.append(Opcion(tr("Aceptar un encargo: {que}. Pagan {e}").format(que=self.que_txt(o), e=euros(o["pago"])), hacer(self.aceptar), callado=True,
                              ayuda=(tr("Buscan pollitos para quien quiere empezar un corral. Nacen en el patio de tu casa, si tienes un gallo y alguna gallina.") if o["que"] == "pollitos" else
                                     tr("Quieren una caja de género fresco. Vale cualquier fruta o verdura de tu patio, de tu huerto o de tus frutales."))
                              + " " + tr("Tienes {n} días. Cuando se acerca la fecha, sale en la agenda del móvil.").format(n=o["hasta"] - int(self.p.dia))))
        return out


def opciones(si_no, lista_p, D):
    return [lista_p("venta_patio", tr("Vender lo que da tu casa"), {"no": tr("no"), "sin_encargos": tr("sí, sin encargos"), "normal": tr("sí, con encargos")},
                    tr("Con lo de serie, en los mercados y en las tiendas de alimentación puedes vender los huevos, la fruta y la verdura que llevas en la bolsa, y en los mercados, "
                       "los pollitos y las gallinas del patio de tu casa. Cada sitio te va teniendo confianza y paga mejor, y a veces te hacen un encargo. "
                       "Puedes quitar los encargos, o todo. Solo sin conexión."))]
