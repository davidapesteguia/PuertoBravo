"""La gestión de stock de tus negocios: la política de reposición de cada local, la caja común y lo que paga el encargado.

Cada negocio con mostrador puede tener su política, en el móvil, Gestión de stock de tus negocios: cuándo pedir (al quedar
tantas unidades en una sección), hasta cuánto (nunca más de lo que cabe), lo más que puede gastar el encargado en un día y
la reserva que el negocio se queda en su caja antes de pagarte lo del día. Con la política activa y alguien que atienda, el
encargado repone solo, hora a hora:

- si hay almacén en la localidad (almacenes_locales.py), del almacén, pagando solo el flete; lo que el almacén no tiene no se
  pide al proveedor: se avisa, y se llena el almacén cuando tú digas;
- si no, al proveedor, con el repartidor de siempre (clientela.py) o al momento, como digan las opciones.

Paga con la caja del negocio (j.cajas: la misma de «Vas tú a recogerlo», donde se queda la reserva) y, si no llega, con la
caja común de los negocios, que llenas y vacías tú desde el banco o el efectivo. Nunca con tu banco ni con lo que llevas
encima. Un local sin política activa sigue con lo de siempre: la opción «Cuando se acaba el género», las llamadas de la
plantilla y el pedido por teléfono al encargado (llamar_encargado.py), que pagas tú o la caja del local.

Aquí también la limpieza automática (el encargado limpia al cierre si la limpieza baja del umbral que pongas, con el mismo
dinero y el mismo tope; negocios_vivos.py la llama) y, a medianoche, la caja de un negocio que ya no es tuyo vuelve a ti.

Subsistema p.sis.almacenes; lo que guarda, en j.almacenes (estado_almacenes.py). Los números, en almacenes.json. Con la
opción «Gestión de stock y almacenes» en no, o en un servidor, nada de esto: todo como antes.
"""
from . import almacenes_locales as alm, locales
from .formato import euros
from .i18n import tr
from .logistica_locales import Politica, dividir_ingreso, faltan_para_pedir
from .subsistemas import Subsistema, registrar

MOTIVOS = {}


def _motivos():
    """Lo que se dice de cada motivo por el que no se pudo hacer algo."""
    if not MOTIVOS:
        MOTIVOS.update({
            "limpieza_tope": tr("limpieza aplazada: el género va primero y no queda tope diario"),
            "limpieza_caja": tr("limpieza aplazada: no alcanzan la caja del local y la caja común"),
            "limpieza_encargado": tr("limpieza aplazada: no hay quien la haga"),
            "limpieza_coste": tr("limpieza aplazada: precio no válido"),
            "almacen": tr("el almacén de la localidad no tiene ese género: llénalo"),
            "almacen_parcial": tr("se envió solo lo que tenía el almacén: llénalo"),
            "excepcion_almacen": tr("con almacén en la localidad, el género sale de allí: no hay pedidos excepcionales al proveedor"),
            "caja": tr("no alcanzan la caja del local y la caja común"), "tope": tr("se alcanzó el tope diario"),
            "plantilla": tr("no hay quien atienda"), "coste": tr("precio no válido"),
            "politica": tr("activa primero la política de ese local"), "en_camino": tr("ya hay un reparto en camino"),
            "lleno": tr("no hace falta más género"), "genero": tr("el local no vende ese género"),
            "cambio": tr("cambió el pedido, revísalo de nuevo")})
    return MOTIVOS


def motivo_txt(motivo):
    return _motivos().get(motivo, "") if motivo else ""


# ---------------------------------------------------------------------- las políticas
def politica_serie():
    """La política con la que empieza un local: los números de los datos, sin activar."""
    tope = alm.tope_seccion()
    return {"activa": False, "minimo": min(alm.AJ.entero("minimo_serie"), tope - 1), "objetivo": tope,
            "tope_diario": alm.AJ.entero("tope_diario_serie"), "reserva": alm.AJ.entero("reserva_serie")}


def politica(p, lid):
    """La política activa del local, con el objetivo recortado a lo que cabe en la sección; None sin política activa."""
    datos = alm.politica_de(p, lid)
    if not datos.get("activa"):
        return None
    tope = alm.tope_seccion()
    try:
        objetivo = max(1, min(int(datos["objetivo"]), tope))
        return Politica(max(0, min(int(datos["minimo"]), objetivo - 1)), objetivo, int(datos["tope_diario"]), int(datos["reserva"]))
    except (TypeError, ValueError, KeyError):
        return None


def gestionado(p, lid):
    """¿Repone este local su política, y no la opción «Cuando se acaba el género»? Solo con la política activa."""
    return alm.activo(p) and politica(p, lid) is not None


def guardar_politica(p, ids, datos, tocado_activa=True):
    """Guarda la política en esos locales. En varios a la vez, «activa» solo cambia si se ha tocado. Devuelve cuántos."""
    tope = alm.tope_seccion()
    if not 0 <= int(datos["minimo"]) < int(datos["objetivo"]) <= tope or min(int(datos["tope_diario"]), int(datos["reserva"])) < 0:
        return 0
    vigentes = {l.id for l, _ in p.sis.clientela.negocios()}
    st = p.j.almacenes
    n = 0
    for lid in ids:
        if lid not in vigentes:
            continue
        nuevo = {k: (bool(datos[k]) if k == "activa" else int(datos[k])) for k in ("activa", "minimo", "objetivo", "tope_diario", "reserva")}
        if not tocado_activa and lid in st.politicas:
            nuevo["activa"] = bool(st.politicas[lid].get("activa"))
        st.politicas[lid] = nuevo
        st.incidencias.pop(lid, None)
        n += 1
    return n


def reservar(p, lid, ganancia):
    """A medianoche: lo que el negocio se queda en su caja antes de pagarte, hasta su reserva. Devuelve lo que te llega."""
    plan = politica(p, lid) if alm.activo(p) else None
    if not plan:
        return ganancia
    retenido, pagar = dividir_ingreso(ganancia, alm.caja_local(p, lid), plan.reserva)
    if retenido:
        p.j.cajas[lid] = alm.caja_local(p, lid) + retenido
    return pagar


# ---------------------------------------------------------------------- reponer
def _plan(p, local, estado, sid, ahora, manual=False):
    """Lo que haría el encargado con esa sección: {"n", "coste", "motivo", "via", "vehiculo"}."""
    no = {"n": 0, "coste": 0, "motivo": "", "via": "", "vehiculo": None}
    plan = politica(p, local.id)
    if not alm.activo(p) or not plan:
        return {**no, "motivo": "politica"}
    if not manual and not p.sis.clientela.atendido(local):
        return {**no, "motivo": "plantilla"}
    if alm.con_llenado(p, local, sid):
        return {**no, "motivo": "en_camino"}
    arts = next((a for s, a in alm.secciones(p, local, estado) if s["id"] == sid), [])
    if not arts:
        return {**no, "motivo": "genero"}
    n = int((estado.get("genero") or {}).get(sid, 0))
    estimado = alm.previsto(p, local, sid, n)
    cantidad = max(0, plan.objetivo - estimado) if manual else faltan_para_pedir(n, estimado, plan)
    cantidad = min(cantidad, alm.hueco(p, local, estado, sid))
    if not cantidad:
        return no
    dia = ahora // 1440
    deposito = p.j.almacenes.almacenes.get(local.mapa)
    if deposito is not None:
        n_dep = min(cantidad, int(deposito["stock"].get(sid, 0)))
        oferta = alm.cotizar(p, local, estado, sid, n_dep) if n_dep else None
        if not oferta:
            return {**no, "n": cantidad, "motivo": "almacen"}
        flete, veh = oferta
        return {"n": n_dep, "coste": flete, "motivo": alm.puede_pagar(p, local.id, flete, dia), "via": "almacen", "vehiculo": veh,
                "falta": cantidad - n_dep}
    coste = locales.coste_unidades(p, local, sid, cantidad)
    return {"n": cantidad, "coste": coste, "motivo": alm.puede_pagar(p, local.id, coste, dia), "via": "proveedor", "vehiculo": None}


def cotizar(p, local, estado, sid, ahora, manual=False):
    """(unidades, euros, motivo por el que no se puede, o "")."""
    x = _plan(p, local, estado, sid, ahora, manual)
    return x["n"], x["coste"], x["motivo"]


def _ejecutar(p, local, estado, sid, ahora, x):
    dia = ahora // 1440
    if x["via"] == "almacen":
        if not alm.despachar(p, local, sid, x["n"], x["coste"], x["vehiculo"], ahora + alm.AJ.entero("reparto_minutos")):
            return "cambio"
        return "almacen_parcial" if x.get("falta") else ""
    alm.cobrar(p, local.id, x["coste"], dia)
    if p.sis.clientela.con_repartidor():
        p.sis.clientela.encargar_unidades(local, sid, x["n"], callado=True, ahora=ahora)
    else:
        genero = estado.setdefault("genero", {})
        genero[sid] = int(genero.get(sid, 0)) + x["n"]
    return ""


def pedir(p, local, estado, sid, ahora, oferta, manual=False):
    """Hace el pedido cotizado si nada ha cambiado. "" si se ha hecho; si no, el motivo."""
    x = _plan(p, local, estado, sid, ahora, manual)
    if (x["n"], x["coste"], x["motivo"]) != tuple(oferta):
        return "cambio"
    if not x["n"] or x["motivo"]:
        return x["motivo"] or "lleno"
    return _ejecutar(p, local, estado, sid, ahora, x)


def cotizar_excepcion(p, local, estado, sid, ahora):
    """Un pedido al proveedor por encima del tope diario, solo esta vez: (oferta, "") u (None, motivo)."""
    if local.mapa in p.j.almacenes.almacenes:
        return None, "excepcion_almacen"
    x = _plan(p, local, estado, sid, ahora, manual=True)
    if not x["n"] or x["motivo"] != "tope":
        return None, x["motivo"] or "lleno"
    if alm.puede_pagar(p, local.id, x["coste"], ahora // 1440, con_tope=False):
        return None, "caja"
    exceso = alm.gastado_hoy(p, local.id, ahora // 1440) + x["coste"] - politica(p, local.id).tope_diario
    return (x["n"], x["coste"], *alm.reparto_pago(p, local.id, x["coste"]), exceso), ""


def pedir_excepcion(p, local, estado, sid, ahora, oferta):
    actual, motivo = cotizar_excepcion(p, local, estado, sid, ahora)
    if actual is None or actual != oferta:
        return motivo or "cambio"
    x = _plan(p, local, estado, sid, ahora, manual=True)
    return _ejecutar(p, local, estado, sid, ahora, x)


def revisar(p, local, estado, ahora):
    """Cada hora, en cada local con política activa: pide lo que falte, una vez por sección, y apunta lo que no se pudo."""
    st = p.j.almacenes
    st.incidencias.pop(local.id, None)
    if not gestionado(p, local.id):
        return
    if not p.sis.clientela.atendido(local):
        st.incidencias[local.id] = "plantilla"
        return
    for s, _ in alm.secciones(p, local, estado):
        oferta = cotizar(p, local, estado, s["id"], ahora)
        if not oferta[0]:
            continue
        problema = pedir(p, local, estado, s["id"], ahora, oferta)
        if problema:
            st.incidencias[local.id] = problema


# ---------------------------------------------------------------------- la caja común
def aportar(p, origen, cantidad):
    """Pasar dinero tuyo (del banco o del efectivo) a la caja común. Solo lo haces tú."""
    if not alm.activo(p) or origen not in ("banco", "dinero") or cantidad <= 0 or getattr(p.j, origen) < cantidad:
        return False
    setattr(p.j, origen, getattr(p.j, origen) - cantidad)
    p.j.almacenes.caja += cantidad
    return True


def retirar(p, destino, cantidad):
    """Sacar dinero de la caja común a tu banco o a tu efectivo."""
    st = p.j.almacenes
    if not alm.activo(p) or destino not in ("banco", "dinero") or not 0 < cantidad <= st.caja:
        return False
    st.caja -= cantidad
    setattr(p.j, destino, getattr(p.j, destino) + cantidad)
    return True


def traspasar_caja(p, lid):
    """La caja de un negocio, entera, a la caja común. Devuelve lo traspasado."""
    n = alm.caja_local(p, lid)
    if not alm.activo(p) or n <= 0:
        return 0
    p.j.cajas[lid] = 0
    p.j.almacenes.caja += n
    return n


def mios(p):
    """Los negocios que son tuyos ahora, con o sin mostrador: comprados y locales que llevas tú."""
    out = set(p.j.propiedades)
    out.update(k for k, e in (p.j.locales or {}).items() if isinstance(e, dict) and e.get("modo") in ("propio", "comprado"))
    return out


# ---------------------------------------------------------------------- la limpieza automática
def limpieza_activa(p):
    return alm.activo(p) and bool(alm.cfg(p, "limpieza_automatica", True)) and p.sis.negocios_vivos.activo()


def poner_limpieza(p, lid, umbral):
    st = p.j.almacenes
    if umbral:
        st.limpieza_umbral[lid] = int(umbral)
    else:
        st.limpieza_umbral.pop(lid, None)
    st.limpieza_avisos.pop(lid, None)


def limpiado(p, lid, dia):
    """Se ha limpiado a fondo ese día (en persona o por teléfono): el encargado no lo vuelve a hacer al cierre."""
    p.j.almacenes.limpieza_ultima[lid] = int(dia)
    p.j.almacenes.limpieza_avisos.pop(lid, None)


def limpiar_al_cierre(p, local, limpieza, dia, coste):
    """Al cierre del día: si la limpieza está por debajo del umbral del local, el encargado limpia y paga. True si ha limpiado."""
    st = p.j.almacenes
    umbral = int(st.limpieza_umbral.get(local.id, 0))
    ultima = st.limpieza_ultima.get(local.id)
    if not limpieza_activa(p) or not 0 < umbral <= 100 or limpieza >= umbral or (ultima is not None and int(dia) <= int(ultima)):
        st.limpieza_avisos.pop(local.id, None)
        return False
    if not p.sis.clientela.atendido(local):
        st.limpieza_avisos[local.id] = "limpieza_encargado"
        return False
    motivo = alm.puede_pagar(p, local.id, coste, dia)
    if motivo:
        st.limpieza_avisos[local.id] = "limpieza_" + motivo
        return False
    alm.cobrar(p, local.id, coste, dia)
    limpiado(p, local.id, dia)
    return True


# ---------------------------------------------------------------------- el subsistema
@registrar
class Almacenes(Subsistema):
    """p.sis.almacenes: lo que los demás preguntan a la gestión de stock, sin tocar su estado."""
    nombre = "almacenes"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def activo(self):
        return alm.activo(self.p)

    def gestionado(self, lid):
        return gestionado(self.p, lid)

    def revisar(self, l, e, ahora):
        revisar(self.p, l, e, ahora)

    def reservar(self, lid, ganancia):
        return reservar(self.p, lid, ganancia)

    def devolver(self, reparto, sobra):
        """Lo de un reparto del almacén que no cabe en los estantes, o que va a un local que ya no es tuyo, vuelve al almacén."""
        return alm.recibir(self.p, reparto, sobra)

    def limpiado(self, lid, dia):
        limpiado(self.p, lid, dia)

    def limpiar_al_cierre(self, l, limpieza, dia, coste):
        return limpiar_al_cierre(self.p, l, limpieza, dia, coste)

    def cobrar_fletes(self):
        """A medianoche (extras3.repartir_ingresos_negocios): lo que tu mensajería ha cobrado de fletes (desde tus almacenes y el
        género que encargas, clientela.reparto_propio), una sola vez, por negocio."""
        p, st = self.p, self.j.almacenes
        fletes = {lid: int(n) for lid, n in st.fletes.items() if lid in p.j.propiedades and int(n) > 0}
        st.fletes.clear()
        for lid, n in fletes.items():
            l = p.lugares.get(lid)
            p.decir(tr("{mensajeria} factura {euros} por los repartos que ha hecho para tus negocios: va con lo que dan.").format(
                mensajeria=l.nombre if l is not None else lid, euros=euros(n)))
        return fletes

    def _al_dia(self, dia):
        p, st = self.p, self.j.almacenes
        if not self.activo():
            return
        tuyos = mios(p)
        for lid in [k for k in st.politicas if k not in tuyos]:
            for d in (st.politicas, st.gastos, st.incidencias, st.limpieza_umbral, st.limpieza_ultima, st.limpieza_avisos):
                d.pop(lid, None)
        for lid in [k for k, n in (p.j.cajas or {}).items() if k not in tuyos and int(n or 0) > 0]:
            n = int(p.j.cajas.pop(lid))                          # la caja de un negocio vendido o perdido no se queda atrapada
            p.j.banco += n
            l = p.lugares.get(lid)
            p.son("dinero", cat="interfaz", vol=0.6)
            p.decir(tr("Lo que quedaba en la caja de {local}, que ya no es tuyo, pasa a tu cuenta del banco: {euros}.").format(
                local=l.nombre if l is not None else lid, euros=euros(n)))
        alm.avisar_minimos(p)


def opciones(si_no, D):
    """Las opciones de la gestión de stock, en Opciones, Vida, reputación y consecuencias (menus_opciones.py)."""
    madre = D("clientela_negocios", "gestion_stock", cuando=lambda c: c["clientela_negocios"] != "no" and c["gestion_stock"])
    return [
        si_no("gestion_stock", tr("Gestión de stock y almacenes de tus negocios"),
              tr("Con sí, que es lo de serie, en el móvil tienes Gestión de stock de tus negocios: cada local con mostrador puede tener su política de reposición "
                 "(cuándo pedir, hasta cuánto, lo más que gasta el encargado en un día y la reserva que se queda en su caja), una caja común para todos "
                 "y un almacén en cada localidad, con su género, sus mínimos de aviso y tus furgonetas para repartir. El encargado paga con la caja del local "
                 "y la caja común, nunca con tu dinero. Mientras no actives la política de un local, todo sigue como antes. Con no, nada de esto: lo que haya "
                 "en la caja común y en los almacenes se queda guardado para cuando vuelvas a ponerlo en sí. Solo sin conexión y con la clientela de tus negocios."),
              depende=D("clientela_negocios", cuando=lambda c: c["clientela_negocios"] != "no")),
        si_no("mensajeria_propia", tr("Tu mensajería hace los repartos de tus almacenes"),
              tr("Con sí, que es lo de serie, si tienes una empresa de mensajería en una localidad con almacén, ella lleva el género a tus locales cuando no va "
                 "una furgoneta tuya: el flete se paga una vez, de la caja del local o de la caja común, y a medianoche entra como lo que da tu mensajería, "
                 "con sus impuestos. Con no, lo lleva un reparto contratado y el flete se va."), depende=madre),
        si_no("limpieza_automatica", tr("Limpieza automática de tus negocios"),
              tr("Con sí, que es lo de serie, en la gestión de stock de cada local puedes poner por debajo de cuánta limpieza la hace el encargado al cierre, "
                 "pagada como el género: de la caja del local y de la caja común, dentro del tope diario, y después del género. Si ese día ya se limpió, en "
                 "persona o por teléfono, no se repite. Con no, solo se limpia cuando lo haces o lo mandas tú. Va con las reseñas y la limpieza de tus negocios."),
              depende=D("clientela_negocios", "gestion_stock", "negocios_vivos",
                        cuando=lambda c: c["clientela_negocios"] != "no" and c["gestion_stock"] and c["negocios_vivos"])),
        si_no("produccion_legal", tr("Producción de tus plantas"),
              tr("Con sí, que es lo de serie, las plantas tuyas que producen (una embotelladora, una cooperativa...) fabrican cada noche género para tus "
                 "tiendas de la misma localidad: va a sus estantes y lo que no cabe, al almacén. Se paga la materia prima, más barata que comprarlo hecho, "
                 "con la caja de la planta y la caja común; lo que no cabe o no se puede pagar no se produce. Con no, no producen: dan lo de siempre."),
              depende=madre),
    ]
