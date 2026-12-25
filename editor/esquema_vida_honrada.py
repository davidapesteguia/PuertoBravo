"""Esquema del editor para la vida honrada con más recorrido (data/datos/vida_honrada.json): la gente que manda la Oficina
de Empleo y sus rasgos (juego/plantilla_oficina.py), los concursos y las empresas rivales (juego/licitaciones.py), lo que
se oye trabajando y sus datos (juego/charla_pasajeros.py) y el puesto del mercado (juego/puesto_mercado.py)."""
from juego.i18n import tr
from juego import charla_pasajeros, licitaciones, plantilla_oficina, puesto_mercado


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_PCT = tr("Por ciento, de 0 a 100.")
_HUECOS_PERSONA = tr("{n} (su nombre), {lugar} (el negocio)")

# ---------------------------------------------------------------------- la Oficina de Empleo
_NUM_PLANTILLA = {
    "candidatos": (tr("Personas que manda la oficina cada día para cada negocio"), "", 1, 10),
    "turno_sueldo_pct": (tr("Jornal de un turno, en por ciento de lo que da el negocio de base"), "", 1, 100),
    "refuerzo_pct": (tr("Cuánto más da el negocio el día que alguien cubre un turno"), _PCT, 0, 100),
    "oportunidades_max": (tr("Oportunidades que se pueden dar a una misma persona"), "", 0, 20),
    "formar_horas": (tr("Horas tuyas que lleva formar a alguien"), "", 0, 24),
    "animo_oportunidad": (tr("Ánimo que sube al dar otra oportunidad"), "", 0, 100),
    "animo_formar": (tr("Ánimo que sube al formar"), "", 0, 100),
    "suave_mult": (tr("Con la opción en suave, por cuánto se multiplican los problemas"), tr("De 0 a 1."), 0, 1),
    "dura_mult": (tr("Con la opción en dura, por cuánto se multiplican los problemas"), tr("Más de 1."), 1, 10),
    "historial_max": (tr("Cosas que se recuerdan de tu gente"), "", 1, 100),
}
_FRASES_PLANTILLA = {
    "frases_alta": (tr("Al dar de alta un negocio en la bolsa"), "{lugar}"), "frases_baja": (tr("Al darlo de baja"), "{lugar}"),
    "frases_contratas": (tr("Al contratar a alguien de plantilla"), _HUECOS_PERSONA + ", {pista}"),
    "frases_refuerzo": (tr("Al contratar a alguien para un turno"), _HUECOS_PERSONA + ", {euros}"),
    "frases_refuerzo_bien": (tr("El turno salió bien"), _HUECOS_PERSONA), "frases_refuerzo_mal": (tr("El turno salió mal"), _HUECOS_PERSONA + ", {frase}"),
    "frases_refuerzo_ya": (tr("Si ya hay un turno cubierto hoy"), "{lugar}"), "frases_sin_hueco": (tr("Si no cabe nadie más"), "{lugar}"),
    "frases_sin_candidatos": (tr("Si hoy no queda nadie"), "{lugar}"), "frases_despides": (tr("Al despedir"), _HUECOS_PERSONA),
    "frases_se_va": (tr("Al dejar que se vaya quien tenía otra oferta"), _HUECOS_PERSONA),
    "frases_oportunidad_bien": (tr("Otra oportunidad, y cambia"), _HUECOS_PERSONA), "frases_oportunidad_igual": (tr("Otra oportunidad, y no cambia"), _HUECOS_PERSONA),
    "frases_formar_bien": (tr("Formar, y aprende"), _HUECOS_PERSONA + ", {horas}"), "frases_formar_igual": (tr("Formar, y no cambia"), _HUECOS_PERSONA + ", {horas}"),
    "frases_retienes": (tr("Al subir el sueldo para que se quede"), _HUECOS_PERSONA + ", {euros}"),
    "frases_asunto_aviso": (tr("Tras un asunto: dónde se decide"), _HUECOS_PERSONA),
}
_DECISIONES = [("despedir", tr("Despedir (o dejar que se vaya)")), ("oportunidad", tr("Dar otra oportunidad")), ("formar", tr("Formar")),
               ("retener", tr("Subir el sueldo para que se quede"))]

# ---------------------------------------------------------------------- las licitaciones
_NUM_LIC = {
    "nivel_min": (tr("Nivel del negocio para una empresa asentada"), "", 1, 10), "rep_min": (tr("Nombre entre la clientela que hace falta"), tr("De 0 a 100."), 0, 100),
    "prestigio_min": (tr("Prestigio que hace falta"), tr("De 0 a 100."), 0, 100), "anuncio_pct": (tr("Probabilidad al día de que salga un concurso"), _PCT, 0, 100),
    "plazo_oferta": (tr("Días para presentar la oferta"), "", 1, 30), "rivales": (tr("Empresas rivales en cada concurso"), "", 1, 10),
    "puntos_base": (tr("Puntos de tu oferta, de base"), "", 0, 200), "puntos_nivel": (tr("Puntos por cada nivel del negocio"), "", 0, 100),
    "puntos_rep": (tr("Puntos con el nombre del negocio a 100"), "", 0, 100), "puntos_prestigio": (tr("Puntos con el prestigio a 100"), "", 0, 100),
    "ajustado_puntos": (tr("Puntos por el precio ajustado"), "", -100, 100), "alto_puntos": (tr("Puntos por el precio alto"), tr("Suele ser negativo."), -100, 100),
    "ajustado_margen": (tr("Lo que cobras con precio ajustado, en por ciento del contrato"), "", 1, 300),
    "alto_margen": (tr("Lo que cobras con precio alto, en por ciento del contrato"), "", 1, 300),
    "soborno_precio_pct": (tr("Lo que cuesta el soborno, en por ciento del contrato"), "", 0, 100), "soborno_puntos": (tr("Puntos del soborno"), "", 0, 200),
    "soborno_pillado_pct": (tr("Probabilidad de que te pillen sobornando"), _PCT, 0, 100),
    "espiar_precio_pct": (tr("Lo que cuesta conseguir las ofertas rivales, en por ciento del contrato"), "", 0, 100),
    "espiar_puntos": (tr("Puntos de conseguir las ofertas rivales"), "", 0, 200), "espiar_pillado_pct": (tr("Probabilidad de que te pillen con eso"), _PCT, 0, 100),
    "duras_mult": (tr("Con la opción en duras, por cuánto se multiplican las trampas y el riesgo"), "", 1, 10),
    "multa_pct": (tr("Multa si te pillan, en por ciento del contrato"), "", 0, 1000), "inhabilitado_dias": (tr("Días sin poder presentarte si te pillan"), "", 0, 3650),
    "prestigio_pillado": (tr("Prestigio que pierdes si te pillan"), "", 0, 100), "denunciar_prestigio": (tr("Prestigio por denunciar a un rival tramposo"), "", 0, 100),
    "rival_pillado_pct": (tr("Probabilidad de que pillen a un rival tramposo sin ti"), _PCT, 0, 100), "pista_puntos": (tr("Puntos de afinar la oferta con un dato"), "", 0, 100),
    "penal_pct": (tr("Penalización por no cumplir el plazo, en por ciento del contrato"), "", 0, 1000), "penal_rep": (tr("Nombre que pierde el negocio por no cumplir"), "", 0, 100),
    "ganar_rep": (tr("Nombre que gana el negocio al cumplir"), "", 0, 100), "ganar_prestigio": (tr("Prestigio al cumplir"), "", 0, 100),
    "entrega_horas": (tr("Horas de una entrega hecha por ti"), "", 1, 24), "entrega_plantilla_coste": (tr("Lo que cuesta mandar a tu plantilla a una entrega"), tr("En euros."), 0, 100000),
    "aviso_dias": (tr("Días antes del fin del plazo en que se avisa"), "", 0, 30), "historial_max": (tr("Cosas que se recuerdan"), "", 1, 100),
    "max_candidaturas": (tr("Candidaturas que puedes presentar a un mismo concurso, cada una con un negocio tuyo"),
                         tr("Solo una va por las buenas; las demás, sobornando. Con 1, un solo negocio por concurso."), 1, 10),
    "precinto_dias": (tr("Días que precintan el negocio que fue por las buenas si pillan a los otros"), tr("Ese tiempo no da dinero. Con 0, no se precinta."), 0, 3650),
}
_FRASES_LIC = {
    "frases_anuncio": (tr("Sale un concurso"), "{concurso}, {cliente}, {euros}, {dia}"), "frases_presentada": (tr("Presentas la oferta"), "{lugar}, {concurso}, {dia}"),
    "frases_ganas": (tr("Ganas"), "{concurso}, {lugar}, {entregas}, {plazo}, {euros}"), "frases_pierdes": (tr("Pierdes"), "{concurso}, {rival}, {motivo}"),
    "frases_pillado": (tr("Te pillan jugando sucio"), "{concurso}, {lugar}, {euros}, {dias}"), "frases_precinto": (tr("Precintan el que fue por las buenas"), "{lugar}, {dias}, {dia}, {euros}"),
    "frases_rival_cae": (tr("Pillan a un rival"), "{rival}, {concurso}"),
    "frases_denuncias": (tr("Denuncias a un rival"), "{rival}"), "frases_afinas": (tr("Afinas la oferta con un dato"), ""),
    "frases_entrega": (tr("Haces una entrega"), "{n}, {entregas}, {cliente}"), "frases_entrega_ya": (tr("Si hoy ya hiciste una"), ""),
    "frases_completado": (tr("Cumples el contrato"), "{cliente}, {lugar}, {euros}"), "frases_plazo_aviso": (tr("Aviso del plazo"), "{cliente}, {faltan}"),
    "frases_plazo_perdido": (tr("Se pasa el plazo"), "{cliente}, {euros}, {lugar}"), "frases_sin_empresa": (tr("Sin empresa asentada"), "{nivel}"),
    "frases_inhabilitado": (tr("Si no puedes presentarte"), "{dia}"),
}

# ---------------------------------------------------------------------- lo que se oye trabajando
_NUM_CHARLA = {
    "charla_pct": (tr("Probabilidad de que hablen en un viaje de taxi"), _PCT, 0, 100), "pocas_mult": (tr("Con pocas veces, por cuánto se multiplica"), "", 0, 1),
    "muchas_mult": (tr("Con a menudo, por cuánto se multiplica"), "", 1, 10), "pista_pct": (tr("Probabilidad de que la conversación traiga un dato"), _PCT, 0, 100),
    "primera_seg": (tr("Segundos hasta la primera frase"), "", 0, 60), "entre_seg": (tr("Segundos entre frase y frase"), "", 1, 60),
    "reparto_pct": (tr("Probabilidad de oír algo al entregar un reparto"), _PCT, 0, 100), "pistas_max": (tr("Datos que se recuerdan a la vez"), "", 1, 50),
    "casino_apuesta": (tr("Lo que se apuesta en el casino con un dato"), tr("En euros."), 1, 100000),
    "policia_prestigio": (tr("Prestigio por contar un dato a la policía"), "", 0, 100),
}
_FRASES_CHARLA = {
    "frases_pista": (tr("Te quedas con un dato"), "{resumen}"), "frases_casino_gana": (tr("En el casino, sale"), "{resumen}, {euros}"),
    "frases_casino_pierde": (tr("En el casino, no sale"), "{euros}"), "frases_policia": (tr("Lo cuentas a la policía"), "{resumen}, {euros}"),
    "frases_reparto": (tr("Lo que se oye al entregar"), "{linea}"),
}

# ---------------------------------------------------------------------- el puesto del mercado
_NUM_PUESTO = {
    "alquiler_semana": (tr("Alquiler del puesto a la semana"), tr("En euros."), 0, 100000), "horas": (tr("Horas de trabajo en el puesto"), "", 1, 24),
    "venta_min": (tr("Lo que vendes en un día, como poco"), tr("En euros."), 0, 100000), "venta_max": (tr("Lo que vendes en un día, como mucho"), tr("En euros."), 0, 100000),
    "ayudar_horas": (tr("Horas de echar una mano"), "", 1, 24), "confianza_ayuda": (tr("Confianza que sube cada vez que echas una mano"), tr("De 0 a 100."), 0, 100),
    "umbral_mercancia": (tr("Confianza del pescadero para que te guarde género"), "", 0, 100), "mercancia_pct": (tr("Cuánto más vendes con su género"), _PCT, 0, 300),
    "umbral_clientes": (tr("Confianza del banco de alimentos para que te mande clientes"), "", 0, 100), "clientes_pct": (tr("Cuánto más vendes con esos clientes"), _PCT, 0, 300),
    "umbral_info": (tr("Confianza del pescadero para que te cuente cosas"), "", 0, 100), "info_pct": (tr("Probabilidad de que te cuente algo al trabajar"), _PCT, 0, 100),
    "umbral_jovenes": (tr("Confianza del banco de alimentos para que te presente a jóvenes"), "", 0, 100),
    "dias_para_equipo": (tr("Días trabajados para poder tener equipo"), "", 0, 365), "ventas_para_equipo": (tr("Lo vendido para poder tener equipo"), tr("En euros."), 0, 1000000),
    "equipo_max": (tr("Jóvenes en el equipo como mucho"), "", 1, 10), "sueldo_joven": (tr("Sueldo al día de cada joven"), tr("En euros."), 0, 10000),
    "equipo_pct": (tr("Cuánto más vendes por cada joven, cuando trabajas tú"), _PCT, 0, 300),
    "equipo_solo_pct": (tr("Lo que vende cada joven el día que no vas, en por ciento de un día normal"), _PCT, 0, 300),
    "tentacion_pct": (tr("Probabilidad al día de que tienten a alguien"), _PCT, 0, 100), "animo_bajo": (tr("Ánimo por debajo del que es más fácil que se vaya"), "", 0, 100),
    "animo_dia": (tr("Ánimo que baja cada día"), "", 0, 100), "apoyo_animo": (tr("Ánimo que sube al hablar con quien está tentado"), "", 0, 100),
    "apoyo_horas": (tr("Horas de esa charla"), "", 0, 24), "paga_joven": (tr("Lo que cuesta una paga"), tr("En euros."), 0, 100000),
    "paga_animo": (tr("Ánimo que sube con una paga"), "", 0, 100), "se_va_pct": (tr("Probabilidad de que se vaya si le dejas decidir"), _PCT, 0, 100),
    "plazo_tentacion": (tr("Días hasta que se va si nadie le hace caso"), "", 1, 30), "prestigio_banco": (tr("Prestigio por echar una mano en el banco de alimentos"), "", 0, 20),
}
_LISTAS_PUESTO = {
    "mercados": (tr("Los mercados donde hay puestos"), tr("Identificadores de lugares, uno por línea.")),
    "pescadero": (tr("Cómo se llama el pescadero"), tr("Se usa el primero.")), "banco": (tr("Quién lleva el banco de alimentos"), tr("Se usa el primero.")),
    "historias_jovenes": (tr("Lo que se cuenta de cada joven"), tr("Una por línea; se dice una al azar.")),
}
_FRASES_PUESTO = {
    "frases_alquilas": (tr("Al alquilar el puesto"), "{lugar}, {euros}"), "frases_ya_tienes": (tr("Si ya tienes puesto"), "{lugar}"),
    "frases_pierdes_puesto": (tr("Si no llega para el alquiler"), "{lugar}"), "frases_alquiler": (tr("Al cobrarte la semana"), "{lugar}, {euros}"),
    "frases_trabajas": (tr("Al trabajar en el puesto"), "{horas}, {lugar}, {euros}"), "frases_ya_trabajado": (tr("Si ya trabajaste hoy"), ""),
    "frases_ayuda_pescadero": (tr("Al echar una mano al pescadero"), "{quien}, {horas}"), "frases_ayuda_banco": (tr("Al echar una mano en el banco de alimentos"), "{quien}, {horas}"),
    "frases_ya_ayudado": (tr("Si ya echaste una mano hoy"), ""), "frases_mercancia": (tr("El género del pescadero"), "{quien}"),
    "frases_clientes": (tr("Los clientes del banco de alimentos"), "{quien}"), "frases_info": (tr("El pescadero te cuenta algo"), "{quien}"),
    "frases_jovenes": (tr("Te hablan de los jóvenes"), "{quien}"), "frases_contratas_joven": (tr("Al contratar a un joven"), "{n}, {euros}"),
    "frases_equipo_lleno": (tr("Con el equipo completo"), ""), "frases_equipo_trabaja": (tr("Lo que deja tu equipo cada medianoche"), "{lugar}, {euros}"),
    "frases_tentacion": (tr("Le tientan con un trabajillo"), "{n}"), "frases_apoyas": (tr("Hablas con esa persona"), "{n}"),
    "frases_pagas": (tr("Le das una paga"), "{n}, {euros}"), "frases_decide_queda": (tr("Decide quedarse"), "{n}"),
    "frases_decide_va": (tr("Decide irse"), "{n}"), "frases_ignorado": (tr("Se va porque nadie le hizo caso"), "{n}"),
}


def _campos(aj, numeros, frases, listas=None):
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, ayuda, minimo, maximo = numeros[k]
        entero = float(serie).is_integer() and float(minimo).is_integer() and float(maximo).is_integer() and maximo > 1
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=tr("Números"),
                        defecto=int(serie) if entero else serie))
    for k in aj._l:
        if listas and k in listas:
            e, ayuda = listas[k]
            campos.append(c(k, e, "textos", ayuda, grupo=tr("Listas")))
            continue
        e, huecos = frases[k]
        campos.append(c(k, e, "textos", (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos else "")).strip(), grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_plantilla_oficina": {"titulo": tr("La Oficina de Empleo y tus negocios: números y frases"),
                                 "resumen": lambda d: tr("{n} personas al día").format(n=d.get("candidatos", 3)),
                                 "campos": _campos(plantilla_oficina.AJ, _NUM_PLANTILLA, _FRASES_PLANTILLA)},
    "rasgo_empleado": {"titulo": tr("Cómo es la gente que manda la Oficina de Empleo"), "resumen": lambda d: f"{d.get('id', '?')}: {d.get('nombre', '')}", "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Cómo es, cuando ya se sabe"), req=True, ayuda=tr("Como se dice tras su nombre: «llega tarde a menudo».")),
        c("pistas", tr("Lo que cuenta la oficina de esa persona"), "textos", tr("Una por línea; se dice una al azar. Que no lo diga todo.")),
        c("peso", tr("Cuánto abunda, con la opción en normal"), "entero", minimo=0, maximo=1000, defecto=10),
        c("peso_suave", tr("Cuánto abunda, en suave"), "entero", minimo=0, maximo=1000, defecto=10),
        c("peso_dura", tr("Cuánto abunda, en dura"), "entero", minimo=0, maximo=1000, defecto=10),
        c("rinde_pct", tr("Cuánto más (o menos) da el negocio con esa persona cada día"), "entero", tr("Por ciento; negativo, resta."), minimo=-100, maximo=100),
        c("incidencia_pct", tr("Probabilidad al día de que pase algo"), "decimal", _PCT, minimo=0, maximo=100),
        c("incidencia_resta", tr("Cuánto menos da el negocio el día que pasa"), "entero", _PCT, minimo=0, maximo=100),
        c("descubre", tr("Veces que tiene que pasar para que te toque decidir"), "entero", minimo=1, maximo=99, defecto=3),
        c("decisiones", tr("Lo que puedes decidir"), "textos", tr("Uno por línea: despedir, oportunidad, formar o retener.")),
        c("oportunidad_pct", tr("Probabilidad de que cambie con otra oportunidad"), "decimal", _PCT, minimo=0, maximo=100),
        c("formar_pct", tr("Probabilidad de que cambie al formarle"), "decimal", _PCT, minimo=0, maximo=100),
        c("formar_precio", tr("Lo que cuesta formarle"), "entero", tr("En euros."), minimo=0, maximo=100000),
        c("retener_precio", tr("Lo que cuesta que se quede"), "entero", tr("En euros."), minimo=0, maximo=100000),
        c("corrige_a", tr("En qué se convierte si cambia"), ayuda=tr("El identificador de otro rasgo.")),
        c("frases_incidencia", tr("Lo que se dice cuando pasa"), "textos", tr("Huecos: ") + _HUECOS_PERSONA + "."),
        c("frases_asunto", tr("Lo que se dice cuando te toca decidir"), "textos", tr("Huecos: ") + _HUECOS_PERSONA + tr(", {veces}."))]},
    "ajuste_licitaciones": {"titulo": tr("Licitaciones y contratos grandes: números y frases"),
                            "resumen": lambda d: tr("Empresa de nivel {n}").format(n=d.get("nivel_min", 2)),
                            "campos": _campos(licitaciones.AJ, _NUM_LIC, _FRASES_LIC)},
    "concurso_licitacion": {"titulo": tr("Concurso"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Qué se contrata"), req=True, ayuda=tr("Como se dice: «el suministro de comidas del hospital».")),
        c("cliente", tr("Para quién"), req=True, ayuda=tr("Como se dice: «el hospital».")),
        c("valor", tr("Lo que se paga por el contrato"), "entero", tr("En euros."), minimo=0, maximo=100000000, defecto=8000),
        c("entregas", tr("Entregas que hay que hacer"), "entero", minimo=1, maximo=100, defecto=3),
        c("plazo_dias", tr("Días de plazo"), "entero", minimo=1, maximo=365, defecto=6),
        c("nivel_min", tr("Nivel del negocio que hace falta"), "entero", minimo=1, maximo=10, defecto=2)]},
    "empresa_rival": {"titulo": tr("Empresa rival"), "resumen": lambda d: f"{d.get('nombre', '?')} ({d.get('estilo', '?')})", "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("estilo", tr("Cómo juega"), "opcion", ops=[("limpia", tr("Limpio")), ("precios", tr("Baja los precios")), ("soborno", tr("Soborna")),
                                                     ("trampa", tr("Presenta papeles falsos"))], req=True, defecto="limpia"),
        c("fuerza_min", tr("Puntos de su oferta, como poco"), "entero", minimo=0, maximo=200, defecto=45),
        c("fuerza_max", tr("Puntos de su oferta, como mucho"), "entero", minimo=0, maximo=200, defecto=75),
        c("motivo", tr("Por qué gana, cuando gana"), "largo")]},
    "ajuste_charla_pasajeros": {"titulo": tr("Lo que se oye trabajando: números y frases"),
                                "resumen": lambda d: tr("Hablan en un {n} por ciento de los viajes").format(n=d.get("charla_pct", 55)),
                                "campos": _campos(charla_pasajeros.AJ, _NUM_CHARLA, _FRASES_CHARLA)},
    "charla_pasajero": {"titulo": tr("Conversación que se oye trabajando"), "resumen": lambda d: (d.get("lineas") or ["?"])[0][:70], "campos": [
        c("id", tr("Identificador"), req=True),
        c("trabajos", tr("En qué trabajos"), "textos", tr("Uno por línea: taxi, o reparto (mensajería y pizzas).")),
        c("lineas", tr("Lo que se oye"), "textos", tr("Una por línea, en orden. Al repartir, se dicen juntas.")),
        c("pista", tr("El dato que deja"), ayuda=tr("El identificador de uno de «Lo que se oye trabajando: los datos». Vacío, ninguno."))]},
    "pista_pasajero": {"titulo": tr("Dato que se oye trabajando"), "resumen": lambda d: f"{d.get('uso', '?')}: {d.get('resumen', '')[:60]}", "campos": [
        c("id", tr("Identificador"), req=True),
        c("resumen", tr("Lo que sabes"), "largo", req=True, ayuda=tr("Como se dice tras «Te quedas con el dato:».")),
        c("uso", tr("Dónde sirve"), "opcion", ops=[(k, k) for k in charla_pasajeros.USOS], req=True, defecto="casino"),
        c("acierto_pct", tr("En el casino, probabilidad de ganar"), "decimal", _PCT, minimo=0, maximo=100),
        c("multiplica", tr("En el casino, por cuánto se multiplica la apuesta"), "decimal", minimo=1, maximo=100, defecto=2),
        c("valor", tr("Con la policía, la recompensa"), "entero", tr("En euros."), minimo=0, maximo=1000000),
        c("dias", tr("Días que sirve"), "entero", minimo=1, maximo=365, defecto=3)]},
    "ajuste_puesto_mercado": {"titulo": tr("Tu puesto en el mercado: números y frases"),
                              "resumen": lambda d: tr("{n} euros a la semana").format(n=d.get("alquiler_semana", 150)),
                              "campos": _campos(puesto_mercado.AJ, _NUM_PUESTO, _FRASES_PUESTO, _LISTAS_PUESTO)},
}
SECCIONES = [("ajuste_plantilla_oficina", tr("La Oficina de Empleo y tus negocios: números y frases"), "ajuste_plantilla_oficina"),
             ("rasgos_empleado", tr("Cómo es la gente que manda la Oficina de Empleo"), "rasgo_empleado"),
             ("ajuste_licitaciones", tr("Licitaciones: números y frases"), "ajuste_licitaciones"),
             ("licitaciones", tr("Licitaciones: los concursos"), "concurso_licitacion"),
             ("empresas_rivales", tr("Licitaciones: las empresas rivales"), "empresa_rival"),
             ("ajuste_charla_pasajeros", tr("Lo que se oye trabajando: números y frases"), "ajuste_charla_pasajeros"),
             ("charlas_pasajeros", tr("Lo que se oye trabajando: las conversaciones"), "charla_pasajero"),
             ("pistas_pasajeros", tr("Lo que se oye trabajando: los datos"), "pista_pasajero"),
             ("ajuste_puesto_mercado", tr("Tu puesto en el mercado: números y frases"), "ajuste_puesto_mercado")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "marli_escenas"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
