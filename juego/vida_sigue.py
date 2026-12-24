"""La vida que sigue (1.8.3): los gustos de cada persona y sus cumpleaños, la ropa que se mancha y el olor, envejecer con
el testamento, la herencia y el relevo, y los fans y la prensa del corazón.

- Gustos y cumpleaños (opción «Gustos y cumpleaños»): cada amistad y cada persona de tu vida social tiene sus gustos y
  sus disgustos (cosas, planes y regalos), que descubres hablando. En el móvil, «Gustos de tu gente», con lo que sabes
  y cuándo es su cumpleaños; la víspera te avisa. Regalar lo que le gusta vale el doble, y en su cumpleaños, mucho más.
  Al hablarle de un tema, suena una chispa sutil si le encanta o un frenazo si no lo soporta.
- Ropa sucia y olor (opción «Ropa sucia y olor»: no, suave o realista): la ropa que llevas se mancha (barro con la
  lluvia por el campo, grasa en el taller, sangre de cerca, comida) y se gasta con los días. La gente lo comenta y te
  coge menos confianza; una mancha de sangre puede delatarte ante un policía cercano. Se lava en casa (la lavadora) o en
  la lavandería, pagando. Con poca higiene y sin perfume, en un paso de sigilo los vigilantes te huelen antes de
  descubrirte; el perfume (en la droguería del súper) sube el trato unas horas y tapa el olor.
- Envejecer (opción «Envejecer»: no, despacio o normal): cumples años con los días; con la edad, frases y efectos
  suaves que nunca impiden jugar. En la notaría haces testamento por menú: quién hereda tus casas, tus negocios, tu dinero
  y tu banda, y quién sigue tu historia. Con «Muerte permanente» (no, de serie), al morir se lee el testamento y sigues
  como tu hija o tu hijo adulto (o quien elegiste), con su apellido, lo heredado, las deudas y los enemigos; si no hay
  nadie, la partida acaba con el resumen de la vida. Quien queda vive el duelo unos días. Desde la 1.8.4 (foro), quien
  hereda es otra persona: su salud, su edad y su aspecto, sin lo personal de quien murió, y deja de estar por la ciudad
  como alguien aparte; con «Al morir con muerte permanente» en preguntar, un menú deja elegir quién sigue (cada hija o
  hijo mayor de edad, tu pareja y, si no hay hijos mayores, tus hermanos adultos; Escape sigue con el primero), una
  partida nueva o terminar con el resumen. Los demás hijos de quien murió pasan a ser hermanos de quien sigue, no sus
  hijos (familia_prota.al_relevo).
- Fans y prensa del corazón (opción «Fans y prensa del corazón»): con muchos seguidores en El Muelle, gente que te para
  por la calle para una foto o un autógrafo, y titulares de cotilleo sobre tus citas en El Muelle.

Igual para protagonistas hombres y mujeres. En un servidor en línea no hay nada de esto. Todo el contenido está en
data/datos/mente_vida.json (secciones gustos, temas_gustos, ropa_olor, manchas, envejecer y fans).
"""
from .i18n import tr
import math
import random
import zlib

import pygame

from .ajustes import Ajustes, quien_es
from .mente import huecos, _num, _textos
from .menus import Menu, Opcion, Dialogo
from . import registro

AJG = Ajustes("gustos", {
    "n_gustos": 3, "n_disgustos": 2, "descubrir_prob": 40, "anio_dias": 60, "cumple_mult": 3, "gusto_mult": 2, "disgusto_afinidad": 4,
    "felicitar_afinidad": 6, "felicitar_amistad": 8, "chispa_afinidad": 3, "frenazo_afinidad": 3, "temas_cita": 4,
}, {
    "frases_gusta": [tr("{n} disfruta de verdad con {cosa}.")], "frases_disgusta": [tr("{n} no soporta {cosa}.")],
    "frases_vispera": [tr("Mañana es el cumpleaños de {n}. Un regalo de lo que le gusta valdría mucho.")],
    "frases_cumple_hoy": [tr("Hoy es el cumpleaños de {n}.")],
    "frases_felicitar": [tr("Llamas a {n} para felicitarle. Se le nota en la voz que no se lo esperaba.")],
    "frases_regalo_cumple": [tr("¡Y en su cumpleaños! A {n} se le saltan las lágrimas.")],
    "frases_regalo_gusta": [tr("Justo algo que le encanta.")], "frases_regalo_disgusta": [tr("{n} lo coge por educación, pero no le gusta nada.")],
    "frases_chispa": [tr("A {n} se le iluminan los ojos.")], "frases_frenazo": [tr("{n} tuerce el gesto. Mejor cambiar de tema.")],
    "frases_neutro": [tr("{n} te escucha con educación, sin más.")],
}, cero=("n_disgustos", "descubrir_prob", "disgusto_afinidad", "felicitar_afinidad", "felicitar_amistad", "chispa_afinidad", "frenazo_afinidad"))

AJR = Ajustes("ropa_olor", {
    "barro_cantidad": 4, "barro_cada": 5, "visible": 30, "comentario_prob": 30, "trato_pct": 30, "policia_prob": 20, "policia_metros": 14,
    "policia_cada": 30, "sangre_umbral": 40, "desgaste_dia": 2, "desgaste_lavado": 3, "gastada": 80, "lavanderia_precio": 8, "lavado_horas": 1,
    "suave": 0.5, "realista": 1.0, "olor_metros": 4, "perfume_horas": 6, "perfume_trato": 3,
    "renovar_desde": 40, "zurcir_desde": 40, "zurcir_casa": 25, "zurcir_minimo": 45, "zurcir_horas": 1, "arreglo_sastre": 60, "arreglo_minimo": 15,
    "arreglo_pct": 30, "arreglo_precio_min": 8, "donar_animo": 2,
}, {
    "suelos_barro": ["hierba", "arena"], "lugares_lavanderia": ["lavanderia"],
    "frases_lavar": [tr("Pones la lavadora con todo lo tuyo. Una hora después, la ropa huele a limpio.")],
    "frases_lavanderia": [tr("Echas las monedas, esperas con una revista vieja y sacas la ropa limpia y caliente.")],
    "frases_gastada": [tr("Esa ropa ya está muy gastada: se le notan los años. Quizás toca otra.")],
    "frases_gastada_aviso": [tr("La ropa que llevas ya está muy gastada y se nota. Zúrcela en casa, desde Tu ropa, llévala a arreglar a la sastrería o cómprala nueva en una tienda de ropa.")],
    "frases_renovar": [tr("Estrenas {prenda}. La gastada se queda en el contenedor de ropa usada de la tienda.")],
    "frases_zurcir": [tr("Aguja, hilo y paciencia: zurces {prenda} donde más se notaba. No queda nueva, pero ya no da pena.")],
    "frases_arreglo": [tr("Te arreglan {prenda}: costuras nuevas, los bajos y los codos repasados. Queda casi como nueva.")],
    "frases_tirar": [tr("Metes {prenda} en una bolsa y a la basura. Ya no es tuya.")],
    "frases_donar": [tr("Lo dejas bien doblado para quien lo necesite. Te dan las gracias, y sales con buen sabor de boca.")],
    "lugares_arreglos": ["sl_ropa", "mf_ropa", "ropa_pb"], "tipos_donar": ["ong", "ropa"],
    "sonidos_zurcir": ["zurcir_ropa"], "sonidos_arreglo": ["zurcir_ropa"], "sonidos_donar": ["ropa_donar"],      # ropa_usada.py
    "frases_olisquea": [tr("Un vigilante olisquea el aire y se vuelve hacia donde estás. Te ha olido antes de verte.")],
    "frases_perfume": [tr("Unas gotas de perfume. Te sientes otra persona: la gente lo notará un rato.")],
    "frases_policia_sangre": [tr("Un agente se fija en la mancha de sangre de tu ropa y se lleva la mano a la radio.")],
    "frases_sangre_propia": [tr("Un agente se fija en la sangre de tu ropa. Le enseñas el golpe: «Es mía, me han atacado». Asiente: «Que te lo miren»."),
                             tr("«¿Eso es sangre?», te pregunta un agente. Le explicas que es tuya, de una pelea en la que te pegaron, y te deja seguir.")],
    "frases_sangre_servicio": [tr("Un agente se fija en la sangre de tu ropa. «De la detención», le dices. Asiente: «Pásate por la lavandería»."),
                               tr("Otro agente ve la sangre de tu ropa y le cuentas el aviso. «Gajes del oficio», dice, y sigue a lo suyo.")],
    "frases_sangre_defensa": [tr("Un agente se fija en la sangre de tu ropa. Le cuentas que te atacaron y te defendiste; lo apunta y te deja ir."),
                              tr("«¿Y esa sangre?» Explicas a un agente que alguien fue a por ti primero. Te mira un momento y asiente.")],
}, cero=("comentario_prob", "trato_pct", "policia_prob", "desgaste_dia", "desgaste_lavado", "lavanderia_precio", "lavado_horas", "olor_metros",
         "perfume_trato", "barro_cantidad", "zurcir_minimo", "zurcir_horas", "arreglo_minimo", "arreglo_precio_min", "donar_animo"))

AJV = Ajustes("envejecer", {
    "edad_inicial": 32, "edad_azar": 4, "despacio_dias": 56, "normal_dias": 28, "madura": 50, "mayor": 65, "anciano": 80,
    "velocidad_mayor": 0.95, "velocidad_anciano": 0.9, "notario_precio": 300, "herencia_habilidad": 0.5, "duelo_dias": 4, "duelo_animo": 6,
    "relevo_estres": 50, "relevo_salud_max": 100, "relevo_animo": 55, "relevo_peso": 45, "relevo_peso_anio": 0.3, "relevo_forma": 50,
    "relevo_forma_anio": 0.5, "relevo_cuerpo_azar": 6, "herencia_afinidad": 0.4, "herencia_afinidad_max": 30,
}, {
    "lugares_notario": ["ayuntamiento"],
    "frases_cumple": [tr("Hoy cumples {edad} años. Nadie lo sabe, pero tú sí.")],
    "frases_madura": [tr("Las rodillas avisan cuando llueve. Ya no tienes veinte años, pero sabes más que entonces.")],
    "frases_mayor": [tr("Vas algo más despacio por la calle, y lo aceptas. La experiencia corre por ti.")],
    "frases_anciano": [tr("El cuerpo pesa más cada año. Sigues en pie, y eso es lo que cuenta.")],
    "frases_lectura": [tr("En la notaría, el notario carraspea y abre el sobre: «Yo, {difunto}, en pleno uso de mis facultades, dispongo lo siguiente».")],
    "frases_relevo": [tr("Desde hoy, la historia sigue con {n}. El apellido, el dinero, las deudas y los enemigos van con {h:él|ella}.")],
    "frases_duelo": [tr("Por un momento olvidas que {difunto} ya no está. Luego te acuerdas.")],
    "frases_duelo_pareja": [tr("{n} llora a {difunto} a su manera, en silencio.")],
    "frases_fin": [tr("{difunto} no dejó a nadie que siguiera su historia. Aquí termina la vida de {difunto} en Puerto Bravo.")],
    "frases_fin_elegido": [tr("Aquí termina la vida de {difunto} en Puerto Bravo.")],
}, cero=("edad_azar", "notario_precio", "herencia_habilidad", "herencia_afinidad", "herencia_afinidad_max", "duelo_dias", "duelo_animo", "relevo_estres", "relevo_peso_anio", "relevo_forma_anio",
         "relevo_cuerpo_azar"))

AJF = Ajustes("fans", {
    "seguidores_fans": 400, "seguidores_prensa": 250, "cada_min": 45, "prob": 35, "metros": 15, "animo": 2, "seguidores_foto": 3, "prensa_prob": 60,
}, {
    "frases_foto": [tr("{n} se te acerca con el móvil en la mano: «¡Eres tú! ¿Una foto, por favor?» Sonreís y clic.")],
    "frases_autografo": [tr("{n} te para con un papel y un boli: «¿Me firmas aquí? Es para mi hermana».")],
    "frases_titular": [tr("Brava Corazón: ¡pillados! {tu} y {n}, muy juntos en {plan}.")],
}, cero=("animo", "seguidores_foto", "prensa_prob"))

TEMAS_SERIE = [
    {"id": "flores", "nombre": tr("las flores"), "tema": tr("Hablarle de flores"), "regalo": "flores"},
    {"id": "chocolate", "nombre": tr("el chocolate"), "tema": tr("Hablarle de chocolate"), "regalo": "bombones"},
    {"id": "tabaco", "nombre": tr("el tabaco"), "tema": tr("Encenderte un cigarro mientras habláis")},
    {"id": "cine", "nombre": tr("el cine"), "tema": tr("Hablarle de una película"), "plan": "cine"},
    {"id": "perros", "nombre": tr("los perros"), "tema": tr("Hablarle de perros")},
    {"id": "playa", "nombre": tr("la playa"), "tema": tr("Hablarle de la playa"), "plan": "paseo"},
]
MANCHAS_SERIE = [
    {"id": "sangre", "nombre": tr("sangre"), "sonidos": ["muerte_npc", "dolor"], "metros": 4, "cantidad": 30, "prob": 60, "delata": True, "trato": 10,
     "frases": [tr("{n} se aparta un paso: «¿Eso es sangre?»")]},
    {"id": "barro", "nombre": tr("barro"), "lluvia": True, "cantidad": 4, "trato": 3, "frases": [tr("«Vienes perdid[o|a] de barro», te dice {n}.")]},
]
TEMAS, MANCHAS = [], []
# De dónde puede venir la sangre que se explica a la policía (vs_manchar); son claves de la partida, no se traducen.
ORIGENES_SANGRE = ("propia", "servicio", "defensa")


def configurar(datos):
    def leer(clave, serie):
        v = datos.get(clave)
        lista = [dict(x) for x in v if isinstance(x, dict) and x.get("id") and x.get("nombre")] if isinstance(v, list) else []
        return lista or [dict(x) for x in serie]
    TEMAS[:] = leer("temas_gustos", TEMAS_SERIE)
    MANCHAS[:] = leer("manchas", MANCHAS_SERIE)


configurar({})


def tema(ident):
    return next((t for t in TEMAS if t["id"] == ident), None)


def mancha(ident):
    return next((m for m in MANCHAS if m["id"] == ident), None)


def gustos_activo(p):
    return bool(p.cfg["gustos_cumples"]) and not p.en_servidor


def opciones(lista_p, Depende):
    """La opción de la sangre de la ropa ante la policía, en Opciones, junto a Ropa sucia y olor."""
    return [lista_p("ropa_sangre", tr("La sangre de tu ropa ante la policía"),
                    {"explica": tr("se explica si es tuya o de servicio"), "siempre": tr("cualquier mancha te delata"), "nunca": tr("no te delata")},
                    tr("Con la ropa sucia en realista, una mancha grande de sangre puede delatarte ante un policía cercano. Con se explica, que es lo de serie, "
                       "el juego recuerda de dónde viene: la de tus propias heridas cuando te pegan o te disparan, la de un aviso estando de servicio como agente "
                       "(una detención, un sospechoso abatido) y la de quien te atacó primero, en defensa propia, se explica al agente que te para, que te deja "
                       "seguir sin delito ni apercibimiento; solo cuenta la sangre de otra gente que no sabrías explicar. Con cualquier mancha te delata, lo de "
                       "antes: de agente de servicio te cuesta un apercibimiento, y si no, un delito. Con no te delata, la policía no se fija en la sangre. "
                       "La sangre se quita lavando la ropa. En un servidor en línea no cuenta."),
                    depende=Depende("ropa_olor", cuando=lambda c: c["ropa_olor"] == "realista"))]


def ropa_activa(p):
    return p.cfg["ropa_olor"] != "no" and not p.en_servidor


def envejecer_activo(p):
    return p.cfg["envejecer"] != "no" and not p.en_servidor


def muerte_permanente(p):
    return bool(p.cfg["muerte_permanente"]) and not p.en_servidor


def fans_activo(p):
    return bool(p.cfg["fans_prensa"]) and not p.en_servidor and p.cfg["red_social_movil"]


class VidaSigue:
    """Mixin de Partida."""

    # ================================================================== gustos y cumpleaños
    def vs_gente(self):
        """Tu gente: [(clave, nombre, persona, social)] con las amistades de la calle y quien conoces de tu vida social."""
        out = []
        if self.vida_sentimental() or self.modo_adulto():
            for pid, r in self.j.relaciones.items():
                if not isinstance(r, dict) or r.get("estado") == "ex":
                    continue
                pers = self.persona_social(pid)
                if pers is not None:
                    out.append(("s:" + pid, pers["nombre"], pers, True))
        for k in self.j.conocidos:
            if isinstance(k, dict) and k.get("nombre"):
                out.append(("c:" + k["nombre"] + "|" + str(k.get("oficio", "")), k["nombre"], k, False))
        return out

    def vs_ficha(self, clave, pers=None):
        """Lo que le gusta y no a una persona, y su cumpleaños; se decide una vez, con la suerte de la partida."""
        g = self.mv()["gustos"]
        f = g.get(clave)
        if isinstance(f, dict) and TEMAS:
            return f
        rng = random.Random(zlib.crc32(f"{getattr(self.j, 'semilla', 0)}:{clave}".encode("utf-8")))
        ids = [t["id"] for t in TEMAS]
        gusta = []
        pers = pers or {}
        for t in TEMAS:                                          # lo que ya decían sus datos: su regalo favorito y sus planes
            if (t.get("regalo") and t.get("regalo") == pers.get("regalo")) or (t.get("plan") and t.get("plan") in (pers.get("gustos") or [])):
                gusta.append(t["id"])
        rng.shuffle(ids)
        gusta = gusta[:AJG.entero("n_gustos")]
        for i in ids:
            if len(gusta) >= AJG.entero("n_gustos"):
                break
            if i not in gusta:
                gusta.append(i)
        odia = [i for i in ids if i not in gusta][:AJG.entero("n_disgustos")]
        f = g[clave] = {"g": gusta, "d": odia, "sabe": [], "cumple": rng.randrange(max(1, AJG.entero("anio_dias"))), "fel": -1}
        return f

    def vs_cumple_en(self, clave):
        """Días que faltan para su cumpleaños (0, hoy)."""
        f = self.vs_ficha(clave)
        anio = max(1, AJG.entero("anio_dias"))
        return (int(f["cumple"]) - self.dia) % anio

    def vs_descubrir(self, clave, nombre, pers=None, genero="h", seguro=False):
        """Al hablar: a veces descubres uno de sus gustos o disgustos. Devuelve la frase o ""."""
        if not gustos_activo(self):
            return ""
        f = self.vs_ficha(clave, pers)
        if not seguro and random.random() * 100 >= AJG("descubrir_prob"):
            return ""
        nuevos = [i for i in f["g"] + f["d"] if i not in f["sabe"] and tema(i)]
        if not nuevos:
            return ""
        i = random.choice(nuevos)
        f["sabe"].append(i)
        t = tema(i)
        quien = {"nombre": nombre, "genero": genero}
        return huecos(AJG.frase("frases_gusta" if i in f["g"] else "frases_disgusta"), quien, cosa=t["nombre"])

    def vs_sabe_txt(self, clave):
        f = self.vs_ficha(clave)
        g = [tema(i)["nombre"] for i in f["g"] if i in f["sabe"] and tema(i)]
        d = [tema(i)["nombre"] for i in f["d"] if i in f["sabe"] and tema(i)]
        partes = []
        if g:
            partes.append(tr("le gusta: {l}").format(l=", ".join(g)))
        if d:
            partes.append(tr("no soporta: {l}").format(l=", ".join(d)))
        return "; ".join(partes) or tr("aún no sabes qué le gusta")

    def vs_cumple_txt(self, clave):
        n = self.vs_cumple_en(clave)
        return tr("su cumpleaños es hoy") if n == 0 else tr("cumple años mañana") if n == 1 else tr("cumple años dentro de {n} días").format(n=n)

    def vs_regalo(self, pid, pers, regalo_id, afin):
        """Un regalo a alguien de tu vida social: lo que vale según sus gustos y si es su cumpleaños. (afinidad, frase)"""
        if not gustos_activo(self):
            return afin, ""
        clave = "s:" + pid
        f = self.vs_ficha(clave, pers)
        quien = {"nombre": pers["nombre"], "genero": pers.get("genero", "h")}
        partes = []
        t = next((t for t in TEMAS if t.get("regalo") == regalo_id), None)
        if t is not None and t["id"] in f["g"]:
            afin = int(round(afin * AJG("gusto_mult")))
            partes.append(huecos(AJG.frase("frases_regalo_gusta"), quien))
            if t["id"] not in f["sabe"]:
                f["sabe"].append(t["id"])
        elif t is not None and t["id"] in f["d"]:
            afin = -AJG.entero("disgusto_afinidad")
            partes.append(huecos(AJG.frase("frases_regalo_disgusta"), quien))
            if t["id"] not in f["sabe"]:
                f["sabe"].append(t["id"])
        if self.vs_cumple_en(clave) == 0 and afin > 0:
            afin = int(round(afin * AJG("cumple_mult")))
            partes.append(huecos(AJG.frase("frases_regalo_cumple"), quien))
        return afin, " ".join(partes)

    def vs_hablar_tema(self, clave, nombre, genero, tid, pid=None, pers=None):
        """Le hablas de un tema: chispa si le encanta, frenazo si no lo soporta. Devuelve la frase."""
        f = self.vs_ficha(clave, pers)
        t = tema(tid)
        quien = {"nombre": nombre, "genero": genero}
        if t is None:
            return ""
        hoy = f.setdefault("temas_hoy", {})
        if hoy.get("dia") != self.dia:
            hoy.clear()
            hoy["dia"] = self.dia
        repetido = tid in hoy
        hoy[tid] = 1
        if tid not in f["sabe"] and (tid in f["g"] or tid in f["d"]):
            f["sabe"].append(tid)
        if tid in f["g"]:
            self.son("gusto_chispa", cat="interfaz", vol=0.4)
            if pid and not repetido:
                self.sumar_afinidad(pid, AJG.entero("chispa_afinidad"))
            return huecos(AJG.frase("frases_chispa"), quien) + " " + huecos(AJG.frase("frases_gusta"), quien, cosa=t["nombre"])
        if tid in f["d"]:
            self.son("gusto_frenazo", cat="interfaz", vol=0.4)
            if pid and not repetido:
                self.sumar_afinidad(pid, -AJG.entero("frenazo_afinidad"))
            return huecos(AJG.frase("frases_frenazo"), quien)
        return huecos(AJG.frase("frases_neutro"), quien)

    def vs_temas_para(self, clave, pers=None):
        """Unos cuantos temas para sacar hoy, con alguno que le guste o no, para que haya de todo."""
        f = self.vs_ficha(clave, pers)
        rng = random.Random(f"{clave}:{self.dia}")
        ids = [t["id"] for t in TEMAS]
        rng.shuffle(ids)
        elegidos = ids[:max(1, AJG.entero("temas_cita"))]
        extra = [i for i in f["g"][:1] + f["d"][:1] if i not in elegidos]
        return [tema(i) for i in (elegidos[:-len(extra)] if extra else elegidos) + extra if tema(i)]

    def vs_felicitar(self, clave, nombre, genero, pid=None, conocido=None):
        f = self.vs_ficha(clave)
        if f.get("fel") == self.dia:
            return tr("Ya le has felicitado hoy.")
        f["fel"] = self.dia
        self.son("movil", cat="interfaz", vol=0.6)
        if pid:
            self.sumar_afinidad(pid, AJG.entero("felicitar_afinidad"))
        if conocido is not None:
            conocido["amistad"] = min(100, int(conocido.get("amistad", 0)) + AJG.entero("felicitar_amistad"))
        self.cambiar_animo(2)
        return huecos(AJG.frase("frases_felicitar"), {"nombre": nombre, "genero": genero})

    def _vs_dia_cumples(self):
        if not gustos_activo(self):
            return
        for clave, nombre, pers, social in self.vs_gente():
            n = self.vs_cumple_en(clave)
            if n == 1:
                self.son("cumple_aviso", cat="interfaz", vol=0.5)
                self.decir(huecos(AJG.frase("frases_vispera"), {"nombre": nombre, "genero": pers.get("genero", "h")}))
            elif n == 0:
                self.decir(huecos(AJG.frase("frases_cumple_hoy"), {"nombre": nombre, "genero": pers.get("genero", "h")}))

    # ================================================================== la ropa y el olor
    def vs_ropa(self):
        """El estado de la ropa que llevas puesta: {"m": {mancha: 0-100}, "g": desgaste}."""
        r = self.mv()["ropa"]
        clave = str(getattr(self.j, "ropa", "") or "ropa")
        e = r.get(clave)
        if not isinstance(e, dict):
            e = r[clave] = {"m": {}, "g": 0.0}
        return e

    def _vs_factor(self):
        return AJR("realista") if self.cfg["ropa_olor"] == "realista" else AJR("suave")

    def vs_manchar(self, ident, cantidad=None, origen=None):
        """Mancha la ropa que llevas. En una mancha que delata (la sangre), `origen` dice de quién es lo que se añade, para
        poder explicarlo a la policía: "propia" (tus heridas), "servicio" (de agente, en un aviso), "defensa" (de quien te
        atacó primero) o None (de otra persona: eso no se explica)."""
        if not ropa_activa(self):
            return
        m = mancha(ident)
        if m is None:
            return
        e = self.vs_ropa()
        n = _num(m.get("cantidad"), 10) if cantidad is None else cantidad
        antes = _num(e["m"].get(ident), 0)
        e["m"][ident] = min(100.0, antes + n * self._vs_factor())
        if m.get("delata") and origen in ORIGENES_SANGRE:
            sg = e.setdefault("sg", {})
            sg[origen] = _num(sg.get(origen), 0) + (e["m"][ident] - antes)

    def _vs_origen_sangre(self, nombre, xy):
        """De quién es la sangre que salpica al oír `nombre` en `xy`: la tuya (tu propio quejido, que suena sin sitio), la
        de un aviso estando de servicio, la de quien te atacó primero, o None si es de otra persona."""
        if xy is None:
            return "propia"
        if hasattr(self, "de_servicio") and self.de_servicio():
            return "servicio"
        if any(q.x == xy[0] and q.y == xy[1] and getattr(q, "agresor", False) and not getattr(q, "provocado", False) for q in self.personas):
            return "defensa"
        return None

    def vs_manchar_por_sonido(self, nombre, xy=None):
        if not ropa_activa(self) or self.j.veh:
            return
        for m in MANCHAS:
            if nombre in (m.get("sonidos") or []):
                metros = _num(m.get("metros"), 0)
                if metros and xy is not None:
                    x, y = self.pos()
                    if math.hypot(xy[0] - x, xy[1] - y) > metros:
                        continue
                if random.random() * 100 < _num(m.get("prob"), 100):
                    self.vs_manchar(m["id"], origen=self._vs_origen_sangre(nombre, xy) if m.get("delata") else None)

    def vs_sangre_explicable(self, e=None):
        """La sangre de tu ropa: (la que no sabrías explicar, de dónde viene sobre todo la que sí). La que se manchó antes de
        llevar la cuenta, o de otra persona, no se explica."""
        e = self.vs_ropa() if e is None else e
        total = _num(e["m"].get("sangre"), 0)
        sg = {k: _num(v, 0) for k, v in (e.get("sg") or {}).items() if k in ORIGENES_SANGRE}
        explica = min(total, sum(sg.values()))
        return total - explica, (max(sg, key=sg.get) if explica > 0 else None)

    def vs_mancha_visible(self):
        """La mancha que más se ve, o None."""
        if not ropa_activa(self):
            return None
        e = self.vs_ropa()
        cand = [(n, i) for i, n in e["m"].items() if _num(n) >= AJR("visible") and mancha(i)]
        return mancha(max(cand)[1]) if cand else None

    def vs_ropa_txt(self):
        if not ropa_activa(self):
            return ""
        e = self.vs_ropa()
        manchas = [mancha(i)["nombre"] for i, n in e["m"].items() if _num(n) >= AJR("visible") and mancha(i)]
        partes = []
        if manchas:
            partes.append(tr("Llevas la ropa manchada de {l}.").format(l=", ".join(manchas)))
        if _num(e.get("g")) >= AJR("gastada"):
            partes.append(tr("La ropa está muy gastada: se zurce en casa, se arregla en la sastrería o se compra nueva."))
        if self.vs_perfumado():
            partes.append(tr("Llevas perfume."))
        return " ".join(partes)

    def vs_trato_ropa(self, n):
        """Lo que resta (o suma, con perfume) a la confianza que te cogen al hablar. A veces lo comentan."""
        if not ropa_activa(self) or n <= 0:
            return 0
        extra = 0.0
        m = self.vs_mancha_visible()
        if m is not None or _num(self.vs_ropa().get("g")) >= AJR("gastada"):
            extra -= n * AJR("trato_pct") / 100.0 + (_num(m.get("trato"), 0) / 10.0 if m else 0)
        if self.vs_perfumado():
            extra += AJR("perfume_trato")
        return extra

    def vs_comentario_ropa(self, f):
        """Lo que dice la gente de tu ropa al empezar a hablar, o ""."""
        m = self.vs_mancha_visible()
        if m is None or random.random() * 100 >= AJR("comentario_prob"):
            if ropa_activa(self) and _num(self.vs_ropa().get("g")) >= AJR("gastada") and random.random() * 100 < AJR("comentario_prob") / 2:
                return quien_es(AJR.frase("frases_gastada"))
            return ""
        return huecos(random.choice(_textos(m.get("frases")) or [""]), {"nombre": f.get("nombre", ""), "genero": f.get("genero", "h")})

    def vs_lavar(self, en_lavanderia=False):
        """La lavadora de casa o la lavandería: toda tu ropa limpia. Devuelve (hecho, frase)."""
        if en_lavanderia and not self.pagar(AJR.entero("lavanderia_precio")):
            return False, ""
        for e in self.mv()["ropa"].values():
            if isinstance(e, dict):
                e["m"], e["sg"] = {}, {}
                e.pop("sg_dicho", None)
                e["g"] = min(100.0, _num(e.get("g")) + AJR("desgaste_lavado"))
        self.son("lavadora", cat="interfaz", vol=0.6)
        if AJR("lavado_horas"):
            self.pasar_horas(AJR("lavado_horas"))
        return True, quien_es(AJR.frase("frases_lavanderia" if en_lavanderia else "frases_lavar"))

    def vs_es_lavanderia(self, l):
        return ropa_activa(self) and l is not None and l.id in AJR.lista("lugares_lavanderia")

    def vs_perfumado(self):
        return int(_num(self.mv().get("perfume"), -1)) >= self.dia * 1440 + self.reloj

    def vs_perfumarse(self, horas=None):
        """Te echas perfume: unas horas de mejor trato y sin olor. Devuelve la frase."""
        h = AJR("perfume_horas") if not horas else horas
        self.mv()["perfume"] = self.dia * 1440 + self.reloj + h * 60
        self.son("perfume", cat="interfaz", vol=0.5)
        return quien_es(AJR.frase("frases_perfume"))

    def vs_olor_sigilo(self, ms, cerca, oido):
        """En un paso de sigilo: los metros de más a los que te huelen los vigilantes (poca higiene y sin perfume), y la
        primera vez que te huelen se dice. Lo llama misiones._paso_sigilo."""
        if not ropa_activa(self) or self.j.veh or not self.apesta() or self.vs_perfumado():
            return 0.0
        extra = AJR("olor_metros") * self._vs_factor()
        if oido < cerca <= oido + extra and not ms.get("sig_olisquea"):
            ms["sig_olisquea"] = True
            self.son("olisquear", cat="interfaz", vol=0.6)
            self.decir(quien_es(AJR.frase("frases_olisquea")), True)
        return extra

    def _vs_actualizar_ropa(self, dt):
        if not ropa_activa(self):
            return
        self._vs_t_barro = getattr(self, "_vs_t_barro", 0.0) - dt
        if self._vs_t_barro <= 0:
            self._vs_t_barro = AJR("barro_cada")
            x, y = self.pos()
            antes = getattr(self, "_vs_pos_barro", None)
            self._vs_pos_barro = (x, y)
            if self.lluvia and not self.j.veh and antes is not None and math.hypot(x - antes[0], y - antes[1]) > 1.5 \
                    and self.mundo.superficie(x, y) in AJR.lista("suelos_barro"):
                for m in MANCHAS:
                    if m.get("lluvia"):
                        self.vs_manchar(m["id"], _num(m.get("cantidad"), AJR("barro_cantidad")))
        m = mancha("sangre")
        e = self.vs_ropa()
        modo = self.cfg["ropa_sangre"]
        if m is None or not m.get("delata") or self.cfg["ropa_olor"] != "realista" or modo == "nunca" or _num(e["m"].get("sangre")) < AJR("sangre_umbral") \
                or self.j.estrellas or self.j.veh:
            return
        self._vs_t_poli = getattr(self, "_vs_t_poli", 0.0) - dt
        if self._vs_t_poli > 0:
            return
        self._vs_t_poli = AJR("policia_cada")
        x, y = self.pos()
        poli = [q for q in self.personas if q.tipo == "policia" and not q.muerto and not getattr(q, "companero", False) and q.dist(x, y) <= AJR("policia_metros")]
        if not poli or random.random() * 100 >= AJR("policia_prob"):
            return
        ajena, origen = self.vs_sangre_explicable(e)
        if modo == "explica" and ajena < AJR("sangre_umbral"):
            total = _num(e["m"].get("sangre"))
            if total > _num(e.get("sg_dicho"), -1):              # se explica una vez; se vuelve a preguntar si se mancha más
                e["sg_dicho"] = total
                self.decir(quien_es(AJR.frase("frases_sangre_" + (origen or "propia"))), True)
            return
        self.decir(quien_es(AJR.frase("frases_policia_sangre")), True)
        self.delito(1, tr("ropa manchada de sangre"))

    # ================================================================== envejecer
    def vs_edad(self):
        d = self.mv()
        if "edad" not in d:
            d["edad"] = int(AJV("edad_inicial") + random.randint(-AJV.entero("edad_azar"), AJV.entero("edad_azar")))
            d["edad_dia"] = self.dia
        return int(d["edad"])

    def _vs_dias_anio(self):
        return max(1, AJV.entero("normal_dias") if self.cfg["envejecer"] == "normal" else AJV.entero("despacio_dias"))

    def vs_anios_pasados(self):
        """Los años que han pasado para los adultos desde que el juego lleva la cuenta: los que cumplen tu pareja y la
        gente de tu vida. Una partida de antes empieza en cero: nadie cumple de golpe los años que no se contaron."""
        return _num(self.mv().get("anios"), 0.0)

    def vs_edad_de(self, pers):
        """Los años de una persona de tu vida (tu pareja, alguien que conoces): los de sus datos y los que han pasado. Si ya
        ha celebrado el cumpleaños de este año, el que cumplió ese día ya cuenta (_vs_cumplen_hoy)."""
        cumplidos = (self.mv().get("cumplidos") or {}).get(str(pers.get("id")), 0)
        return int(_num(pers.get("edad"), AJV("edad_inicial"))) + max(int(self.vs_anios_pasados()), int(_num(cumplidos)))

    def _vs_cumplen_hoy(self):
        """Quien celebra hoy su cumpleaños tiene desde hoy un año más: antes la edad subía otro día cualquiera, cuando se
        completaba el año de los adultos (foro, 1.8.9). Nunca va más de un año por delante de esa cuenta."""
        if not gustos_activo(self) or not envejecer_activo(self):
            return
        for clave, _nombre, pers, social in self.vs_gente():
            if social and pers.get("id") and self.vs_cumple_en(clave) == 0:
                self.mv().setdefault("cumplidos", {})[str(pers["id"])] = int(self.vs_anios_pasados()) + 1

    def _vs_crecido(self, dias):
        """Los años que ha crecido en esos días el hijo que más ha crecido, con lo que de verdad ha crecido cada uno (también
        el día en que nace o en que cumple los dieciocho). Deja apuntado en cada hijo lo crecido, para la próxima vez."""
        ritmo = max(0.01, self.fam_ritmo())
        mas = 0.0
        for h in self.fam_hijos():
            ahora = self.fam_edad_dias(h)
            antes = min(ahora, _num(h.get("dias_vistos"), max(0.0, ahora - dias / ritmo)))
            h["dias_vistos"] = ahora
            mas = max(mas, self.fam_anios_exactos(h, ahora) - self.fam_anios_exactos(h, antes))
        return mas

    def _vs_anios_en(self, dias):
        """Los años que pasan para los adultos en esos días. Con la opción «El paso del tiempo en la familia» en todos al
        mismo ritmo (de serie), mientras crece un hijo menor de edad, los que crece él: si cumple diez años, tú y tu pareja
        también. Si no, o con los hijos más deprisa, al ritmo de Envejecer."""
        normal = dias / self._vs_dias_anio()
        crecido = self._vs_crecido(dias)
        if self.cfg["familia_tiempo"] == "juntos" and self.fam_activa():
            return max(normal, crecido)
        return normal

    def _vs_dia_edad(self):
        d = self.mv()
        if not envejecer_activo(self):
            d["edad_visto"] = self.dia                           # sin envejecer no se acumula nada para luego
            self._vs_crecido(0)                                  # ni lo que crecen los hijos
            return
        edad = self.vs_edad()
        if "edad_visto" not in d:                                # una partida de antes: lo que llevaba desde su último cumpleaños, al ritmo de Envejecer
            d["edad_frac"] = max(0.0, self.dia - int(_num(d.get("edad_dia"), self.dia))) / self._vs_dias_anio()
            d["edad_visto"] = self.dia
        dias = max(0, self.dia - int(_num(d.get("edad_visto"), self.dia)))
        d["edad_visto"] = self.dia
        anios = self._vs_anios_en(dias)                          # con cero días, solo apunta lo crecido por los hijos
        d["anios"] = self.vs_anios_pasados() + anios
        self._vs_hijos_mayores()                                 # quien cumple hoy los dieciocho, con los años de hoy ya contados
        frac = _num(d.get("edad_frac"), 0.0) + anios
        n = int(frac + 1e-9)                                     # un año que llega por sumas de decimales no se queda en 0,9999
        d["edad_frac"] = frac - n
        if n <= 0:
            return
        d["edad"] = edad + n
        d["edad_dia"] = self.dia
        self.son("cumple_aviso", cat="interfaz", vol=0.5)
        t = AJV.frase("frases_cumple", edad=edad + n)
        for umbral, clave in ((AJV("anciano"), "frases_anciano"), (AJV("mayor"), "frases_mayor"), (AJV("madura"), "frases_madura")):
            if edad < int(umbral) <= edad + n:
                t += " " + AJV.frase(clave)
                break
        self.decir(quien_es(t))

    def _vs_hijos_mayores(self):
        """Apunta, a cada hijo que ya es mayor de edad, en qué punto de los años de los adultos cumplió la mayoría: desde
        ahí cumple años con los adultos (vs_anios_hijo). Al de una partida de antes, con los años que ya llevaba."""
        for h in self.fam_hijos():
            if "anios_18" not in h and self.fam_es_adulto(h):
                a = self.fam_anios(h)
                extra = int(max(0.0, self.fam_edad_dias(h) - self.fam_dias_para(a)) / self._vs_dias_anio())
                h["anios_18"] = self.vs_anios_pasados() - extra

    def vs_factor_velocidad(self):
        """Con los años, algo más despacio a pie. Nunca impide jugar."""
        if not envejecer_activo(self):
            return 1.0
        e = self.vs_edad()
        return AJV("velocidad_anciano") if e >= AJV("anciano") else AJV("velocidad_mayor") if e >= AJV("mayor") else 1.0

    # ================================================================== el testamento y el relevo
    def vs_es_notaria(self, l):
        return l is not None and l.id in AJV.lista("lugares_notario") and not self.en_servidor

    def vs_testamento(self):
        t = self.mv().get("testamento")
        return t if isinstance(t, dict) else None

    def vs_herederos(self):
        """Quien puede heredar: [(clave, nombre)]. Tus hijos, tu pareja y una obra benéfica."""
        out = []
        if hasattr(self, "fam_hijos"):
            for h in self.fam_hijos():
                out.append(("h:" + str(h.get("id")), h.get("nombre") or tr("tu hijo")))
        if self.j.pareja:
            pers = self.persona_social(self.j.pareja)
            if pers:
                out.append(("p:" + self.j.pareja, pers["nombre"]))
        out.append(("caridad", tr("el comedor social")))
        return out

    def vs_relevos(self):
        """Quien puede seguir tu historia: [(clave, nombre)], como vs_candidatos."""
        return [(c["clave"], c["nombre"]) for c in self.vs_candidatos()]

    def vs_anios_hijo(self, h):
        """Los años de un hijo: los de su etapa y, ya mayor de edad, los que cumple después con los adultos si se envejece."""
        a = self.fam_anios(h)
        if self.fam_es_adulto(h) and envejecer_activo(self):
            if "anios_18" in h:
                return a + int(max(0.0, self.vs_anios_pasados() - _num(h.get("anios_18"), 0.0)) + 1e-9)
            a += int(max(0.0, self.fam_edad_dias(h) - self.fam_dias_para(a)) / self._vs_dias_anio())
        return a

    def vs_candidatos(self):
        """Quien puede seguir tu historia, del primero al último: tus hijas e hijos mayores de edad (del mayor al menor), tu
        pareja y, si no tienes hijos mayores de edad, tus hermanos adultos. Quien dice tu testamento va el primero.
        [{"clave", "nombre", "genero", "edad", "que"}]"""
        out = []
        hijos = [h for h in self.fam_hijos() if self.fam_es_adulto(h) and not h.get("tutela")] if hasattr(self, "fam_hijos") else []
        for h in sorted(hijos, key=lambda h: -self.fam_edad_dias(h)):
            out.append({"clave": "h:" + str(h.get("id")), "nombre": h.get("nombre") or (tr("tu hija") if h.get("genero") == "m" else tr("tu hijo")),
                        "genero": h.get("genero", "h"), "edad": self.vs_anios_hijo(h), "que": tr("tu hija") if h.get("genero") == "m" else tr("tu hijo")})
        pers = self.persona_social(self.j.pareja) if self.j.pareja else None
        if pers:
            out.append({"clave": "p:" + self.j.pareja, "nombre": pers["nombre"], "genero": pers.get("genero", "h"),
                        "edad": self.vs_edad_de(pers), "que": tr("tu pareja")})
        if not hijos and hasattr(self, "sis") and hasattr(self.sis, "familia_prota"):
            fp = self.sis.familia_prota
            for x in fp.hermanos_adultos():
                out.append({"clave": "f:" + str(x["id"]), "nombre": x["nombre"], "genero": x.get("genero", "h"), "edad": fp.edad(x),
                            "que": x.get("parentesco") or (tr("tu hermana") if x.get("genero") == "m" else tr("tu hermano"))})
        t = self.vs_testamento() or {}
        elegido = next((c for c in out if c["clave"] == t.get("relevo")), None)
        if elegido is not None:
            out.remove(elegido)
            out.insert(0, elegido)
        return out

    def vs_candidato(self, clave):
        return next((c for c in self.vs_candidatos() if c["clave"] == clave), None)

    def vs_candidato_txt(self, c):
        """Quién es, para el menú: «Nora: tu hija, mujer de 30 años»."""
        return tr("{n}: {que}, {sexo} de {edad} años").format(n=c["nombre"], que=c["que"], sexo=tr("mujer") if c["genero"] == "m" else tr("hombre"), edad=c["edad"])

    def vs_nombre_de(self, clave):
        n = next((n for k, n in self.vs_herederos() if k == clave), None)
        if n is None:
            c = self.vs_candidato(clave) if clave else None
            n = c["nombre"] if c else tr("nadie")
        return n

    def vs_firmar_testamento(self, reparto):
        """Firmas el testamento ante notario. Devuelve (hecho, frase)."""
        if not self.pagar(AJV.entero("notario_precio")):
            return False, ""
        self.mv()["testamento"] = dict(reparto, dia=self.dia)
        self.son("firma_divorcio", cat="interfaz", vol=0.6)
        return True, tr("Firmas el testamento ante notario. Queda guardado en la notaría, y lo puedes cambiar cuando quieras.")

    def vs_relevo_elegido(self):
        """Quien sigue tu historia si no se elige otro: el del testamento si aún puede; si no, tu hija o tu hijo mayor de
        edad de más edad; si no, tu pareja; si no, tu hermano adulto mayor; o None."""
        rel = self.vs_candidatos()
        return rel[0]["clave"] if rel else None

    def vs_al_morir(self):
        """Con la muerte permanente: se lee el testamento y, según la opción «Al morir con muerte permanente», se pregunta en
        un menú (seguir como tu heredero, una partida nueva o terminar con el resumen) o sigue directamente tu heredero.
        Sin nadie que siga, la partida acaba. True si se encarga."""
        if not muerte_permanente(self):
            return False
        difunto = (self.j.nombre + " " + self.j.apellido).strip()
        relevo = self.vs_relevo_elegido()
        self.son("testamento_lectura", cat="interfaz", vol=0.7)
        lineas = [(tr("Narrador"), quien_es(AJV.frase("frases_lectura", difunto=difunto)))]
        if self.cfg["muerte_permanente_relevo"] == "heredero":
            if not relevo:
                self._vs_terminar(lineas, difunto, AJV.frase("frases_fin", difunto=difunto))
                return True
            self.app.abrir(Dialogo(self.app, lineas + self.vs_hacer_relevo(relevo, difunto)))
            return True
        if relevo:
            lineas.append((tr("Narrador"), self.vs_relevo_txt(relevo)))
        self.app.abrir(Dialogo(self.app, lineas, lambda: self.vs_menu_muerte(relevo, difunto)))
        return True

    def vs_relevo_txt(self, relevo):
        """Quien puede seguir tu historia, dicho para el menú de la muerte: «Lucía, tu pareja, de 29 años»."""
        c = self.vs_candidato(relevo) or {"nombre": self.vs_nombre_de(relevo), "que": tr("tu familia"), "edad": AJV.entero("edad_inicial")}
        return tr("Puede seguir tu historia {n}, {que}, de {edad} años.").format(n=c["nombre"], que=c["que"], edad=c["edad"])

    def vs_menu_muerte(self, relevo, difunto):
        """El menú tras la lectura del testamento: seguir como cada uno de los que pueden seguir tu historia (el primero, el
        de serie), empezar una partida nueva o terminar con el resumen de tu vida. Escape sigue como el primero; sin nadie
        que siga, hay que elegir."""
        app = self.app
        m = None
        cands = self.vs_candidatos()

        def seguir(clave):
            def f():
                app.cerrar(m)
                app.abrir(Dialogo(app, self.vs_hacer_relevo(clave, difunto)))
            return f

        def nueva():
            app.cerrar(m)
            from . import menus_vida

            def empezar():
                app.volver_al_menu()
                menus_vida.elegir_personaje(app)
            self.transicion = True
            app.abrir(Dialogo(app, [(tr("Narrador"), quien_es(AJV.frase("frases_fin_elegido", difunto=difunto)))], empezar))

        def terminar():
            app.cerrar(m)
            self._vs_terminar([], difunto, AJV.frase("frases_fin_elegido" if relevo else "frases_fin", difunto=difunto))
        ops = []
        for c in cands:
            ops.append(Opcion(tr("Seguir como {quien}").format(quien=self.vs_candidato_txt(c)), seguir(c["clave"]),
                              ayuda=tr("Empieza con su propia salud, su edad y su aspecto, y con lo que le dejas en el testamento, las deudas y los "
                                       "enemigos. Tus otros hijos son sus hermanos, no sus hijos.")))
        ops.append(Opcion(tr("Empezar una partida nueva"), nueva,
                          ayuda=tr("Esta vida termina aquí y eliges personaje para empezar la historia desde el principio. Tus partidas guardadas no se tocan.")))
        ops.append(Opcion(tr("Terminar con el resumen de tu vida"), terminar,
                          ayuda=tr("Esta vida termina aquí: oyes el resumen de tu vida y vuelves al menú principal. Tus partidas guardadas no se tocan.")))
        if len(cands) > 1:
            intro = tr("Pueden seguir tu historia {n} personas: elige con quién sigues. Escape sigue con {quien}, la primera de la lista.").format(
                n=len(cands), quien=cands[0]["nombre"])
        elif cands:
            intro = tr("Solo puede seguir tu historia {quien}.").format(quien=self.vs_candidato_txt(cands[0]))
        else:
            intro = tr("No hay nadie que pueda seguir tu historia.")
        m = MenuMuerte(app, tr("Has muerto. ¿Cómo sigue la historia?"), ops, intro=intro, al_escape=seguir(cands[0]["clave"]) if cands else None)
        app.abrir(m)

    def _vs_terminar(self, lineas, difunto, frase):
        """Aquí acaba la partida: la frase del final y el resumen de la vida, y al menú principal."""
        lineas = list(lineas) + [(tr("Narrador"), quien_es(frase)), (tr("Narrador"), self.vs_resumen_vida())]
        self.transicion = True
        self.app.abrir(Dialogo(self.app, lineas, self.app.volver_al_menu))

    def vs_hacer_relevo(self, relevo, difunto):
        """El reparto del testamento y el relevo. Devuelve las líneas para el diálogo: lo que va a cada cual, quién eres ahora
        y qué ha cambiado."""
        t = self.vs_testamento() or {}
        lineas = []
        for que, nombre in (("casas", tr("Las casas")), ("negocios", tr("Los negocios")), ("dinero", tr("El dinero")), ("banda", tr("La banda"))):
            quien = t.get(que) or relevo
            lineas.append((tr("Narrador"), tr("{que}, para {quien}.").format(que=nombre, quien=self.vs_nombre_de(quien))))
        joyas = __import__("juego.joyeria", fromlist=["x"]).al_heredar(self, t.get("joyas"), relevo, difunto)      # las joyas, con sus recuerdos (1.8.4)
        if joyas:
            lineas.append((tr("Narrador"), joyas))
        frase, ahora = self.vs_relevar(relevo, t, difunto)
        lineas.append((tr("Narrador"), frase))
        lineas += [(tr("Narrador"), x) for x in ahora]
        return lineas

    # lo que es de la persona, no de la herencia: quien sigue empieza con lo suyo, que es lo de una partida nueva
    PERSONAL = ("hambre", "sueno", "sed", "suciedad", "its", "efectos", "adiccion", "ultima_dosis", "lesion", "foco", "gimnasio_dia", "cafeina",
                "blindaje", "agachado", "estrellas", "puntos_busqueda", "antecedentes", "justicia", "carne_puntos", "cargos_helicoptero", "alias",
                "titulos", "universidad", "biblioteca", "contrato", "policia", "iglesia", "quedadas", "peticion_pareja", "mudanza", "convive_hoy",
                "ropa", "calzado", "accesorios", "arma_guardada")

    def vs_relevar(self, relevo, t, difunto):
        """Pasa la historia a quien hereda: otra persona, con su propia salud, su edad y su aspecto, sin lo personal de quien
        murió (heridas, enfermedades, adicciones, cansancio, ropa, antecedentes, estudios, trabajo), y con lo que le toca del
        testamento, las deudas y los enemigos. Quien hereda deja de estar por la ciudad como alguien aparte. Devuelve la
        frase del relevo y las frases de quién eres ahora y qué ha cambiado."""
        from .entidades import Jugador
        from . import genero
        j = self.j
        d = self.mv()
        base = Jugador()
        antes = {"salud": int(j.salud_max), "edad": self.vs_edad(), "genero": j.genero, "voz": getattr(j, "voz", "dani")}
        nuevo = {"nombre": tr("tu hijo"), "genero": "h"}
        edad = AJV.entero("edad_inicial")
        aspecto, parentesco = {}, "hijo"
        superviviente = None
        familia_txt = []
        fp = self.sis.familia_prota
        if relevo.startswith("f:"):                              # tu hermana o tu hermano adulto
            x = fp.miembro(relevo[2:]) or {}
            parentesco = "hermano"
            nuevo = {"nombre": x.get("nombre") or tr("tu hermano"), "genero": x.get("genero", "h")}
            edad = fp.edad(x) or edad
            if j.pareja:                                         # la pareja de quien murió es tu cuñada o tu cuñado
                superviviente = self.persona_social(j.pareja)
                r = j.relaciones.get(j.pareja)
                if isinstance(r, dict):
                    r["estado"] = "conocida"
                    r["parentesco"] = "cunado"
                if j.convive == j.pareja:
                    j.convive, j.convive_casa, j.convive_desde = "", "", 0
                j.pareja = ""
            familia_txt = fp.al_relevo("hermano", quita=relevo[2:])
        elif relevo.startswith("h:"):
            h = next((h for h in self.fam_hijos() if "h:" + str(h.get("id")) == relevo), None)
            if h is not None:
                nuevo = {"nombre": h.get("nombre") or (tr("tu hija") if h.get("genero") == "m" else tr("tu hijo")), "genero": h.get("genero", "h")}
                edad = self.fam_anios(h)
                aspecto = h.get("aspecto") if isinstance(h.get("aspecto"), dict) else {}
                self.fam()["hijos"].remove(h)
                otro = h.get("pareja")                           # su otra madre o su otro padre, aunque ya no fuera pareja de quien murió (foro 1142)
                r = j.relaciones.get(otro) if otro else None
                if isinstance(r, dict) and otro != j.pareja:
                    r["estado"] = "conocida"
                    r["parentesco"] = "progenitor"
            if j.pareja:                                         # la pareja de quien murió es tu madre o tu padre: ya no es tu pareja
                superviviente = self.persona_social(j.pareja)
                r = j.relaciones.get(j.pareja)
                if isinstance(r, dict):
                    r["estado"] = "conocida"
                    r["parentesco"] = "progenitor"
                    for k in ("compromiso", "hoy", "desconfia_hasta"):
                        r.pop(k, None)
                if j.convive == j.pareja:
                    j.convive, j.convive_casa, j.convive_desde = "", "", 0
                j.pareja = ""
            familia_txt = fp.al_relevo("hijo")                   # sus otros hijos son tus hermanos, no tus hijos
        else:
            pid = relevo[2:]
            pers = self.persona_social(pid) or {}
            parentesco = "pareja"
            nombre_pila = str(pers.get("nombre", tr("tu pareja")))
            apellido = str(pers.get("apellido") or "")
            if apellido and nombre_pila.endswith(" " + apellido):          # «Lucía Ferrer» lleva ya el apellido: el nombre es «Lucía»
                nombre_pila = nombre_pila[:-len(apellido) - 1]
            nuevo = {"nombre": nombre_pila, "genero": pers.get("genero", "h")}
            edad = self.vs_edad_de(pers) if pers.get("edad") not in (None, "") else edad
            aspecto = pers.get("aspecto") if isinstance(pers.get("aspecto"), dict) else {}
            j.relaciones.pop(pid, None)
            j.pareja = ""
            if j.convive == pid:
                j.convive, j.convive_casa, j.convive_desde = "", "", 0
            for lista in (j.ocultos_social, j.conocidos):
                while pid in lista:
                    lista.remove(pid)
            relevados = d.get("relevados") if isinstance(d.get("relevados"), list) else []
            d["relevados"] = relevados + [pid]                   # ya no está por la ciudad como alguien aparte: eres tú (adultos.dato_adulto)
            j.apellido = str(pers.get("apellido") or "")
            if getattr(self, "acompanante", None) and self.acompanante.get("pid") == pid:
                self.acompanante = None
            for h in self.fam_hijos(pid):                        # sus hijos con quien murió ya son solo tuyos
                h["pareja"] = ""
                h["custodia"] = "tuya"
            familia_txt = fp.al_relevo("pareja")                 # la familia de quien murió es tu familia política
        self._vs_relaciones_heredadas(difunto)
        f = self.fam()
        e = f.get("embarazo")
        if isinstance(e, dict):                                  # un embarazo de quien murió se va con quien murió; el de quien sigue, sigue
            if parentesco == "pareja" and e.get("quien") != "tu" and e.get("pareja") == relevo[2:]:
                e.update(quien="tu", pareja="")
            else:
                f.pop("embarazo", None)
        f.pop("plan", None)
        f.pop("adopcion", None)
        # lo que no le toca a quien sigue, se va con quien lo hereda
        if (t.get("casas") or relevo) != relevo:
            j.propiedades = [i for i in j.propiedades if not (self.lug(i) and self.lug(i).tipo == "casa")]
        if (t.get("negocios") or relevo) != relevo:
            j.propiedades = [i for i in j.propiedades if not (self.lug(i) and self.lug(i).tipo == "negocio")]
        if (t.get("dinero") or relevo) != relevo:
            j.dinero, j.banco = 0, 0
        if (t.get("banda") or relevo) != relevo:
            j.banda, j.banda_gente, j.territorios = 0, [], []
        # quién es ahora
        j.nombre, j.genero = nuevo["nombre"], nuevo["genero"]
        j.nombre_dicho = ""
        j.personaje = "propio"
        voces = ("dani", "alex", "sam", "cris")                  # otra voz que la de quien murió: es otra persona
        j.voz = voces[(voces.index(antes["voz"]) + 1) % len(voces)] if antes["voz"] in voces else "alex"
        for k in list(j.hab):
            j.hab[k] = j.hab[k] * AJV("herencia_habilidad")
        j.cocina_practica = _num(getattr(j, "cocina_practica", 0)) * AJV("herencia_habilidad")
        for k in self.PERSONAL:                                  # su propio cuerpo, su ropa, su historial y su vida
            if hasattr(base, k):
                setattr(j, k, getattr(base, k))
        j.tiendas_casa.calzado, j.tiendas_casa.roto_dicho = {}, []      # y su calzado, sin gastar (ropa_usada.py)
        j.salud_max = float(AJV("relevo_salud_max"))
        j.salud = j.salud_max
        j.animo = float(AJV("relevo_animo"))
        j.nivel_aviso = 0
        j.stats["generacion"] = int(j.stats.get("generacion", 0)) + 1
        antepasados = d.get("antepasados") if isinstance(d.get("antepasados"), list) else []
        d.update(edad=edad, edad_dia=self.dia, edad_frac=0.0, edad_visto=self.dia, pens={}, habitos={}, afronta={}, secuelas={}, ofrecidos=[], snap={},
                 estres=AJV("relevo_estres"), testamento=None, ropa={}, cotilleos=[], hoy_citas=[], crisis_n=0, crisis_dia=-99,
                 antepasados=antepasados + [{"nombre": difunto, "genero": antes["genero"], "edad": antes["edad"], "dia": self.dia, "parentesco": parentesco}],
                 duelo={"difunto": difunto, "hasta": self.dia + AJV.entero("duelo_dias")})
        d.pop("fan_min", None)
        genero.poner(j.genero)
        self._vs_aspecto_nuevo(aspecto, edad)
        if parentesco in ("hijo", "hermano") and j.nombre:
            try:
                registro.ocultar(j.nombre)                       # el nombre de un hijo lo puso el jugador
            except Exception:
                pass
        donde = self._vs_llevar_a_casa()
        self.cambiar_animo(-AJV("duelo_animo") * 2)
        self.mv_apuntar_diario(quien_es(AJD_frase("frases_relevo", difunto=difunto)))
        try:
            from . import vozgen
            vozgen.al_jugar(self)                                # las frases que dicen tu nombre, con el nombre y la voz de ahora
        except Exception:
            pass
        frase = huecos(AJV.frase("frases_relevo"), nuevo)
        if superviviente:
            frase += " " + huecos(AJV.frase("frases_duelo_pareja"), superviviente, difunto=difunto)
        return frase, self.vs_quien_eres(difunto, parentesco, antes, donde) + familia_txt

    # lo de una relación que era de quien murió y no pasa a quien sigue: el romance, las citas y la historia juntos
    ROMANCE = ("compromiso", "compromiso_dia", "boda_dia", "pareja_dia", "ruptura_dia", "desconfia_hasta", "hoy", "citas", "contrato_boda", "sep")

    def _vs_relaciones_heredadas(self, difunto):
        """La gente que conocía quien murió no es gente tuya (foro 1142): sus exparejas no son las tuyas y su confianza con
        ellas no pasa entera. Quedan como conocidas que te tratan por ser de su familia, con algo de la afinidad que tenían
        (herencia_afinidad, hasta herencia_afinidad_max) y una marca para su ficha. Tu madre o tu padre, si sigue, no se toca."""
        j = self.j
        parte, tope = AJV("herencia_afinidad"), AJV.entero("herencia_afinidad_max")
        for pid, r in list(j.relaciones.items()):
            if not isinstance(r, dict) or r.get("parentesco") == "progenitor":
                continue
            if r.get("estado") in ("ex", "pareja"):
                r["estado"] = "conocida"
            for k in self.ROMANCE:
                r.pop(k, None)
            r["afinidad"] = int(min(tope, round(_num(r.get("afinidad"), 0) * parte)))
            r["de_antes"] = difunto
            r["ultimo"] = self.dia

    def _vs_aspecto_nuevo(self, aspecto, edad):
        """El aspecto de quien sigue: el de sus datos si los trae (pelo, barba, tatuajes, peso y forma); si no, uno coherente
        con su edad (con los años, algo más de peso y menos forma), y el pelo y la barba de siempre."""
        from . import vida_protagonista as VP
        vp = self.vp()
        dia = int(self.dia)
        rng = random.Random(zlib.crc32(f"relevo:{self.j.semilla}:{self.j.nombre}:{dia}".encode("utf-8")))
        anios = max(0, edad - 18)
        azar = AJV("relevo_cuerpo_azar")
        peso = AJV("relevo_peso") + anios * AJV("relevo_peso_anio") + rng.uniform(-azar, azar)
        forma = AJV("relevo_forma") - anios * AJV("relevo_forma_anio") + rng.uniform(-azar, azar)
        tatuajes = []
        for x in aspecto.get("tatuajes") or []:
            if isinstance(x, dict) and VP.de_lista(VP.TATUAJES, x.get("t")) and VP.de_lista(VP.ZONAS, x.get("z")):
                tatuajes.append({"t": x["t"], "z": x["z"]})
        pelo = aspecto.get("pelo") if VP.de_lista(VP.PEINADOS, aspecto.get("pelo")) else ""
        barba = aspecto.get("barba") if self.vp_puede_barba() and VP.de_lista(VP.BARBAS, aspecto.get("barba")) else ""
        vp.update(pelo=pelo, pelo_dia=dia, barba=barba, barba_dia=dia, cuidados={}, tatuajes=tatuajes, novedad={}, comido=0.0, gimnasio=0,
                  peso=float(max(20.0, min(95.0, _num(aspecto.get("peso"), peso)))), forma=float(max(5.0, min(95.0, _num(aspecto.get("forma"), forma)))),
                  hechos=[], stats0={}, red={}, citas={})
        self.vp()                                                # lo que falta, como en una partida nueva

    def _vs_llevar_a_casa(self):
        """Quien sigue empieza en una casa suya, o en el hospital donde le dieron la noticia si no tiene. Devuelve el sitio."""
        j = self.j
        casa = next((self.lug(i) for i in j.propiedades if self.lug(i) is not None and self.lug(i).tipo == "casa"), None)
        # sin red: un fallo al cambiar de localidad dejaba a quien hereda a medio mudar y devolvía None (issue 123, B9b)
        if casa is None or casa.mapa not in self.mapas and casa.mapa != self.mundo.id:
            return self._reaparecer("hospital")
        if casa.mapa == self.mundo.id:
            self.teletransportar(casa.x, casa.y)
        else:
            m = self.mapas[casa.mapa]
            x, y = m.punto_libre(casa.x, casa.y)
            self.cambiar_mapa(casa.mapa, x, y)
        return casa

    def vs_quien_eres(self, difunto, parentesco, antes, donde=None):
        """Las frases de quién eres ahora y qué ha cambiado: tu nombre y tu edad, tu salud, tu aspecto y lo heredado."""
        j = self.j
        que = {"hijo": tr("hij[o|a] de {d}"), "hermano": tr("herman[o|a] de {d}")}.get(parentesco, tr("quien fue la pareja de {d}"))
        out = [quien_es(tr("Ahora eres {n}, {que}, de {edad} años.").format(n=(j.nombre + " " + j.apellido).strip(), que=que.format(d=difunto),
                                                                              edad=self.vs_edad()))]
        out.append(quien_es(tr("Tu salud es tuya: {s} de {m}, sin las heridas, las enfermedades, las adicciones, el cansancio ni los antecedentes de {d}. "
                               "Tu ropa, tu aspecto, tu trabajo y tus estudios también son los tuyos; de lo que sabía hacer, sabes un {h} por ciento.").format(
            s=int(j.salud), m=int(j.salud_max), d=difunto, h=int(round(AJV("herencia_habilidad") * 100)))))
        if self.vp_aspecto_activo() or self.vp_cuerpo_activo():
            asp = self.vp_aspecto_txt()
            if asp:
                out.append(tr("Tu aspecto: {a}.").format(a=asp))
        casas = [self.lug(i).nombre for i in j.propiedades if self.lug(i) is not None and self.lug(i).tipo == "casa"]
        negocios = [i for i in j.propiedades if self.lug(i) is not None and self.lug(i).tipo == "negocio"]
        partes = []
        if casas:
            partes.append(tr("{n} casas").format(n=len(casas)) if len(casas) > 1 else casas[0])
        if negocios:
            partes.append(tr("{n} negocios").format(n=len(negocios)) if len(negocios) > 1 else tr("un negocio"))
        if j.dinero + j.banco > 0:
            partes.append(tr("{e} euros entre el bolsillo y el banco").format(e=int(j.dinero + j.banco)))
        if j.banda:
            partes.append(tr("una banda de {n}").format(n=int(j.banda)))
        out.append(tr("Heredas: {lista}.").format(lista=", ".join(partes)) if partes else tr("No heredas casas, negocios, dinero ni banda."))
        out.append(tr("Las deudas y los enemigos de {d} ahora son tuyos.").format(d=difunto))
        if donde is not None:
            l = self.nombre_lugar(donde) if hasattr(self, "nombre_lugar") else donde.nombre
            out.append(tr("Empiezas en tu casa: {l}.").format(l=l) if getattr(donde, "tipo", "") == "casa" else
                       tr("Empiezas en {l}, donde te han dado la noticia.").format(l=l))
        return out

    def vs_resumen_vida(self):
        j, s = self.j, self.j.stats
        hijos = len(self.fam_hijos()) if hasattr(self, "fam_hijos") else 0
        return tr("Una vida de {dias} días en Puerto Bravo, hasta los {edad} años. {m} misiones, {h} hijos, {e} euros entre el bolsillo y el banco, "
                  "y una fama en la calle de {f} sobre cien.").format(dias=self.dia, edad=self.vs_edad(), m=int(_num(s.get("misiones"))), h=hijos,
                                                                       e=int(j.dinero + j.banco), f=int(min(100, j.reputacion)))

    def _vs_dia_duelo(self):
        du = self.mv().get("duelo")
        if isinstance(du, dict) and int(du.get("hasta", -1)) >= self.dia:
            self.cambiar_animo(-AJV("duelo_animo"))
            self.decir(quien_es(AJV.frase("frases_duelo", difunto=du.get("difunto", ""))))

    # ================================================================== fans y prensa del corazón
    def vs_seguidores(self):
        try:
            return int(self.vp()["red"]["seguidores"])
        except Exception:
            return 0

    def _vs_fans(self, dt):
        if not fans_activo(self) or self.j.veh or self.j.estrellas or self.mision or self.vs_seguidores() < AJF("seguidores_fans"):
            return
        minuto = self.dia * 1440 + self.reloj
        if minuto - int(self.mv().get("fan_min", -10 ** 9)) < AJF("cada_min"):
            return
        self.mv()["fan_min"] = minuto
        if random.random() * 100 >= AJF("prob"):
            return
        x, y = self.pos()
        cerca = [q for q in self.personas if q.tipo == "civil" and not q.muerto and not q.hostil and q.dist(x, y) <= AJF("metros")]
        if not cerca:
            return
        q = random.choice(cerca)
        from .charla import ficha
        f = ficha(q)
        foto = random.random() < 0.6
        if foto:
            self.son("camara_foto", xy=(q.x, q.y), vol=0.6)
        t = huecos(AJF.frase("frases_foto" if foto else "frases_autografo"), {"nombre": f["nombre"], "genero": f["genero"]})
        if AJF("animo"):
            self.cambiar_animo(AJF("animo"))
        try:
            self.vp()["red"]["seguidores"] = self.vs_seguidores() + AJF.entero("seguidores_foto")
        except Exception:
            pass
        self.decir(t)

    def vs_cotilleo_cita(self):
        """Tras una cita: el nombre para el diario y, con muchos seguidores, un titular de la prensa del corazón."""
        pid = next((k for k, r in self.j.relaciones.items() if isinstance(r, dict) and (r.get("hoy") or {}).get("cita") == self.dia), None)
        pers = self.persona_social(pid) if pid else None
        if pers is None:
            return
        self.mv()["hoy_citas"].append(pers["nombre"])
        if not fans_activo(self) or self.vs_seguidores() < AJF("seguidores_prensa") or random.random() * 100 >= AJF("prensa_prob"):
            return
        plan = tr("una cita")
        sitio = self.lugar_cercano(30) if hasattr(self, "lugar_cercano") else None
        if sitio is not None:
            plan = sitio.nombre
        titular = AJF.frase("frases_titular", tu=self.j.nombre, n=pers["nombre"], plan=plan)
        c = self.mv()["cotilleos"]
        c.append({"dia": self.dia, "texto": titular})
        del c[:-6]

    def vs_cotilleos_muro(self):
        """Los titulares de estos días para El Muelle (vida_protagonista.vp_muro)."""
        if not fans_activo(self):
            return []
        return [c["texto"] for c in self.mv()["cotilleos"] if isinstance(c, dict) and self.dia - int(c.get("dia", 0)) <= 3][-2:]

    # ================================================================== cada fotograma y cada medianoche
    def actualizar_vida_sigue(self, dt):
        if self.en_servidor:
            return
        self._vs_actualizar_ropa(dt)
        self._vs_fans(dt)

    def dia_vida_sigue(self):
        if self.en_servidor:
            return
        self._vs_dia_cumples()
        self._vs_dia_edad()
        self._vs_cumplen_hoy()
        self._vs_dia_duelo()
        if ropa_activa(self):
            e = self.vs_ropa()
            antes = _num(e.get("g"))
            e["g"] = min(100.0, antes + AJR("desgaste_dia") * self._vs_factor())
            if antes < AJR("gastada") <= e["g"]:
                self.decir(quien_es(AJR.frase("frases_gastada_aviso")))      # con dónde se arregla (ropa_usada.py)


class MenuMuerte(Menu):
    """El menú de cómo sigue la historia al morir: no tiene «Volver»; Escape sigue como el primero de los que pueden seguir
    tu historia, y sin nadie que siga no hace nada (hay que elegir)."""

    def __init__(self, app, titulo, opciones, intro=None, al_escape=None):
        self.al_escape = al_escape
        super().__init__(app, titulo, opciones, escapable=False, intro=intro)

    def tecla(self, ev):
        if ev.key == pygame.K_ESCAPE and self.al_escape is not None:
            self.app.son("menu_ok")
            self.al_escape()
            return
        super().tecla(ev)


def AJD_frase(clave, **kw):
    from .mente import AJD
    return AJD.frase(clave, **kw)
