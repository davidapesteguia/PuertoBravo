"""El trato con tus inquilinos (1.8.4, foro: «más interacciones con los inquilinos de las propiedades que tenemos alquiladas»).

Hasta ahora, en una casa tuya alquilada (alquiler.py) vivía alguien sin cara: pagaba cada medianoche y poco más. Ahora
quien vive allí es una persona con nombre, sexo, edad, profesión y forma de ser, que se decide una vez con la suerte de la
partida y se guarda con el contrato (alquiladas[casa]["trato"]); una partida antigua la recibe la primera vez que hace
falta, así que nada se rompe.

Desde la puerta de la casa alquilada, «Llamar a la puerta» abre el trato con quien vive allí:

- Charlar, hacerle una visita, preguntarle qué se cuenta (sucesos, cotilleos, negocios, gente sospechosa o pistas, según
  su profesión y su forma de ser), pedirle el baño, un sitio para dormir, algo de comer, dinero prestado o cobijo cuando
  te persigue la policía o alguien con malas intenciones; tontear, si está sol[o|a] y te atrae; subir o bajar el alquiler.
- La confianza (de 0 a 100) sube y baja con lo que haces: con más confianza ayuda más; con poca, se niega. Si le tratas
  mal (un alquiler abusivo, problemas que no arreglas, faltar a su cumpleaños) baja cada día, y por debajo de un umbral
  se va, o te denuncia: a la policía, si sabe algo de ti porque te escondiste en su casa, o por el estado de la vivienda.
- A veces, al llamar, sale algo inesperado con su elección: que pida una rebaja, te invite a un café o a comer, te pida
  dinero prestado, se queje de la casa o del ruido de otro inquilino tuyo, celebre su cumpleaños, haya perdido el trabajo...
- Recuerda lo que hiciste: si le ayudaste, te debe un favor y te lo devuelve cuando más lo necesitas (cobijo aunque no
  quiera, una cama, o dinero si vas sin blanca); lo que le prestaste te lo devuelve a los días.
- Entre inquilinos hay amistades y rivalidades: uno puede quejarse del ruido de otro.

Opción «Trato con tus inquilinos»: normal, tranquilo (la mitad de sucesos y nadie se va ni denuncia), animado (más
sucesos) o apagado (como antes: solo el contrato). Solo sin conexión: en un servidor no se alquila. Los números, las
frases, las formas de ser, los perfiles y los sucesos están en data/datos/inquilinos.json.
"""
from . import contenido
from .i18n import tr
import math
import random
import zlib

from .ajustes import Ajustes

SECCIONES = ("inquilinos_trato", "personalidades_inquilino", "perfiles_inquilino", "sucesos_inquilino")
GRADOS = ("normal", "tranquilo", "animado", "apagado")
INFO = ("sucesos", "cotilleos", "negocios", "sospechosos", "pistas")
EFECTOS = ("", "cafe", "comer", "presta", "pendiente", "hablar_vecino", "trabajo", "perdonar", "romance")
TIPOS_SUCESO = ("rebaja", "cafe", "comida", "prestamo", "queja_vivienda", "vecino", "cumple", "trabajo", "favor", "romance", "otro")

# Lo de serie, por si faltan los datos: una forma de ser, un perfil cualquiera y ningún suceso.
_PERSONALIDADES_SERIE = [{"id": "normal", "nombre": tr("de trato fácil"), "confianza": 0, "ayuda": 1.0, "quejas": 1.0, "info": ["sucesos"]}]
_PERFILES_SERIE = [{"id": "generico", "texto": "", "genero": "", "edad_min": 22, "edad_max": 70,
                    "profesiones_h": [tr("dependiente")], "profesiones_m": [tr("dependienta")], "info": ["sucesos"], "solo": True}]
PERSONALIDADES = [dict(x) for x in _PERSONALIDADES_SERIE]
PERFILES = [dict(x) for x in _PERFILES_SERIE]
SUCESOS = []


class _Ajustes(Ajustes):
    """Los números y las frases, y además las listas de formas de ser, perfiles y sucesos de inquilinos.json."""

    def configurar(self, datos):
        super().configurar(datos)

        def leer(clave, serie):
            v = datos.get(clave)
            lista = [dict(x) for x in v if isinstance(x, dict) and x.get("id")] if isinstance(v, list) else []
            return lista or [dict(x) for x in serie]
        PERSONALIDADES[:] = leer("personalidades_inquilino", _PERSONALIDADES_SERIE)
        PERFILES[:] = leer("perfiles_inquilino", _PERFILES_SERIE)
        SUCESOS[:] = [s for s in leer("sucesos_inquilino", []) if s.get("disponible", True) is not False and isinstance(s.get("elecciones"), list) and s["elecciones"]]


AJ = _Ajustes("inquilinos_trato", {
    "confianza_inicial": 50, "charla_conf": 2, "visita_conf": 4, "visita_animo": 2, "info_min": 35, "bano_min": 35, "comer_min": 50,
    "dormir_min": 60, "dormir_dias": 1, "cobijo_min": 55, "cobijo_horas": 3, "cobijo_estrella_pct": 12, "cobijo_no_conf": 3,
    "prestamo_min": 70, "prestamo_rentas": 2, "prestamo_dias": 7, "pedir_no_conf": 1, "noche_conf": 3,
    "romance_min": 65, "romance_conf": 5, "romance_animo": 4,
    "subida_pct": 10, "subida_conf": 12, "bajada_pct": 10, "bajada_conf": 8, "abuso_pct": 125, "abuso_dia": 3,
    "pendiente_dias": 3, "pendiente_dia": 2, "arreglo_rentas": 1.5, "arreglo_conf": 6,
    "suceso_pct": 35, "vecinos_pct": 4, "vecinos_metros": 100, "amistad_pct": 3, "vecino_otro_conf": 3,
    "irse_umbral": 15, "irse_pct": 25, "denuncia_umbral": 8, "denuncia_pct": 40, "denuncia_puntos": 4, "multa_rentas": 3,
    "devolver_dias": 5, "apuro_euros": 40, "apuro_rentas": 3, "invita_min": 45, "cumple_falta_conf": 5, "trabajo_dias": 4,
    "perdon_dia": 0.5, "recuerdo_pct": 35, "tranquilo": 0.5, "animado": 1.6,
}, {
    "frases_abre_bien": [tr("{n} te abre con una sonrisa: «¡Qué alegría verte! Pasa, pasa.»")],
    "frases_abre_normal": [tr("{n} abre la puerta: «Ah, hola. ¿Pasa algo?»")],
    "frases_abre_mal": [tr("{n} abre la puerta solo un palmo y te mira sin ganas.")],
    "frases_noche": [tr("{n} abre en pijama y con cara de sueño: «¿Tú sabes la hora que es?»")],
    "frases_charla": [tr("Charláis un rato en el rellano. {n} te cuenta cómo le va de {profesion}.")],
    "frases_charla_hoy": [tr("Ya habéis charlado hoy: {n} tiene cosas que hacer.")],
    "frases_visita": [tr("Pasas una hora en casa de {n}, con algo de beber y buena conversación.")],
    "frases_info_sucesos": [tr("{n} baja la voz: «Dicen que anoche hubo jaleo en el puerto.»")],
    "frases_info_cotilleos": [tr("{n} se ríe: «No te lo vas a creer, pero la del tercero ha vuelto con su ex.»")],
    "frases_info_negocios": [tr("{n} te comenta: «Hay un local en el centro que se traspasa barato. Yo que tú lo miraba.»")],
    "frases_info_sospechosos": [tr("{n} te cuenta: «Hay un coche oscuro que para todas las noches en la esquina. No me gusta nada.»")],
    "frases_info_pistas": [tr("{n} te dice: «Si buscas trabajo de lo tuyo, he oído que en el puerto necesitan a alguien.»")],
    "frases_info_nada": [tr("{n} se encoge de hombros: hoy no sabe nada nuevo.")],
    "frases_info_no": [tr("{n} no tiene tanta confianza contigo como para contarte nada.")],
    "frases_bano_si": [tr("{n} te deja pasar al baño. Te lavas y sales como nuev[o|a].")],
    "frases_bano_no": [tr("{n} pone mala cara: «¿Mi baño? Mejor no.»")],
    "frases_dormir_si": [tr("{n} te prepara el sofá con una manta. Duermes ocho horas.")],
    "frases_dormir_no": [tr("{n} niega con la cabeza: «Aquí no hay sitio. Lo siento.»")],
    "frases_dormir_hoy": [tr("Ya has dormido en casa de {n} hace nada: no abuses.")],
    "frases_dormir_policia": [tr("«¿Con la policía detrás? Ni hablar, no quiero líos», dice {n}.")],
    "frases_cobijo_si": [tr("{n} te hace pasar deprisa y cierra con llave. Esperáis {horas} horas con las persianas bajadas.")],
    "frases_cobijo_favor": [tr("«Hoy por ti, mañana por mí», dice {n}, y te hace pasar. Esperáis {horas} horas con las persianas bajadas.")],
    "frases_cobijo_no": [tr("{n} te cierra la puerta en las narices: «¡Aquí no te escondes!»")],
    "frases_cobijo_nadie": [tr("Nadie te persigue: no hace falta esconderse.")],
    "frases_prestamo_si": [tr("{n} te presta {euros} euros: «Me los devuelves cuando puedas.» Se descuentan del alquiler en unos días.")],
    "frases_prestamo_no": [tr("{n} no está para prestar dinero, y menos a su caser[o|a].")],
    "frases_prestamo_debes": [tr("Todavía le debes dinero a {n}.")],
    "frases_comer_si": [tr("{n} te pone un plato de lo que había hecho. Comes a gusto.")],
    "frases_comer_no": [tr("{n} se excusa: hoy no tiene nada hecho.")],
    "frases_romance_si": [tr("{n} se ríe y te sostiene la mirada un poco más de la cuenta.")],
    "frases_romance_algo": [tr("Entre {n} y tú ya hay algo: se nota en cómo te mira.")],
    "frases_romance_no": [tr("{n} se aparta un poco: «Mejor lo dejamos en caser[o|a] e inquilin{o}, ¿vale?»")],
    "frases_subida": [tr("Le dices a {n} que la renta sube: desde hoy, {renta} euros al día. No le hace ninguna gracia.")],
    "frases_bajada": [tr("Le dices a {n} que la renta baja: desde hoy, {renta} euros al día. Te da las gracias de corazón.")],
    "frases_arreglo": [tr("Pagas el arreglo de {problema}: {euros} euros. {n} te lo agradece.")],
    "frases_pendiente": [tr("{n} te recuerda que sigue sin arreglarse {problema}.")],
    "frases_hablar_vecino": [tr("Hablas con {otro} del ruido. Promete tener más cuidado, aunque no le ha gustado que se quejen.")],
    "frases_devuelve": [tr("{n}, de {casa}, te devuelve los {euros} euros que le prestaste.")],
    "frases_descuento": [tr("Del alquiler de {casa} se descuentan los {euros} euros que te prestó {n}.")],
    "frases_favor_apuro": [tr("{n}, de {casa}, se entera de que vas mal de dinero y te deja {euros} euros: «Tú me ayudaste cuando lo necesité.»")],
    "frases_se_va": [tr("{n} se ha ido de {casa} sin despedirse. Te deja las llaves en el buzón: está harto de cómo le tratas.")],
    "frases_denuncia_policia": [tr("{n}, de {casa}, ha ido a la policía a contar lo que sabe de ti. Te buscan.")],
    "frases_denuncia_multa": [tr("{n}, de {casa}, te ha denunciado por el estado de la vivienda. La multa: {euros} euros.")],
    "frases_queja_vecino": [tr("{n}, de {casa}, te llama: se queja del ruido que hace {otro}, de {casa_otro}.")],
    "frases_amistad": [tr("{n} y {otro}, tus inquilinos, se han hecho amigos: se ayudan con la compra y se cuentan sus cosas.")],
    "frases_invita": [tr("{n} te invita a su cumpleaños, mañana, en {casa}.")],
    "frases_cumple_falta": [tr("No fuiste al cumpleaños de {n}. Se ha notado.")],
    "frases_trabajo_encontrado": [tr("{n} ha encontrado trabajo gracias a tu recomendación.")],
    "frases_recuerda_bien": [tr("{n} no olvida {recuerdo}.")],
    "frases_recuerda_mal": [tr("{n} todavía te tiene en cuenta {recuerdo}.")],
    "frases_lo_hecho": [tr("Lo que le dices a {n} queda dicho.")],
    "problemas_vivienda": [tr("la caldera, que hace un ruido raro"), tr("la humedad del dormitorio")],
}, cero=("charla_conf", "visita_conf", "visita_animo", "info_min", "bano_min", "comer_min", "dormir_min", "dormir_dias", "cobijo_min", "cobijo_estrella_pct",
         "cobijo_no_conf", "prestamo_min", "pedir_no_conf", "noche_conf", "romance_conf", "romance_animo", "subida_conf", "bajada_conf", "abuso_dia",
         "pendiente_dia", "arreglo_conf", "suceso_pct", "vecinos_pct", "vecinos_metros", "amistad_pct", "vecino_otro_conf", "irse_umbral", "irse_pct",
         "denuncia_umbral", "denuncia_pct", "denuncia_puntos", "multa_rentas", "apuro_euros", "apuro_rentas", "invita_min", "cumple_falta_conf",
         "perdon_dia", "recuerdo_pct", "prestamo_rentas"))


def _huecos(texto, f=None, **kw):
    from .familia import huecos
    h = {"nombre": f.get("nombre", ""), "genero": f.get("genero", "h")} if f else None
    if f:
        kw.setdefault("profesion", f.get("profesion", ""))
    return huecos(texto, h, **kw)


def frase(clave, f=None, rng=random, **kw):
    return _huecos(AJ.frase(clave, rng), f, **kw)


def _may(t):
    return t[:1].upper() + t[1:] if t else t


def _num(v, defecto=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return float(defecto)


# ====================================================================== la opción
def modo(p):
    try:
        v = p.cfg["inquilinos_trato"]
    except (KeyError, TypeError):
        v = "normal"
    return v if v in GRADOS else "normal"


def activo(p):
    return modo(p) != "apagado" and contenido.permite(p, "inquilinos_trato")


def factor(p):
    return {"tranquilo": AJ("tranquilo"), "animado": AJ("animado")}.get(modo(p), 1.0)


def suave(p):
    """Con «tranquilo», nadie se va ni denuncia, y lo malo pesa la mitad."""
    return modo(p) == "tranquilo"


# ====================================================================== quien vive allí
def personalidad(ident):
    return next((x for x in PERSONALIDADES if x.get("id") == ident), None) or PERSONALIDADES[0]


def perfil(ident):
    return next((x for x in PERFILES if x.get("id") == ident), None)


def _perfil_de_texto(texto):
    """El perfil que cuadra con la descripción del inquilino del contrato («una enfermera del hospital»...)."""
    t = str(texto or "").strip().lower()
    return next((x for x in PERFILES if t and str(x.get("texto", "")).strip().lower() == t), None) or \
        next((x for x in PERFILES if not str(x.get("texto", "")).strip()), None) or PERFILES[0]


def _lista(v):
    return [str(x) for x in v if str(x).strip()] if isinstance(v, list) else ([str(v)] if v else [])


def nueva_ficha(p, lid, a):
    """Quién vive en la casa: se decide una vez, con la suerte de la partida, y se guarda con el contrato."""
    from . import gente
    semilla = getattr(p.j, "semilla", 0)
    rng = random.Random(zlib.crc32(f"{semilla}:{lid}:{a.get('desde', 0)}:{a.get('inquilino', '')}".encode("utf-8")))
    pf = _perfil_de_texto(a.get("inquilino"))
    g = str(pf.get("genero") or "")
    if g not in ("h", "m"):
        g = rng.choice(("h", "m"))
    nombre = rng.choice(gente.nombres(g) or [tr("Alex")])
    apellidos = gente.lista("apellidos")
    if apellidos:
        nombre = f"{nombre} {rng.choice(apellidos)}"
    a_min, a_max = sorted((int(_num(pf.get("edad_min"), 25)), int(_num(pf.get("edad_max"), 60))))
    edad = rng.randint(max(16, a_min), max(16, a_max))
    profs = _lista(pf.get("profesiones_m" if g == "m" else "profesiones_h")) or _lista(pf.get("profesiones_h")) or [tr("sin oficio fijo")]
    permitidas = _lista(pf.get("personalidades"))
    pers = [x for x in PERSONALIDADES if not permitidas or x.get("id") in permitidas] or PERSONALIDADES
    pe = rng.choices(pers, weights=[max(0.01, _num(x.get("peso"), 1)) for x in pers])[0]
    try:
        from .vida_sigue import AJG
        anio = max(1, AJG.entero("anio_dias"))
    except Exception:
        anio = 60
    conf = max(0.0, min(100.0, AJ("confianza_inicial") + _num(pe.get("confianza"))))
    return {"nombre": nombre, "genero": g, "edad": edad, "perfil": pf.get("id", ""), "profesion": rng.choice(profs), "personalidad": pe.get("id", ""),
            "confianza": conf, "favores": 0, "cumple": rng.randrange(anio), "recuerdos": [], "vecinos": {}}


def ficha(p, lid):
    """La ficha de quien vive en esa casa alquilada (o None si no está alquilada). Una partida antigua la recibe ahora."""
    a = (getattr(p.j, "alquiladas", None) or {}).get(lid)
    if not isinstance(a, dict):
        return None
    f = a.get("trato")
    if not isinstance(f, dict) or not f.get("nombre"):
        f = a["trato"] = nueva_ficha(p, lid, a)
    for k, v in (("favores", 0), ("recuerdos", []), ("vecinos", {}), ("confianza", AJ("confianza_inicial"))):
        f.setdefault(k, v)
    return f


def fichas(p):
    """[(casa, contrato, ficha)] de tus casas alquiladas que siguen siendo tuyas."""
    out = []
    for lid, a in list((getattr(p.j, "alquiladas", None) or {}).items()):
        if isinstance(a, dict) and p.lug(lid) is not None:
            out.append((lid, a, ficha(p, lid)))
    return out


def nombre_corto(f):
    return str(f.get("nombre", "")).split(" ")[0] or tr("tu inquilino")


def cambiar_confianza(p, f, n, sonar=True):
    """Sube o baja la confianza (con «tranquilo», lo que baja pesa la mitad). Devuelve lo que ha cambiado."""
    if n < 0 and suave(p):
        n *= 0.5
    antes = float(f.get("confianza", 50))
    f["confianza"] = max(0.0, min(100.0, antes + n))
    d = f["confianza"] - antes
    if sonar and abs(d) >= 1:
        p.son("afinidad_sube" if d > 0 else "afinidad_baja", cat="interfaz", vol=0.6)
    return d


def confianza_txt(c):
    c = float(c)
    return tr("ninguna") if c < 15 else tr("poca") if c < 35 else tr("normal") if c < 60 else tr("buena") if c < 80 else tr("mucha")


def ficha_txt(p, l):
    f = ficha(p, l.id)
    if f is None:
        return ""
    pe = personalidad(f.get("personalidad"))
    partes = [tr("Vive aquí {n}, de {e} años, {prof}, {pers}. Confianza contigo: {c}.").format(
        n=f["nombre"], e=f.get("edad", "?"), prof=f.get("profesion", ""), pers=_huecos(str(pe.get("nombre", "")), f), c=confianza_txt(f.get("confianza", 50)))]
    if int(f.get("favores", 0) or 0) > 0:
        partes.append(_huecos(tr("Te debe un favor."), f) if int(f["favores"]) == 1 else tr("Te debe {n} favores.").format(n=int(f["favores"])))
    if int(f.get("prestado", 0) or 0) > 0:
        partes.append(tr("Le prestaste {e} euros.").format(e=int(f["prestado"])))
    if int(f.get("te_presto", 0) or 0) > 0:
        partes.append(tr("Te prestó {e} euros.").format(e=int(f["te_presto"])))
    if isinstance(f.get("pendiente"), dict):
        partes.append(tr("Está pendiente de arreglar {x}.").format(x=f["pendiente"].get("problema", "")))
    if int(f.get("romance", 0) or 0) >= 3:
        partes.append(tr("Hay algo entre vosotros."))
    if f.get("parado"):
        partes.append(tr("Busca trabajo."))
    otros = []
    for olid, v in (f.get("vecinos") or {}).items():
        of = ((p.j.alquiladas.get(olid) or {}).get("trato") or {})
        if of.get("nombre") and abs(_num(v)) >= 10:
            otros.append((tr("se lleva bien con {o}") if _num(v) > 0 else tr("se lleva mal con {o}")).format(o=nombre_corto(of)))
    if otros:
        partes.append(_may(", ".join(otros)) + ".")
    return " ".join(partes)


def _recordar(f, sid, idx):
    r = f.setdefault("recuerdos", [])
    r.append([sid, idx])
    del r[:-6]


def _recuerdo_txt(f, rng=random):
    """Una cosa que recuerda de ti (de los sucesos que viviste con él o ella): (texto, bueno) o None."""
    ops = []
    for x in f.get("recuerdos") or []:
        if not isinstance(x, list) or len(x) != 2:
            continue
        s = next((s for s in SUCESOS if s.get("id") == x[0]), None)
        if s is None or not isinstance(x[1], int) or not 0 <= x[1] < len(s["elecciones"]):
            continue
        e = s["elecciones"][x[1]]
        if str(e.get("recuerdo", "")).strip():
            ops.append((str(e["recuerdo"]), _num(e.get("confianza")) >= 0))
    return rng.choice(ops) if ops else None


# ====================================================================== cada medianoche
def renta_perdonada(p, a):
    """¿Le has perdonado el alquiler estos días? (una elección de un suceso: «perdonar»)."""
    f = a.get("trato") if isinstance(a, dict) else None
    return isinstance(f, dict) and int(f.get("perdon_hasta", -1) or -1) >= p.dia


def dia(p, rng=random):
    """Cada medianoche (alquiler.dia_alquiler): la confianza que se pierde por tratarle mal, los préstamos que vuelven, los
    favores que se devuelven, los cumpleaños, las quejas entre vecinos y, si la cosa va muy mal, que se vaya o te denuncie."""
    if not activo(p):
        return
    lista = fichas(p)
    if not lista:
        return
    fac = factor(p)
    for lid, a, f in lista:
        l = p.lug(lid)
        casa = p.nombre_lugar(l)
        mala = False
        # un alquiler abusivo
        if int(a.get("renta", 0) or 0) > p.renta_de(l) * AJ("abuso_pct") / 100.0:
            cambiar_confianza(p, f, -AJ("abuso_dia"), sonar=False)
            mala = True
        # lo que prometiste arreglar y no arreglas
        pen = f.get("pendiente")
        if isinstance(pen, dict) and p.dia - int(pen.get("desde", p.dia)) >= AJ.entero("pendiente_dias"):
            cambiar_confianza(p, f, -AJ("pendiente_dia"), sonar=False)
            mala = True
        # faltaste a su cumpleaños
        if f.get("invita") is not None and int(f["invita"]) < p.dia:
            if not f.get("fue"):
                cambiar_confianza(p, f, -AJ("cumple_falta_conf"), sonar=False)
                p.decir(frase("frases_cumple_falta", f, rng, n=f["nombre"], casa=casa))
            f.pop("invita", None)
            f.pop("fue", None)
        if not mala and float(f["confianza"]) < AJ("confianza_inicial"):
            cambiar_confianza(p, f, AJ("perdon_dia"), sonar=False)        # con buen trato, lo malo se va olvidando
        # encontró trabajo con tu ayuda
        if f.get("parado") and int(f.get("trabajo_dia", 10 ** 9)) <= p.dia:
            f.pop("parado", None)
            f.pop("trabajo_dia", None)
            p.decir(frase("frases_trabajo_encontrado", f, rng, n=f["nombre"], casa=casa))
        # te devuelve lo que le prestaste
        if int(f.get("prestado", 0) or 0) > 0 and int(f.get("devuelve", 0) or 0) <= p.dia:
            euros = int(f.pop("prestado"))
            f.pop("devuelve", None)
            p.j.dinero += euros
            p.son("dinero", cat="interfaz", vol=0.6)
            p.decir(frase("frases_devuelve", f, rng, n=f["nombre"], casa=casa, euros=euros))
        # lo que te prestó se descuenta del alquiler
        if int(f.get("te_presto", 0) or 0) > 0 and int(f.get("descuenta", 0) or 0) <= p.dia:
            euros = int(f.pop("te_presto"))
            f.pop("descuenta", None)
            p.j.dinero = max(0, p.j.dinero - euros)
            p.decir(frase("frases_descuento", f, rng, n=f["nombre"], casa=casa, euros=euros))
        # te devuelve el favor cuando más lo necesitas
        if int(f.get("favores", 0) or 0) > 0 and p.j.dinero + int(getattr(p.j, "banco", 0) or 0) < AJ("apuro_euros") and f.get("apuro") != p.dia:
            euros = max(1, int(int(a.get("renta", 0) or 0) * AJ("apuro_rentas")))
            f["favores"] = int(f["favores"]) - 1
            f["apuro"] = p.dia
            p.j.dinero += euros
            p.son("dinero", cat="interfaz", vol=0.6)
            p.decir(frase("frases_favor_apuro", f, rng, n=f["nombre"], casa=casa, euros=euros))
        # la víspera de su cumpleaños te invita, si te tiene aprecio
        try:
            from .vida_sigue import AJG
            anio = max(1, AJG.entero("anio_dias"))
        except Exception:
            anio = 60
        if (int(f.get("cumple", 0)) - p.dia) % anio == 1 and float(f["confianza"]) >= AJ("invita_min"):
            f["invita"] = p.dia + 1
            f.pop("fue", None)
            p.sis.avisador.avisar(frase("frases_invita", f, rng, n=f["nombre"], casa=casa), "contestar")
    # amistades y quejas entre vecinos
    if len(lista) >= 2:
        (la, aa, fa), (lb, ab, fb) = rng.sample(lista, 2)
        if rng.random() * 100 < AJ("vecinos_pct") * fac and not fa.get("queja_de") and se_oyen(p, la, lb):
            fa["queja_de"] = lb
            fa.setdefault("vecinos", {})[lb] = _num(fa["vecinos"].get(lb)) - 15
            p.son("movil", cat="interfaz", vol=0.6)
            p.decir(frase("frases_queja_vecino", fa, rng, n=fa["nombre"], casa=p.nombre_lugar(p.lug(la)), otro=fb["nombre"], casa_otro=p.nombre_lugar(p.lug(lb))))
        elif rng.random() * 100 < AJ("amistad_pct") * fac and _num(fa.get("vecinos", {}).get(lb)) < 30:
            for x, y in ((fa, lb), (fb, la)):
                x.setdefault("vecinos", {})[y] = _num(x["vecinos"].get(y)) + 30
            p.decir(frase("frases_amistad", fa, rng, n=fa["nombre"], otro=fb["nombre"]))
    # si le tratas muy mal, se va o te denuncia
    if suave(p):
        return
    for lid, a, f in lista:
        if lid not in p.j.alquiladas:
            continue
        l = p.lug(lid)
        casa = p.nombre_lugar(l)
        c = float(f["confianza"])
        if c < AJ("denuncia_umbral") and rng.random() * 100 < AJ("denuncia_pct"):
            if f.get("sabe") and not p.cfg["sin_policia"]:
                p.son("testigo_denuncia", cat="interfaz")
                p.decir(frase("frases_denuncia_policia", f, rng, n=f["nombre"], casa=casa), True)
                p.delito(AJ("denuncia_puntos"), tr("la denuncia de tu inquilino"), denuncia=True)
            else:
                euros = max(1, int(int(a.get("renta", 0) or 0) * AJ("multa_rentas")))
                p.j.dinero = max(0, p.j.dinero - euros)
                p.son("multa", cat="interfaz")
                p.decir(frase("frases_denuncia_multa", f, rng, n=f["nombre"], casa=casa, euros=euros), True)
            irse(p, lid, rng)
        elif c < AJ("irse_umbral") and rng.random() * 100 < AJ("irse_pct"):
            irse(p, lid, rng)


def irse(p, lid, rng=random):
    """El inquilino se va por su cuenta: no hay fianza que devolver, que se la cobra de lo que le debías."""
    a = p.j.alquiladas.pop(lid, None)
    if a is None:
        return
    f = a.get("trato") or {}
    p.son("mudanza_irse", cat="interfaz")
    p.decir(frase("frases_se_va", f, rng, n=f.get("nombre", tr("Tu inquilino")), casa=p.nombre_lugar(p.lug(lid))), True)
    for otro in (getattr(p.j, "alquiladas", None) or {}).values():
        o = (otro or {}).get("trato") if isinstance(otro, dict) else None
        if isinstance(o, dict):
            (o.get("vecinos") or {}).pop(lid, None)
            if o.get("queja_de") == lid:
                o.pop("queja_de", None)
    p.j.stats["inquilinos_idos"] = p.j.stats.get("inquilinos_idos", 0) + 1


# ====================================================================== los sucesos al llamar
def se_oyen(p, la, lb):
    """¿Están dos casas lo bastante cerca para que el ruido de una llegue a la otra? Con cero metros en los datos, siempre."""
    a, b, metros = p.lug(la), p.lug(lb), AJ("vecinos_metros")
    if a is None or b is None or metros <= 0:
        return a is not None and b is not None
    return a.mapa == b.mapa and math.hypot(a.x - b.x, a.y - b.y) <= metros


def _cumple_hoy(p, f):
    return f.get("invita") is not None and int(f["invita"]) == p.dia and not f.get("fue")


def suceso_para(p, lid, f, rng=random):
    """El suceso que sale al llamar (o None). El cumpleaños y la queja de un vecino, siempre; lo demás, a veces."""
    def de_tipo(tipo):
        return [s for s in SUCESOS if s.get("tipo") == tipo and _cabe(p, f, s)]
    if _cumple_hoy(p, f):
        ops = de_tipo("cumple")
        if ops:
            return rng.choice(ops)
    if f.get("queja_de") and not se_oyen(p, lid, f["queja_de"]):
        f.pop("queja_de")                                        # de una partida de antes: se quejaba de quien vive en la otra punta
    if f.get("queja_de") and f["queja_de"] in p.j.alquiladas:
        ops = de_tipo("vecino")
        if ops:
            return rng.choice(ops)
    if f.get("suceso") == p.dia or rng.random() * 100 >= AJ("suceso_pct") * factor(p):
        return None
    ops = [s for s in SUCESOS if s.get("tipo") not in ("cumple", "vecino") and _cabe(p, f, s)]
    if not ops:
        return None
    quejas = max(0.0, _num(personalidad(f.get("personalidad")).get("quejas"), 1.0))      # quien es de queja fácil pide más rebajas y arreglos
    return rng.choices(ops, weights=[max(0.01, _num(s.get("peso"), 1) * (quejas if s.get("tipo") in ("rebaja", "queja_vivienda") else 1.0)) for s in ops])[0]


def _cabe(p, f, s):
    c = float(f.get("confianza", 50))
    if c < _num(s.get("confianza_min"), 0) or c > _num(s.get("confianza_max"), 100):
        return False
    t = s.get("tipo")
    if t == "prestamo" and int(f.get("prestado", 0) or 0) > 0:
        return False
    if t == "queja_vivienda" and isinstance(f.get("pendiente"), dict):
        return False
    if t == "trabajo" and f.get("parado"):
        return False
    if t == "romance" and not puede_romance(p, f):
        return False
    pf = perfil(f.get("perfil")) or {}
    solo = _lista(s.get("perfiles"))
    if solo and pf.get("id") not in solo:
        return False
    return True


def aplicar_eleccion(p, lid, f, s, idx, rng=random):
    """Lo que pasa al elegir una respuesta de un suceso. Devuelve la frase."""
    a = p.j.alquiladas.get(lid) or {}
    e = s["elecciones"][idx]
    renta = int(a.get("renta", 0) or 0)
    kw = _kw_suceso(p, lid, f, s)
    partes = [_huecos(str(e.get("respuesta", "")), f, **kw)] if str(e.get("respuesta", "")).strip() else []
    euros = int(round(_num(e.get("dinero")) + _num(e.get("dinero_rentas")) * renta))
    efecto = str(e.get("efecto", "") or "")
    if euros < 0:                                                # lo que pagas tú
        if p.j.dinero < -euros:
            p.son("error")
            return tr("No llevas suficiente dinero: hacen falta {e} euros.").format(e=-euros)
        p.j.dinero -= -euros
        p.son("caja", cat="interfaz", vol=0.6)
        if efecto == "presta":
            f["prestado"] = int(f.get("prestado", 0) or 0) + (-euros)
            f["devuelve"] = p.dia + AJ.entero("devolver_dias")
    elif euros > 0:
        p.j.dinero += euros
        p.son("dinero", cat="interfaz", vol=0.6)
    if _num(e.get("renta_pct")):
        a["renta"] = max(1, int(round(renta * (1 + _num(e.get("renta_pct")) / 100.0))))
    if _num(e.get("animo")):
        p.cambiar_animo(_num(e.get("animo")))
    if _num(e.get("horas")) > 0:
        p.pasar_horas(_num(e.get("horas")))
    f["favores"] = max(0, int(f.get("favores", 0) or 0) + int(_num(e.get("favor"))))
    if efecto == "cafe":
        p.ha_bebido(40)
        p.son("beber", cat="interfaz", vol=0.6)
        from . import cafeina
        extra = cafeina.tomar(p, {"cafeina": 1})
        if extra:
            partes.append(extra.strip())
    elif efecto == "comer":
        p.ha_comido(45)
        p.son("comer", cat="interfaz", vol=0.6)
    elif efecto == "pendiente":
        f["pendiente"] = {"problema": kw.get("problema", ""), "desde": p.dia, "coste": max(1, int(renta * AJ("arreglo_rentas")))}
    elif efecto == "hablar_vecino":
        otro = f.pop("queja_de", None)
        of = ficha(p, otro) if otro else None
        if of is not None:
            cambiar_confianza(p, of, -AJ("vecino_otro_conf"), sonar=False)
            partes.append(frase("frases_hablar_vecino", f, rng, n=f["nombre"], otro=of["nombre"]))
    elif efecto == "trabajo":
        f["parado"] = True
        f["trabajo_dia"] = p.dia + AJ.entero("trabajo_dias")
    elif efecto == "perdonar":
        f["perdon_hasta"] = p.dia + max(1, int(_num(e.get("dias"), 7)))
    elif efecto == "romance":
        f["romance"] = min(3, int(f.get("romance", 0) or 0) + 1)
    if s.get("tipo") == "queja_vivienda" and efecto != "pendiente":
        f.pop("_problema", None)                                 # arreglado al momento, o ni caso: la próxima queja será de otra cosa
    if s.get("tipo") == "vecino" and efecto != "hablar_vecino":
        f.pop("queja_de", None)
    if s.get("tipo") == "cumple":
        f["fue"] = True
        p.son("cumple_fiesta", cat="interfaz", vol=0.7)
    cambiar_confianza(p, f, _num(e.get("confianza")))
    if str(e.get("recuerdo", "")).strip():
        _recordar(f, s.get("id"), idx)
    return " ".join(x for x in partes if x) or frase("frases_lo_hecho", f, rng, n=f["nombre"])


def _kw_suceso(p, lid, f, s):
    a = p.j.alquiladas.get(lid) or {}
    renta = int(a.get("renta", 0) or 0)
    kw = {"n": f["nombre"], "casa": p.nombre_lugar(p.lug(lid)), "renta": renta}
    if s.get("tipo") == "queja_vivienda":
        if not f.get("_problema"):
            f["_problema"] = random.choice(AJ.lista("problemas_vivienda") or [tr("la caldera")])
        kw["problema"] = f["_problema"]
    if f.get("queja_de"):
        of = ficha(p, f["queja_de"])
        if of is not None:
            kw["otro"] = of["nombre"]
            kw["casa_otro"] = p.nombre_lugar(p.lug(f["queja_de"]))
    for e in s.get("elecciones") or []:                         # los euros que se piden, para poder decirlos en el texto
        if _num(e.get("dinero_rentas")) or _num(e.get("dinero")):
            kw.setdefault("euros", abs(int(round(_num(e.get("dinero")) + _num(e.get("dinero_rentas")) * renta))))
    return kw


# ====================================================================== lo que pides tú
def puede_romance(p, f):
    """¿Cabe tontear? Si las relaciones están encendidas, vive sol[o|a], es adult[o|a] y te atrae."""
    try:
        if not p.vida_sentimental():
            return False
    except Exception:
        return False
    pf = perfil(f.get("perfil")) or {}
    if not pf.get("solo") or int(f.get("edad", 0) or 0) < 18:
        return False
    try:
        atr = p.cfg["atraccion"]
    except (KeyError, TypeError):
        atr = "todos"
    return atr == "todos" or (atr == "mujeres" and f.get("genero") == "m") or (atr == "hombres" and f.get("genero") == "h")


def _ayuda(f):
    return _num(personalidad(f.get("personalidad")).get("ayuda"), 1.0) or 1.0


def _llega(f, minimo):
    """¿Le tiene bastante confianza? La forma de ser cuenta: alguien servicial ayuda antes."""
    return float(f.get("confianza", 50)) * _ayuda(f) >= minimo


def _es_noche(p):
    return p.reloj < 7 * 60 or p.reloj >= 23 * 60


def perseguidores(p):
    """Quien va a por ti y no es la policía: gente hostil cerca, fuera de las misiones."""
    if p.mision:
        return []
    try:
        x, y = p.pos()
        return [q for q in p.personas if getattr(q, "hostil", False) and getattr(q, "tipo", "") != "policia" and not getattr(q, "muerto", False) and q.dist(x, y) < 150]
    except Exception:
        return []


def charlar(p, lid, rng=random):
    f = ficha(p, lid)
    if f.get("charla") == p.dia:
        return frase("frases_charla_hoy", f, rng, n=f["nombre"])
    f["charla"] = p.dia
    cambiar_confianza(p, f, AJ("charla_conf"))
    p.son("dialogo", cat="interfaz", vol=0.6)
    t = frase("frases_charla", f, rng, n=f["nombre"])
    try:
        gusto = p.vs_descubrir("i:" + lid + "|" + f["nombre"], f["nombre"], genero=f.get("genero", "h"))      # sus gustos (vida_sigue.py)
    except Exception:
        gusto = ""
    return (t + " " + gusto).strip()


def visitar(p, lid, rng=random):
    f = ficha(p, lid)
    if f.get("visita") == p.dia:
        return frase("frases_charla_hoy", f, rng, n=f["nombre"])
    f["visita"] = p.dia
    p.pasar_horas(1)
    p.son("pasan_horas", cat="interfaz", vol=0.6)
    cambiar_confianza(p, f, AJ("visita_conf"))
    if AJ("visita_animo"):
        p.cambiar_animo(AJ("visita_animo"))
    t = frase("frases_visita", f, rng, n=f["nombre"])
    r = _recuerdo_txt(f, rng) if rng.random() * 100 < AJ("recuerdo_pct") else None
    if r:
        t += " " + frase("frases_recuerda_bien" if r[1] else "frases_recuerda_mal", f, rng, n=f["nombre"], recuerdo=_huecos(r[0], f))
    return t


def informacion(p, lid, rng=random):
    """Lo que se cuenta: según su profesión y su forma de ser, y a veces lo que de verdad pasa en la partida."""
    f = ficha(p, lid)
    if not _llega(f, AJ("info_min")):
        cambiar_confianza(p, f, -AJ("pedir_no_conf"))
        p.son("rechazo", cat="interfaz", vol=0.6)
        return frase("frases_info_no", f, rng, n=f["nombre"])
    if f.get("info") == p.dia:
        return frase("frases_info_nada", f, rng, n=f["nombre"])
    f["info"] = p.dia
    tipos = [t for t in _lista((perfil(f.get("perfil")) or {}).get("info")) + _lista(personalidad(f.get("personalidad")).get("info")) if t in INFO] or ["sucesos"]
    t = rng.choice(tipos)
    p.son("dialogo", cat="interfaz", vol=0.6)
    real = ""
    try:
        if t == "negocios":
            real = p.ms_pista_txt(rng)                           # la semana de un receptador (mercado_semana.py)
        elif t in ("sucesos", "sospechosos", "cotilleos") and rng.random() < 0.5:
            real = p.rumor()                                     # lo que de verdad pasa (charla.py, rumores.py)
        elif t == "pistas":
            disp = p.misiones_disponibles()
            if disp:
                lu = p.lugares.get(disp[0]["lugar"])
                if lu is not None:
                    real = tr("En {l} buscan a alguien para un trabajo.").format(l=p.nombre_lugar(lu))
    except Exception:
        real = ""
    if real:
        return f"{f['nombre']}: {real}"
    return frase("frases_info_" + t, f, rng, n=f["nombre"])


def bano(p, lid, rng=random):
    f = ficha(p, lid)
    if not _llega(f, AJ("bano_min")):
        cambiar_confianza(p, f, -AJ("pedir_no_conf"))
        p.son("rechazo", cat="interfaz", vol=0.6)
        return frase("frases_bano_no", f, rng, n=f["nombre"])
    p.son("salpicadura", vol=0.5)
    p.ha_duchado()
    p.ha_bebido(30)
    return frase("frases_bano_si", f, rng, n=f["nombre"])


def comer(p, lid, rng=random):
    f = ficha(p, lid)
    if f.get("comido") == p.dia or not _llega(f, AJ("comer_min")):
        cambiar_confianza(p, f, -AJ("pedir_no_conf"))
        p.son("rechazo", cat="interfaz", vol=0.6)
        return frase("frases_comer_no", f, rng, n=f["nombre"])
    f["comido"] = p.dia
    p.ha_comido(45)
    p.son("comer", cat="interfaz", vol=0.6)
    return frase("frases_comer_si", f, rng, n=f["nombre"])


def _usar_favor(f):
    if int(f.get("favores", 0) or 0) > 0:
        f["favores"] = int(f["favores"]) - 1
        return True
    return False


def dormir(p, lid, rng=random):
    f = ficha(p, lid)
    if p.j.estrellas:
        p.son("rechazo", cat="interfaz", vol=0.6)
        return frase("frases_dormir_policia", f, rng, n=f["nombre"])
    if f.get("dormido") is not None and p.dia - int(f["dormido"]) < AJ.entero("dormir_dias"):
        return frase("frases_dormir_hoy", f, rng, n=f["nombre"])
    if not (_llega(f, AJ("dormir_min")) or int(f.get("romance", 0) or 0) >= 3 or _usar_favor(f)):
        cambiar_confianza(p, f, -AJ("pedir_no_conf"))
        p.son("rechazo", cat="interfaz", vol=0.6)
        return frase("frases_dormir_no", f, rng, n=f["nombre"])
    f["dormido"] = p.dia
    p.pasar_horas(8, dormir=True)
    p.j.salud = p.j.salud_max
    p.son("pasan_horas", cat="interfaz")
    return frase("frases_dormir_si", f, rng, n=f["nombre"]) + " " + tr("Son las {h} del día {d}.").format(h=p.hora_txt(), d=p.dia)


def cobijo(p, lid, rng=random):
    """Con la policía detrás, o con alguien que va a por ti, te escondes en su casa, si te lo permite."""
    f = ficha(p, lid)
    hostiles = perseguidores(p)
    if not p.j.estrellas and not hostiles:
        return frase("frases_cobijo_nadie", f, rng, n=f["nombre"])
    prob = 100 - AJ("cobijo_estrella_pct") * max(0, int(p.j.estrellas) - 2)
    favor = False
    if not _llega(f, AJ("cobijo_min")) or rng.random() * 100 >= prob:
        favor = _usar_favor(f)
        if not favor:
            cambiar_confianza(p, f, -AJ("cobijo_no_conf"))
            p.son("rechazo", cat="interfaz", vol=0.6)
            return frase("frases_cobijo_no", f, rng, n=f["nombre"])
    horas = AJ("cobijo_horas")
    p.pasar_horas(horas)
    if p.j.estrellas:
        f["sabe"] = True                                         # sabe que la policía te buscaba: con mala relación, puede contarlo
        p._fin_persecucion()
    for q in hostiles:
        if q in p.personas:
            p.personas.remove(q)                                 # te pierden la pista
    p.son("policia_perdida", cat="interfaz")
    return frase("frases_cobijo_favor" if favor else "frases_cobijo_si", f, rng, n=f["nombre"], horas=AJ.entero("cobijo_horas"))


def pedir_prestado(p, lid, rng=random):
    f = ficha(p, lid)
    a = p.j.alquiladas.get(lid) or {}
    if int(f.get("te_presto", 0) or 0) > 0:
        return frase("frases_prestamo_debes", f, rng, n=f["nombre"])
    if not (_llega(f, AJ("prestamo_min")) or _usar_favor(f)):
        cambiar_confianza(p, f, -AJ("pedir_no_conf"))
        p.son("rechazo", cat="interfaz", vol=0.6)
        return frase("frases_prestamo_no", f, rng, n=f["nombre"])
    euros = max(1, int(int(a.get("renta", 0) or 0) * AJ("prestamo_rentas")))
    f["te_presto"] = euros
    f["descuenta"] = p.dia + AJ.entero("prestamo_dias")
    p.j.dinero += euros
    p.son("dinero", cat="interfaz", vol=0.6)
    return frase("frases_prestamo_si", f, rng, n=f["nombre"], euros=euros)


def tontear(p, lid, rng=random):
    f = ficha(p, lid)
    if f.get("tonteo") == p.dia:
        return frase("frases_charla_hoy", f, rng, n=f["nombre"])
    f["tonteo"] = p.dia
    if not _llega(f, AJ("romance_min")):
        cambiar_confianza(p, f, -AJ("pedir_no_conf") * 2)
        p.son("rechazo", cat="interfaz", vol=0.6)
        return frase("frases_romance_no", f, rng, n=f["nombre"])
    f["romance"] = min(3, int(f.get("romance", 0) or 0) + 1)
    cambiar_confianza(p, f, AJ("romance_conf"))
    if AJ("romance_animo"):
        p.cambiar_animo(AJ("romance_animo"))
    return frase("frases_romance_algo" if f["romance"] >= 3 else "frases_romance_si", f, rng, n=f["nombre"])


def cambiar_renta(p, lid, subir, rng=random):
    f = ficha(p, lid)
    a = p.j.alquiladas.get(lid) or {}
    renta = int(a.get("renta", 0) or 0)
    pct = AJ("subida_pct") if subir else -AJ("bajada_pct")
    a["renta"] = max(1, int(round(renta * (1 + pct / 100.0))))
    if subir:
        cambiar_confianza(p, f, -AJ("subida_conf"))
        return frase("frases_subida", f, rng, n=f["nombre"], renta=a["renta"])
    cambiar_confianza(p, f, AJ("bajada_conf"))
    return frase("frases_bajada", f, rng, n=f["nombre"], renta=a["renta"])


def arreglar(p, lid, rng=random):
    f = ficha(p, lid)
    pen = f.get("pendiente")
    if not isinstance(pen, dict):
        return ""
    euros = int(pen.get("coste", 0) or 0)
    if not p.pagar(euros):
        return None
    f.pop("pendiente", None)
    f.pop("_problema", None)
    cambiar_confianza(p, f, AJ("arreglo_conf"))
    return frase("frases_arreglo", f, rng, n=f["nombre"], problema=pen.get("problema", ""), euros=euros)


# ====================================================================== el menú de la puerta
def llamar(p, l, Menu, Opcion, rng=random):
    """Llamas a la puerta: abre quien vive allí, a veces con algo que contarte, y luego, lo que quieras pedirle."""
    app = p.app
    f = ficha(p, l.id)
    if f is None:
        return
    p.son("timbre", cat="interfaz")
    c = float(f.get("confianza", 50))
    noche = _es_noche(p) and not (p.j.estrellas or perseguidores(p))
    if noche:
        cambiar_confianza(p, f, -AJ("noche_conf"), sonar=False)
        saludo = frase("frases_noche", f, rng, n=f["nombre"])
    else:
        saludo = frase("frases_abre_bien" if c >= 60 else "frases_abre_mal" if c < 30 else "frases_abre_normal", f, rng, n=f["nombre"])
    if isinstance(f.get("pendiente"), dict) and p.dia - int(f["pendiente"].get("desde", p.dia)) >= 1:
        saludo += " " + frase("frases_pendiente", f, rng, n=f["nombre"], problema=f["pendiente"].get("problema", ""))
    s = None if noche else suceso_para(p, l.id, f, rng)
    if s is not None:
        f["suceso"] = p.dia
        kw = _kw_suceso(p, l.id, f, s)
        p.son("evento", cat="interfaz", vol=0.5)

        def elegir(i):
            def fn():
                app.cerrar(ms)
                t = aplicar_eleccion(p, l.id, f, s, i, rng)
                app.decir(t, True)
                _menu_trato(p, l, Menu, Opcion)
            return fn
        ops = [Opcion(_huecos(str(e.get("texto", "")), f, **kw), elegir(i), ayuda=_huecos(str(e.get("ayuda", "")), f, **kw) or None, callado=True)
               for i, e in enumerate(s["elecciones"])]
        ms = Menu(app, _huecos(str(s.get("texto", "")), f, **kw), ops, escapable=False, intro=None)
        ms.antes = saludo
        app.abrir(ms)
        return
    _menu_trato(p, l, Menu, Opcion, antes=saludo)


def _menu_trato(p, l, Menu, Opcion, antes=None):
    app = p.app
    lid = l.id
    if lid not in p.j.alquiladas:
        return

    def hacer(fn, cerrar=False):
        def accion():
            t = fn(p, lid)
            if t is None:
                return
            if cerrar or lid not in p.j.alquiladas:
                app.cerrar(m)
            app.decir(t, True)
        return accion

    def renta(subir):
        def accion():
            a = p.j.alquiladas.get(lid) or {}
            r = int(a.get("renta", 0) or 0)
            nueva = max(1, int(round(r * (1 + (AJ("subida_pct") if subir else -AJ("bajada_pct")) / 100.0))))

            def si():
                app.cerrar(mm)
                app.decir(cambiar_renta(p, lid, subir), True)
            mm = Menu(app, (tr("¿Subes el alquiler de {r} a {n} euros al día?") if subir else tr("¿Bajas el alquiler de {r} a {n} euros al día?")).format(r=r, n=nueva),
                      [Opcion(tr("No, dejarlo como está"), lambda: app.cerrar(mm)),
                       Opcion(tr("Sí, subirlo") if subir else tr("Sí, bajarlo"), si,
                              ayuda=tr("Cobras más, pero baja mucho su confianza; muy por encima de lo que vale la casa es un abuso, y cada día la confianza baja un poco más.") if subir
                              else tr("Cobras menos, y sube su confianza."))])
            app.abrir(mm)
        return accion

    def opciones():
        f = ficha(p, lid)
        if f is None:
            return []
        n = nombre_corto(f)
        ops = [Opcion(lambda: ficha_txt(p, l), ayuda=tr("Quién vive aquí y cómo os lleváis. La confianza sube si le tratas bien y le ayudas, y baja si le tratas mal.")),
               Opcion(tr("Charlar un rato con {n}").format(n=n), hacer(charlar), callado=True,
                      ayuda=tr("Una vez al día sube un poco la confianza, y a veces descubres algo que le gusta o que no soporta.")),
               Opcion(tr("Hacerle una visita: pasar una hora en su casa"), hacer(visitar), callado=True,
                      ayuda=tr("Pasa una hora. Sube la confianza y tu ánimo, una vez al día, y a veces te recuerda lo que hiciste por su bien o lo que le sentó mal.")),
               Opcion(tr("Preguntarle qué se cuenta por ahí"), hacer(informacion), callado=True,
                      ayuda=tr("Con algo de confianza te cuenta sucesos de la ciudad, cotilleos, negocios, gente sospechosa o pistas, según su profesión y su forma de ser. Una vez al día."))]
        if p.j.estrellas or perseguidores(p):
            ops.insert(1, Opcion(tr("Pedirle cobijo: te persiguen"), hacer(cobijo, cerrar=True), callado=True,
                                 ayuda=tr("Si te tiene confianza, te esconde unas horas y te pierden la pista. Con muchas estrellas es más difícil. Si te debe un favor, te lo devuelve ahora. "
                                          "Si te esconde de la policía, ya sabe algo de ti: si un día le tratas muy mal, puede contarlo.")))
        if isinstance(f.get("pendiente"), dict):
            ops.append(Opcion(tr("Pagar el arreglo de {x}: {e} euros").format(x=f["pendiente"].get("problema", ""), e=f["pendiente"].get("coste", 0)), hacer(arreglar), callado=True,
                              ayuda=tr("Lo que le prometiste arreglar. Mientras no se arregla, cada día baja su confianza.")))
        ops += [Opcion(tr("Pedirle que te deje usar el baño"), hacer(bano), callado=True, ayuda=tr("Te lavas: quedas limpi[o|a]. Hace falta algo de confianza.")),
                Opcion(tr("Pedirle algo de comer"), hacer(comer), callado=True, ayuda=tr("Con bastante confianza, te pone un plato. Una vez al día.")),
                Opcion(tr("Pedirle un sitio para dormir"), hacer(dormir, cerrar=True), callado=True,
                       ayuda=tr("En su sofá: duermes ocho horas y recuperas la salud. Hace falta mucha confianza, o que te deba un favor, y no con la policía detrás.")),
                Opcion(tr("Pedirle dinero prestado"), hacer(pedir_prestado), callado=True,
                       ayuda=tr("Con mucha confianza, o si te debe un favor, te presta un par de días de renta, que se descuentan solos del alquiler a la semana."))]
        if puede_romance(p, f):
            ops.append(Opcion(tr("Tontear con {n}").format(n=n), hacer(tontear), callado=True,
                              ayuda=_huecos(tr("Vive sol{o} y te atrae. Con mucha confianza, poco a poco puede haber algo entre vosotros; sin ella, le incomoda y baja la confianza."), f)))
        ops += [Opcion(tr("Subir el alquiler un {p} por ciento").format(p=AJ.entero("subida_pct")), renta(True), ayuda=tr("Antes te pide que lo confirmes.")),
                Opcion(tr("Bajar el alquiler un {p} por ciento").format(p=AJ.entero("bajada_pct")), renta(False), ayuda=tr("Antes te pide que lo confirmes.")),
                Opcion(tr("Despedirte"), lambda: app.cerrar(m), ayuda=tr("Vuelves a la puerta."))]
        return ops
    f = ficha(p, lid)
    m = Menu(app, tr("En la puerta de {n}").format(n=nombre_corto(f)), opciones)
    if antes:
        m.antes = antes
    app.abrir(m)
    return m


def opciones_puerta(p, l, Menu, Opcion):
    """Lo que añade el trato al menú de la puerta de una casa alquilada (alquiler.menu_alquilada)."""
    if not activo(p) or ficha(p, l.id) is None:
        return []
    f = ficha(p, l.id)
    return [Opcion(tr("Llamar a la puerta de {n}").format(n=nombre_corto(f)), lambda: llamar(p, l, Menu, Opcion), callado=True,
                   ayuda=tr("Abre quien vive aquí. A veces trae algo: una rebaja, un café, un préstamo, una queja, su cumpleaños... Luego puedes charlar, visitarle, preguntarle "
                            "qué se cuenta o pedirle el baño, comida, una cama, dinero o cobijo si te persiguen. Cuanta más confianza, más ayuda."))]


def opciones(lista_p):
    """La opción, en la sección de la vida en la ciudad (menus_juego.py)."""
    return [lista_p("inquilinos_trato", tr("Trato con tus inquilinos"),
                    {"normal": tr("normal"), "tranquilo": tr("tranquilo"), "animado": tr("animado"), "apagado": tr("apagado")},
                    tr("En una casa tuya alquilada vive alguien con nombre, edad, profesión y forma de ser. Desde la puerta de la casa, Llamar a la puerta: charlar, visitarle, "
                       "preguntarle qué se cuenta, pedirle el baño, comida, una cama, dinero prestado o cobijo si te persiguen, tontear si vive sin pareja y te atrae, o subir y bajar "
                       "el alquiler. La confianza sube si le tratas bien y le ayudas, y baja si le tratas mal: con poca se niega a ayudarte, y con muy poca se va o te denuncia. "
                       "A veces, al llamar, te pide una rebaja, te invita a un café o a comer, te pide dinero prestado, se queja de la casa o del ruido de otro inquilino, te invita "
                       "a su cumpleaños o te pide ayuda para encontrar trabajo; recuerda lo que hiciste, y si le ayudaste te devuelve el favor cuando más lo necesitas. "
                       "Con normal, que es lo de serie, como se ha dicho; tranquilo, la mitad de sucesos y nadie se va ni te denuncia; animado, más sucesos; apagado, como antes: "
                       "solo el contrato. Cámbialo con las flechas izquierda y derecha. En un servidor en línea no se alquilan casas."))]
