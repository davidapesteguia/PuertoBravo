"""Esquema del editor para las multas por dejar el vehículo en la calzada (data/datos/policia_golpes.json, sección
mal_aparcado, y juego/mal_aparcado.py): la multa, la grúa si reincides y el depósito municipal."""
from juego.i18n import tr
from juego import mal_aparcado


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_G_MULTA = tr("La multa y el depósito")
_G_PATRULLA = tr("La patrulla que pasa")
_G_GRUA = tr("Cuándo viene la grúa")
_MIN = tr("En minutos de la partida.")

# clave: (etiqueta, grupo, ayuda, mínimo, máximo)
_NUMEROS = {
    "multa": (tr("La multa, en euros"), _G_MULTA, "", 0, 100000),
    "dia_deposito": (tr("Cada día en el depósito municipal, en euros"), _G_MULTA, tr("Se cobra también el primer día."), 0, 100000),
    "calzada_metros": (tr("Metros del centro de la calle que son calzada"), _G_PATRULLA, tr("Un vehículo a menos de esto del centro de la calle está en mitad de la calzada. Junto al bordillo se aparca a 6,7."), 1, 6.5),
    "cada_minutos": (tr("Cada cuánto se mira si pasa una patrulla"), _G_PATRULLA, _MIN, 1, 1440),
    "gracia_minutos": (tr("Lo que puede estar en la calzada sin multa"), _G_PATRULLA, _MIN, 0, 1440),
    "patrulla_pct": (tr("Probabilidad de que pase una patrulla y lo vea, por ciento"), _G_PATRULLA, tr("Cada vez que se mira."), 0, 100),
    "reincide_minutos": (tr("Tras una multa, cuánto puede seguir ahí el mismo vehículo antes de la grúa"), _G_GRUA, _MIN, 1, 10080),
    "reincide_multas": (tr("Con cuántas multas en pocos días viene la grúa"), _G_GRUA, tr("Contando la de ese momento."), 1, 100),
    "reincide_dias": (tr("Los días que cuentan para esas multas"), _G_GRUA, "", 1, 365),
}
_DECIMALES = ("calzada_metros",)
# clave: (etiqueta, huecos)
_FRASES = {
    "frases_multa": (tr("La multa"), "{vehiculo}, {donde}, {euros}"),
    "frases_grua": (tr("La grúa se lo lleva al depósito"), "{vehiculo}, {euros}"),
}


def _campos():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in mal_aparcado.AJ._n.items():
        e, grupo, ayuda, minimo, maximo = _NUMEROS[k]
        campos.append(c(k, e, "decimal" if k in _DECIMALES else "entero", ayuda, minimo=minimo, maximo=maximo, grupo=grupo, defecto=serie))
    for k, (e, huecos) in _FRASES.items():
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar. ") + tr("Huecos: ") + huecos + ".", grupo=tr("Frases")))
    return campos


ESQUEMAS = {"ajuste_mal_aparcado": {"titulo": tr("Multas por dejar el vehículo en la calzada: números y frases"), "campos": _campos()}}
SECCIONES = [("mal_aparcado", tr("Multas por dejar el vehículo en la calzada: números y frases"), "ajuste_mal_aparcado")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "alarma_golpes"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
