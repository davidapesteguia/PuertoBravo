"""Las pantallas del oficio de mecánico y de tu propio taller (issue 72, versión 1.8.1; talleres.py).

El turno se juega en una pantalla con teclas (PantallaTaller), como las faenas de la mina (faenas.py), y las decisiones se
toman en menús pequeños, como en el mostrador (dependiente.py):

- C, lo que dijo el cliente; 1, arrancar y escuchar el motor; 2, una prueba corta por la calle; 3, la máquina de
  diagnosis; 4, mirar y tocar; D, decir qué tiene. E sube y baja el elevador, H abre la estantería de las herramientas y
  P la de las piezas: en las dos, al moverte suena cada cosa, e Intro la coge. Intro hace lo que toca: el presupuesto,
  el paso siguiente de desmontar o de montar, probarlo y entregarlo, la tarea de entre coches o el coche siguiente.
- Tabulador dice cómo vas, N repite lo último, F1 las teclas y Escape el menú para seguir o dejarlo.

La lógica del turno (Turno) no sabe nada de teclas: la pantalla la maneja, y las pruebas también. El mismo turno sirve
para un trabajo suelto sin cliente: montar tú una mejora en tu coche, ponerlo a punto o una fase de una restauración.
"""
from .i18n import tr
import random

import pygame

from . import talleres as T
from . import taller_red as TR
from . import mecanico_mas as MM, taller_pistas as TP
from . import sistemas, tuneo
from .talleres import AJ, euros, paso_txt
from .menus import Menu, Opcion
from .taller_restaurar import chatarras_hoy, precio_chatarra, precio_restaurado, menu_restaurar, vender_restaurado, quedar_restaurado  # noqa: F401

INTRO = (pygame.K_RETURN, pygame.K_KP_ENTER)
NOMBRES_PRUEBA = {"motor": tr("arrancar y escuchar el motor"), "carretera": tr("una prueba corta por la calle"),
                  "diagnosis": tr("la máquina de diagnosis"), "vista": tr("mirar y tocar")}
PRECIOS_TXT = {"bajos": tr("bajos"), "normales": tr("normales"), "altos": tr("altos")}
MODELOS_CLIENTE = ("utilitario", "sedan", "furgoneta", "deportivo", "todoterreno", "pickup", "descapotable", "moto")


def _may(t):
    t = str(t).lstrip()
    return t[:1].upper() + t[1:]


def _frase(lista, rng, **kw):
    t = rng.choice(lista) if lista else ""
    for k, v in kw.items():
        t = t.replace("{" + k + "}", str(v))
    return t


# ============================================================================ el turno, sin pantalla
class Turno:
    """El estado de un turno en el taller. Cada método devuelve la frase que hay que decir."""

    def __init__(self, p, l, propio=None, suelto=None, rng=None, coche_nombre=None):
        self.p, self.l = p, l
        self.info = T.info(l)
        self.propio = propio                                     # el estado de tu taller (talleres.tal_mio), o None
        self.suelto = suelto                                     # una avería sin cliente: tu mejora, tu puesta a punto, una restauración
        self.rng = rng or random.Random()
        self.maquinas = p.tal_maquinas(l)
        self.clases = p.tal_clases(l)
        self.vehiculo = "tractor" if self.info["especialidad"] == "agricola" else "coche"
        self.jefe = self.info["jefe"] or tr("tu jefe")
        self.companero = self.info["companero"] or tr("tu compañero")
        self.minutos = 0.0
        self.n = 1 if suelto else self.rng.randint(*sorted((AJ.entero("coches_min"), AJ.entero("coches_max"))))
        if propio and not suelto:
            self.n += int(max(0.0, float(propio.get("fama", 50)) - AJ("coches_fama")) // 15)
        self.cola = list(propio.get("cola") or []) if propio and not suelto else []
        self.atendidos = self.hechos = self.contentos = self.enfadados = 0
        self.errores = self.tareas_hechas = self.tareas_mal = 0
        self.cobrado = self.coste_piezas = self.propinas = self.primas = 0
        self.notas = []
        self.coche = None
        self.mano = None                                         # la herramienta que llevas en la mano
        self.pieza_mano = None                                   # la pieza nueva que has cogido
        self.elevado = False
        self.tarea = None
        self.terminado = False
        self.coche_nombre = coche_nombre
        # más formas de trabajar y dejar las herramientas (1.8.4, mecanico_mas.py)
        self.modo = "normal"                                     # normal, medio, noche, suelto_taller, domicilio o chapuza
        self.n_base = self.n                                     # los coches del turno, sin las horas extra
        self.extra = self.extra_hechos = self.urgentes = self.entregados = self.facturado = self.usadas = 0
        self.ultimo_contento = False
        self.fijas = []                                          # las averías que entran sí o sí (a domicilio, una chapuza)
        self.cliente_fijo = None
        self.llega_txt = self.inicio_txt = ""
        self.precio_fijo = None                                  # el precio ya hablado: sin presupuesto
        self.clases_diag = None                                  # entre qué averías se elige al diagnosticar
        self.sin_tareas = False
        self.con_caja = False                                    # solo con las herramientas de tu caja
        self.oferta = None
        self.banco = []                                          # lo que has dejado en el banco o el carrito (o en el suelo)
        self.olvidada = None                                     # lo que se ha quedado dentro del vano del motor
        self.perdidas = []
        self.aviso_suelo = False                                 # a domicilio, el aviso de lo que se queda en el suelo, una vez

    # ------------------------------------------------------------------ utilidades
    def son(self, nombre, **kw):
        if nombre:
            self.p.son(nombre, cat="interfaz", **kw)

    def gastar(self, minutos):
        self.minutos += minutos
        if self.coche:
            self.coche["minutos"] += minutos
            if self.coche["fase"] == "diagnostico":
                self.coche["espera"] += minutos

    def quedan(self):
        return max(0, self.n - self.atendidos - (1 if self.coche else 0))

    def tiene(self, maquina):
        return maquina in self.maquinas

    def cliente_nombre(self):
        c = self.coche
        if not c or not c.get("cliente"):
            return tr("el cliente")
        if c["cliente"].get("propio"):                           # un nombre propio, a domicilio o en una chapuza
            return c["cliente"]["nombre"]
        return c["cliente"]["nombre"][:1].lower() + c["cliente"]["nombre"][1:]

    # ------------------------------------------------------------------ llega un coche
    def _modelo_nombre(self):
        if self.vehiculo == "tractor":
            return tr("tractor")
        ids = [m for m in MODELOS_CLIENTE if m in self.p.modelos] or list(self.p.modelos)[:1]
        mo = self.p.modelos.get(self.rng.choice(ids)) if ids else None
        return (mo or {}).get("nombre", tr("coche")).lower()

    def _elegir_averia(self):
        while self.fijas:                                        # a domicilio o en una chapuza, la del aviso
            a = T.averia(self.fijas.pop(0))
            if a:
                return a, False
        while self.cola:                                         # lo que te ha traído tu grúa entra el primero
            a = T.averia(self.cola.pop(0))
            if self.propio is not None and self.propio.get("cola"):
                self.propio["cola"].pop(0)
            if a:
                return a, True
        clases = [c for c in self.clases if c not in ("propia", "restauracion") and (c != "tuneo" or self.propio is not None)]
        lista = T.averias_de(clases, self.vehiculo)
        if self.vehiculo == "tractor" and self.rng.random() < 0.6:
            lista = [a for a in lista if a["clase"] == "tractor"] or lista
        elif self.vehiculo != "tractor":
            lista = [a for a in lista if a["clase"] != "tractor"] or lista
        tuneo_ = [a for a in lista if a["clase"] == "tuneo"]
        if tuneo_ and len(tuneo_) < len(lista):                  # en tu taller, viene a tunear uno de cada tantos, haya los trabajos que haya
            lista = tuneo_ if self.rng.random() * 100 < AJ("tuneo_pct") else [a for a in lista if a["clase"] != "tuneo"]
        if not lista:
            return T.AVERIAS[0], False
        a = self.rng.choice(lista)
        return (T.averia_nivel(a, self.rng.randint(1, len(a["niveles"]))) if a.get("niveles") else a), False

    def nuevo_coche(self):
        """Entra el siguiente coche y su dueño cuenta lo que le pasa. Devuelve la frase, o la de que no entra nadie más."""
        if self.coche or self.tarea:
            return ""
        if self.suelto:
            if self.atendidos:
                return ""
            a = self.suelto
            self.coche = self._coche(a, None, self.coche_nombre or tr("coche"), False)
            self.coche["fase"] = "desmontar"
            self.coche["precio"] = 0
            return tr("{trabajo}. {sintoma}").format(trabajo=a["trabajo"], sintoma=a["sintomas"][0]) + " " + self._que_toca()
        if self.propio is None and self.modo in ("normal", "medio", "noche") and hasattr(self.p, "tlr_siguiente"):     # en un servidor: el coche de otro jugador entra el primero
            texto = self.p.tlr_siguiente(self)
            if texto:
                return texto
        if self.atendidos >= self.n:
            return AJ.frase("frases_sin_coches", self.rng)
        a, remolcado = self._elegir_averia()
        pesos = [max(0.0, c["peso"]) or 0.01 for c in T.CLIENTES]
        cl = self.cliente_fijo or self.rng.choices(T.CLIENTES, weights=pesos)[0]
        modelo = self._modelo_nombre()
        self.coche = c = self._coche(a, cl, modelo, remolcado)
        self.son("arranque" if self.vehiculo == "coche" else "motor_tractor", vol=0.5)
        if remolcado:
            partes = [tr("El {coche} que remolcaste con tu grúa está en la puerta. Su dueño llama por teléfono:").format(coche=modelo)]
        else:
            llega = AJ.frase("frases_llega_tractor", self.rng) if self.vehiculo == "tractor" else AJ.frase("frases_llega", self.rng, coche=modelo)
            if self.llega_txt:
                llega = self.llega_txt.replace("{coche}", modelo)
            partes = [llega, _frase(cl["entra"], self.rng)]
        partes.append("«" + self.rng.choice(a["sintomas"]).rstrip("»«") + "»")
        partes.append(MM.al_llegar(self, c))                     # urgente, de noche; de horas extra
        if a["clase"] == "tuneo":
            c["fase"] = "presupuesto"
            partes.append(tr("Sabe lo que quiere: Intro para el presupuesto."))
        else:
            partes.append(tr("Encuentra tú la avería: 1, 2, 3 y 4 para las pruebas, y D para decir qué tiene."))
        return " ".join(x for x in partes if x)

    def _coche(self, a, cl, modelo, remolcado):
        clase = cl["clase"] if cl else "normal"
        paciencia = (cl or {}).get("paciencia") or (AJ("paciencia_prisa") if clase == "prisa" else AJ("paciencia"))
        return {"averia": a, "cliente": cl, "clase": clase, "modelo": modelo, "fase": "diagnostico", "pruebas": [], "mal": 0, "nota": 100.0,
                "precio": 0, "minutos": 0.0, "espera": 0.0, "paciencia": float(paciencia), "promesa": None, "gratis": False, "engano": False,
                "desmontados": 0, "montados": 0, "candidatas": None, "remolcado": remolcado, "aviso": False, "propina": 1.0}

    def sintoma_txt(self):
        c = self.coche
        if not c:
            return tr("No hay ningún coche en el taller.") + (" " + self.tarea_txt() if self.tarea else "")
        a = c["averia"]
        t = tr("Un {coche}. ").format(coche=c["modelo"])
        if c.get("red"):
            t += tr("Es de {cliente}, otro jugador: {dano} por ciento de daño. ").format(cliente=c["red"]["cliente"], dano=c["red"]["dano"])
        elif c["cliente"]:
            t += tr("{cliente}, que dice: «{sintoma}»").format(cliente=_may(c["cliente"]["nombre"]), sintoma=a["sintomas"][0].rstrip("»«")) + ". "
        else:
            t += a["trabajo"] + ". "
        return t + self._que_toca()

    def _que_toca(self):
        c = self.coche
        f = c["fase"]
        if f == "diagnostico":
            hechas = ", ".join(NOMBRES_PRUEBA[x] for x in c["pruebas"])
            return tr("Toca encontrar la avería.") + (" " + tr("Ya has probado: {lista}.").format(lista=hechas) if hechas else "")
        if f == "presupuesto":
            return tr("Toca darle el presupuesto: Intro.")
        if f in ("desmontar", "montar"):
            a = c["averia"]
            lista = a["desmontar"] if f == "desmontar" else a["montar"]
            hecho = c["desmontados"] if f == "desmontar" else c["montados"]
            t = (tr("Desmontando: paso {n} de {total}.") if f == "desmontar" else tr("Montando: paso {n} de {total}.")).format(n=hecho + 1, total=len(lista))
            mano = T.herramienta(self.mano)
            t += " " + (tr("En la mano llevas {h}.").format(h=mano["nombre"].lower()) if mano else tr("No llevas ninguna herramienta en la mano.")) + TP.en_paso(self)
            if f == "montar":
                pz = T.pieza(self.pieza_mano)
                if c["averia"]["pieza"]:
                    t += " " + (tr("Tienes {p}.").format(p=pz["nombre"].lower()) if pz else tr("Aún no tienes la pieza nueva."))
            if self.elevado:
                t += " " + tr("El coche está en el elevador.")
            return t
        if f == "probar":
            return tr("Está montado: Intro para probarlo y entregarlo.") + MM.pista_probar(self)
        return ""

    # ------------------------------------------------------------------ las pruebas
    def probar(self, que):
        """Una prueba para encontrar la avería. Devuelve la frase; suena lo que se oye."""
        c = self.coche
        if c and c["fase"] == "probar" and que == "vista" and not c.get("red"):
            return MM.mirar_vano(self)                           # repasar el vano del motor por si te dejas algo (1.8.4)
        if not c or c["fase"] != "diagnostico":
            self.p.app.son("menu_borde")
            return tr("Ahora no hay nada que diagnosticar.") if not c else tr("Eso ya está diagnosticado.")
        if que == "diagnosis" and not self.tiene("diagnosis"):
            self.p.app.son("error")
            return tr("No llevas máquina de diagnosis en tu caja.") if self.con_caja else tr("En este taller no hay máquina de diagnosis.")
        if que == "carretera" and self.vehiculo == "tractor" and c["averia"]["clase"] == "tractor":
            que = "motor"                                    # el tractor no sale a la calle: se prueba en el patio
        a = c["averia"]
        self.gastar(AJ("min_" + que))
        if que not in c["pruebas"]:
            c["pruebas"].append(que)
        revela = que in a["pruebas"]
        if que == "motor":
            if revela and a["sonido"]:
                self.son(a["sonido"], vol=0.8)
                t = AJ.frase("frases_motor_mal", self.rng)
            else:
                self.son("ralenti_sano" if self.vehiculo == "coche" else "motor_tractor", vol=0.7)
                t = AJ.frase("frases_motor_bien", self.rng)
        elif que == "carretera":
            if revela and a["sonido"]:
                self.son(a["sonido"], vol=0.8)
                t = AJ.frase("frases_carretera_mal", self.rng)
            else:
                self.son("rodadura", vol=0.5)
                t = AJ.frase("frases_carretera_bien", self.rng)
        elif que == "diagnosis":
            self.son("diagnosis_pitido", vol=0.7)
            if a["codigo"] and revela:
                t = AJ.frase("frases_diagnosis_codigo", self.rng, codigo=" ".join(a["codigo"]), texto=a["codigo_txt"])
            else:
                t = AJ.frase("frases_diagnosis_nada", self.rng)
        else:
            if revela and a["vista"]:
                self.son(a["sonido_vista"], vol=0.8)
                t = a["vista"]
            else:
                t = AJ.frase("frases_vista_bien", self.rng)
        if revela and self.p.tal_mecanica() >= AJ("pista_mecanica"):
            t += " " + AJ.frase("frases_pista_oido", self.rng, averia=a["nombre"].lower())
        return (t + " " + self._paciencia()).strip()

    def _paciencia(self):
        c = self.coche
        if not c or not c["cliente"] or c["fase"] != "diagnostico" or c.get("red"):
            return ""
        if c["espera"] > c["paciencia"]:
            return self._se_va(AJ.frase("frases_diagnostico_se_va", self.rng))
        if c["espera"] > c["paciencia"] * 0.6 and not c["aviso"]:
            c["aviso"] = True
            return tr("{cliente} resopla y mira el reloj.").format(cliente=_may(self.cliente_nombre()))
        return ""

    def candidatas(self):
        """Las averías entre las que eliges al diagnosticar: la buena y otras que podrían ser, siempre las mismas para este coche."""
        c = self.coche
        if c is None:
            return []
        if c["candidatas"] is None:
            a = c["averia"]
            clases = self.clases_diag or (("tractor", "pequena") if self.vehiculo == "tractor" else ("pequena", "grande", "chapa"))
            otras = [x for x in T.AVERIAS if x["clase"] in clases and x["id"] != a["id"]]
            self.rng.shuffle(otras)
            lista = otras[:4] + [a]
            self.rng.shuffle(lista)
            c["candidatas"] = [x["id"] for x in lista]
        return [T.averia(x) for x in c["candidatas"] if T.averia(x)]

    def diagnosticar(self, aid):
        """Dices qué tiene. Si aciertas, pasas al presupuesto; si no, pierdes tiempo y el cliente se impacienta."""
        c = self.coche
        if not c or c["fase"] != "diagnostico":
            return ""
        a = c["averia"]
        if aid != a["id"]:
            c["mal"] += 1
            self.errores += 1
            c["nota"] -= AJ("nota_mal_diagnostico")
            self.gastar(AJ("min_mal_diagnostico"))
            self.p.app.son("error")
            if c["mal"] >= AJ.entero("diagnosticos_max") and not c.get("red"):
                return self._se_va(AJ.frase("frases_diagnostico_se_va", self.rng))
            return (AJ.frase("frases_diagnostico_mal", self.rng, cliente=_may(self.cliente_nombre())) + " " + self._paciencia()).strip()
        if c.get("red"):                                         # el coche de otro jugador: el precio ya lo ha puesto el servidor
            c["fase"] = "desmontar"
            c["precio"] = c["red"]["precio"]
            self.p.tlr_enviar("diagnostico", trabajo=c["red"]["trabajo"], averia=a["id"])
            self.p.app.son("menu_ok")
            return (AJ.frase("frases_diagnostico_bien", self.rng, cliente=_may(self.cliente_nombre())) + " " +
                    tr("El precio lo ha puesto el servidor: {euros}. Manos a la obra: busca la herramienta en la estantería, tecla H, y luego Intro para cada paso.").format(euros=euros(c["precio"])) + TP.al_empezar(self))
        if a["requiere"] and not self.tiene(a["requiere"]):
            m = T.maquina(a["requiere"])
            texto = tr("Es {averia}, pero aquí no se puede hacer: hace falta {maquina}. Le mandas a otro taller.").format(
                averia=a["nombre"].lower(), maquina=(m["nombre"].lower() if m else a["requiere"]))
            self.son("cliente_contento", vol=0.4)
            return texto + " " + self._fin_coche()
        if self.precio_fijo is not None:                         # a domicilio o en una chapuza el precio ya está hablado
            c["fase"] = "desmontar"
            c["precio"] = int(self.precio_fijo)
            self.p.app.son("menu_ok")
            return (AJ.frase("frases_diagnostico_bien", self.rng, cliente=_may(self.cliente_nombre())) + " " +
                    tr("Manos a la obra: tu caja de herramientas, tecla H, y luego Intro para cada paso.") + TP.al_empezar(self))
        c["fase"] = "presupuesto"
        self.p.app.son("menu_ok")
        return AJ.frase("frases_diagnostico_bien", self.rng, cliente=_may(self.cliente_nombre())) + " " + tr("Ahora, el presupuesto: Intro.")

    # ------------------------------------------------------------------ el presupuesto
    def precio_lista(self):
        a = self.coche["averia"]
        precio = a["precio"]
        if self.propio is not None:
            precio *= 1.0 + {"bajos": -AJ("precios_bajos"), "altos": AJ("precios_altos")}.get(self.propio.get("precios"), 0.0) / 100.0
        return max(1, int(round(precio)))

    def opciones_presupuesto(self):
        """[(clave, texto, ayuda)] según el cliente."""
        c = self.coche
        if not c or c["fase"] != "presupuesto":
            return []
        a, precio, clase = c["averia"], self.precio_lista(), c["clase"]
        ops = [("lista", tr("Decirle el precio: {trabajo}, {euros}").format(trabajo=a["trabajo"].lower(), euros=euros(precio)),
                tr("Lo que cuesta, sin más."))]
        if clase == "prisa":
            ops = [("verdad", tr("Decirle la verdad: {trabajo}, {euros}, y unos {min} minutos").format(trabajo=a["trabajo"].lower(), euros=euros(precio), min=a["minutos"]),
                    tr("Si es mucho rato, puede que se vaya, pero no se llevará un chasco.")),
                   ("prometer", tr("Prometerle que en media hora lo tiene"), tr("Se queda contento ahora. Si tardas más, se enfadará.")),
                   ("delante", tr("Pasarlo delante de todo y ponerte ya"), tr("Lo agradece, y deja mejor propina."))]
        elif clase == "barato":
            ops += [("desguace", tr("Ponerle una pieza de desguace, más barata: {euros}").format(euros=euros(precio * AJ("desguace_pct") / 100.0)),
                     tr("Le sale más barato, pero el arreglo no queda igual de bien: cuenta un poco menos en tu nota.")),
                    ("descuento", tr("Hacerle un {n} por ciento de descuento").format(n=AJ.entero("descuento_pct")), tr("Se va contento, y se gana algo menos."))]
        elif clase == "desconfiado":
            ops += [("ensenar", tr("Enseñarle la pieza gastada y explicárselo"), tr("Lleva un rato, pero se convence: el precio es justo.")),
                    ("descuento", tr("Bajarle el precio para que se quede"), tr("Se queda, aunque se gane menos.")),
                    ("echar", tr("Decirle que vaya a otro sitio"), tr("Se va con el coche sin arreglar, y no contento."))]
        elif clase == "mayor":
            ops = [("explicar", tr("Explicárselo despacio, con paciencia"), tr("Lleva un rato, pero se va encantada y sube tu prestigio.")),
                   ("lista", tr("Darle el precio sin más: {euros}").format(euros=euros(precio)), tr("Lo acepta, pero no se entera de nada.")),
                   ("enganar", tr("Cobrarle de más, total no se entera"), tr("Ganas más, pero está muy feo: baja tu prestigio, y si alguien se da cuenta, tu nota."))]
        elif clase == "pandillero":
            ops = [("firme", tr("Decirle con firmeza que se paga: {euros}").format(euros=euros(precio)), tr("Con fama en la calle, paga. Si no, puede ponerse violento.")),
                   ("gratis", tr("Hacérselo gratis, por no buscarte líos"), tr("No hay pelea, pero no cobras nada y en el taller no gusta.")),
                   ("policia", tr("Llamar a la policía"), tr("Se va antes de que lleguen, sin arreglar y con malas pulgas."))]
            if self.propio is None:
                ops.append(("jefe", tr("Que lo hable con {jefe}").format(jefe=self.jefe), tr("Tu jefe lo arregla a su manera: cobra la mitad y no hay líos.")))
        else:
            ops.append(("descuento", tr("Hacerle un {n} por ciento de descuento").format(n=AJ.entero("descuento_pct")), tr("Se va más contento, y se gana algo menos.")))
        if a["clase"] == "tuneo":
            ops = [o for o in ops if o[0] not in ("desguace", "ensenar")]
        return ops

    def presupuesto(self, clave):
        c = self.coche
        if not c or c["fase"] != "presupuesto":
            return ""
        a, precio = c["averia"], self.precio_lista()
        rng = self.rng
        t = ""
        acepta = True
        if clave == "verdad":
            if a["minutos"] > AJ("paciencia_prisa") and rng.random() < 0.5:
                acepta = False
                t = tr("«¿Tanto? No puedo esperar». Se va, pero te agradece que se lo digas claro.")
                c["nota"] = 60
                return t + " " + self._fin_coche()
            t = tr("«Bueno, si es lo que hay, espero»."); c["precio"] = precio
        elif clave == "prometer":
            c["promesa"] = AJ("prisa_promesa"); c["precio"] = precio
            t = tr("«¡Perfecto! Media hora, ni un minuto más»."); c["paciencia"] = AJ("prisa_promesa")
        elif clave == "delante":
            c["precio"] = precio; c["propina"] = 1.5; c["nota"] += 5
            t = tr("Lo pasas delante de todo. «Así se trabaja»."); self.gastar(-5)
        elif clave == "desguace":
            c["precio"] = int(precio * AJ("desguace_pct") / 100.0); c["nota"] -= 10
            t = tr("«Eso, eso, lo más barato». Le pones una pieza de desguace.")
        elif clave == "descuento":
            c["precio"] = int(precio * (1 - AJ("descuento_pct") / 100.0)); c["nota"] += 3
            t = tr("«Hombre, así sí». Acepta.")
        elif clave == "ensenar":
            self.gastar(AJ("min_explicar")); c["precio"] = precio; c["nota"] += 5
            self.son("chapa_martillo", vol=0.3)
            t = tr("Le enseñas la pieza gastada y le explicas por qué falla. Se calla, asiente y acepta el precio.")
        elif clave == "echar":
            self.enfadados += 1
            self.son("cliente_enfadado", vol=0.6)
            return _frase((c["cliente"] or {}).get("enfado") or [tr("Se va.")], rng) + " " + self._fin_coche(contar=False)
        elif clave == "explicar":
            self.gastar(AJ("min_explicar")); c["precio"] = precio; c["nota"] += 8
            self.p.cambiar_ciudadania(AJ("prestigio_mayor"))
            t = tr("Se lo explicas despacio, con un dibujo en un papel. «Ahora sí lo entiendo, criatura». Acepta encantada.")
        elif clave == "enganar":
            c["precio"] = int(precio * 1.5); c["engano"] = True
            self.p.cambiar_ciudadania(-AJ("prestigio_engano"))
            t = tr("Le dices un precio que no es. Paga sin rechistar. No es algo de lo que presumir.")
        elif clave == "firme":
            if rng.random() * 100 < AJ("pandillero_paga") + self.p.j.reputacion / 2:
                c["precio"] = precio
                t = tr("Le miras a los ojos y no te mueves. «Vale, vale, pagaré». Te ha respetado.")
            else:
                self.p.j.salud = max(1.0, self.p.j.salud - AJ("pandillero_dano"))
                self.son("golpe", vol=0.7)
                self.enfadados += 1
                return tr("Te da un empujón contra el banco de trabajo y se va con el coche sin arreglar. Te has llevado un golpe.") + " " + self._fin_coche(contar=False)
        elif clave == "gratis":
            c["precio"] = 0; c["gratis"] = True; c["nota"] -= 15
            t = tr("Se lo haces gratis. Sonríe torcido: «Así me gusta». A tu jefe no le hará ninguna gracia.") if self.propio is None else tr(
                "Se lo haces gratis. Sonríe torcido: «Así me gusta». Te toca poner las piezas.")
        elif clave == "policia":
            self.gastar(20)
            self.son("movil", vol=0.6)
            return tr("Coges el teléfono y, antes de que marques, se va quemando rueda: «Esto no queda así».") + " " + self._fin_coche(contar=False)
        elif clave == "jefe":
            c["precio"] = precio // 2
            t = tr("{jefe} sale de la oficina, habla un minuto con él y vuelve: «Pagará la mitad. Tú, a lo tuyo».").format(jefe=_may(self.jefe))
        else:
            c["precio"] = precio
            t = AJ.frase("frases_acepta", rng)
        if acepta:
            c["fase"] = "desmontar"
            t += " " + tr("Manos a la obra: busca la herramienta en la estantería, tecla H, y luego Intro para cada paso.") + TP.al_empezar(self)
            if a["requiere"] == "elevador":
                t += " " + tr("Este trabajo se hace con el coche en el elevador: tecla E.")
        return t

    # ------------------------------------------------------------------ el elevador, las herramientas y las piezas
    def elevar(self):
        if not self.tiene("elevador"):
            self.p.app.son("error")
            if self.con_caja:
                return tr("Aquí no hay elevador: trabajas con el gato y tumbad[o|a] en el suelo.")
            return AJ.frase("frases_sin_elevador", self.rng) if self.coche and self.coche["averia"]["requiere"] == "elevador" else tr("En este taller no hay elevador: se trabaja con el gato y el foso.")
        if not self.coche:
            self.p.app.son("menu_borde")
            return tr("No hay ningún coche que subir.")
        self.elevado = not self.elevado
        self.son("elevador_taller", vol=0.8)
        return AJ.frase("frases_elevar", self.rng) if self.elevado else AJ.frase("frases_bajar", self.rng)

    def herramientas(self):
        if self.con_caja:                                        # a domicilio, solo lo que llevas en tu caja
            return MM.herramientas_caja(self.p)
        return list(T.HERRAMIENTAS)

    def coger_herramienta(self, hid):
        h = T.herramienta(hid)
        if h is None:
            return ""
        if self.con_caja and not MM.en_caja(self.p, hid):
            self.p.app.son("error")
            return tr("Eso no lo llevas en tu caja.")
        if self.mano == hid:
            return tr("Ya llevas {h} en la mano.").format(h=h["nombre"].lower())
        antes, del_banco = MM.al_coger(self, hid)               # la que llevabas se queda en el banco (1.8.4)
        self.mano = hid
        self.gastar(1 if del_banco else AJ("min_herramienta"))
        self.son(h["sonido"], vol=0.6)
        if del_banco:
            return antes + tr("Coges {h} del banco, donde la dejaste.").format(h=h["nombre"].lower())
        return antes + tr("Coges {h}.").format(h=h["nombre"].lower())

    def existencias(self, pid):
        if self.propio is None:
            return None
        pz = T.pieza(pid)
        if pz is None or pz["coste"] <= 0:
            return None
        return int((self.propio.get("piezas") or {}).get(pid, 0))

    def coger_pieza(self, pid):
        pz = T.pieza(pid)
        if pz is None:
            return ""
        n = self.existencias(pid)
        t = ""
        if n is not None and n <= 0:
            coste = int(pz["coste"] * (1 + AJ("pieza_coste") / 100.0))
            if not self.p.pagar_sin_fiar(coste):
                return tr("No te llega para pedir {p}.").format(p=pz["nombre"].lower())
            self.gastar(AJ("min_pedir_pieza"))
            self.son("movil", vol=0.5)
            t = AJ.frase("frases_sin_existencias", self.rng, pieza=pz["nombre"].lower(), euros=euros(coste)) + " "
            self.propio["piezas"][pid] = 1
        self.pieza_mano = pid
        self.son("cesta", vol=0.6)
        return t + tr("Coges {p} de la estantería.").format(p=pz["nombre"].lower())

    # ------------------------------------------------------------------ desmontar y montar
    def _lista(self):
        c = self.coche
        return c["averia"]["desmontar"] if c["fase"] == "desmontar" else c["averia"]["montar"]

    def opciones_paso(self):
        """Los pasos entre los que eliges el siguiente: el bueno y otros que aún no tocan, revueltos."""
        c = self.coche
        if not c or c["fase"] not in ("desmontar", "montar"):
            return []
        lista = self._lista()
        k = c["desmontados"] if c["fase"] == "desmontar" else c["montados"]
        otros = list(range(k + 1, len(lista)))
        if c["fase"] == "montar":                                     # al montar, lo que ya has desmontado también confunde
            otros += [("d", i) for i in range(len(c["averia"]["desmontar"]))]
        random.Random(f"{id(c)}-{c['fase']}-{k}").shuffle(otros)
        elegidos = [k] + otros[:2]
        random.Random(f"{id(c)}-{k}-orden").shuffle(elegidos)
        out = []
        for x in elegidos:
            if isinstance(x, tuple):
                out.append((f"d{x[1]}", paso_txt(c["averia"]["desmontar"][x[1]])))
            else:
                out.append((str(x), paso_txt(lista[x])))
        return out

    def hacer_paso(self, clave):
        """Haces un paso: si es el que toca y llevas lo que hace falta, avanza; si no, pierdes un rato."""
        c = self.coche
        if not c or c["fase"] not in ("desmontar", "montar"):
            return ""
        a = c["averia"]
        red = c.get("red")
        if red is not None:                                     # trabajando con otro: cada uno hace sus pasos, en orden
            g = self._global(c)
            if g not in red["mios"]:
                self.p.app.son("menu_borde")
                return _frase(TR.AJ.lista("frases_le_toca"), self.rng, companero=red["dueno"].get(g) or tr("tu compañero"))
            if red.get("pend") is not None:
                return tr("Estás en ello.")
        if a["requiere"] == "elevador" and not self.elevado and (self.tiene("elevador") or red is None):
            self.p.app.son("error")
            return AJ.frase("frases_elevar_antes", self.rng)
        if a["requiere"] == "cabina" and not self.tiene("cabina") and red is None:
            self.p.app.son("error")
            return tr("Sin cabina de pintura esto no se puede hacer.")
        if self.mano != a["herramienta"]:
            self.p.app.son("error")
            self.gastar(AJ("min_herramienta"))
            if self.mano is None:
                return AJ.frase("frases_sin_herramienta", self.rng) + TP.al_fallar(self)
            c["nota"] -= AJ("nota_mala_herramienta")
            self.errores += 1
            return AJ.frase("frases_herramienta_mal", self.rng, herramienta=T.herramienta(self.mano)["nombre"].lower()) + TP.al_fallar(self)
        k = c["desmontados"] if c["fase"] == "desmontar" else c["montados"]
        if c["fase"] == "montar" and k == 0 and a["pieza"] and self.pieza_mano != a["pieza"]:
            self.p.app.son("error")
            if self.pieza_mano is None:
                return AJ.frase("frases_sin_pieza", self.rng)
            c["nota"] -= AJ("nota_mala_herramienta")
            self.errores += 1
            return AJ.frase("frases_pieza_mal", self.rng, pieza=T.pieza(self.pieza_mano)["nombre"])
        if clave != str(k):
            c["nota"] -= AJ("nota_mal_paso")
            self.errores += 1
            self.gastar(AJ("min_mal_paso"))
            self.p.app.son("error")
            return AJ.frase("frases_paso_mal", self.rng)
        if red is not None:                                     # el servidor lo apunta; el paso se da cuando lo confirma
            red["pend"] = self._global(c)
            self.p.tlr_enviar("paso", trabajo=red["trabajo"], n=red["pend"])
            self.son(T.herramienta(a["herramienta"])["sonido"], vol=0.4)
            return ""
        return self._avanzar()

    def _global(self, c):
        """El número del paso que toca, contando desde el primero de desmontar: así lo cuenta el servidor."""
        if c["fase"] == "desmontar":
            return c["desmontados"]
        if c["fase"] == "montar":
            return len(c["averia"]["desmontar"]) + c["montados"]
        return len(c["averia"]["desmontar"]) + len(c["averia"]["montar"])

    def _avanzar(self, quien=None):
        """Se da el paso que toca: lo haces tú, o (con `quien`) un compañero con el que trabajas el coche de otro jugador."""
        c = self.coche
        a = c["averia"]
        lista = self._lista()
        k = c["desmontados"] if c["fase"] == "desmontar" else c["montados"]
        paso = lista[k]
        self.son(paso.get("sonido") or T.herramienta(a["herramienta"])["sonido"], vol=0.8 if quien is None else 0.5)
        if quien is None:
            self.gastar(a["minutos"] * (1.0 - self.p.tal_mecanica() / 300.0) / max(1, len(a["desmontar"]) + len(a["montar"])) * MM.factor_tiempo(self, a["herramienta"]))
            t = AJ.frase("frases_paso_bien", self.rng, paso=paso_txt(paso))
            gasto = MM.uso(self, a["herramienta"])               # tu caja: la herramienta se gasta (1.8.4)
            if gasto:
                t += " " + gasto
        else:
            t = tr("{quien}: {paso}. Hecho.").format(quien=quien, paso=paso_txt(paso))
        red = c.get("red")
        if c["fase"] == "desmontar":
            c["desmontados"] += 1
            if c["desmontados"] >= len(a["desmontar"]):
                c["fase"] = "montar"
                t += " " + AJ.frase("frases_desmontado", self.rng)
                if red is None or self._global(c) in red["mios"]:
                    t += " " + tr("Coge la pieza nueva en la estantería de piezas, tecla P.")
        else:
            c["montados"] += 1
            if c["montados"] == 1 and quien is None and self.existencias(a["pieza"]) is not None:
                self.propio["piezas"][a["pieza"]] = max(0, int(self.propio["piezas"].get(a["pieza"], 0)) - 1)
            if c["montados"] == 1 and quien is None:
                self.coste_piezas += (T.pieza(a["pieza"]) or {}).get("coste", 0)
                self.pieza_mano = None
            if c["montados"] >= len(a["montar"]):
                c["fase"] = "probar"
                MM.al_montar(self)                               # con cosas en el banco, alguna puede quedarse dentro
                t += " " + AJ.frase("frases_montado", self.rng)
        if red is not None and quien is not None and c["fase"] in ("desmontar", "montar") and self._global(c) in red["mios"]:
            t += " " + tr("Ahora te toca a ti.")
        return t

    # ------------------------------------------------------------------ probar y entregar
    def probar_y_entregar(self):
        c = self.coche
        if not c or c["fase"] != "probar":
            return ""
        if self.elevado:
            self.p.app.son("error")
            return AJ.frase("frases_bajar_antes", self.rng)
        self.son("ralenti_sano" if self.vehiculo == "coche" else "motor_tractor", vol=0.7)
        self.gastar(5)
        olvido_antes, olvido_despues = ("", "") if c.get("red") else MM.al_probar(self)
        partes = [olvido_antes, AJ.frase("frases_prueba_final", self.rng)]
        if c.get("red"):
            self.p.tlr_enviar("listo", trabajo=c["red"]["trabajo"])
            return " ".join(partes + [self.red_acabado(probado=True)])
        if self.suelto:
            self.hechos += 1
            self.notas.append(max(0.0, min(100.0, c["nota"])))
            self.atendidos += 1
            self.coche = None
            self.p.tal()["arreglados"] = int(self.p.tal().get("arreglados", 0)) + 1
            return " ".join(partes)
        nota = c["nota"]
        if c["promesa"] is not None and c["minutos"] > c["promesa"] + 10:
            nota -= 25
        contento = (nota >= 60 and not c["gratis"]) or (c["gratis"] and c["clase"] == "pandillero")
        cl = c["cliente"] or {}
        dice = _frase(cl.get("contento") if contento else cl.get("enfado") or [""], self.rng)
        self.son("cliente_contento" if contento else "cliente_enfadado", vol=0.6)
        partes.append(AJ.frase("frases_entrega", self.rng, cliente=self.cliente_nombre(), dice=dice))
        if contento:
            self.contentos += 1
        else:
            self.enfadados += 1
        if nota >= AJ("nota_buena") or c["nota"] >= AJ("nota_buena"):
            self.hechos += 1
        if self.propio is not None:
            if c["precio"] > 0:
                self.cobrado += c["precio"]
                self.son("caja", vol=0.6)
                partes.append(AJ.frase("frases_cobras", self.rng, euros=euros(c["precio"])))
            self.p.tal_cambiar_fama(self.l, AJ("fama_contento") if contento else -AJ("fama_enfado"))
            if c["mal"]:
                self.p.tal_cambiar_fama(self.l, -AJ("fama_mal") * c["mal"])
        elif contento and (c["clase"] in ("mayor", "prisa") or self.rng.random() < 0.4):
            prop = int(self.rng.uniform(2, max(2, AJ("propina_max"))) * c["propina"])
            self.propinas += prop
            partes.append(tr("Te deja {euros} de propina.").format(euros=euros(prop)))
        if c["engano"] and self.rng.random() < 0.3:
            nota -= 30
            partes.append(tr("Su hijo llama al rato: se ha dado cuenta de lo que le cobraste. Vaya bochorno."))
            if self.propio is not None:
                self.p.tal_cambiar_fama(self.l, -AJ("fama_enfado") * 2)
        partes.append(olvido_despues)
        partes.append(MM.al_entregar(self, c, nota, contento))
        self.notas.append(max(0.0, min(100.0, nota)))
        self.atendidos += 1
        self.p.tal_practicar(AJ("practica_buena") if nota >= AJ("nota_buena") else AJ("practica_mala"))
        self.p.tal()["arreglados"] = int(self.p.tal().get("arreglados", 0)) + 1
        self.coche = None
        partes.append(MM.soltar(self))                           # lo que llevas en la mano se queda en el banco (1.8.4)
        mas = self._quizas_tarea()
        return " ".join(x for x in partes + [mas] if x)

    def _se_va(self, frase):
        self.enfadados += 1
        self.son("cliente_enfadado", vol=0.6)
        if self.propio is not None:
            self.p.tal_cambiar_fama(self.l, -AJ("fama_enfado"))
        return (frase + " " + self._fin_coche(contar=False)).strip()

    def _fin_coche(self, contar=True, avisar=True):
        if self.coche and self.coche.get("red") and avisar:
            self.p.tlr_enviar("dejar", trabajo=self.coche["red"]["trabajo"])
        if self.coche:
            self.notas.append(max(0.0, min(100.0, self.coche["nota"] if contar else 30.0)))
        self.atendidos += 1
        self.coche = None
        MM.soltar(self)
        if self.olvidada:                                        # el coche se va sin arreglar: lo de dentro vuelve al banco
            self.banco.append(self.olvidada)
            self.olvidada = None
        self.pieza_mano = None
        self.elevado = False
        return self._quizas_tarea()

    # ------------------------------------------------------------------ las tareas de entre coches
    # ------------------------------------------------------------------ el coche de otro jugador, en un servidor (taller_red.py)
    def _averia_red(self, aid, pasos):
        """La avería que ha puesto el servidor; si este juego no la tiene, una con los mismos pasos."""
        a = T.averia(aid)
        if a is not None and len(a["desmontar"]) + len(a["montar"]) == pasos:
            return a
        igual = [x for x in T.AVERIAS if len(x["desmontar"]) + len(x["montar"]) == pasos and x["clase"] in ("pequena", "chapa", "grande")]
        return igual[0] if igual else (a or T.AVERIAS[0])

    def red_partes(self, m, yo):
        """El servidor dice qué pasos te tocan: entra el coche de otro jugador (lo has cogido o te has unido), o cambia el
        reparto porque alguien se une o lo deja. Devuelve la frase."""
        tid = m.get("trabajo")
        partes = m.get("partes") if isinstance(m.get("partes"), dict) else {}
        nombres = m.get("nombres") if isinstance(m.get("nombres"), dict) else {}
        mios = {int(x) for x in partes.get(str(yo), []) if isinstance(x, int)}
        dueno = {int(k): str(nombres.get(i, "")) for i, ks in partes.items() for k in ks if isinstance(k, int)}
        c = self.coche
        otros = [str(n) for i, n in nombres.items() if i != str(yo)]
        if c is not None and (c.get("red") or {}).get("trabajo") == tid:
            c["red"].update(mios=mios, dueno=dueno)
            if otros:
                return tr("Con este coche estáis {quienes} y tú: te tocan {n} de los pasos que quedan.").format(quienes=", ".join(otros), n=len(mios))
            return ""
        if c is not None or self.tarea:
            self.p.tlr_enviar("dejar", trabajo=tid)
            return tr("Ahora tienes las manos ocupadas: acaba antes lo que tienes.")
        a = self._averia_red(m.get("averia"), int(m.get("pasos", 0) or 0))
        nombre = str(m.get("cliente") or tr("otro jugador"))
        cl = {"id": "jugador", "nombre": nombre, "clase": "normal", "peso": 0.0, "paciencia": 0.0, "entra": [], "extra": [], "contento": [], "enfado": []}
        modelo = str(m.get("modelo") or tr("coche")).lower()
        self.coche = c = self._coche(a, cl, modelo, False)
        c["red"] = {"trabajo": tid, "mios": mios, "dueno": dueno, "precio": int(m.get("precio", 0) or 0), "pend": None, "cliente": nombre,
                    "dano": int(m.get("dano", 0) or 0)}
        c["precio"] = c["red"]["precio"]
        self.n += 1                                              # el coche de un jugador no quita sitio a los del turno
        hechos = int(m.get("hechos", 0) or 0)
        nd, nm = len(a["desmontar"]), len(a["montar"])
        self.son("arranque", vol=0.5)
        if m.get("diag"):
            if hechos < nd:
                c.update(fase="desmontar", desmontados=hechos)
            elif hechos < nd + nm:
                c.update(fase="montar", desmontados=nd, montados=hechos - nd)
            else:
                c.update(fase="probar", desmontados=nd, montados=nm)
        if otros:
            return _frase(TR.AJ.lista("frases_juntos"), self.rng, companero=", ".join(otros), coche=modelo, cliente=nombre, mios=len(mios),
                          quedan=max(0, int(m.get("pasos", 0) or 0) - hechos)) + " " + self._que_toca()
        return (tr("El {coche} de {cliente}, otro jugador, ya está dentro: {dano} por ciento de daño.").format(coche=modelo, cliente=nombre, dano=c["red"]["dano"])
                + " " + tr("Encuentra tú la avería: 1, 2, 3 y 4 para las pruebas, y D para decir qué tiene."))

    def red_diagnosticado(self, tid, quien):
        c = self.coche
        if c is None or (c.get("red") or {}).get("trabajo") != tid or c["fase"] != "diagnostico":
            return ""
        c["fase"] = "desmontar"
        return tr("{quien} ha encontrado la avería: {averia}. A desmontar.").format(quien=quien, averia=c["averia"]["nombre"].lower())

    def red_paso(self, m):
        """El servidor apunta un paso del coche que trabajáis: el tuyo, confirmado, o el de un compañero."""
        c = self.coche
        if c is None or (c.get("red") or {}).get("trabajo") != m.get("trabajo") or c["fase"] not in ("desmontar", "montar"):
            return ""
        if m.get("n") != self._global(c):
            return ""
        c["red"]["pend"] = None
        mio = self.p.red is not None and m.get("por_id") == self.p.red.id
        return self._avanzar(None if mio else str(m.get("por") or tr("Tu compañero")))

    def red_cancelado(self, tid, texto):
        c = self.coche
        if c is None or (c.get("red") or {}).get("trabajo") != tid:
            return ""
        return (texto + " " + self._fin_coche(contar=False, avisar=False)).strip()

    def red_acabado(self, probado=False):
        """El coche de otro jugador, entregado: cuenta como un coche bien hecho del turno. El dinero lo paga el servidor."""
        c = self.coche
        if c is None or not c.get("red"):
            return ""
        nota = max(0.0, min(100.0, c["nota"]))
        self.son("cliente_contento", vol=0.5)
        self.contentos += 1
        if nota >= AJ("nota_buena"):
            self.hechos += 1
        self.notas.append(nota)
        self.atendidos += 1
        self.p.tal_practicar(AJ("practica_buena") if nota >= AJ("nota_buena") else AJ("practica_mala"))
        self.p.tal()["arreglados"] = int(self.p.tal().get("arreglados", 0)) + 1
        self.p.j.stats["coches_jugadores"] = self.p.j.stats.get("coches_jugadores", 0) + 1
        nombre = c["red"]["cliente"]
        self.coche = None
        self.mano = None
        self.pieza_mano = None
        self.elevado = False
        texto = (tr("Le das las llaves a {cliente}.") if probado else tr("Tu compañero ha probado el coche de {cliente} y se lo ha entregado.")).format(cliente=nombre)
        return " ".join(x for x in (texto, self._quizas_tarea()) if x)

    def _quizas_tarea(self):
        if self.suelto or self.sin_tareas or self.tarea or not T.TAREAS or not self.quedan() or self.rng.random() * 100 >= AJ("prob_tarea"):
            return ""
        return self.nueva_tarea()

    def nueva_tarea(self, tipo=None):
        cand = [x for x in T.TAREAS if tipo is None or x["tipo"] == tipo]
        if self.vehiculo != "tractor":
            cand = [x for x in cand if x["id"] != "cita_tractor"] or cand
        if not cand:
            return ""
        x = self.rng.choice(cand)
        t = {"tipo": x["tipo"], "def": x}
        if x["tipo"] == "telefono":
            horas = ["9:00", "11:00", "16:00", "18:00"]
            libres = {h: self.rng.random() < 0.5 for h in horas}
            buena = [h for h in horas if (h in ("9:00", "11:00")) == (x["franja"] == "manana")]
            libres[self.rng.choice(buena)] = True
            t["agenda"] = libres
            self.tarea = t
            self.son("telefono_taller", vol=0.7)
            return AJ.frase("frases_tarea_telefono", self.rng, pide=x["pide"].rstrip("»«")) + " " + tr("Intro para atenderlo.")
        if x["tipo"] == "pedido":
            piezas = [pz for pz in T.PIEZAS if pz["coste"] > 0]
            if len(piezas) < 2:
                return ""
            muestra = self.rng.sample(piezas, min(4, len(piezas)))
            if self.propio is not None:
                cuenta = {pz["id"]: int(self.propio["piezas"].get(pz["id"], 0)) for pz in muestra}
            else:
                cuenta = {pz["id"]: self.rng.randint(3, 9) for pz in muestra}
                cuenta[self.rng.choice(muestra)["id"]] = self.rng.randint(0, 1)      # la que escasea, en cualquier puesto de la lista
            t["cuenta"] = cuenta
            self.tarea = t
            return AJ.frase("frases_tarea_pedido", self.rng) + " " + tr("Intro para hacer el pedido.")
        if x["tipo"] == "herramientas":
            hs = self.rng.sample(T.HERRAMIENTAS, min(3, len(T.HERRAMIENTAS)))
            t["herramientas"] = [h["id"] for h in hs if h["sitio"]]
            if not t["herramientas"]:
                return ""
            self.tarea = t
            return AJ.frase("frases_tarea_herramientas", self.rng) + " " + tr("Intro para recogerlas.")
        h = self.rng.choice(T.HERRAMIENTAS)
        t["herramienta"] = h["id"]
        self.tarea = t
        return AJ.frase("frases_tarea_companero", self.rng, companero=_may(self.companero), para=h["para"]) + " " + tr("Intro y le pasas la herramienta.")

    def tarea_txt(self):
        t = self.tarea
        if not t:
            return ""
        if t["tipo"] == "telefono":
            return tr("Tarea: atender el teléfono y dar una cita.")
        if t["tipo"] == "pedido":
            return tr("Tarea: el pedido de recambios.")
        if t["tipo"] == "herramientas":
            return tr("Tarea: recoger las herramientas, quedan {n}.").format(n=len(t["herramientas"]))
        h = T.herramienta(t["herramienta"])
        return tr("Tarea: pasarle a {c} lo de {para}.").format(c=self.companero, para=h["para"] if h else "")

    def titulo_tarea(self):
        t = self.tarea
        if not t:
            return ""
        if t["tipo"] == "telefono":
            agenda = "; ".join(tr("a las {h}, {estado}").format(h=h, estado=tr("libre") if libre else tr("ocupado")) for h, libre in t["agenda"].items())
            return tr("«{pide}». La agenda de mañana: {agenda}.").format(pide=t["def"]["pide"].rstrip("»«"), agenda=agenda)
        if t["tipo"] == "pedido":
            return tr("¿Qué pieza pides al almacén de recambios?")
        if t["tipo"] == "herramientas":
            h = T.herramienta(t["herramientas"][0])
            return tr("¿Dónde va {h}?").format(h=h["nombre"].lower())
        return self.tarea_txt()

    def opciones_tarea(self):
        t = self.tarea
        if not t:
            return []
        if t["tipo"] == "telefono":
            return [(h, tr("Darle cita mañana a las {h}").format(h=h), tr("Mira en la agenda si está libre y si es lo que pide.")) for h in t["agenda"]] + [
                ("no", tr("Decirle que llame otro día"), tr("Pierdes un cliente."))]
        if t["tipo"] == "pedido":
            return [(pid, tr("{p}: quedan {n}").format(p=T.pieza(pid)["nombre"], n=n), tr("Pide lo que menos queda.")) for pid, n in t["cuenta"].items()]
        if t["tipo"] == "herramientas":
            sitios = [x for x in AJ.lista("sitios")] or [T.herramienta(t["herramientas"][0])["sitio"]]
            return [(s, _may(s), tr("Cada herramienta tiene su sitio.")) for s in sitios]
        return []

    def hacer_tarea(self, clave):
        t = self.tarea
        if not t:
            return ""
        bien = False
        if t["tipo"] == "telefono":
            franja = t["def"]["franja"]
            if clave in t["agenda"]:
                en_franja = (clave in ("9:00", "11:00")) == (franja == "manana")
                bien = t["agenda"][clave] and en_franja
                extra = "" if bien else (tr("Esa hora ya estaba ocupada.") if not t["agenda"][clave] else tr("No es la hora que pedía."))
            else:
                extra = tr("El cliente se va a otro taller.")
        elif t["tipo"] == "pedido":
            menos = min(t["cuenta"].values())
            bien = t["cuenta"].get(clave) == menos
            extra = ""
            if self.propio is not None and clave in t["cuenta"]:
                pz = T.pieza(clave)
                falta = max(0, AJ.entero("piezas_tope") - int(self.propio["piezas"].get(clave, 0)))
                coste = falta * pz["coste"]
                if falta and self.p.pagar_sin_fiar(coste):
                    self.propio["piezas"][clave] = AJ.entero("piezas_tope")
                    extra = tr("Pides {n} de {p}: {euros}.").format(n=falta, p=pz["nombre"].lower(), euros=euros(coste))
        elif t["tipo"] == "herramientas":
            h = T.herramienta(t["herramientas"].pop(0))
            bien = h is not None and clave == h["sitio"]
            extra = "" if bien else tr("Va en {s}.").format(s=h["sitio"] if h else "")
            self.son(h["sonido"] if h else "", vol=0.4)
            if t["herramientas"]:
                self._contar_tarea(bien, parcial=True)
                return (AJ.frase("frases_tarea_bien" if bien else "frases_tarea_mal", self.rng, companero=_may(self.companero)) + " " + extra).strip()
        else:
            bien = clave == t["herramienta"]
            h = T.herramienta(clave)
            if h:
                self.son(h["sonido"], vol=0.6)
            extra = ""
        self._contar_tarea(bien)
        self.tarea = None
        return (AJ.frase("frases_tarea_bien" if bien else "frases_tarea_mal", self.rng, companero=_may(self.companero)) + " " + extra).strip()

    def _contar_tarea(self, bien, parcial=False):
        if bien:
            self.tareas_hechas += 1
        else:
            self.tareas_mal += 1
        if not parcial:
            self.gastar(AJ("min_tarea"))

    # ------------------------------------------------------------------ la nota
    def nota(self):
        if not self.notas:
            base = 40.0
        else:
            base = sum(self.notas) / len(self.notas)
        n = base + AJ("nota_tarea") * self.tareas_hechas - AJ("nota_tarea") / 2.0 * self.tareas_mal
        if self.atendidos < self.n:
            n -= 10 * (self.n - self.atendidos)
        return max(0, min(100, int(round(n))))


# ============================================================================ la estantería
class Estante(Menu):
    """Una estantería: al moverte suena cada cosa antes de decir lo que es; Intro la coge."""

    def __init__(self, app, titulo, cosas, al_coger, intro=None):
        self.sonidos = [son for _, _, son in cosas]
        self._cosas = cosas
        self.al_coger = al_coger

        def coger(ident):
            def f():
                app.cerrar(self)
                al_coger(ident)
            return f
        super().__init__(app, titulo, [Opcion(texto, coger(ident), callado=True, ayuda=tr("Intro la coge. Al moverte suena cada una.")) for ident, texto, _ in cosas], intro=intro)

    def leer(self):
        if 0 <= self.i < len(self.sonidos) and self.sonidos[self.i]:
            self.app.son(self.sonidos[self.i], cat="interfaz", vol=0.5)
        super().leer()


# ============================================================================ la pantalla
# Los botones del mando en el taller (1.8.4): cada uno manda la tecla que hace lo mismo con el teclado. La cruceta, las
# cuatro pruebas (1 a 4); LB, las herramientas; gatillo izquierdo, las piezas; gatillo derecho, el elevador; RB, decir la
# avería; pulsar la palanca izquierda, lo que dijo el cliente; la derecha, devolver la herramienta; el panel táctil o el
# botón extra, el banco; Vista o Share, F1; Y, repetir; X, cómo vas; Menú y B, el menú del taller.
_K = pygame
BOTONES_MANDO = {"a": _K.K_RETURN, "b": _K.K_ESCAPE, "start": _K.K_ESCAPE, "x": _K.K_TAB, "y": _K.K_n, "lb": _K.K_h, "rb": _K.K_d, "back": _K.K_F1,
                 "lt": _K.K_p, "rt": _K.K_e, "l3": _K.K_c, "r3": _K.K_g, "touchpad": _K.K_b, "misc": _K.K_b,
                 "arriba": _K.K_1, "derecha": _K.K_2, "abajo": _K.K_3, "izquierda": _K.K_4}


class PantallaTaller:
    """El taller por dentro, con teclas: las pruebas, el diagnóstico, el elevador, las estanterías y los pasos."""
    pausa_mundo = True
    a_salvo = True                       # en un servidor, en mitad del turno nadie te hiere ni te atraca
    botones_mando = BOTONES_MANDO        # con mando, cada botón hace una tecla del taller

    def __init__(self, p, turno, al_terminar):
        self.p, self.app, self.turno = p, p.app, turno
        self.al_terminar = al_terminar
        self.visto = False
        self.ultimo = ""
        self.canales = []
        self.salir = False

    def decir(self, texto, interrumpir=True):
        if not texto:
            return
        from . import genero
        texto = _may(genero.resolver(str(texto)))
        self.ultimo = texto
        self.app.decir(texto, interrumpir)

    def al_entrar(self):
        self.app.mez.entorno = "interior"
        if self.visto:
            return
        self.visto = True
        t = self.turno
        for nombre, vol in (("taller_ambiente", 0.25), ("radio_taller", 0.12)):
            c = self.app.son(nombre, cat="interfaz", bucle=True, vol=vol)
            if c is not None:
                self.canales.append(c)
        if t.inicio_txt:                                         # medio turno, noche, trabajo suelto, a domicilio o chapuza
            inicio = t.inicio_txt
        elif t.suelto:
            inicio = tr("Te pones manos a la obra en {taller}.").format(taller=t.l.nombre)
        elif t.propio is not None:
            inicio = AJ.frase("frases_inicio_propio", t.rng, taller=t.l.nombre)
        else:
            inicio = AJ.frase("frases_inicio", t.rng, taller=t.l.nombre, jefe=_may(t.jefe))
        self.decir(inicio + " " + tr("F1, las teclas.") + " " + t.nuevo_coche())

    def ayuda_txt(self):
        from . import ayuda
        md = getattr(self.app, "mando", None)
        if md is None:
            return ". ".join(f"{tecla}: {que}" for tecla, que in ayuda.TECLAS_TALLER) + "."
        # con mando, cada tecla con su botón; lo que no lo tiene (las horas extra, y en un servidor los avisos y unirte) va en el menú
        menu = md.boton_pantalla(pygame.K_ESCAPE, tr("Escape"), BOTONES_MANDO)
        return md.lineas_teclas(ayuda.TECLAS_TALLER, BOTONES_MANDO, sin_boton=lambda t: tr("En el menú del taller, que abre {menu} (con el teclado, {tecla})").format(menu=menu, tecla=t))

    def estado_txt(self):
        t = self.turno
        partes = [t.sintoma_txt()]
        if not t.suelto:
            partes.append(tr("Coches: {hechos} atendidos de {n}. Llevas {h} horas y {m} minutos.").format(hechos=t.atendidos, n=t.n, h=int(t.minutos // 60), m=int(t.minutos % 60)))
        if t.tarea and t.coche:
            partes.append(t.tarea_txt())
        partes.append(MM.banco_txt(t))                           # lo que hay en el banco y en la mano (1.8.4)
        return " ".join(x for x in partes if x)

    def tecla(self, ev):
        k = ev.key
        t = self.turno
        if k == pygame.K_ESCAPE:
            return self.menu()
        if k == pygame.K_F1:
            return self.decir(self.ayuda_txt())
        if k == pygame.K_TAB:
            return self.decir(self.estado_txt())
        if k == pygame.K_n:
            return self.app.decir(self.ultimo or tr("Taller"), True)
        if k == pygame.K_c:
            return self.decir(t.sintoma_txt())
        if k in (pygame.K_1, pygame.K_KP1, pygame.K_2, pygame.K_KP2, pygame.K_3, pygame.K_KP3, pygame.K_4, pygame.K_KP4):
            que = {pygame.K_1: "motor", pygame.K_KP1: "motor", pygame.K_2: "carretera", pygame.K_KP2: "carretera", pygame.K_3: "diagnosis",
                   pygame.K_KP3: "diagnosis", pygame.K_4: "vista", pygame.K_KP4: "vista"}[k]
            return self.decir(t.probar(que))
        if k == pygame.K_d:
            return self.menu_diagnostico()
        if k == pygame.K_e:
            return self.decir(t.elevar())
        if k == pygame.K_h:
            return self.estante_herramientas()
        if k == pygame.K_p:
            return self.estante_piezas()
        if k == pygame.K_g:                                      # devolver la herramienta a su sitio (1.8.4)
            return self.decir(MM.devolver(t))
        if k == pygame.K_b:                                      # el banco o el carrito
            return MM.menu_banco(self)
        if k == pygame.K_o:                                      # horas extra
            return MM.horas_extra(self)
        aparte = t.modo in MM.APARTE
        if k == pygame.K_a and t.propio is None and not t.suelto and not aparte:
            return self.avisos()
        if k == pygame.K_j and t.propio is None and not t.suelto and not aparte:
            return self.juntos()
        if k in INTRO:
            return self.intro()

    def intro(self):
        t = self.turno
        c = t.coche
        if c is None:
            if t.tarea:
                return self.menu_tarea()
            if t.suelto or (not t.quedan() and not (t.propio is None and t.modo not in MM.APARTE and self.p.tlr_hay_coches(t))):
                if MM.antes_de_irte(self):                       # a domicilio: lo que se queda en el suelo se avisa una vez
                    return None
                return self.terminar()
            return self.decir(t.nuevo_coche())
        f = c["fase"]
        if f == "diagnostico":
            return self.menu_diagnostico()
        if f == "presupuesto":
            return self.menu_presupuesto()
        if f in ("desmontar", "montar"):
            return self.menu_paso()
        if f == "probar":
            texto = t.probar_y_entregar()
            if (t.suelto or t.modo in MM.APARTE) and t.coche is None and not t.quedan():
                if t.modo in MM.APARTE and t.banco and not t.aviso_suelo:   # recoger antes de irte: Intro otra vez
                    return self.decir(texto + " " + tr("Recoge tus herramientas, tecla B, o pulsa Intro para irte."))
                return self.terminar(texto)
            return self.decir(texto)

    # ------------------------------------------------------------------ los menús pequeños
    def _elegir(self, titulo, ops, hacer, intro=None):
        """ops: [(clave, texto, ayuda)]. Elegir hace `hacer(clave)` y dice lo que devuelva."""
        app = self.app

        def tomar(clave):
            def f():
                app.cerrar(m)
                self.decir(hacer(clave))
            return f
        m = Menu(app, titulo, [Opcion(texto, tomar(clave), callado=True, ayuda=ayuda or None) for clave, texto, ayuda in ops], intro=intro)
        app.abrir(m)
        return m

    def menu_diagnostico(self):
        t = self.turno
        if not t.coche or t.coche["fase"] != "diagnostico":
            self.app.son("menu_borde")
            return self.decir(tr("Ahora no hay nada que diagnosticar."))
        ops = [(a["id"], a["nombre"], tr("Si aciertas, pasas al presupuesto. Si no, pierdes tiempo y el cliente se impacienta.")) for a in t.candidatas()]
        return self._elegir(tr("¿Qué tiene el {coche}?").format(coche=t.coche["modelo"]), ops, t.diagnosticar)

    def menu_presupuesto(self):
        t = self.turno
        c = t.coche
        extra = _frase((c["cliente"] or {}).get("extra") or [], t.rng)
        titulo = (extra + " " if extra else "") + tr("¿Qué le dices?")
        return self._elegir(titulo, t.opciones_presupuesto(), t.presupuesto)

    def menu_paso(self):
        t = self.turno
        c = t.coche
        titulo = tr("¿Qué haces ahora?") + " " + (tr("Desmontando.") if c["fase"] == "desmontar" else tr("Montando."))
        return self._elegir(titulo, [(k, txt, tr("Si no es lo que toca, pierdes un rato.")) for k, txt in t.opciones_paso()], t.hacer_paso)

    def menu_tarea(self):
        t = self.turno
        if t.tarea["tipo"] == "companero":
            h = [(x["id"], x["nombre"], x["sonido"]) for x in T.HERRAMIENTAS]
            return self.app.abrir(Estante(self.app, t.tarea_txt(), h, lambda hid: self.decir(t.hacer_tarea(hid)),
                                          intro=tr("Al moverte suena cada herramienta. Intro se la pasa.")))
        return self._elegir(t.titulo_tarea(), t.opciones_tarea(), t.hacer_tarea)

    def estante_herramientas(self):
        t = self.turno
        cosas = [(h["id"], MM.etiqueta_estante(t, h), h["sonido"]) for h in t.herramientas()]
        if not cosas:
            self.app.son("menu_borde")
            return self.decir(tr("Tu caja está vacía."))
        self.app.abrir(Estante(self.app, tr("Tu caja de herramientas") if t.con_caja else tr("La estantería de las herramientas"), cosas, lambda hid: self.decir(t.coger_herramienta(hid)),
                               intro=tr("Flechas arriba y abajo: suena cada herramienta. Intro la coge")))

    def estante_piezas(self):
        t = self.turno
        cosas = []
        for pz in T.PIEZAS:
            if pz["coste"] <= 0 and not t.suelto:
                continue
            n = t.existencias(pz["id"])
            cosas.append((pz["id"], pz["nombre"] + (tr(", quedan {n}").format(n=n) if n is not None else ""), "cesta"))
        self.app.abrir(Estante(self.app, tr("La estantería de las piezas"), cosas, lambda pid: self.decir(t.coger_pieza(pid)),
                               intro=tr("Flechas arriba y abajo para buscar la pieza. Intro la coge")))

    def avisos(self):
        """Los avisos de avería de otros jugadores (en un servidor): aceptar uno acaba el turno y te lleva hasta el coche."""
        if not self.p.tlr_activo():
            self.app.son("menu_borde")
            return self.decir(tr("Los avisos de avería son de los servidores en línea, entre jugadores."))
        return self.p.menu_avisos()

    def juntos(self):
        """Unirte a un compañero de turno con una reparación grande del coche de otro jugador (en un servidor)."""
        t = self.turno
        if not self.p.tlr_activo():
            self.app.son("menu_borde")
            return self.decir(tr("Trabajar juntos en un coche es de los servidores en línea, entre jugadores."))
        if t.coche is not None or t.tarea:
            self.app.son("error")
            return self.decir(tr("Acaba antes lo que tienes entre manos."))
        ops = self.p.tlr_juntos_ops(t)
        if not ops:
            self.app.son("menu_borde")
            return self.decir(tr("Ningún compañero de turno aquí está con una reparación grande."))

        def unirse(k):
            self.p.tlr_unirse(k)
            return tr("Te acercas a echar una mano...")
        return self._elegir(tr("¿A quién ayudas?"), [(k, txt, tr("El servidor os reparte los pasos que quedan y la paga, según lo que haga cada uno.")) for k, txt in ops], unirse)

    def menu(self):
        app = self.app

        def seguir():
            app.cerrar(m)

        def dejar():
            app.cerrar(m)
            self.terminar()
        def hacer(f):
            def g():
                app.cerrar(m)
                f()
            return g
        t = self.turno
        mas = [Opcion(tr("Devolver a su sitio la herramienta que llevas en la mano"), hacer(lambda: self.decir(MM.devolver(t))), callado=True,
                      ayuda=tr("Como la tecla G: la herramienta vuelve a la estantería, o a tu caja.")),
               Opcion(tr("El banco: dejar o coger herramientas"), hacer(lambda: MM.menu_banco(self)), callado=True,
                      ayuda=tr("Como la tecla B: lo que tienes a mano en el banco o el carrito.")),
               Opcion(tr("Subir o bajar el elevador"), hacer(lambda: self.decir(t.elevar())), callado=True, ayuda=tr("Como la tecla E."))]
        if MM.puede_extra(t):
            mas.append(Opcion(tr("Pedir horas extra: un coche más"), hacer(lambda: MM.horas_extra(self)), callado=True,
                              ayuda=tr("Como la tecla O, al acabar los coches del turno: uno más, pagado aparte, si no estás demasiado cansad[o|a].")))
        if t.propio is None and not t.suelto and t.modo not in MM.APARTE and self.p.tlr_activo():      # en un servidor: lo de las teclas A y J, también con mando (1.8.4)
            mas.append(Opcion(tr("Avisos de avería de otros jugadores"), hacer(self.avisos), callado=True,
                              ayuda=tr("Como la tecla A: aceptar uno acaba el turno y el GPS te lleva hasta el coche.")))
            mas.append(Opcion(tr("Unirte a un compañero de turno"), hacer(self.juntos), callado=True,
                              ayuda=tr("Como la tecla J: la reparación grande del coche de otro jugador, entre los dos.")))
        m = Menu(app, tr("Menú del taller"), [
            Opcion(tr("Seguir trabajando"), seguir),
            Opcion(lambda: self.estado_txt(), ayuda=tr("Solo informa. Intro lo vuelve a leer."))] + mas + [
            Opcion(tr("Dejarlo aquí y terminar el turno") if t.modo not in MM.APARTE else tr("Dejarlo aquí e irte"), dejar, callado=True,
                   ayuda=tr("Se acaba aquí. Lo hecho cuenta; los coches que faltan, en contra.") if t.modo not in MM.APARTE else tr("Te vas: si el trabajo está a medias, no cobras y se nota.")),
            Opcion(tr("Las teclas del taller"), lambda: app.decir(self.ayuda_txt(), True), ayuda=tr("Lo que hace cada tecla aquí.")),
            Opcion(tr("Volver al taller"), seguir)])
        app.abrir(m)

    def actualizar(self, dt):
        pass

    def _callar(self):
        for c in self.canales:
            try:
                c.parar()
            except Exception:  # noqa: BLE001
                pass
        self.canales = []

    def cerrado(self):
        self._callar()
        if not self.turno.terminado:
            self.turno.terminado = True
            texto = self.al_terminar(self.turno)
            if texto:
                self.app.decir(texto)

    def terminar(self, antes=""):
        app = self.app
        while self in app.pila and app.pila[-1] is not self:
            app.cerrar(app.pila[-1])
        self._callar()
        self.turno.terminado = True
        texto = self.al_terminar(self.turno)
        if self in app.pila:
            app.cerrar(self)
        self.decir(" ".join(x for x in (antes, texto) if x))


# ============================================================================ empezar y acabar
def turno_empleado(p, l):
    """Un turno de mecánico, jugándolo, en un taller que no es tuyo."""
    motivo = p.tal_motivo_turno(l)
    if motivo:
        p.app.son("error")
        p.decir(motivo, True)
        return None
    t = Turno(p, l)
    p.j.jornada_dia = p.dia
    pant = PantallaTaller(p, t, lambda turno: terminar(p, turno))
    p.app.abrir(pant)
    return pant


def turno_propio(p, l, e=None):
    """Llevas hoy tu taller en persona: el mismo turno, pero el dinero es tuyo."""
    motivo = p.tal_motivo_turno(l)
    if motivo:
        p.app.son("error")
        p.decir(motivo, True)
        return None
    mio = p.tal_mio(l)
    mio["en_persona"] = p.dia
    if e is not None:
        e["en_persona"] = p.dia
    t = Turno(p, l, propio=mio)
    pant = PantallaTaller(p, t, lambda turno: terminar(p, turno))
    p.app.abrir(pant)
    return pant


def trabajo_suelto(p, l, a, al_acabar, coche=None):
    """Un trabajo sin cliente: tu mejora, tu puesta a punto o una fase de una restauración. `al_acabar(turno)` dice lo
    que pasa al terminar (si `turno.hechos`, salió)."""
    t = Turno(p, l, propio=p.tal_mio(l) if T.es_mio(p, l) else None, suelto=a, coche_nombre=coche)

    def fin(turno):
        p.pasar_horas(max(0.25, turno.minutos / 60.0))
        return al_acabar(turno)
    pant = PantallaTaller(p, t, fin)
    p.app.abrir(pant)
    return pant


def terminar(p, t):
    """Fin del turno: lo que se cobra, lo que cuenta para tu contrato y cómo ha ido."""
    j = p.j
    if t.coche is not None and t.coche.get("red"):                # el coche de otro jugador, a medias: vuelve a esperar
        p.tlr_enviar("dejar", trabajo=t.coche["red"]["trabajo"])
        t.coche = None
    if t.modo in MM.APARTE:                                      # trabajo suelto, a domicilio o chapuza: se cobra por trabajo
        return MM.terminar_aparte(p, t)
    orden = MM.revisar_orden(p, t)                               # la revisión del jefe: herramientas fuera, perdidas, orden
    nota = max(0, min(100, int(round(t.nota() + orden["nota"]))))
    horas = max(1.0, min(AJ("turno_horas") + 2, t.minutos / 60.0 if t.minutos else AJ("turno_horas") / 2))
    p.pasar_horas(horas)
    j.stats["turnos_taller"] = j.stats.get("turnos_taller", 0) + 1
    j.stats["coches_reparados"] = j.stats.get("coches_reparados", 0) + t.hechos
    p.son("jornada", cat="interfaz")
    partes = []
    if t.propio is not None:
        euros_dia = max(0, int(t.cobrado + T_base(p, t.l) * AJ("en_persona_pct") / 100.0 * nota / 100.0 / 3.0))
        if euros_dia:
            p.dar_dinero(euros_dia)
        t.propio["visto"] = p.dia
        from . import locales
        e = locales.estado(p, t.l)
        if e:
            e["visto"] = p.dia
        p.cambiar_ciudadania(0.5)
        partes.append(AJ.frase("frases_fin_propio", t.rng, coches=t.hechos, contentos=t.contentos, euros=euros(euros_dia), hora=p.hora_txt()))
        partes.append(tr("Tu taller tiene ahora fama de {fama}.").format(fama=p.tal_fama_txt(t.l)))
        partes.append(orden["texto"])
        return " ".join(x for x in partes if x)
    parte = min(1.0, (t.atendidos - t.extra_hechos) / max(1, t.n_base))
    extra, extra_txt = MM.paga_extra(p, t)
    noche, noche_txt = MM.plus_noche(p, t, bool(j.contrato and j.contrato.get("empleo") == T.EMPLEO) and t.modo != "medio", parte)
    ajuste = extra + noche + orden["plus"] - orden["descuento"]
    prima = AJ.entero("prima_bien") * t.hechos + AJ.entero("prima_contento") * t.contentos
    contrato = bool(j.contrato and j.contrato.get("empleo") == T.EMPLEO) and t.modo != "medio"   # el medio turno va aparte
    if contrato:
        cobro = prima + t.propinas + ajuste
        if prima:
            p.sv_encargo("taller_prima", p.hon_ingresar(prima))          # en un servidor: un encargo que reconoce, con su tope
        if t.propinas:
            p.dar_dinero(t.propinas)
        _ajuste(p, t, extra, noche, orden)
        partes.append(AJ.frase("frases_fin_contrato", t.rng, coches=t.hechos, contentos=t.contentos, euros=euros(max(0, cobro)), hora=p.hora_txt()))
    else:
        sueldo = int(AJ("sueldo_turno") * MM.factor_sueldo(t) * p.mult_trabajo("jornada") * parte)
        cobro = max(0, sueldo + prima + t.propinas + ajuste)
        p.dar_dinero(max(0, sueldo + prima + t.propinas + orden["plus"] - orden["descuento"]))
        if extra or noche:                                        # en un servidor, aparte y con su tope
            p.dar_dinero(extra + noche)
            if t.modo == "noche" and noche:
                p.sv_encargo("taller_noche", noche)
            if extra:
                p.sv_encargo("taller_extra", extra)
        if t.modo == "medio" and sueldo:
            p.sv_encargo("taller_medio", sueldo)
        partes.append(AJ.frase("frases_fin", t.rng, coches=t.hechos, contentos=t.contentos, euros=euros(cobro), hora=p.hora_txt()))
        partes.append(tr("Sueldo {sueldo}, prima {prima}, propinas {propinas}.").format(sueldo=euros(sueldo), prima=euros(prima), propinas=euros(t.propinas)))
    partes += [extra_txt, noche_txt, orden["texto"]]
    p.servicio_hecho("jornada", "trabajador")
    p.cambiar_ciudadania(1.0)
    p.cambiar_animo(3 if nota >= AJ("nota_buena") else -3 if nota < AJ("nota_mala") else 0)
    partes.append(tr("Tu nota de hoy: {nota} de 100.").format(nota=nota))
    if nota >= AJ("nota_buena"):
        partes.append(AJ.frase("frases_nota_buena", t.rng, jefe=t.jefe))
    elif nota < AJ("nota_mala"):
        partes.append(AJ.frase("frases_nota_mala", t.rng, jefe=t.jefe))
    ct = j.contrato
    antes = len(ct.get("calidad") or []) if ct else 0
    if t.modo != "medio":
        p.hon_turno("taller:turno")                              # si es de tu contrato fijo, cuenta como turno
    if ct and len(ct.get("calidad") or []) > antes:
        p.tal_calidad(nota)
    return " ".join(x for x in partes if x)


def _ajuste(p, t, extra, noche, orden):
    """Con contrato: las horas extra, la noche y el plus del orden se cobran aparte; lo perdido se descuenta."""
    mas = extra + noche + orden["plus"]
    if mas > 0:
        p.dar_dinero(mas)
        if extra:
            p.sv_encargo("taller_extra", extra)
        if noche:
            p.sv_encargo("taller_noche", noche)
    if orden["descuento"] > 0:
        p.j.dinero = max(0, p.j.dinero - orden["descuento"])


def T_base(p, l):
    """Lo que da tu taller al día, de base (locales.base)."""
    from . import locales
    try:
        return locales.base(p, l)
    except (KeyError, TypeError, ValueError, AttributeError):
        return 300


# ============================================================================ el menú del taller, a pie
def jornada_rapida(p, l):
    """El trabajo rápido de siempre: ayudante de mecánico, ocho horas de una vez."""
    x = next((x for x in p.datos.get("jornadas", []) if x.get("id") == "mecanico"), None) or {"nombre": tr("Jornada de ayudante de mecánico"), "paga": 105, "salud": -2}
    p.jornada("mecanico", x["nombre"], int(x.get("paga", 105)), float(x.get("salud", -2)))


def opciones_pie(p, l, con_vehiculo=False):
    """Las opciones del taller cuando entras a pie, con el oficio activo. Con `con_vehiculo`, las de trabajar, para
    añadirlas al menú de reparar el vehículo que has dejado en la puerta."""
    inf = T.info(l)
    ops = []
    if T.es_mio(p, l):
        if MM.activo(p):
            ops.append(Opcion(lambda: tr("Tu caja de herramientas: ") + (tr("{n} cosas").format(n=len(MM.caja(p))) if MM.caja(p) else tr("vacía")), lambda: MM.menu_caja(p),
                              ayuda=tr("Tus propias herramientas: en tu taller ahorran tiempo, y son las que llevas a domicilio y a las chapuzas.")))
        ops.append(Opcion(tr("Abrir hoy tu taller y reparar en persona"), lambda: turno_propio(p, l), callado=True,
                          ayuda=tr("El turno de mecánico, con el dinero para ti: lo que pagan los clientes y un extra por llevarlo en persona. Las piezas salen de tu estantería. Lo bueno y lo malo se comenta en la ciudad. Una vez al día.")))
        ops.append(Opcion(tr("Llevar el negocio: mecánicos, máquinas, piezas, precios y restauraciones"), lambda: menu_negocio(p, l),
                          ayuda=tr("Todo lo de tu taller: contratar mecánicos, comprar máquinas que abren trabajos, pedir piezas, poner precios y restaurar coches del desguace.")))
        if l.tipo != "taller" and not p.j.veh:                   # un taller comprado no tiene la puerta de reparar: tu vehículo, aparcado al lado
            v = p.vc_dejado_en(l) or p.tu_vehiculo(30)          # el que trajiste con la grúa, o del que te has bajado
            if v is not None and not v.muerto and v.dist(l.x, l.y) < 30:
                ops += opciones_vehiculo(p, l, v)
    else:
        jefe = inf["jefe"]
        ops.append(Opcion(tr("Trabajar aquí de mecánico, jugando el turno"), lambda: turno_empleado(p, l), callado=True,
                          ayuda=tr("Los coches llegan de uno en uno: el cliente cuenta la avería y la encuentras tú, de oído o con la máquina, y la reparas paso a paso. Paga base y prima por lo bien hecho y los clientes contentos. Cuenta para el contrato fijo de los talleres. Una jornada al día.")))
        x = next((x for x in p.datos.get("jornadas", []) if x.get("id") == "mecanico"), None)
        paga = int(int((x or {}).get("paga", 105)) * p.mult_trabajo("jornada"))
        ops.append(Opcion(tr("Turno rápido de ayudante de mecánico: ocho horas de una vez, unos {euros}").format(euros=euros(paga)), lambda: jornada_rapida(p, l), callado=True,
                          ayuda=tr("El trabajo de siempre, sin jugarlo: pasan las ocho horas y cobras. También cuenta para el contrato.")))
        ops += MM.opciones_taller(p, l, Opcion)                  # medio turno, noche, trabajo suelto y tu caja (1.8.4)
        if jefe:
            ops.append(Opcion(tr("Quién manda aquí: {jefe}").format(jefe=jefe), ayuda={"chapa": tr("Un taller de chapa y pintura: golpes, rayones y pintura en la cabina."),
                                                                                    "agricola": tr("Un taller agrícola: tractores, y algún coche del pueblo."),
                                                                                    "neumaticos": tr("Un taller rápido: ruedas, frenos, aceite y lo pequeño.")}.get(inf["especialidad"], tr("Un taller general: lo pequeño y lo grande."))))
    ops.append(Opcion(lambda: p.tal_mecanica_txt(), ayuda=tr("Sube con cada coche bien arreglado y con los libros de mecánica de la biblioteca.")))
    if p.en_servidor:
        ops.append(Opcion(tr("Tu propio taller: solo sin conexión"), ayuda=tr("En un servidor en línea los negocios son de los jugadores: llevar tu propio taller, sus mecánicos, la restauración y el desguace clandestino son para jugar sin conexión. El turno de mecánico sí: la nómina la paga el servidor.")))
    if not con_vehiculo:
        ops.append(Opcion(tr("Ven con un vehículo para repararlo, pintarlo o mejorarlo"),
                          ayuda=tr("Vuelve conduciendo el vehículo y párate en la puerta.")))
    return ops


def menu_pie(p, l):
    from .menus_juego import _menu_lugar
    return _menu_lugar(p, l, lambda: opciones_pie(p, l))


# ============================================================================ con un vehículo, en tu taller
def _coste_reparar(p, v):
    from .biblioteca import factor_taller
    return int((p.precio("reparacion_base", 40) + (1 - v.salud / v.salud_max) * max(300, v.modelo["valor"]) * 0.3) * factor_taller(p))


def opciones_vehiculo(p, l, v):
    """Lo que añade tu taller al menú cuando vienes con un vehículo: repararlo tú, montarle tú una mejora y, de noche, el
    desguace clandestino."""
    if not T.activo(p) or not T.es_mio(p, l) or v is None:
        return []
    ops = []
    if p.tal_precintado(l):
        return [Opcion(tr("Tu taller está precintado por la policía: quedan {n} días").format(n=p.tal_precintado(l)), ayuda=tr("Hasta entonces no puedes trabajar en él."))]
    reventada = getattr(v, "reventada", False) and getattr(v, "pinchada", False)
    if v.salud < v.salud_max or reventada:
        coste = int(_coste_reparar(p, v) * AJ("propio_piezas_pct") / 100.0)
        ops.append(Opcion(tr("Repararlo tú mismo en tu taller: {euros} de piezas").format(euros=euros(coste)), lambda: reparar_tu_vehiculo(p, l, v, coste), callado=True,
                          ayuda=tr("Lo pones a punto tú, paso a paso: solo pagas las piezas, mucho menos que en un taller ajeno.")))
    if not v.tag and not v.modelo.get("vuela"):
        ops.append(Opcion(tr("Montar tú una mejora: nitro, turbo, escape, ruedas antibalas o doble fondo"), lambda: menu_montar_mejora(p, l, v),
                          ayuda=tr("Las mejoras del taller de tuneo, montadas por ti: pagas solo las piezas.")))
    if p.tal_es_noche() and not v.tag and not p.es_mio(v) and not getattr(v, "alquilado", False):
        ops += opciones_clandestino(p, l, v)
    return ops


def reparar_tu_vehiculo(p, l, v, coste):
    a = T.averia("puesta_punto") or T.AVERIAS[0]
    if not p.pagar_sin_fiar(coste):
        return None

    def fin(t):
        if t.hechos:
            v.salud = v.salud_max
            if getattr(v, "pinchada", False):
                v.pinchada = v.reventada = False
            p.tal_practicar(AJ("practica_buena") / 2)
            return tr("{coche} queda como nuevo, reparado por ti.").format(coche=v.nombre)
        return tr("Lo dejas a medias. Las piezas ya las habías pagado.")
    return trabajo_suelto(p, l, a, fin, coche=v.nombre.lower())


def menu_montar_mejora(p, l, v):
    """Las mejoras que montas tú en tu taller: cada una con su trabajo de tuneo (talleres.json), y en cada nivel la pieza
    y los pasos de ese nivel si el trabajo los trae. El claxon se elige antes de oído, como en cualquier taller."""
    app = p.app

    def montar(a, mejora, nuevo=None, coste=None, nombre=None):
        def f():
            app.cerrar(m)
            n = sistemas.nivel(v, mejora)
            gasto = int(sistemas.precio(v, mejora) * AJ("mejora_piezas_pct") / 100.0) if coste is None else coste
            if a["requiere"] and a["requiere"] not in p.tal_maquinas(l):
                app.son("error")
                mq = T.maquina(a["requiere"])
                return p.decir(tr("Para esto hace falta {m} en tu taller.").format(m=mq["nombre"].lower() if mq else a["requiere"]), True)
            if not p.pagar_sin_fiar(gasto):
                return None

            def fin(t):
                if not t.hechos:
                    return tr("Lo dejas a medias. Las piezas ya las habías pagado.")
                mej = dict(getattr(v, "mejoras", {}))
                mej[mejora] = n + 1 if nuevo is None else nuevo
                sistemas.poner(v, mej)
                p.hacer_mio(v, callar=True)
                v.robado = False
                p.tal_practicar(AJ("practica_buena") / 2)
                return AJ.frase("frases_mejora_montada", mejora=nombre or tr(sistemas.MEJORAS[mejora]["nombre"]), coche=v.nombre, euros=euros(gasto))
            trabajo_suelto(p, l, T.averia_nivel(a, n + 1 if nuevo is None else 1), fin, coche=v.nombre.lower())
        return f

    def claxon(a, mejora):
        def f():
            def oir(c):
                return lambda _delta=0: p.son(c["sonido"], vol=0.8, cat="interfaz")
            actual = tuneo.claxon_elegido(v)
            ops2 = [Opcion(tr("{nombre}: {euros} de piezas").format(nombre=c["nombre"], euros=euros(int(c["precio"] * AJ("mejora_piezas_pct") / 100.0))) if c is not actual
                           else tr("{nombre}: ya lo llevas").format(nombre=c["nombre"]),
                           (lambda: app.decir(tr("Ya llevas este claxon."), True)) if c is actual else
                           (lambda n=n, c=c: (app.cerrar(m2), montar(a, mejora, n, int(c["precio"] * AJ("mejora_piezas_pct") / 100.0), c["nombre"])())),
                           ajuste=oir(c), callado=True, ayuda=tr("Flecha derecha o izquierda lo hace sonar. Intro lo montas tú, paso a paso."))
                    for n, c in enumerate(tuneo.CLAXONES, 1)]
            ops2.append(Opcion(tr("Volver"), lambda: app.cerrar(m2), ayuda=tr("Vuelve atrás. También sirve Escape.")))
            m2 = Menu(app, tr("Claxones"), ops2, intro=tr("Flecha derecha o izquierda hace sonar el claxon de cada opción, e Intro lo monta"))
            app.abrir(m2)
        return f

    def ops():
        lista = []
        valen = set(tuneo.ofrecidas(p, v.modelo))                # a lo que vuela, solo lo que vale para aeronaves; sin robos, ni alarma
        for a in T.AVERIAS:
            mejora = a["mejora"]
            if a["clase"] != "tuneo" or mejora not in sistemas.MEJORAS or mejora not in valen:
                continue
            n, tope = sistemas.nivel(v, mejora), sistemas.niveles(mejora)
            nombre = tr(sistemas.MEJORAS[mejora]["nombre"])
            if sistemas.MEJORAS[mejora]["efecto"] == "claxon":
                c = tuneo.claxon_elegido(v)
                lista.append(Opcion(tr("{m}: elegirlo de oído. Llevas: {c}").format(m=nombre, c=c["nombre"] if c else tr("el de serie")), claxon(a, mejora),
                                    ayuda=tr(sistemas.MEJORAS[mejora].get("desc", "")) + " " + tr("Se oyen todos antes de elegir, y luego lo montas tú, paso a paso.")))
                continue
            if n >= tope:
                lista.append(Opcion(tr("{m}: ya al máximo").format(m=nombre), ayuda=tr("No se puede subir más.")))
                continue
            coste = int(sistemas.precio(v, mejora) * AJ("mejora_piezas_pct") / 100.0)
            lista.append(Opcion(tr("{m}, nivel {n} de {tope}: {euros} de piezas").format(m=nombre, n=n + 1, tope=tope, euros=euros(coste)), montar(a, mejora), callado=True,
                                ayuda=tr(sistemas.MEJORAS[mejora].get("desc", "")) + " " + tr("La montas tú, paso a paso.")))
        return lista or [Opcion(tr("No hay mejoras que montar"), ayuda=tr("En estos datos no hay trabajos de tuneo."))]
    m = Menu(app, tr("Montar tú una mejora en {coche}").format(coche=v.nombre), ops)
    app.abrir(m)
    return m


# ============================================================================ el desguace clandestino
def opciones_clandestino(p, l, v):
    """De noche, con un vehículo que no es tuyo: repintarlo y hacerle papeles, despiezarlo o prepararlo para la exportación."""
    from . import desguace
    if desguace.oficial(v):
        return []
    cabina = "cabina" in p.tal_maquinas(l)
    precio = AJ.entero("repintar_precio" if cabina else "repintar_sin_cabina")
    ops = [Opcion(tr("De noche: repintarlo y cambiarle placas y papeles, {euros}").format(euros=euros(precio)), lambda: repintar(p, l, v, precio), callado=True,
                  ayuda=tr("Con la persiana bajada: color nuevo, placas nuevas y papeles. Pasa a ser tuyo y la policía deja de buscarlo. Sin cabina de pintura cuesta más y se nota más. En el barrio se habla, y si se habla mucho, hay redada.")),
           Opcion(tr("De noche: despiezarlo, unos {euros} en negro").format(euros=euros(valor_despiece(v))), lambda: despiezar(p, l, v), callado=True,
                  ayuda=tr("En piezas sueltas se vende sin que nadie pregunte. Dinero que no puedes justificar, y más riesgo de redada."))]
    if hasattr(p, "exp_pedido_de") and p.exp_pedido_de(v.modelo["id"]):
        ops.append(Opcion(tr("De noche: prepararlo para la exportación, {euros}").format(euros=euros(AJ.entero("exportar_precio"))), lambda: preparar_exportar(p, l, v), callado=True,
                          ayuda=tr("Lo dejas como nuevo y le cambias los números del bastidor: hay un pedido de este modelo en la nave del puerto, que pagará más, y la aduana sospechará menos.")))
    return ops


def valor_despiece(v):
    from . import desguace
    return int(max(200, desguace.valor(v)) * AJ("despiece_pct") / 100.0 * max(0.3, v.salud / v.salud_max))


def repintar(p, l, v, precio):
    if p.es_mio(v) or not p.pagar_sin_fiar(precio):            # con el menú abierto, otra pulsación no vuelve a cobrar
        return p.decir(tr("Ese ya está repintado y con papeles a tu nombre."), True) if p.es_mio(v) else None
    cabina = "cabina" in p.tal_maquinas(l)
    p.son("pistola_pintura", cat="interfaz", vol=0.8)
    p.pasar_horas(2)
    v.color = None
    v.robado = False
    p.hacer_mio(v, callar=True)
    if p.j.estrellas and p.j.veh is v:
        p._fin_persecucion()
    p.tal_calentar(l, AJ("calor_repintar" if cabina else "calor_sin_cabina"))
    p.j.stats["coches_repintados"] = p.j.stats.get("coches_repintados", 0) + 1
    p.decir(AJ.frase("frases_repintar", coche=v.nombre), True)


def despiezar(p, l, v):
    n = valor_despiece(v)
    p.son("llave_impacto", cat="interfaz", vol=0.8)
    if p.chofer and p.chofer.get("veh") is v:
        p.despedir_chofer(callar=True)
    if p.j.veh is v:
        p.salir_vehiculo(forzado=True)
    p.quitar_vehiculo(v)
    p.j.x, p.j.y = l.x, l.y
    p.pasar_horas(2)
    p.hon_negro(n)
    p.j.dinero += n
    p.j.stats["dinero_ganado"] += n
    p.son("dinero", cat="interfaz")
    p.tal_calentar(l, AJ("calor_despiece"))
    p.j.stats["coches_despiezados"] = p.j.stats.get("coches_despiezados", 0) + 1
    app = p.app
    while len(app.pila) > 1 and app.pila[-1] is not p:
        app.cerrar(app.pila[-1])
    p.decir(AJ.frase("frases_despiece", coche=v.nombre, euros=euros(n)), True)


def preparar_exportar(p, l, v):
    if getattr(v, "listo_exportar", False) or not p.pagar_sin_fiar(AJ.entero("exportar_precio")):     # una vez por coche
        return p.decir(tr("Ese ya está preparado. Llévalo a la nave de exportación."), True) if getattr(v, "listo_exportar", False) else None
    p.son("carraca", cat="interfaz", vol=0.8)
    p.pasar_horas(2)
    v.salud, v.listo_exportar = v.salud_max, True
    try:
        e = p.exp()
        e["calor"] = max(0.0, float(e.get("calor", 0.0)) - AJ("exportar_quita"))
    except (AttributeError, KeyError, TypeError):
        pass
    p.tal_calentar(l, AJ("calor_exportar"))
    p.decir(AJ.frase("frases_exportar", coche=v.nombre) + " " + tr("Llévalo a la nave de exportación."), True)


# ============================================================================ llevar el negocio
def menu_negocio(p, l):
    app = p.app
    if p.en_servidor:
        app.son("error")
        return app.decir(tr("En un servidor en línea tu propio taller no se lleva: es para jugar sin conexión."), True)

    def h(f, *a):
        def g():
            f(p, l, *a)
            if m in app.pila:
                m.refrescar(False)
        return g

    def ops():
        e = p.tal_mio(l)
        maq = [T.maquina(x)["nombre"].lower() for x in e["maquinas"] if T.maquina(x)]
        lista = [Opcion(lambda: estado_txt(p, l), ayuda=tr("Cómo va tu taller."))]
        lista += [Opcion(lambda: tr("Contratar a un mecánico: {euros} al día de sueldo. Tienes {n}").format(euros=euros(AJ.entero("mecanico_sueldo")), n=p.tal_mio(l)["mecanicos"]),
                         h(mecanicos, 1), callado=True, ayuda=tr("Cada mecánico arregla coches cuando no estás: deja dinero cada medianoche según la fama del taller y sus máquinas, ya con su sueldo pagado. En persona se gana más.")),
                  Opcion(tr("Despedir a un mecánico"), h(mecanicos, -1), callado=True, ayuda=tr("Te ahorras su sueldo."))]
        for mq in T.MAQUINAS:
            if mq["id"] in e["maquinas"]:
                continue
            lista.append(Opcion(tr("Comprar {m}: {euros}").format(m=mq["nombre"].lower(), euros=euros(mq["precio"])), h(comprar_maquina, mq["id"]), callado=True, ayuda=mq["desc"]))
        lista += [Opcion(lambda: tr("Pedir piezas para llenar la estantería: {euros}").format(euros=euros(coste_piezas(p, l))), h(pedir_piezas), callado=True,
                         ayuda=tr("Lo que gastas en tus reparaciones sale de aquí. Si una pieza se acaba en mitad del turno, se pide al momento y sale más cara.")),
                  Opcion(lambda: tr("Precios: {pre}").format(pre=PRECIOS_TXT.get(p.tal_mio(l)["precios"], "")), h(precios), callado=True,
                         ayuda=tr("Intro cambia entre bajos, normales y altos. Con precios altos ganas más por coche; con bajos, los clientes se van más contentos.")),
                  Opcion(tr("Restaurar coches del desguace"), lambda: menu_restaurar(p, l), ayuda=tr("Compras chatarra, la restauras fase a fase y la vendes, te la quedas o la llevas a tu concesionario."))]
        if maq:
            lista.append(Opcion(tr("Tus máquinas: {lista}").format(lista=", ".join(maq)), ayuda=tr("Las que ya tienes.")))
        return lista
    m = Menu(app, lambda: tr("{taller}, tu taller").format(taller=l.nombre), ops)
    app.abrir(m)
    return m


def estado_txt(p, l):
    e = p.tal_mio(l)
    partes = [tr("Fama: {fama}").format(fama=p.tal_fama_txt(l)), tr("{n} mecánicos contratados").format(n=e["mecanicos"]), tr("precios {pre}").format(pre=PRECIOS_TXT.get(e["precios"], ""))]
    if e["cola"]:
        partes.append(tr("{n} coches remolcados esperando").format(n=len(e["cola"])))
    if e["restauraciones"]:
        partes.append(tr("{n} coches en restauración").format(n=len(e["restauraciones"])))
    if p.tal_precintado(l):
        partes.append(tr("precintado {n} días").format(n=p.tal_precintado(l)))
    elif float(e.get("calor", 0)) >= 10:
        partes.append(tr("en el barrio se habla de lo que entra de noche"))
    return ". ".join(_may(x) for x in partes)


def mecanicos(p, l, d):
    e = p.tal_mio(l)
    n = int(e["mecanicos"]) + d
    if n < 0 or n > AJ.entero("mecanicos_max"):
        p.app.son("menu_borde")
        return p.decir(tr("No tienes a nadie contratado.") if n < 0 else tr("No caben más mecánicos."), True)
    e["mecanicos"] = n
    p.son("llaves_local" if d > 0 else "despido", cat="interfaz", vol=0.6)
    p.decir(tr("Ahora tienes {n} mecánicos.").format(n=n), True)


def comprar_maquina(p, l, ident):
    mq = T.maquina(ident)
    e = p.tal_mio(l)
    if mq is None or ident in e["maquinas"]:
        return None
    if not p.pagar_sin_fiar(mq["precio"]):
        return None
    e["maquinas"].append(ident)
    p.son({"elevador": "elevador_taller", "diagnosis": "diagnosis_pitido", "cabina": "compresor", "grua": "grua_cabrestante"}.get(ident, "mision_ok"), cat="interfaz", vol=0.8)
    extra = ""
    if ident == "grua":
        g = sacar_grua(p, l)
        extra = " " + (tr("Está aparcada en la puerta: súbete y pulsa J.") if g else "")
    p.decir(tr("{m}, ya en tu taller.").format(m=_may(mq["nombre"])) + extra, True)
    return True


def sacar_grua(p, l):
    """Deja la grúa de tu taller aparcada en la puerta, y es tuya."""
    if "grua" not in p.modelos or l.mapa != p.mundo.id:
        return None
    x, y, d = p.mundo.plaza_junto_a(l)
    p._despejar_plaza(x, y)
    v = p.crear_vehiculo("grua", x, y, d, "aparcado", tr("Grúa de {taller}").format(taller=l.nombre))
    p.hacer_mio(v, callar=True)
    return v


def coste_piezas(p, l):
    e = p.tal_mio(l)
    tope = AJ.entero("piezas_tope")
    return int(sum(max(0, tope - int(e["piezas"].get(x["id"], 0))) * x["coste"] for x in T.PIEZAS if x["coste"] > 0))


def pedir_piezas(p, l):
    coste = coste_piezas(p, l)
    if coste <= 0:
        p.app.son("menu_borde")
        return p.decir(tr("La estantería está llena: no hace falta pedir nada."), True)
    if not p.pagar_sin_fiar(coste):
        return None
    e = p.tal_mio(l)
    for x in T.PIEZAS:
        if x["coste"] > 0:
            e["piezas"][x["id"]] = AJ.entero("piezas_tope")
    p.son("carga_cajas", cat="interfaz", vol=0.7)
    p.decir(tr("Llegan las cajas del almacén de recambios: {euros}. La estantería queda llena.").format(euros=euros(coste)), True)


def precios(p, l):
    e = p.tal_mio(l)
    e["precios"] = T.PRECIOS[(T.PRECIOS.index(e["precios"]) + 1) % len(T.PRECIOS)] if e["precios"] in T.PRECIOS else "normales"
    p.decir(tr("Precios {pre}.").format(pre=PRECIOS_TXT.get(e["precios"], "")), True)


# ============================================================================ la grúa: coches averiados en la carretera
def grua_averias(p):
    """¿Salen coches averiados en el servicio de grúa? Para quien es del oficio: con el contrato de los talleres o con un
    taller tuyo. Para los demás, la grúa retira coches mal aparcados, como siempre."""
    return T.activo(p) and (p.tal_puesto() >= 0 or bool(T.mios(p)))


def taller_destino(p, x, y):
    """Al taller que se remolca: el tuyo de esta localidad si tienes, y si no, el más cercano."""
    ls = [l for l in p.mundo.lugares.values() if l.tipo == "taller" or l.id in T._POR_LUGAR]
    if not ls:
        return None
    mios = [l for l in ls if T.es_mio(p, l)]
    return min(mios or ls, key=lambda l: (l.x - x) ** 2 + (l.y - y) ** 2)


def menu_auxilio(p, t):
    """Has llegado al coche averiado: escuchar, arreglarlo allí o remolcarlo."""
    app = p.app
    a = T.averia(t.get("averia")) or T.AVERIAS[0]
    o = t.get("objetivo")
    estado = {"probado": False}

    def escuchar():
        estado["probado"] = True
        if a["sonido"]:
            p.son(a["sonido"], cat="interfaz", vol=0.8)
            app.decir(AJ.frase("frases_motor_mal"), True)
        else:
            p.son(a["sonido_vista"] or "ralenti_sano", cat="interfaz", vol=0.7)
            app.decir(AJ.frase("frases_motor_bien") + (" " + a["vista"] if a["vista"] else ""), True)

    def arreglar(aid):
        def f():
            app.cerrar(m)
            if aid == a["id"] and a["clase"] == "pequena":
                p.son(T.herramienta(a["herramienta"])["sonido"] if T.herramienta(a["herramienta"]) else "reparar", cat="interfaz", vol=0.8)
                if o is not None and not o.muerto:
                    p.quitar_vehiculo(o)
                t["objetivo"] = None
                p.tal_practicar(AJ("practica_buena") / 2)
                p.decir(AJ.frase("frases_auxilio_arreglado"))
                p._cobrar(int((AJ("paga_auxilio") + AJ("prima_auxilio")) * MM.mult_guardia(p)), tr("Avería arreglada en la carretera"))
                p._servicio_nuevo()
            elif aid == a["id"]:
                p.decir(AJ.frase("frases_auxilio_no"))
                remolcar()
            else:
                p.app.son("error")
                p.decir(tr("Lo intentas, pero no era eso. El conductor se cruza de brazos."))
                abrir()
        return f

    def remolcar():
        if m in app.pila:
            app.cerrar(m)
        if o is not None and not o.muerto:
            p.quitar_vehiculo(o)
        t["objetivo"] = None
        x, y = p.pos()
        dest = taller_destino(p, x, y)
        p.son("grua_cabrestante", cat="interfaz", vol=0.8)
        if dest is None:
            p._cobrar(int(AJ("paga_remolque") * MM.mult_guardia(p)), tr("Coche remolcado"))
            return p._servicio_nuevo()
        t.update(fase="remolcar", lugar=dest, dist=p._dist(dest), texto=tr('Grúa: lleva el coche averiado a {nombre}.').format(nombre=dest.nombre))
        p.decir(AJ.frase("frases_auxilio_enganchado", coche=t.get("modelo", tr("coche")), taller=dest.nombre))
        p.gps_a_lugar(dest, auto=True)

    def abrir():
        nonlocal m
        cand = [a] + [x for x in T.AVERIAS if x["clase"] == "pequena" and x["id"] != a["id"]][:2]
        random.Random(f"auxilio-{id(t)}").shuffle(cand)
        ops = [Opcion(tr("Arrancarlo y escuchar"), escuchar, callado=True, ayuda=tr("Lo que suena te dice qué tiene."))]
        ops += [Opcion(tr("Arreglarlo aquí: {a}").format(a=x["nombre"].lower()), arreglar(x["id"]), callado=True,
                       ayuda=tr("Si es eso y es algo pequeño, lo arreglas en la cuneta y cobras con prima. Lo grande no se arregla aquí.")) for x in cand]
        ops.append(Opcion(tr("Engancharlo y remolcarlo al taller"), remolcar, callado=True,
                          ayuda=tr("Lo llevas al taller más cercano, o al tuyo si tienes: allí lo cobras tú en tu próximo turno.")))
        m = Menu(app, AJ.frase("frases_auxilio", coche=t.get("modelo", tr("coche")), conductor=t.get("conductor", tr("El conductor")), sintoma=a["sintomas"][0].rstrip("»«")), ops)
        app.abrir(m)
    m = None
    abrir()
    return m


def remolque_entregado(p, t):
    """Has dejado en el taller el coche averiado que remolcabas."""
    dest = t["lugar"]
    p.son("grua_cabrestante", cat="interfaz", vol=0.7)
    if T.es_mio(p, dest):
        e = p.tal_mio(dest)
        e["cola"].append(t.get("averia") or T.AVERIAS[0]["id"])
        p.decir(AJ.frase("frases_auxilio_tuyo", coche=t.get("modelo", tr("coche"))))
        p._cobrar(int((AJ("paga_remolque") + t.get("dist", 0) * 0.15 + AJ("remolque_tuyo")) * MM.mult_guardia(p)), tr("Remolque a tu taller"))
    else:
        p.decir(AJ.frase("frases_auxilio_entregado", coche=t.get("modelo", tr("coche")), taller=dest.nombre))
        p._cobrar(int((AJ("paga_remolque") + t.get("dist", 0) * 0.18) * MM.mult_guardia(p)), tr("Coche remolcado al taller"))
    p._servicio_nuevo()
