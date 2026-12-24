"""Esquema del editor para el trato con tus inquilinos (1.8.4, foro; data/datos/inquilinos.json y juego/inquilinos_trato.py):
quien vive en tus casas alquiladas, la confianza, los favores, lo que le pides al llamar a su puerta, los sucesos con sus
elecciones y lo que pasa si le tratas mal. Las formas de ser, los perfiles y los sucesos tienen cada uno su sección."""
from juego.i18n import tr
from juego import inquilinos_trato as T


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_PCT = tr("Por ciento, de 0 a 100.")
_CONF = tr("Puntos de confianza, que va de 0 a 100.")
_MIN = tr("La confianza que hace falta, de 0 a 100. La forma de ser cuenta: alguien servicial llega antes.")
_G_CONF = tr("La confianza")
_G_PEDIR = tr("Lo que le pides")
_G_RENTA = tr("El alquiler y los arreglos")
_G_SUCESOS = tr("Sucesos y vecinos")
_G_MAL = tr("Si le tratas mal")
_G_FAVOR = tr("Préstamos, favores y cumpleaños")
_G_OPC = tr("Los grados de la opción")

# clave: (etiqueta, grupo, ayuda, mínimo, máximo)
_NUMEROS = {
    "confianza_inicial": (tr("Confianza con la que empieza"), _G_CONF, tr("De 0 a 100; la forma de ser suma o resta."), 0, 100),
    "charla_conf": (tr("Confianza que sube al charlar"), _G_CONF, _CONF, 0, 100),
    "visita_conf": (tr("Confianza que sube al hacerle una visita"), _G_CONF, _CONF, 0, 100),
    "visita_animo": (tr("Ánimo que te da una visita"), _G_CONF, "", 0, 100),
    "noche_conf": (tr("Confianza que baja si llamas de madrugada"), _G_CONF, _CONF, 0, 100),
    "perdon_dia": (tr("Confianza que recupera cada día si le tratas bien"), _G_CONF, tr("Solo hasta la confianza con la que empezó."), 0, 100),
    "recuerdo_pct": (tr("Probabilidad de que, de visita, te recuerde algo que hiciste"), _G_CONF, _PCT, 0, 100),
    "info_min": (tr("Confianza para contarte lo que se cuenta"), _G_PEDIR, _MIN, 0, 100),
    "bano_min": (tr("Confianza para dejarte el baño"), _G_PEDIR, _MIN, 0, 100),
    "comer_min": (tr("Confianza para darte de comer"), _G_PEDIR, _MIN, 0, 100),
    "dormir_min": (tr("Confianza para dejarte dormir"), _G_PEDIR, _MIN, 0, 100),
    "dormir_dias": (tr("Días entre una noche y otra en su casa"), _G_PEDIR, "", 0, 60),
    "cobijo_min": (tr("Confianza para esconderte"), _G_PEDIR, _MIN, 0, 100),
    "cobijo_horas": (tr("Horas que pasas escondid[o|a]"), _G_PEDIR, "", 0.5, 24),
    "cobijo_estrella_pct": (tr("Probabilidad menos de esconderte por cada estrella por encima de dos"), _G_PEDIR, _PCT, 0, 100),
    "cobijo_no_conf": (tr("Confianza que baja si te niega el cobijo"), _G_PEDIR, _CONF, 0, 100),
    "prestamo_min": (tr("Confianza para prestarte dinero"), _G_PEDIR, _MIN, 0, 100),
    "prestamo_rentas": (tr("Lo que te presta, en días de renta"), _G_PEDIR, "", 0, 60),
    "prestamo_dias": (tr("Días hasta que se descuenta del alquiler"), _G_PEDIR, "", 1, 365),
    "pedir_no_conf": (tr("Confianza que baja cada vez que te dice que no"), _G_PEDIR, _CONF, 0, 100),
    "romance_min": (tr("Confianza para que el tonteo vaya a más"), _G_PEDIR, _MIN, 0, 100),
    "romance_conf": (tr("Confianza que sube al tontear con éxito"), _G_PEDIR, _CONF, 0, 100),
    "romance_animo": (tr("Ánimo que te da"), _G_PEDIR, "", 0, 100),
    "subida_pct": (tr("Lo que sube el alquiler cada vez"), _G_RENTA, _PCT, 1, 100),
    "subida_conf": (tr("Confianza que baja al subirlo"), _G_RENTA, _CONF, 0, 100),
    "bajada_pct": (tr("Lo que baja el alquiler cada vez"), _G_RENTA, _PCT, 1, 90),
    "bajada_conf": (tr("Confianza que sube al bajarlo"), _G_RENTA, _CONF, 0, 100),
    "abuso_pct": (tr("Desde qué alquiler es un abuso"), _G_RENTA, tr("Por ciento de lo que vale de verdad: 125 es una cuarta parte más."), 100, 1000),
    "abuso_dia": (tr("Confianza que baja cada día con un alquiler abusivo"), _G_RENTA, _CONF, 0, 100),
    "pendiente_dias": (tr("Días de gracia para un arreglo prometido"), _G_RENTA, "", 0, 60),
    "pendiente_dia": (tr("Confianza que baja cada día después"), _G_RENTA, _CONF, 0, 100),
    "arreglo_rentas": (tr("Lo que cuesta un arreglo prometido, en días de renta"), _G_RENTA, "", 0.1, 60),
    "arreglo_conf": (tr("Confianza que sube al pagarlo"), _G_RENTA, _CONF, 0, 100),
    "suceso_pct": (tr("Probabilidad de que salga algo al llamar"), _G_SUCESOS, tr("Por ciento, de 0 a 100; uno al día como mucho. Su cumpleaños y las quejas de un vecino salen siempre."), 0, 100),
    "vecinos_pct": (tr("Probabilidad cada día de que un inquilino se queje del ruido de otro"), _G_SUCESOS, _PCT, 0, 100),
    "vecinos_metros": (tr("Hasta qué distancia se oye el ruido de otro inquilino"), _G_SUCESOS, tr("Metros entre las dos casas. Con cero, se quejan aunque vivan lejos."), 0, 10000),
    "amistad_pct": (tr("Probabilidad cada día de que dos inquilinos se hagan amigos"), _G_SUCESOS, _PCT, 0, 100),
    "vecino_otro_conf": (tr("Confianza que baja en quien hace ruido al hablar con él o con ella"), _G_SUCESOS, _CONF, 0, 100),
    "irse_umbral": (tr("Por debajo de esta confianza, puede irse"), _G_MAL, tr("De 0 a 100."), 0, 100),
    "irse_pct": (tr("Probabilidad cada día de que se vaya"), _G_MAL, _PCT, 0, 100),
    "denuncia_umbral": (tr("Por debajo de esta confianza, puede denunciarte"), _G_MAL, tr("De 0 a 100."), 0, 100),
    "denuncia_pct": (tr("Probabilidad cada día de que te denuncie"), _G_MAL, _PCT, 0, 100),
    "denuncia_puntos": (tr("Búsqueda si cuenta a la policía que te escondió"), _G_MAL, "", 0, 20),
    "multa_rentas": (tr("Multa por el estado de la vivienda, en días de renta"), _G_MAL, "", 0, 365),
    "devolver_dias": (tr("Días hasta que te devuelve lo que le prestaste"), _G_FAVOR, "", 1, 365),
    "apuro_euros": (tr("Con menos de estos euros, te devuelve un favor en dinero"), _G_FAVOR, tr("Contando el banco."), 0, 1000000),
    "apuro_rentas": (tr("Lo que te da entonces, en días de renta"), _G_FAVOR, "", 0, 60),
    "invita_min": (tr("Confianza para invitarte a su cumpleaños"), _G_FAVOR, _MIN, 0, 100),
    "cumple_falta_conf": (tr("Confianza que baja si faltas a su cumpleaños"), _G_FAVOR, _CONF, 0, 100),
    "trabajo_dias": (tr("Días hasta que encuentra trabajo con tu recomendación"), _G_FAVOR, "", 1, 365),
    "tranquilo": (tr("Con tranquilo, sucesos y quejas por"), _G_OPC, tr("Multiplicador: 0,5 es la mitad."), 0.01, 10),
    "animado": (tr("Con animado, sucesos y quejas por"), _G_OPC, tr("Multiplicador: 1,6 es algo más de la mitad más."), 0.01, 10),
}
_ENTEROS = ("dormir_dias", "prestamo_dias", "pendiente_dias", "devolver_dias", "trabajo_dias", "apuro_euros", "subida_pct", "bajada_pct", "abuso_pct",
            "irse_pct", "denuncia_pct", "cobijo_estrella_pct", "suceso_pct", "recuerdo_pct")

_N = tr("{n} el nombre")
_FRASES = {
    "frases_abre_bien": (tr("Al abrir, con mucha confianza"), _N),
    "frases_abre_normal": (tr("Al abrir, con confianza normal"), _N),
    "frases_abre_mal": (tr("Al abrir, con poca confianza"), _N),
    "frases_noche": (tr("Al abrir de madrugada"), _N),
    "frases_charla": (tr("Al charlar"), _N + ", {profesion}"),
    "frases_charla_hoy": (tr("Si ya habéis hablado hoy"), _N),
    "frases_visita": (tr("En una visita"), _N),
    "frases_info_sucesos": (tr("Lo que cuenta: sucesos"), _N),
    "frases_info_cotilleos": (tr("Lo que cuenta: cotilleos"), _N),
    "frases_info_negocios": (tr("Lo que cuenta: negocios"), _N),
    "frases_info_sospechosos": (tr("Lo que cuenta: gente sospechosa"), _N),
    "frases_info_pistas": (tr("Lo que cuenta: pistas de trabajo"), _N),
    "frases_info_nada": (tr("Si hoy no sabe nada nuevo"), _N),
    "frases_info_no": (tr("Si no te tiene confianza para contarte nada"), _N),
    "frases_bano_si": (tr("Te deja el baño"), _N),
    "frases_bano_no": (tr("No te deja el baño"), _N),
    "frases_dormir_si": (tr("Te deja dormir"), _N),
    "frases_dormir_no": (tr("No te deja dormir"), _N),
    "frases_dormir_hoy": (tr("Si has dormido allí hace nada"), _N),
    "frases_dormir_policia": (tr("Si te busca la policía y pides dormir"), _N),
    "frases_cobijo_si": (tr("Te esconde"), _N + ", {horas}"),
    "frases_cobijo_favor": (tr("Te esconde para devolverte un favor"), _N + ", {horas}"),
    "frases_cobijo_no": (tr("No te esconde"), _N),
    "frases_cobijo_nadie": (tr("Si nadie te persigue"), ""),
    "frases_prestamo_si": (tr("Te presta dinero"), _N + ", {euros}"),
    "frases_prestamo_no": (tr("No te presta dinero"), _N),
    "frases_prestamo_debes": (tr("Si todavía le debes dinero"), _N),
    "frases_comer_si": (tr("Te da de comer"), _N),
    "frases_comer_no": (tr("No te da de comer"), _N),
    "frases_romance_si": (tr("Tonteo que sale bien"), _N),
    "frases_romance_algo": (tr("Cuando ya hay algo entre vosotros"), _N),
    "frases_romance_no": (tr("Tonteo que le incomoda"), _N),
    "frases_subida": (tr("Al subir el alquiler"), _N + ", {renta}"),
    "frases_bajada": (tr("Al bajar el alquiler"), _N + ", {renta}"),
    "frases_arreglo": (tr("Al pagar un arreglo prometido"), _N + ", {problema}, {euros}"),
    "frases_pendiente": (tr("Te recuerda el arreglo pendiente"), _N + ", {problema}"),
    "frases_hablar_vecino": (tr("Hablas con el vecino ruidoso"), _N + ", {otro}"),
    "frases_devuelve": (tr("Te devuelve lo que le prestaste"), _N + ", {casa}, {euros}"),
    "frases_descuento": (tr("Se descuenta del alquiler lo que te prestó"), _N + ", {casa}, {euros}"),
    "frases_favor_apuro": (tr("Te devuelve un favor cuando vas sin dinero"), _N + ", {casa}, {euros}"),
    "frases_se_va": (tr("Se va"), _N + ", {casa}"),
    "frases_denuncia_policia": (tr("Te denuncia a la policía"), _N + ", {casa}"),
    "frases_denuncia_multa": (tr("Te denuncia por el estado de la vivienda"), _N + ", {casa}, {euros}"),
    "frases_queja_vecino": (tr("Se queja del ruido de otro inquilino"), _N + ", {casa}, {otro}, {casa_otro}"),
    "frases_amistad": (tr("Dos inquilinos se hacen amigos"), _N + ", {otro}"),
    "frases_invita": (tr("Te invita a su cumpleaños"), _N + ", {casa}"),
    "frases_cumple_falta": (tr("Faltaste a su cumpleaños"), _N),
    "frases_trabajo_encontrado": (tr("Encuentra trabajo con tu ayuda"), _N),
    "frases_recuerda_bien": (tr("Recuerda algo bueno que hiciste"), _N + ", {recuerdo}"),
    "frases_recuerda_mal": (tr("Recuerda algo que le sentó mal"), _N + ", {recuerdo}"),
    "frases_lo_hecho": (tr("Si una elección no tiene respuesta"), _N),
    "problemas_vivienda": (tr("Lo que se puede estropear en la casa"), ""),
}


def _campos_ajuste():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in T.AJ._n.items():
        e, grupo, ayuda, minimo, maximo = _NUMEROS[k]
        campos.append(c(k, e, "entero" if k in _ENTEROS else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=grupo,
                        defecto=int(serie) if float(serie).is_integer() else serie))
    for k in T.AJ._l:
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos else "")).strip(), grupo=tr("Frases")))
    return campos


_INFO = tr("Uno por línea: sucesos, cotilleos, negocios, sospechosos o pistas.")
_TIPOS = [(t, t) for t in T.TIPOS_SUCESO]
_EFECTOS = [("", tr("Ninguno")), ("cafe", tr("Te tomas un café")), ("comer", tr("Comes")), ("presta", tr("Le prestas el dinero: te lo devuelve")),
            ("pendiente", tr("Queda un arreglo pendiente")), ("hablar_vecino", tr("Hablas con el vecino ruidoso")),
            ("trabajo", tr("Le ayudas a encontrar trabajo")), ("perdonar", tr("Le perdonas unos días de alquiler")), ("romance", tr("Lo vuestro va a más"))]

ESQUEMAS = {
    "ajuste_inquilinos": {"titulo": tr("El trato con tus inquilinos: números y frases"),
                          "resumen": lambda d: tr("Empiezan con {n} de confianza").format(n=d.get("confianza_inicial", 50)), "campos": _campos_ajuste()},
    "personalidad_inquilino": {"titulo": tr("Forma de ser de un inquilino"), "resumen": lambda d: d.get("nombre", "?"), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Cómo se dice"), req=True, ayuda=tr("Tras la profesión: «enfermera, reservada». {o} cambia si es hombre o mujer: reservad{o}.")),
        c("peso", tr("Cuánto abunda"), "decimal", tr("Cuanto más, más a menudo."), minimo=0, maximo=100, defecto=1),
        c("confianza", tr("Confianza de más al empezar"), "decimal", tr("Negativo, de menos."), minimo=-100, maximo=100),
        c("ayuda", tr("Cuánto ayuda"), "decimal", tr("Multiplicador de su confianza para lo que le pides: 1,3 ayuda antes."), minimo=0.1, maximo=5, defecto=1),
        c("quejas", tr("Cuánto se queja"), "decimal", tr("Multiplicador de las rebajas y quejas de la casa que pide."), minimo=0, maximo=10, defecto=1),
        c("info", tr("De qué sabe"), "textos", _INFO)]},
    "perfil_inquilino": {"titulo": tr("Perfil de inquilino"), "resumen": lambda d: d.get("texto") or d.get("id", "?"), "campos": [
        c("id", tr("Identificador"), req=True),
        c("texto", tr("Descripción del contrato"), ayuda=tr("Igual que en la lista de inquilinos del alquiler: «una enfermera del hospital». Vacío: para cualquier otra.")),
        c("genero", tr("Es"), "opcion", ops=[("", tr("Hombre o mujer, al azar")), ("h", tr("Hombre")), ("m", tr("Mujer"))], defecto=""),
        c("edad_min", tr("Edad mínima"), "entero", minimo=16, maximo=110, defecto=22),
        c("edad_max", tr("Edad máxima"), "entero", minimo=16, maximo=110, defecto=70),
        c("profesiones_h", tr("Profesiones, si es hombre"), "textos", tr("Una por línea.")),
        c("profesiones_m", tr("Profesiones, si es mujer"), "textos", tr("Una por línea.")),
        c("personalidades", tr("Solo estas formas de ser"), "textos", tr("Identificadores, uno por línea. Vacío: cualquiera.")),
        c("info", tr("De qué sabe por su profesión"), "textos", _INFO),
        c("solo", tr("Vive sin pareja"), "si_no", tr("Con sí, se puede tontear, si te atrae."))]},
    "eleccion_inquilino": {"titulo": tr("Respuesta a un suceso"), "resumen": lambda d: d.get("texto", "")[:70], "campos": [
        c("texto", tr("Lo que eliges"), req=True), c("ayuda", tr("Ayuda, con F1"), "largo"), c("respuesta", tr("Lo que pasa"), "largo"),
        c("confianza", tr("Confianza"), "decimal", tr("Negativo, baja."), minimo=-100, maximo=100),
        c("dinero", tr("Euros"), "decimal", tr("Negativo, lo pagas tú."), minimo=-1000000, maximo=1000000),
        c("dinero_rentas", tr("Euros en días de renta"), "decimal", tr("Negativo, lo pagas tú."), minimo=-365, maximo=365),
        c("renta_pct", tr("Cambio del alquiler"), "decimal", tr("Por ciento; negativo, baja."), minimo=-90, maximo=500),
        c("animo", tr("Ánimo"), "decimal", minimo=-100, maximo=100),
        c("horas", tr("Horas que pasan"), "decimal", minimo=0, maximo=24),
        c("favor", tr("Favores que te debe de más"), "entero", minimo=0, maximo=10),
        c("efecto", tr("Efecto"), "opcion", ops=_EFECTOS, defecto=""),
        c("dias", tr("Días de alquiler perdonados"), "entero", tr("Con el efecto de perdonar."), minimo=1, maximo=365, defecto=7),
        c("recuerdo", tr("Lo que recordará de ti"), ayuda=tr("Tras «no olvida»: «el dinero que le prestaste». Vacío: no lo recuerda."))]},
    "suceso_inquilino": {"titulo": tr("Suceso al llamar a la puerta"), "resumen": lambda d: d.get("texto", "?")[:70], "campos": [
        c("id", tr("Identificador"), req=True),
        c("tipo", tr("Tipo"), "opcion", ops=_TIPOS, defecto="otro",
          ayuda=tr("cumple sale el día de su cumpleaños; vecino, cuando se queja de otro; romance, solo si se puede tontear.")),
        c("texto", tr("Lo que pasa"), "largo", req=True, ayuda=tr("Huecos: {n}, {profesion}, {casa}, {renta}, {euros}, {problema}, {otro}, {casa_otro}.")),
        c("peso", tr("Cuánto sale"), "decimal", minimo=0, maximo=100, defecto=1),
        c("confianza_min", tr("Confianza mínima"), "decimal", minimo=0, maximo=100, defecto=0),
        c("confianza_max", tr("Confianza máxima"), "decimal", minimo=0, maximo=100, defecto=100),
        c("perfiles", tr("Solo con estos perfiles"), "textos", tr("Identificadores, uno por línea. Vacío: con todos.")),
        c("disponible", tr("Disponible"), "si_no", defecto=True),
        c("elecciones", tr("Respuestas"), "lista", sub="eleccion_inquilino", req=True)]},
}
SECCIONES = [("inquilinos_trato", tr("El trato con tus inquilinos: números y frases"), "ajuste_inquilinos"),
             ("personalidades_inquilino", tr("El trato con tus inquilinos: formas de ser"), "personalidad_inquilino"),
             ("perfiles_inquilino", tr("El trato con tus inquilinos: perfiles"), "perfil_inquilino"),
             ("sucesos_inquilino", tr("El trato con tus inquilinos: sucesos al llamar"), "suceso_inquilino")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "venta_casa"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
