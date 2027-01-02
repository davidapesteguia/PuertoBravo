"""La agenda del móvil (1.8.3): lo que tiene día y hora, en un solo sitio, y qué hacer ahora.

- Recordatorios tuyos: un texto, un día y una hora del juego, y si se repite cada día o cada semana. Se guardan en la
  partida (j.agenda) y avisan a su hora, con su sonido.
- Lo que pone el juego: la agenda no guarda nada de los demás sistemas, solo les pregunta cada vez lo que ya saben
  (las quedadas, las misas, la boda, los partidos, las funciones, el contrato, el examen, los libros prestados, el juicio,
  los tuyos detenidos, la cosecha, el suministro, el buscado, los cobros, los créditos, el seguro, la lotería y el pedido).
  Si un sistema no está, o está apagado, simplemente no sale.
- Avisos: un rato antes (los minutos, en los datos) y a la hora; lo que solo tiene día, a una hora fija de ese día.
  Opciones, Orientación y avisos: «Recordatorios de la agenda» (normal, con más antelación, solo los tuyos o nada) y
  «Decir lo pendiente al cargar la partida».
- «Ideas para ahora»: unas pocas cosas abiertas y cerca que encajan con la hora, dónde estás, tu dinero y lo que llevas,
  para quien no sabe qué hacer. Las ideas están en los datos (ideas_ahora), con sus condiciones.
En un servidor es igual, con lo que sea de tu personaje.

Los números, las frases y las ideas están en data/datos/agenda_ayudas.json (secciones agenda e ideas_ahora).
"""
import math

from .i18n import tr
from . import mar_abierto, presente_pausa
from .ajustes import Ajustes
from . import registro

AJ = Ajustes("agenda", {
    "dias_vista": 7, "antelacion_normal": 30, "antelacion_pronto": 90, "hora_dia": 9, "margen": 45,
    "dias_funciones": 1, "ideas_max": 3, "ideas_metros": 1500, "max_recordatorios": 60,
}, {
    "frases_aviso_antes": [tr("Dentro de {minutos} minutos: {texto}.")],
    "frases_aviso_hora": [tr("Agenda, es la hora: {texto}.")],
    "frases_aviso_dia": [tr("Agenda, hoy: {texto}.")],
    "frases_al_cargar": [tr("Hoy tienes {n} cosas en la agenda; la primera, {cuando}: {texto}.")],
    "frases_al_cargar_una": [tr("Hoy tienes una cosa en la agenda, {cuando}: {texto}.")],
    "frases_sin_ideas": [tr("Ahora no se me ocurre nada cerca. Prueba con la lista de lugares, con la L, o con las misiones del móvil.")],
}, cero=("antelacion_normal", "antelacion_pronto", "margen", "dias_funciones"))

IDEAS = []          # las ideas para ahora: [{"id", "texto", "tipos", "desde", "hasta", "dinero_min", ...}]

_IDEAS_SERIE = [
    {"id": "comer", "texto": tr("Comer algo"), "tipos": ["comida", "pizzeria", "bar", "taberna"], "desde": 7, "hasta": 24, "dinero_min": 15,
     "prioridad": 2, "necesidad": "hambre", "necesidad_min": 45},
    {"id": "curarte", "texto": tr("Curarte: te falta salud"), "tipos": ["hospital", "farmacia"], "desde": 0, "hasta": 24, "dinero_min": 0, "salud_max": 60, "prioridad": 3},
    {"id": "mision", "texto": tr("Empezar una misión de la historia"), "tipos": ["mision"], "desde": 0, "hasta": 24, "dinero_min": 0, "prioridad": 2, "sin_busqueda": True},
    {"id": "banco", "texto": tr("Guardar dinero en el banco"), "tipos": ["banco"], "desde": 8, "hasta": 20, "dinero_min": 3000, "prioridad": 1},
    {"id": "armeria", "texto": tr("Comprar un arma, que no llevas ninguna"), "tipos": ["armeria"], "desde": 9, "hasta": 21, "dinero_min": 200, "sin_armas": True, "prioridad": 1},
    {"id": "taxi", "texto": tr("Ganar dinero de taxista"), "tipos": ["taxi"], "desde": 7, "hasta": 23, "dinero_min": 0, "dinero_max": 500, "prioridad": 1, "sin_busqueda": True},
    {"id": "empleo", "texto": tr("Buscar trabajo en la oficina de empleo"), "tipos": ["empleo"], "desde": 9, "hasta": 14, "dinero_min": 0, "dinero_max": 800, "prioridad": 1},
    {"id": "cine", "texto": tr("Ver una película en el cine"), "tipos": ["cine"], "desde": 16, "hasta": 24, "dinero_min": 10, "prioridad": 0},
    {"id": "bolera", "texto": tr("Echar unas partidas en la bolera"), "tipos": ["bolera"], "desde": 17, "hasta": 25, "dinero_min": 10, "prioridad": 0},
    {"id": "gimnasio", "texto": tr("Entrenar en el gimnasio"), "tipos": ["gimnasio", "club_deportivo"], "desde": 7, "hasta": 22, "dinero_min": 10, "prioridad": 0},
    {"id": "casino", "texto": tr("Probar suerte en el casino"), "tipos": ["casino"], "desde": 20, "hasta": 28, "dinero_min": 200, "prioridad": 0},
    {"id": "pescar", "texto": tr("Ir a pescar"), "tipos": ["pesca"], "desde": 5, "hasta": 10, "dinero_min": 0, "prioridad": 0},
    {"id": "ropa", "texto": tr("Cambiar de ropa en una tienda"), "tipos": ["ropa"], "desde": 10, "hasta": 21, "dinero_min": 80, "prioridad": 0},
    {"id": "taller", "texto": tr("Arreglar tu vehículo en un taller"), "tipos": ["taller"], "desde": 8, "hasta": 20, "dinero_min": 50, "con": "vehiculo_danado", "prioridad": 2},
    {"id": "dormir", "texto": tr("Dormir en una casa tuya"), "tipos": ["casa"], "desde": 23, "hasta": 30, "dinero_min": 0, "propia": True, "prioridad": 1},
    {"id": "alta_mar", "texto": tr("Salir a alta mar desde el muelle"), "tipos": ["embarcadero", "muelle"], "desde": 7, "hasta": 18, "dinero_min": 0, "con": "alta_mar", "prioridad": 0},
    {"id": "botin", "texto": tr("Repartir el botín en el patio de Isla Ceniza"), "tipos": ["muelle", "monumento"], "desde": 0, "hasta": 24, "dinero_min": 0, "con": "botin_pirata", "prioridad": 3},
    {"id": "golpe_mar", "texto": tr("Un golpe en el mar: preguntar en el patio de Isla Ceniza"), "tipos": ["muelle", "monumento"], "desde": 0, "hasta": 24, "dinero_min": 0, "con": "golpe_pirata", "prioridad": 1},
]


def _int(v, serie=0):
    try:
        return int(v)
    except (TypeError, ValueError):
        return serie


def configurar(datos):
    """Las ideas de los datos (ideas_ahora), mezcladas por id con las de los mods. Sin ninguna válida, las de serie."""
    lista = []
    for d in datos.get("ideas_ahora", []) or []:
        if not isinstance(d, dict) or not d.get("id") or not d.get("texto") or d.get("disponible") is False:
            continue
        tipos = [str(t) for t in (d.get("tipos") or []) if str(t).strip()]
        if not tipos:
            continue
        x = dict(d)
        x["tipos"] = tipos
        lista.append(x)
    IDEAS[:] = lista or [dict(x) for x in _IDEAS_SERIE]


# ====================================================================== el tiempo dicho
def ahora(p):
    return int(p.dia * 1440 + p.reloj)


def cuando_txt(p, m, hora=True):
    """«hoy a las 8 de la tarde», «mañana», «el jueves, día 12 a las 9 de la mañana»."""
    from .iglesias import hora_dicha
    d = int(m) // 1440
    dia = tr("hoy") if d == p.dia else tr("mañana") if d == p.dia + 1 else tr("el {dia}").format(dia=p.fecha_txt(d))
    return tr("{cuando} a las {hora}").format(cuando=dia, hora=hora_dicha(int(m) % 1440)) if hora else dia


def _dia_min(dia):
    """El minuto en que se avisa de lo que solo tiene día."""
    return int(dia) * 1440 + AJ.entero("hora_dia") * 60


# ====================================================================== lo que pone el juego
def _entrada(clave, minuto, texto, lugar=None, hora=True, tipo="juego"):
    return {"clave": clave, "min": int(minuto), "texto": texto, "lugar": lugar, "hora": hora, "tipo": tipo}


def _quedadas(p, out):
    acts = {}
    try:
        acts = {a.get("id"): a.get("nombre", "") for a in (p.dato_adulto("actividades") or []) if isinstance(a, dict)}
    except Exception:
        pass
    for q in getattr(p.j, "quedadas", None) or []:
        if isinstance(q, dict) and q.get("estado", "pendiente") == "pendiente" and q.get("min") is not None:
            plan = acts.get(q.get("act"), "")
            texto = tr("Has quedado con {n}").format(n=q.get("nombre", tr("alguien"))) + (": " + plan if plan else "")
            out.append(_entrada(f"quedada:{q.get('con')}:{int(q['min'])}", q["min"], texto, q.get("lugar")))


def _iglesia(p, out):
    from . import iglesias
    if not iglesias.activo(p):
        return
    for ig in iglesias.IGLESIAS:
        l = p.lug(ig.get("lugar"))
        if l is None or l.mapa != p.mundo.id:
            continue
        prox = p.igl_proxima_misa(ig)
        if prox:
            d, m = prox
            out.append(_entrada(f"misa:{ig['id']}:{d}:{m}", d * 1440 + m, tr("Misa en {n}").format(n=l.nombre), l.id))
    b = p.igl_boda()
    if b and b.get("dia") is not None:
        ig = next((x for x in iglesias.IGLESIAS if x["id"] == b.get("iglesia")), None)
        l = p.lug(ig["lugar"]) if ig else None
        out.append(_entrada(f"boda:{b['dia']}", int(b["dia"]) * 1440 + int(b.get("hora", 720)),
                            tr("Tu boda en {n}").format(n=l.nombre if l else tr("la iglesia")), l.id if l else None))


def _estadio(p, out):
    from . import estadio
    lugar = next((i for i in estadio.lugares() if p.lug(i) is not None), None)
    for k, a, b, m in p.est_casa_proximos()[:2]:
        out.append(_entrada(f"partido:{k}:{m}", m, tr("Fútbol en casa: {partido}").format(partido=p.est_partido_txt(k, a, b)), lugar))


def _espectaculos(p, out):
    from . import espectaculos
    if not espectaculos.activo(p):
        return
    for sala in espectaculos.SALAS:
        l = p.lug(sala.get("lugar"))
        if l is None or l.mapa != p.mundo.id:
            continue
        ses = espectaculos.sesiones(p, sala, None, ahora(p), AJ.entero("dias_funciones"))
        ses = [x for x in ses if x[0] >= ahora(p)]
        if ses:
            m, f = ses[0]
            out.append(_entrada(f"funcion:{sala['id']}:{m}", m, tr("Función en {sala}: {que}").format(sala=espectaculos.nombre_sala(p, sala), que=espectaculos.funcion_txt(f)), l.id))


def _trabajo_y_estudios(p, out):
    j = p.j
    c = getattr(j, "contrato", None)
    if isinstance(c, dict) and c.get("fin") is not None and c.get("puesto"):
        out.append(_entrada(f"contrato:{c['fin']}", _dia_min(c["fin"]), tr("Acaba el periodo de tu contrato: cuenta los turnos que llevas"), hora=False))
    try:
        from . import universidad
        u = p.uni()
        for cid, pr in (u.get("progreso") or {}).items():
            if isinstance(pr, dict) and pr.get("suspenso") is not None and int(pr["suspenso"]) >= 0:
                dia = int(pr["suspenso"]) + universidad.AJ.entero("recuperar_dias")
                if dia >= p.dia:
                    lugar = next((i for i in universidad.AJ.lista("lugares") if p.lug(i) is not None), None)
                    out.append(_entrada(f"examen:{cid}:{dia}", _dia_min(dia), tr("Ya puedes volver a presentarte al examen"), lugar, hora=False))
    except Exception:
        pass
    try:
        from . import biblioteca
        lugar = next((i for i in biblioteca.AJ.lista("lugares") if p.lug(i) is not None), None)
        for x in p.bib().get("prestados") or []:
            lb = biblioteca.libro(x.get("libro"))
            if lb and x.get("hasta") is not None:
                out.append(_entrada(f"libro:{x['libro']}:{x['hasta']}", _dia_min(x["hasta"]), tr("Devolver {titulo} a la biblioteca").format(titulo=lb["titulo"]), lugar, hora=False))
    except Exception:
        pass


def _justicia(p, out):
    from . import justicia
    c = p.jus_causa()
    if isinstance(c, dict) and c.get("juicio") is not None:
        z, l = p.jus_juzgado()
        out.append(_entrada(f"juicio:{c['juicio']}", int(c["juicio"]) * 1440 + justicia.AJ.entero("juicio_hora") * 60,
                            tr("Tu juicio en {n}").format(n=z["nombre"] if z else tr("los juzgados")), l.id if l else None))
    for f in p.det_lista():
        d = f.get("det") or {}
        nombre = f.get("n", tr("uno de los tuyos"))
        if d.get("traslado") is not None and not d.get("prision") and int(d["traslado"]) >= p.dia:
            out.append(_entrada(f"traslado:{nombre}:{d['traslado']}", _dia_min(d["traslado"]), tr("Trasladan a {n} a la prisión: es el día de sacarle o de pagar la fianza").format(n=nombre),
                                d.get("comisaria"), hora=False))
        if d.get("sale") is not None and int(d["sale"]) >= p.dia:
            out.append(_entrada(f"sale:{nombre}:{d['sale']}", _dia_min(d["sale"]), tr("Sale {n} de la comisaría").format(n=nombre), d.get("comisaria"), hora=False))


def _campo_y_encargos(p, out):
    j = p.j
    try:
        from . import trabajos_mundo as tm
        pa = (getattr(j, "oficios", None) or {}).get("parcela")
        if isinstance(pa, dict):
            campo = next((c for c in tm.CAMPOS if c.get("id") == pa.get("campo")), None)
            lugar = campo.get("lugar") if campo else None
            cul = next((c for c in tm.CULTIVOS if c.get("id") == pa.get("cultivo")), None)
            if cul and pa.get("siembra") is not None:
                dia = int(pa["siembra"]) + int(tm._num(cul, "dias", 7))
                out.append(_entrada(f"cosecha:{pa['siembra']}", _dia_min(dia), tr("La cosecha de {c} está lista para recoger").format(c=cul.get("nombre", "")), lugar, hora=False))
            if pa.get("hasta") is not None:
                out.append(_entrada(f"parcela:{pa['hasta']}", _dia_min(pa["hasta"]), tr("Acaba el alquiler de tu parcela"), lugar, hora=False))
    except Exception:
        pass
    s = (getattr(j, "tactica", None) or {}).get("suministro")
    if isinstance(s, dict) and s.get("hasta") is not None:
        out.append(_entrada(f"suministro:{s['hasta']}", _dia_min(s["hasta"]), tr("Último día para el encargo de suministro de {n}").format(n=s.get("nombre", "")), s.get("lugar"), hora=False))
    c = getattr(j, "caza", None)
    if isinstance(c, dict) and c.get("dia_fin") is not None:
        out.append(_entrada(f"caza:{c.get('alias')}:{c['dia_fin']}", _dia_min(c["dia_fin"]), tr("Último día para entregar a {n}").format(n=c.get("nombre") or c.get("alias", "")), hora=False))


def _dinero(p, out):
    j = p.j
    h = getattr(j, "honra", None) or {}
    if h.get("cobro") is not None:
        out.append(_entrada(f"cobro:{h['cobro']}", _dia_min(h["cobro"]), tr("Te cobran las facturas y los impuestos"), hora=False))
    for a in h.get("asuntos") or []:
        if isinstance(a, dict) and a.get("plazo") is not None:
            try:
                texto = p.hon_asunto_txt(a)
            except Exception:
                texto = tr("Un asunto pendiente")
            out.append(_entrada(f"asunto:{a.get('tipo')}:{a['plazo']}", _dia_min(a["plazo"]), tr("Plazo: {t}").format(t=str(texto).rstrip(".")), a.get("lugar"), hora=False))
    for c in getattr(j, "creditos", None) or []:
        if isinstance(c, dict) and c.get("prox") is not None:
            try:
                nombre = p.hon_credito_nombre(c)
            except Exception:
                nombre = tr("tu crédito")
            out.append(_entrada(f"credito:{c.get('tipo')}:{c.get('lugar')}:{c['prox']}", _dia_min(c["prox"]),
                                tr("Cuota de {n}: {e} euros").format(n=nombre, e=int(c.get("cuota", 0))), hora=False))
    for s in getattr(j, "seguro_pend", None) or []:
        if isinstance(s, dict) and s.get("dia") is not None:
            ficha = s.get("ficha") or {}
            nombre = ficha.get("nombre") or (p.modelos.get(ficha.get("modelo"), {}) or {}).get("nombre", tr("tu vehículo"))
            out.append(_entrada(f"seguro:{ficha.get('modelo')}:{s['dia']}", _dia_min(s["dia"]), tr("El seguro te repone {n}").format(n=nombre), hora=False))
    from . import loteria
    vistos = set()
    for b in getattr(getattr(j, "loteria", None), "boletos", None) or []:
        if isinstance(b, dict) and b.get("sorteo") is not None and b["sorteo"] not in vistos:
            vistos.add(b["sorteo"])
            out.append(_entrada(f"loteria:{b['sorteo']}", int(b["sorteo"]) * 1440 + loteria.HORA_SORTEO, tr("Sorteo de la lotería, con tus boletos"), b.get("donde")))
    d = getattr(j, "pedido", None)
    if isinstance(d, dict) and d.get("llega") is not None and d.get("estado") != "puerta":
        out.append(_entrada(f"pedido:{int(d['llega'])}", d["llega"], tr("Llega tu pedido de {local}").format(local=d.get("local", "")), d.get("casa")))


def _fiestas(p, out):
    """Las fiestas del calendario que vienen (fiestas.py, 1.8.3)."""
    if not p.fi_activo():
        return
    from .fiestas import FIESTAS
    for f in FIESTAS:
        d = p.fi_proximo(f, AJ.entero("dias_vista"))
        if d is None:
            continue
        l = p.fi_lugar(f)
        nombre = f["nombre"][:1].upper() + f["nombre"][1:]
        out.append(_entrada(f"fiesta:{f['id']}:{d}", d * 1440 + int(f["hora_desde"]) * 60,
                            nombre + (tr(", en {lugar}").format(lugar=l.nombre) if l else ""), l.id if l else None))


def _vacaciones_y_cursos(p, out):
    """Las vacaciones del trabajo, los exámenes y las recuperaciones: cada subsistema pone lo suyo, con su día."""
    def entrada(clave, dia, texto, lugar=None):
        out.append(_entrada(clave, _dia_min(dia), texto, lugar, hora=False))
    for s in (p.sis.vacaciones, p.sis.cursos_hijos, p.sis.cursos_adultos):
        s.agenda(entrada)


_FALLIDAS = set()                    # las categorías que ya han fallado: se registran una vez por sesión
def _encargos_comida(p, out):
    for uid, minuto, texto, lugar in p.sis.encargos_comida.agenda():
        out.append(_entrada("encargo_comida:" + uid, minuto, texto, lugar))
    for clave, dia, texto, lugar in p.sis.venta_patio.agenda():
        out.append(_entrada(clave, _dia_min(dia), texto, lugar, hora=False))


FUENTES = (_encargos_comida, _quedadas, _iglesia, _estadio, _espectaculos, _trabajo_y_estudios, _justicia, _campo_y_encargos, _dinero, _fiestas, _vacaciones_y_cursos)


class Agenda:
    """Mixin de Partida."""

    def agenda_iniciar(self):
        self._t_agenda = 2.0

    def agenda_mia(self):
        lista = getattr(self.j, "agenda", None)
        if not isinstance(lista, list):
            lista = self.j.agenda = []
        return lista

    def agenda_vistos(self):
        v = getattr(self.j, "agenda_vistos", None)
        if not isinstance(v, list):
            v = self.j.agenda_vistos = []
        return v

    def agenda_entradas(self, hasta=None, desde=None):
        """Todo lo de la agenda, de lo más pronto a lo más tarde: lo tuyo y lo del juego, sin lo ya pasado."""
        ya = ahora(self)
        desde = ya - AJ.entero("margen") if desde is None else desde
        hasta = ya + AJ.entero("dias_vista") * 1440 if hasta is None else hasta
        out = []
        for r in self.agenda_mia():
            if isinstance(r, dict) and r.get("min") is not None:
                out.append(_entrada(f"mio:{r.get('id')}:{int(r['min'])}", r["min"], r.get("texto") or tr("Recordatorio"), r.get("lugar"), tipo="mio"))
                out[-1]["rec"] = r
        for f in FUENTES:
            try:
                f(self, out)
            except Exception:                                    # frontera: una categoría que falla no tira la agenda, pero se registra (issue 123)
                if f.__name__ not in _FALLIDAS:
                    _FALLIDAS.add(f.__name__)
                    registro.excepcion("agenda", "Una categoría de la agenda ha fallado y no sale", categoria=f.__name__)
        out = [e for e in out if desde <= e["min"] <= hasta or (not e["hora"] and e["min"] // 1440 == self.dia)]
        out.sort(key=lambda e: (e["min"], e["texto"]))
        return out

    def agenda_linea(self, e):
        return f"{cuando_txt(self, e['min'], e['hora'])}: {e['texto']}"

    # ------------------------------------------------------------------ los avisos
    def actualizar_agenda(self, dt):
        self._t_agenda = getattr(self, "_t_agenda", 2.0) - dt
        if self._t_agenda > 0:
            return
        self._t_agenda = 3.0
        modo = self.cfg["agenda_avisos"]
        if modo == "nada" or presente_pausa.pausado(self):      # en otra época, la agenda de hoy no avisa (foro 965)
            return
        antel = AJ.entero("antelacion_pronto") if modo == "pronto" else AJ.entero("antelacion_normal")
        ya = ahora(self)
        vistos = self.agenda_vistos()
        for e in self.agenda_entradas(hasta=ya + antel + 1, desde=ya - AJ.entero("margen")):
            if modo == "solo_tuyos" and e["tipo"] != "mio":
                continue
            m = e["min"]
            if e["hora"] and antel > 0 and m - antel <= ya < m and e["clave"] + ":a" not in vistos and m - ya > 5:
                self._agenda_aviso(e["clave"] + ":a", AJ.frase("frases_aviso_antes", minutos=int(m - ya), texto=e["texto"]))
            elif ya >= m and e["clave"] not in vistos and (ya - m <= AJ.entero("margen") or (not e["hora"] and ya // 1440 == m // 1440)):
                self._agenda_aviso(e["clave"], AJ.frase("frases_aviso_hora" if e["hora"] else "frases_aviso_dia", texto=e["texto"]))
                if e["tipo"] == "mio":
                    self._agenda_repetir(e.get("rec"))
        mios = self.agenda_mia()
        mios[:] = [r for r in mios if isinstance(r, dict) and r.get("min") is not None and (r.get("repite") in ("diaria", "semanal") or int(r["min"]) >= ya - 1440)]

    def _agenda_aviso(self, clave, texto):
        vistos = self.agenda_vistos()
        vistos.append(clave)
        del vistos[:-300]
        self.app.son("agenda_aviso", cat="interfaz")
        self.decir(texto)

    def _agenda_repetir(self, r):
        if not isinstance(r, dict):
            return
        paso = {"diaria": 1440, "semanal": 7 * 1440}.get(r.get("repite"))
        if paso:
            ya = ahora(self)
            while int(r["min"]) <= ya:
                r["min"] = int(r["min"]) + paso

    def agenda_al_cargar_txt(self):
        """Lo que se dice al cargar la partida, tras dónde estás, la hora y el objetivo: lo que queda de hoy."""
        if not self.cfg["agenda_al_cargar"]:
            return ""
        ya = ahora(self)
        hoy = [e for e in self.agenda_entradas(hasta=(self.dia + 1) * 1440 - 1, desde=ya) if e["min"] // 1440 == self.dia]
        if not hoy:
            return ""
        e = hoy[0]
        clave = "frases_al_cargar_una" if len(hoy) == 1 else "frases_al_cargar"
        return " " + AJ.frase(clave, n=len(hoy), cuando=cuando_txt(self, e["min"], e["hora"]).replace(tr("hoy") + " ", "", 1) if e["hora"] else tr("hoy"), texto=e["texto"])

    def agenda_resumen(self):
        """Para el móvil: cuántas cosas hay hoy."""
        ya = ahora(self)
        n = sum(1 for e in self.agenda_entradas(hasta=(self.dia + 1) * 1440 - 1, desde=ya) if e["min"] // 1440 == self.dia)
        return tr("nada para hoy") if n == 0 else tr("1 cosa hoy") if n == 1 else tr("{n} cosas hoy").format(n=n)

    def agenda_poner(self, texto, minuto, repite="no", lugar=None):
        mios = self.agenda_mia()
        if len(mios) >= AJ.entero("max_recordatorios"):
            return None
        ident = max([_int(r.get("id")) for r in mios if isinstance(r, dict)] + [0]) + 1
        r = {"id": ident, "texto": str(texto)[:120], "min": int(minuto), "repite": repite if repite in ("no", "diaria", "semanal") else "no", "lugar": lugar}
        mios.append(r)
        return r

    # ------------------------------------------------------------------ ideas para ahora
    def ideas_ahora(self):
        """[(idea, lugar, metros)] de lo que encaja ahora, de lo mejor a lo peor."""
        from . import encuentros
        j = self.j
        x, y = self.pos()
        h = self.reloj / 60.0
        cand = []
        for idea in IDEAS:
            try:
                desde, hasta = float(idea.get("desde", 0)), float(idea.get("hasta", 24))
                hh = h if h >= desde else h + 24
                if not (desde <= hh < hasta):
                    continue
                if j.dinero < _int(idea.get("dinero_min"), 0):
                    continue
                if idea.get("dinero_max") is not None and j.dinero > _int(idea.get("dinero_max"), 0):
                    continue
                if idea.get("salud_max") is not None and j.salud > float(idea["salud_max"]):
                    continue
                if idea.get("sin_busqueda") and j.estrellas:
                    continue
                if idea.get("sin_armas") and any(self.armas_d.get(a, {}).get("tipo") == "fuego" for a in j.armas):
                    continue
                if idea.get("necesidad"):
                    if not self.vida_realista() or float(getattr(j, str(idea["necesidad"]), 0.0)) < float(idea.get("necesidad_min", 50)):
                        continue
                con = idea.get("con", "")
                if con == "vehiculo" and not j.veh:
                    continue
                if con == "pie" and j.veh:
                    continue
                if con == "vehiculo_danado" and not (j.veh and j.veh.salud < j.veh.salud_max * 0.7):
                    continue
                if con in mar_abierto.IDEAS and not self.sis.mar_abierto.idea(con):
                    continue
            except (TypeError, ValueError, AttributeError):
                continue
            if "mision" in idea["tipos"]:
                if self.mision or self.trabajo:
                    continue
                sitios = [(self.lug(m["lugar"]), m) for m in self.misiones_disponibles()]
                sitios = [(l, m) for l, m in sitios if l is not None and l.mapa == self.mundo.id]
                if sitios:
                    l, m = min(sitios, key=lambda s: math.hypot(s[0].x - x, s[0].y - y))
                    d = math.hypot(l.x - x, l.y - y)
                    cand.append((dict(idea, texto=tr("{idea}: {titulo}").format(idea=idea["texto"], titulo=m["titulo"])), l, d))
                continue
            sitios = [l for l in self.mundo.lugares.values() if l.tipo in idea["tipos"] and math.hypot(l.x - x, l.y - y) <= AJ("ideas_metros")]
            if idea.get("propia"):
                sitios = [l for l in sitios if l.id in j.propiedades]
            if con in mar_abierto.IDEAS:                         # del muelle que da al mar, o del patio de los piratas
                sitios = [l for l in sitios if self.sis.mar_abierto.vale_idea(con, l)]
            sitios = [l for l in sitios if encuentros.local_abierto(self, l)[0]]
            if not sitios:
                continue
            l = min(sitios, key=lambda s: math.hypot(s.x - x, s.y - y))
            cand.append((idea, l, math.hypot(l.x - x, l.y - y)))
        cand.sort(key=lambda c: c[2] / (1.0 + max(0.0, float(c[0].get("prioridad", 0)))))
        return cand[:max(1, AJ.entero("ideas_max"))]


# ====================================================================== los menús
def menu_agenda(p):
    from .menus import Menu, Opcion
    app = p.app

    def volver_al_juego():
        while len(app.pila) > 1 and app.pila[-1] is not p:
            app.pila.pop()
        app.teclas.clear()

    def ir(e):
        def f():
            l = p.lug(e["lugar"]) if e.get("lugar") else None
            if e["tipo"] == "mio":
                editar(e["rec"])
                return
            if l is None:
                app.decir(p.agenda_linea(e) + ". " + tr("No tiene un sitio al que ir."), True)
                return
            volver_al_juego()
            p.gps_a_lugar(l)
        return f

    def editar(r):
        def borrar():
            if r in p.agenda_mia():
                p.agenda_mia().remove(r)
            app.son("menu_atras")
            app.cerrar(sub)
            app.decir(tr("Recordatorio borrado."), True)

        def texto():
            def hecho(t):
                if t.strip():
                    r["texto"] = t.strip()[:120]
                    app.decir(tr("Texto cambiado."), True)
            from .menus import EntradaTexto
            app.abrir(EntradaTexto(app, tr("Texto del recordatorio"), hecho, inicial=r.get("texto", ""), maximo=120,
                                   ayuda=tr("Lo que te dirá la agenda a su hora. Lo que escribas no se anota en el registro del juego.")))
        sub = Menu(app, lambda: f"{cuando_txt(p, r['min'])}: {r.get('texto', '')}",
                   [Opcion(tr("Cambiar el texto"), texto, ayuda=tr("Escribe otra vez lo que te tiene que recordar.")),
                    Opcion(tr("Borrar este recordatorio"), borrar, ayuda=tr("Lo quita de la agenda. No se puede deshacer.")),
                    Opcion(tr("Volver"), lambda: app.cerrar(sub))])
        app.abrir(sub)

    def ops():
        lista = [Opcion(tr("Ideas para ahora"), lambda: menu_ideas(p),
                        ayuda=tr("Unas pocas cosas que puedes hacer ahora cerca de ti, según la hora, dónde estás, tu dinero y lo que llevas. Intro marca el sitio en el GPS.")),
                 Opcion(tr("Añadir un recordatorio"), lambda: menu_nuevo(p),
                        ayuda=tr("Un aviso tuyo a una hora y un día del juego, con el texto que quieras, que se puede repetir cada día o cada semana."))]
        for e in p.agenda_entradas():
            ayuda = (tr("Un recordatorio tuyo. Intro para cambiar el texto o borrarlo.") if e["tipo"] == "mio" else
                     tr("Intro marca el sitio en el GPS.") if e.get("lugar") else tr("Algo que pone el juego, sin un sitio al que ir."))
            lista.append(Opcion(p.agenda_linea(e), ir(e), ayuda=ayuda))
        if len(lista) == 2:
            lista.append(Opcion(tr("No tienes nada en la agenda para los próximos días"), ayuda=tr("Aquí sale todo lo que tiene día y hora: quedadas, misas, partidos, funciones, juicios, libros que devolver, cobros y tus recordatorios.")))
        return lista
    app.abrir(Menu(app, lambda: tr("Agenda. Son las {h}, {f}").format(h=p.hora_txt(), f=p.fecha_txt()), ops,
                   intro=tr("Lo que tienes, por orden. Intro lleva el GPS al sitio")))


def menu_nuevo(p):
    from .menus import EntradaTexto, Menu, Opcion
    app = p.app
    nuevo = {"dia": 0, "hora": min(23, int(p.reloj // 60) + 1), "minuto": 0, "repite": "no", "texto": ""}
    repites = {"no": tr("una sola vez"), "diaria": tr("cada día"), "semanal": tr("cada semana")}

    def minuto_abs():
        return (p.dia + nuevo["dia"]) * 1440 + nuevo["hora"] * 60 + nuevo["minuto"]

    def aj(clave, paso, modulo):
        def f(d):
            nuevo[clave] = (nuevo[clave] + paso * d) % modulo
        return f

    def aj_rep(d):
        ops = list(repites)
        nuevo["repite"] = ops[(ops.index(nuevo["repite"]) + d) % len(ops)]

    def escribir():
        def hecho(t):
            nuevo["texto"] = t.strip()[:120]
        app.abrir(EntradaTexto(app, tr("Texto del recordatorio"), hecho, inicial=nuevo["texto"], maximo=120,
                               ayuda=tr("Lo que te dirá la agenda a su hora, por ejemplo: ir a por el coche al taller. Lo que escribas no se anota en el registro del juego.")))

    def guardar():
        if not nuevo["texto"]:
            app.son("error")
            app.decir(tr("Primero escribe el texto del recordatorio."), True)
            return
        if minuto_abs() <= ahora(p):
            app.son("error")
            app.decir(tr("Esa hora ya ha pasado. Elige otra."), True)
            return
        if p.agenda_poner(nuevo["texto"], minuto_abs(), nuevo["repite"]) is None:
            app.son("error")
            app.decir(tr("La agenda está llena: borra algún recordatorio."), True)
            return
        app.son("guardado")
        app.cerrar(m)
        app.decir(tr("Apuntado: {cuando}, {t}.").format(cuando=cuando_txt(p, minuto_abs()), t=nuevo["texto"]), True)

    from .iglesias import hora_dicha
    ops = [Opcion(lambda: tr("Texto: {t}").format(t=nuevo["texto"] or tr("sin escribir")), escribir, ayuda=tr("Intro para escribir lo que te tiene que recordar.")),
           Opcion(lambda: tr("Día: {d}").format(d=cuando_txt(p, minuto_abs(), False)), ajuste=aj("dia", 1, 7), ayuda=tr("De hoy a dentro de seis días. Cámbialo con las flechas izquierda y derecha.")),
           Opcion(lambda: tr("Hora: {h}").format(h=hora_dicha(nuevo["hora"] * 60 + nuevo["minuto"])), ajuste=aj("hora", 1, 24), ayuda=tr("Cámbiala con las flechas izquierda y derecha, de hora en hora.")),
           Opcion(lambda: tr("Minutos: {m}").format(m=nuevo["minuto"]), ajuste=aj("minuto", 15, 60), ayuda=tr("De cuarto en cuarto de hora, con las flechas izquierda y derecha.")),
           Opcion(lambda: tr("Se repite: {r}").format(r=repites[nuevo["repite"]]), ajuste=aj_rep, ayuda=tr("Una sola vez, cada día a esa hora o cada semana ese día. Con las flechas izquierda y derecha.")),
           Opcion(tr("Guardar el recordatorio"), guardar, ayuda=tr("Lo apunta en la agenda. A su hora suena el aviso y se dice el texto.")),
           Opcion(tr("Cancelar"), lambda: app.cerrar(m))]
    m = Menu(app, tr("Nuevo recordatorio"), ops, intro=tr("Escribe el texto, elige el día y la hora, y guárdalo"))
    app.abrir(m)


def menu_ideas(p):
    from .menus import Menu, Opcion
    app = p.app

    def ir(l):
        def f():
            while len(app.pila) > 1 and app.pila[-1] is not p:
                app.pila.pop()
            app.teclas.clear()
            p.gps_a_lugar(l)
        return f
    ideas = p.ideas_ahora()
    ops = [Opcion(tr("{idea}: {lugar}, {metros}").format(idea=i["texto"], lugar=l.nombre, metros=__import__("juego.mundo", fromlist=["x"]).metros(d)), ir(l),
                  ayuda=tr("Intro marca el sitio en el GPS y vuelves al juego.")) for i, l, d in ideas]
    if not ops:
        ops = [Opcion(AJ.frase("frases_sin_ideas"), ayuda=tr("Las ideas cambian con la hora, el sitio, tu dinero, tu salud y lo que llevas."))]
    app.abrir(Menu(app, tr("Ideas para ahora"), ops, intro=tr("Cosas abiertas y cerca que encajan contigo ahora")))
