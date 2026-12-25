"""Los almacenes de tus negocios, uno por localidad, y lo común de la gestión de stock: las cajas con las que paga el
encargado, lo que cabe en cada sección del mostrador y el reparto desde el almacén.

- Lo que cabe en una sección es siempre el tope de género de los datos (dependiente, genero_tope): nunca se pide ni se
  manda más de lo que entra, contando lo que ya viene de camino. Lo que vuelve de un reparto y no cabe, vuelve al almacén.
- Se paga primero con la caja del propio negocio (j.cajas, la misma de «Vas tú a recogerlo») y, si no llega, con la caja
  común de los negocios (j.almacenes.caja). Nunca con tu banco ni con lo que llevas encima. Si el local tiene política
  (gestion_locales.py), su tope diario de gasto vale para todo lo que paga el encargado.
- El almacén guarda género pagado con la caja común; se manda a un local de su localidad pagando solo el flete. Con un
  vehículo de carga tuyo asignado, el flete es más barato; con una mensajería tuya en la localidad (y la opción «Tu
  mensajería hace los repartos»), el flete se cobra una vez y entra a medianoche como ingreso de tu mensajería. A veces
  lleva también el género que encargas para un negocio (clientela.reparto_propio).
- El género del almacén se puede vender (a una parte de lo que costó) o mandar a tus locales: nada se queda atrapado.

Los números, en almacenes.json (ajuste_almacenes) y en el editor de mods. Solo sin conexión.
"""
from . import constructor, dependiente, locales
from .ajustes import Ajustes
from .i18n import tr
from .logistica_locales import coste_pedido, extraer, motivo_no_pedir, puede_almacenar, stock_previsto

AJ = Ajustes("ajuste_almacenes", {
    "porte": 20, "rebaja_propia": 25, "reparto_minutos": 60, "contratado_minutos": 25,
    "capacidad_tope": 1000, "capacidad_serie": 100,
    "minimo_serie": 2, "tope_diario_serie": 400, "reserva_serie": 150,
    "venta_pct": 50, "cercano_margen": 2, "ruta_salida": 15, "ruta_parada": 3, "ruta_metros": 150,
}, cero=("rebaja_propia", "minimo_serie", "reserva_serie", "cercano_margen", "ruta_parada"))


def cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


def activo(p):
    """¿Hay gestión de stock en esta partida? Con la opción, sin conexión y con la clientela de tus negocios en marcha."""
    return not p.en_servidor and bool(cfg(p, "gestion_stock", True)) and p.sis.clientela.activa()


def minuto(p):
    return int(p.dia) * 1440 + int(p.reloj % 1440)


# ---------------------------------------------------------------------- las secciones del mostrador
def tope_seccion():
    """Lo que cabe en cada sección de un mostrador: lo mismo que llena «Encargar género»."""
    return max(1, dependiente.AJ.entero("genero_tope"))


def secciones(p, local, estado):
    """Las secciones que vende el local, con sus artículos: [(sección, artículos)]."""
    return [(s, arts) for s, arts in locales.secciones_genero(p, local, estado) if arts]


def nombre_seccion(p, local, estado, sid):
    return next((s["nombre"] for s, _ in secciones(p, local, estado) if s["id"] == sid), "")


def previsto(p, local, sid, n):
    """Lo que habrá en la sección cuando llegue lo que viene de camino."""
    repartos = p.sis.clientela.en_camino(local)
    return stock_previsto(n, [(r.get("llenar") or {}).get(sid, 0) for r in repartos], [(r.get("sumar") or {}).get(sid, 0) for r in repartos])


def hueco(p, local, estado, sid):
    """Las unidades que caben aún en la sección, contando lo que viene de camino."""
    return max(0, tope_seccion() - previsto(p, local, sid, int((estado.get("genero") or {}).get(sid, 0))))


def con_llenado(p, local, sid):
    """¿Viene de camino un pedido de los de llenar estantes (el de siempre) con esa sección? Entonces no se suma otro."""
    return any((r.get("llenar") or {}).get(sid) for r in p.sis.clientela.en_camino(local))


# ---------------------------------------------------------------------- las cajas
def politica_de(p, lid):
    return p.j.almacenes.politicas.get(lid) or {}


def gastado_hoy(p, lid, dia):
    d = p.j.almacenes.gastos.get(lid) or (-1, 0)
    return int(d[1]) if int(d[0]) == int(dia) else 0


def caja_local(p, lid):
    return int((p.j.cajas or {}).get(lid, 0) or 0)


def puede_pagar(p, lid, coste, dia, con_tope=True):
    """"" si el encargado puede pagar eso hoy; si no, el motivo: «tope», «caja» o «coste»."""
    datos = politica_de(p, lid)
    tope = int(datos["tope_diario"]) if con_tope and datos.get("activa") and "tope_diario" in datos else 10 ** 9
    return motivo_no_pedir(coste, caja_local(p, lid) + int(p.j.almacenes.caja), gastado_hoy(p, lid, dia), tope)


def reparto_pago(p, lid, coste):
    """(de la caja del negocio, de la caja común) para pagar eso ahora."""
    de_local = min(caja_local(p, lid), max(0, coste))
    return de_local, max(0, coste) - de_local


def cobrar(p, lid, coste, dia):
    """Cobra con la caja del negocio y lo que falte con la caja común, y lo apunta en el gasto del día. (de_local, de_comun)."""
    de_local, de_comun = reparto_pago(p, lid, coste)
    if de_local:
        p.j.cajas[lid] = caja_local(p, lid) - de_local
    p.j.almacenes.caja = int(p.j.almacenes.caja) - de_comun
    p.j.almacenes.gastos[lid] = [int(dia), gastado_hoy(p, lid, dia) + max(0, coste)]
    return de_local, de_comun


# ---------------------------------------------------------------------- los almacenes
def locales_en(p, mid):
    return [(l, e) for l, e in p.sis.clientela.negocios() if l.mapa == mid]


def localidades(p):
    """Las localidades con negocios tuyos con mostrador o con almacén, ordenadas."""
    return sorted({l.mapa for l, _ in p.sis.clientela.negocios()} | set(p.j.almacenes.almacenes))


def nombre_localidad(p, mid):
    m = (getattr(p, "mapas", None) or {}).get(mid)
    return m.nombre if m is not None else mid


def salidas_en_camino(p, mid):
    """Lo que ha salido del almacén y aún va de camino: {sección: unidades}."""
    out = {}
    for r in p.sis.clientela.repartos():
        if r.get("origen") == mid:
            for sid, n in (r.get("sumar") or {}).items():
                out[sid] = out.get(sid, 0) + int(n)
    return out


def ocupado(p, mid):
    d = p.j.almacenes.almacenes.get(mid) or {}
    return sum(int(n) for n in (d.get("stock") or {}).values()) + sum(salidas_en_camino(p, mid).values())


def libre(p, mid):
    d = p.j.almacenes.almacenes.get(mid)
    return max(0, int(d["capacidad"]) - ocupado(p, mid)) if d else 0


def configurar(p, mid, capacidad):
    """Abre el almacén de la localidad o le cambia la capacidad. No puede quedar por debajo de lo que tiene dentro."""
    alm = p.j.almacenes.almacenes
    anterior = alm.get(mid) or {}
    if not (locales_en(p, mid) or anterior) or not max(1, ocupado(p, mid)) <= capacidad <= AJ.entero("capacidad_tope"):
        return False
    alm[mid] = {**anterior, "capacidad": int(capacidad), "stock": dict(anterior.get("stock") or {})}
    return True


def cerrar(p, mid):
    """Cierra un almacén vacío y sin nada de camino."""
    if mid not in p.j.almacenes.almacenes or ocupado(p, mid):
        return False
    p.j.almacenes.almacenes.pop(mid, None)
    p.j.almacenes.vehiculos.pop(mid, None)
    return True


def catalogo(p, mid):
    """Lo que se puede guardar en el almacén: lo que venden tus locales de la localidad. {sección: (nombre, precio por unidad)}."""
    out = {}
    for l, e in locales_en(p, mid):
        for s, arts in secciones(p, l, e):
            precio = locales.coste_unidad(arts, locales.pct_genero(p, l, s))
            if s["id"] not in out or precio < out[s["id"]][1]:
                out[s["id"]] = (s["nombre"], precio)
    return out


def nombre_en(p, mid, sid):
    return catalogo(p, mid).get(sid, (tr("género sin tienda que lo venda"),))[0]


def _sin_aviso(d, sid):
    if int((d.get("stock") or {}).get(sid, 0)) >= int((d.get("minimos") or {}).get(sid, 0)):
        d.setdefault("avisados", {}).pop(sid, None)


def guardar(p, mid, sid, n):
    """Mete n unidades en el almacén, sin pasar de su capacidad. Devuelve las que han entrado."""
    d = p.j.almacenes.almacenes.get(mid)
    n = min(int(n), libre(p, mid))
    if not d or n <= 0:
        return 0
    d["stock"][sid] = int(d["stock"].get(sid, 0)) + n
    _sin_aviso(d, sid)
    return n


def coste_compra(p, mid, sid, n):
    gen = catalogo(p, mid).get(sid)
    return coste_pedido(n, gen[1], 0)[0] if gen else None


def comprar(p, mid, sid, n, coste_aceptado):
    """Compra género para el almacén con la caja común. "" si se ha hecho; si no, la frase de por qué no."""
    d = p.j.almacenes.almacenes.get(mid)
    if not d or not puede_almacenar(d["stock"], salidas_en_camino(p, mid), d["capacidad"], n):
        return tr("No queda espacio para ese género en el almacén.")
    coste = coste_compra(p, mid, sid, n)
    if coste is None or coste != coste_aceptado:
        return tr("Cambió el precio. Revisa el pedido de nuevo.")
    if p.j.almacenes.caja < coste:
        return tr("No alcanza la caja común.")
    p.j.almacenes.caja -= coste
    guardar(p, mid, sid, n)
    return ""


def precio_venta(p, mid, sid, n):
    """Lo que te pagan por n unidades del almacén: una parte de lo que cuestan (venta_pct de los datos)."""
    gen = catalogo(p, mid).get(sid)
    unidad = gen[1] if gen else 0
    return int(round(max(0, n) * unidad * AJ("venta_pct") / 100.0))


def vender(p, mid, sid, n, importe_aceptado):
    """Vende género del almacén; el dinero va a la caja común. "" si se ha hecho; si no, la frase de por qué no."""
    d = p.j.almacenes.almacenes.get(mid)
    importe = precio_venta(p, mid, sid, n)
    if not d or importe != importe_aceptado:
        return tr("Cambió el género o su precio. Revisa la venta de nuevo.")
    if not extraer(d["stock"], sid, n):
        return tr("No queda tanto de ese género en el almacén.")
    p.j.almacenes.caja += importe
    return ""


def cotizar_llenado(p, mids=None):
    """Llenar los almacenes: reparte el espacio libre entre las secciones, la que menos tiene primero. (saldo, filas)."""
    st = p.j.almacenes
    filas = []
    if not activo(p):
        return int(st.caja), filas
    for mid in sorted(st.almacenes if mids is None else set(mids) & st.almacenes.keys()):
        d = st.almacenes[mid]
        secs = catalogo(p, mid)
        transito = salidas_en_camino(p, mid)
        niveles = {sid: int(d["stock"].get(sid, 0)) + int(transito.get(sid, 0)) for sid in secs}
        cantidades = {}
        for _ in range(libre(p, mid) if niveles else 0):
            sid = min(niveles, key=lambda k: (niveles[k], k))
            niveles[sid] += 1
            cantidades[sid] = cantidades.get(sid, 0) + 1
        cargos = [(sid, secs[sid][0], n, coste_pedido(n, secs[sid][1], 0)[0]) for sid, n in sorted(cantidades.items())]
        filas.append((mid, cargos, dict(d["stock"]), transito, d["capacidad"]))
    return int(st.caja), filas


def comprar_llenado(p, mids, oferta):
    if cotizar_llenado(p, mids) != oferta:
        return tr("Cambió el saldo, el catálogo o el espacio. Vuelve a cotizar. No se compró nada.")
    saldo, filas = oferta
    coste = sum(cargo for _, linea, *_ in filas for _, _, _, cargo in linea)
    if coste > saldo:
        return tr("No alcanza la caja común. No se compró nada.")
    if not any(linea for _, linea, *_ in filas):
        return tr("No hay espacio libre ni secciones para abastecer.")
    for mid, linea, *_ in filas:
        for sid, _, n, _ in linea:
            guardar(p, mid, sid, n)
    p.j.almacenes.caja = saldo - coste
    return ""


def bajo_minimo(p):
    """Las secciones de los almacenes que han bajado de su mínimo de aviso y aún no se han dicho: [(localidad, sección, n, mínimo)].
    Las apunta como dichas; las que vuelven a estar por encima se olvidan para avisar otra vez."""
    out = []
    for mid, d in p.j.almacenes.almacenes.items():
        avisados = d.setdefault("avisados", {})
        for sid, minimo in (d.get("minimos") or {}).items():
            n = int(d["stock"].get(sid, 0))
            if n >= int(minimo):
                avisados.pop(sid, None)
            elif not avisados.get(sid):
                avisados[sid] = True
                out.append((mid, sid, n, int(minimo)))
    return out


def avisar_minimos(p):
    """Dice, con su sonido, cada sección de un almacén que ha bajado de su mínimo. No compra nada."""
    for mid, sid, n, minimo in bajo_minimo(p):
        p.son("notificacion", cat="interfaz", vol=0.6)
        p.decir(tr("Almacén de {localidad}: quedan {n} unidades de {seccion}, por debajo del mínimo de {minimo}. No se ha comprado nada.").format(
            localidad=nombre_localidad(p, mid), n=n, seccion=nombre_en(p, mid, sid), minimo=minimo))


# ---------------------------------------------------------------------- los vehículos y la mensajería
def vehiculos(p, mid):
    """Tus pickups y furgonetas de esa localidad que pueden repartir: (número, nombre, carga)."""
    capacidades = {x["id"]: int(float(x.get("carga", 0))) for x in constructor.CARGA if x["id"] in ("pickup", "furgoneta")}
    if p.mundo.id == mid:
        for v in p.mis_vivos():
            n = capacidades.get(v.modelo["id"], 0)
            if n > 0 and getattr(v, "mio_n", 0) > 0 and v is not p.j.veh and not v.ocupado and v.ardiendo < 0:
                yield v.mio_n, v.nombre, n
    for v in p.mis_lejos:
        n = capacidades.get(v.get("modelo"), 0)
        numero = int(v.get("n", 0))
        if v.get("mapa") == mid and n > 0 and numero > 0 and not v.get("ardiendo") and v.get("salud", 1) > 0:
            yield numero, v.get("nombre", v["modelo"]), n


def asignados(p, mid):
    guardado = p.j.almacenes.vehiculos.get(mid, [])
    return [guardado] if isinstance(guardado, int) else list(guardado)


def en_reparto(p):
    return {r.get("vehiculo") for r in p.sis.clientela.repartos() if r.get("vehiculo") is not None}


def asignar(p, mid, numero):
    st = p.j.almacenes
    if mid not in st.almacenes or not any(k == numero for k, _, _ in vehiculos(p, mid)):
        return False
    if any(m != mid and numero in asignados(p, m) for m in st.vehiculos):
        return False
    st.vehiculos[mid] = list(dict.fromkeys([*asignados(p, mid), numero]))
    return True


def quitar(p, mid, numero):
    if numero in en_reparto(p):
        return False
    p.j.almacenes.vehiculos[mid] = [n for n in asignados(p, mid) if n != numero]
    return True


def mensajeria_propia(p, mid):
    """Tu empresa de mensajería en esa localidad, si la tienes y la opción la deja repartir: un negocio tuyo con vehículo de paquetería."""
    if not cfg(p, "mensajeria_propia", True):
        return None
    mapa = (getattr(p, "mapas", None) or {}).get(mid)
    for l in (getattr(mapa, "lugares", None) or {}).values():
        if l.tipo == "negocio" and l.id in p.j.propiedades:
            modelo = p.modelos.get(l.get("vehiculo") or "")
            if modelo and modelo.get("trabajo") == "paqueteria":
                return l
    return None


def nombre_reparto(p, mid, vehiculo):
    """Quién trae el género del almacén: tu vehículo, tu mensajería si la tienes, o un reparto contratado."""
    if vehiculo is not None:
        return tr("Tu reparto")
    l = mensajeria_propia(p, mid)
    return l.nombre if l is not None else tr("Reparto contratado")


def anotar_flete(p, mid, porte, vehiculo):
    """Con mensajería tuya, el flete de un reparto contratado se apunta una vez a su nombre: entra a medianoche con lo que dan tus negocios."""
    l = mensajeria_propia(p, mid) if vehiculo is None and porte > 0 else None
    if l is not None:
        p.j.almacenes.fletes[l.id] = int(p.j.almacenes.fletes.get(l.id, 0)) + int(porte)


def flete(vehiculo):
    return coste_pedido(1, 0, AJ.entero("porte"), min(100, AJ.entero("rebaja_propia")) if vehiculo is not None else 0)[1]


# ---------------------------------------------------------------------- mandar del almacén a un local
def cotizar(p, local, estado, sid, n):
    """Lo que cuesta mandar n unidades del almacén al local: (flete, vehículo o None), o None si no se puede."""
    d = p.j.almacenes.almacenes.get(local.mapa)
    if not d or not 0 < n <= int(d["stock"].get(sid, 0)) or con_llenado(p, local, sid):
        return None
    if not any(s["id"] == sid for s, _ in secciones(p, local, estado)) or n > hueco(p, local, estado, sid):
        return None
    ocupados = en_reparto(p)
    aptos = [(capacidad, k) for k, _, capacidad in vehiculos(p, local.mapa) if k in asignados(p, local.mapa) and k not in ocupados and capacidad >= n]
    interno = min(aptos)[1] if aptos else None
    return flete(interno), interno


def cotizar_envio(p, local, estado, sid, n):
    """La oferta para confirmar un envío: (flete, vehículo, de la caja del local, de la caja común, día), o None."""
    if not activo(p):
        return None
    oferta = cotizar(p, local, estado, sid, n)
    if oferta is None:
        return None
    precio, veh = oferta
    if puede_pagar(p, local.id, precio, p.dia):
        return None
    return (precio, veh, *reparto_pago(p, local.id, precio), p.dia)


def despachar(p, local, sid, n, precio, veh, llega):
    """Saca n unidades del almacén, las pone de camino al local y cobra el flete una vez."""
    if not extraer(p.j.almacenes.almacenes[local.mapa]["stock"], sid, n):
        return False
    p.sis.clientela.reparto_almacen(local, {sid: n}, llega, nombre_reparto(p, local.mapa, veh), veh, local.mapa)
    cobrar(p, local.id, precio, p.dia)
    anotar_flete(p, local.mapa, precio, veh)
    return True


def enviar(p, lid, sid, n, oferta):
    local, estado = next(((l, e) for l, e in p.sis.clientela.negocios() if l.id == lid), (None, None))
    actual = cotizar_envio(p, local, estado, sid, n) if local else None
    if actual is None or actual != oferta:
        return tr("Cambió el stock, el espacio o el vehículo. Revisa el traslado de nuevo.")
    if not despachar(p, local, sid, n, actual[0], actual[1], minuto(p) + AJ.entero("reparto_minutos")):
        return tr("No queda ese género en el almacén.")
    return ""


def recibir(p, r, sobra):
    """Lo que trae un reparto del almacén y no cabe, o va a un local que ya no es tuyo: vuelve al almacén. Las que no caben ni allí se venden."""
    mid = r.get("origen")
    if mid not in p.j.almacenes.almacenes or not sobra:
        return 0
    vuelven = 0
    for sid, n in sobra.items():
        entran = guardar(p, mid, sid, n)
        vuelven += entran
        if n - entran > 0:
            p.j.almacenes.caja += precio_venta(p, mid, sid, n - entran)
    return vuelven

