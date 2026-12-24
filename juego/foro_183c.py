"""Lo que contaron los jugadores tras la 1.8.2 (versión 1.8.3, tercera tanda del foro y la issue 78).

- Tu pareja que pasa a buscarte (recogida.py) ya no «se cansa de esperarte» si vais juntos en su coche: si tardáis por
  un atasco o un tiroteo, lo comenta con sus frases, dice que llegaréis más tarde y la cita se ajusta. Con un tiroteo
  cerca se asusta, acelera y te pide salir de ahí.
- Hablar y dar órdenes a quien va contigo en el vehículo (Mayúsculas J al volante o de pasajero): con tu pareja o con
  quien te acompaña de la vida social, la conversación de siempre; con tu banda y tus guardaespaldas, órdenes que valen
  en el combate desde el vehículo: cubrirte, disparar por la ventanilla, no disparar, agacharse, bajarse a esperar y
  volver a subir, y si pueden o no disparar a la policía.
- Tus aliados y la policía: de serie solo disparan a un agente si la policía os dispara (Opciones: nunca, en defensa o
  siempre) o si tú se lo ordenas. Si lo hacen, se dice, y la búsqueda se reparte: lo que hacen por su cuenta en defensa
  te cuenta menos que lo que les mandas tú.
- El laboratorio que arde sin ti (capo.py): se cuenta lo que ha pasado (tus hombres, el laboratorio, la policía que
  investiga) y la búsqueda solo te cae si te relacionan con él (Opciones: nunca, si te relacionan o siempre).
- Dos bandas tuyas con varios protagonistas (vida_protagonista.py): un barrio de la banda de tu otra vida se dice suyo,
  y según la opción se respeta (no se puede conquistar) o se pelea como el de cualquier otra banda; la otra vida se
  entera al volver a ella.

Los números y las frases están en data/datos/foro_183c.json (sección foro_183c), que un mod puede cambiar; el editor
de mods la tiene en «Lo que pidieron los jugadores (1.8.3)». Las frases de los bomberos, la camilla de la ambulancia y la
boda por la iglesia de quien ya está casado también están aquí.
"""
import math
import random

from .ajustes import Ajustes
from .i18n import tr

AJ = Ajustes("foro_183c", {
    # tu pareja, en su coche
    "retraso_minutos": 20,       # minutos del reloj del juego que se corre la cita cuando vais tarde en su coche
    "atasco_segundos": 25,       # segundos casi parados camino de la cita para comentar el atasco
    "atasco_vel": 2,             # metros por segundo por debajo de los que cuenta como parado
    "comenta_cada": 60,          # segundos, como poco, entre un comentario y el siguiente
    "tiroteo_radio": 70,         # metros a los que un tiroteo la asusta
    "huye_segundos": 30,         # segundos que conduce con prisa para salir de ahí
    # las órdenes a los tuyos en el vehículo
    "cubrir_radio": 22, "atacar_radio": 40, "normal_radio": 28, "atacar_acierto": 60, "normal_acierto": 50,
    "agachados_punteria": 80,    # por ciento de puntería que les queda a los enemigos con los tuyos agachados
    "recoger_metros": 25,        # a cuántos metros tienen que estar los que esperan para volver a subir
    "botin_radio": 25,           # metros a tu alrededor en los que tu banda, tus guardaespaldas y quien te acompaña buscan botín
    "botin_recoger": 1.4,        # metros a los que se agachan a cogerlo
    "mascotas_botin_radio": 18,  # lo mismo para cualquier mascota que te acompañe
    "mascotas_botin_recoger": 1.3,
    # tus aliados y la policía
    "policia_defensa_pct": 40,   # por ciento de la búsqueda que te cae cuando tus aliados se defienden de la policía
    "policia_cada": 15,          # segundos entre un aviso y otro de que los tuyos disparan a la policía
    # el laboratorio que arde sin ti
    "lab_relaciona_pct": 25, "lab_desleal_pct": 35, "lab_puntos": 4, "lab_cerca_metros": 120,
    # el bombero apaga su fuego
    "bomberos_manguera_seg": 5,
    # la camilla
    "camilla_segundos": 3, "camilla_vel": 1,
    # la boda por la iglesia de quien ya está casado
    "boda_religiosa_animo": 15, "boda_religiosa_afinidad": 10, "boda_religiosa_prestigio": 1, "boda_religiosa_horas": 3,
}, {
    # tu pareja, en su coche
    "frases_atasco": [tr("{n} resopla: «Vaya atasco. A este paso llegamos más tarde, pero llegamos.»"),
                      tr("{n} tamborilea en el volante: «No se mueve nada. Tranquilidad, que la cita no se va a ningún sitio: llegaremos más tarde.»")],
    "frases_tiroteo": [tr("{n} da un respingo al oír los tiros: «¡Madre mía! Agárrate, que salimos de aquí.» Acelera."),
                       tr("{n} se agacha sobre el volante: «¡Están disparando! Vámonos de aquí ya.» Pisa el acelerador.")],
    "frases_retraso": [tr("{n}: «Se nos ha hecho tarde, pero ya vamos juntos. Llegaremos más tarde; les aviso de que nos guarden el sitio.»"),
                       tr("{n} mira el reloj: «Vamos tarde, qué le vamos a hacer. Llegaremos más tarde y ya está.»")],
    "frases_retraso_tiroteo": [tr("{n}, todavía temblando: «Después del susto, la cita es lo de menos. Llegaremos más tarde.»")],
    "frases_retraso_viene": [tr("{n} te escribe: «Me he liado con el tráfico, pero ya llego. Llegaremos más tarde, no pasa nada.»")],
    # las órdenes
    "frases_cubrir": [tr("{n}: «Te cubrimos. Al que asome, se lo quitamos de encima.»")],
    "frases_atacar": [tr("{n} baja la ventanilla: «A por ellos.»"), tr("{n}: «Ventanillas abajo. Dadles.»")],
    "frases_alto": [tr("{n}: «Armas abajo. Nadie dispara si no lo dices tú.»")],
    "frases_agachados": [tr("{n}: «¡Todos abajo!» Se agachan en los asientos.")],
    "frases_bajar": [tr("{n}: «Aquí te esperamos.» Se bajan del vehículo."), tr("{n}: «Vale, nos quedamos aquí. Avísanos.» Se bajan.")],
    "frases_subir": [tr("{n}: «Ya estamos.» Suben al vehículo."), tr("{n}: «Vamos.» Vuelven a subir.")],
    "frases_policia_si": [tr("{n}: «Entendido: a la policía también.»")],
    "frases_policia_no": [tr("{n}: «A la policía ni tocarla, entendido.»")],
    "frases_normal": [tr("{n}: «Como siempre: si nos atacan, respondemos.»")],
    "frases_botin_si": [tr("{n}: «Vale, iremos recogiendo lo que se caiga por el suelo.»")],
    "frases_botin_si_uno": [tr("{n}: «Vale, iré recogiendo lo que se caiga por el suelo.»")],
    "frases_botin_no": [tr("{n}: «Dejamos el botín del suelo para ti.»")],
    "frases_botin_no_uno": [tr("{n}: «Vale, dejo el botín del suelo para ti.»")],
    "frases_botin_coge": [tr("{n} te trae {cosa}."), tr("{n} recoge {cosa} del suelo.")],
    "frases_mascota_botin_si": [tr("{nombre} se pone a rebuscar por el suelo: algo ha visto."), tr("{nombre} agacha la cabeza y empieza a buscar entre los charcos.")],
    "frases_mascota_botin_no": [tr("{nombre} deja de rebuscar por el suelo y vuelve a tu lado."), tr("Fuera, al lado tuyo: {nombre} no coge nada más del suelo.")],
    "frases_mascota_botin_coge": [tr("{nombre} te trae {cosa}."), tr("{nombre} rebusca un momento y saca {cosa}.")],
    # las mismas órdenes a pie, por la calle (1.8.4, foro)
    "frases_atacar_pie": [tr("{n} saca el arma: «A por ellos.»"), tr("{n}: «Entendido. Al que veamos, le damos.»")],
    "frases_esperar_pie": [tr("{n}: «Aquí te esperamos.» Se quedan donde están."), tr("{n}: «Vale, nos quedamos aquí. Avísanos.»")],
    "frases_venir_pie": [tr("{n}: «Vamos contigo.» Vuelven a tu lado."), tr("{n}: «Ya vamos.» Echan a andar hacia ti.")],
    # tus aliados y la policía
    "frases_aliado_policia": [tr("¡{n} abre fuego contra la policía! {por}"), tr("{n} dispara a los agentes. {por}")],
    # el laboratorio que arde sin ti
    "frases_lab_investiga": [tr("La policía investiga el incendio de {casa}, pero nadie te relaciona con él."),
                             tr("La policía precinta {casa} e investiga. Por ahora, tu nombre no sale.")],
    "frases_lab_relaciona": [tr("La policía investiga el incendio de {casa} y te relaciona con el laboratorio: te buscan."),
                             tr("Un vecino ha hablado: la policía te relaciona con el laboratorio de {casa} y te busca.")],
    # el bombero apaga su fuego
    "frases_bomberos_llegas": [tr("Llegas al incendio de {lugar}. El fuego sigue: abre la manguera con la X y aguanta junto a él hasta apagarlo.")],
    "frases_bomberos_aviso": [tr("Aviso para ti, que vas en el camión: fuego en {nombre}. {situar}. Apágalo con la manguera, con la X.")],
    "frases_bomberos_falta": [tr("El fuego de {lugar} sigue ardiendo: abre la manguera con la X.")],
    # la camilla
    "frases_camilla_pide": [tr("Para la ambulancia y despliega la camilla con la X para subir al herido.")],
    "frases_camilla_pide_hospital": [tr("En urgencias: despliega la camilla con la X para bajar al herido.")],
    "frases_camilla_fuera": [tr("Despliegas la camilla. Los sanitarios suben al herido con cuidado."), tr("Sacas la camilla y la abres junto al herido.")],
    "frases_camilla_lista": [tr("El herido ya está en la camilla: recógela con la X para meterlo en la ambulancia.")],
    "frases_camilla_lista_hospital": [tr("El herido ya está en la camilla, a la puerta de urgencias: recógela con la X.")],
    "frases_camilla_dentro": [tr("Recoges la camilla y la encajas en la ambulancia, con el herido.")],
    "frases_camilla_entregado": [tr("Recoges la camilla vacía: el herido ya está en urgencias.")],
    "frases_camilla_sin": [tr("Despliegas la camilla."), tr("Recoges la camilla.")],
    # la boda por la iglesia de quien ya está casado por lo civil
    "frases_boda_religiosa_entrada": [tr("Entráis juntos, ya casados por lo civil, y {pareja} te aprieta la mano. Hoy lo celebráis ante el altar.")],
    "frases_boda_religiosa_homilia": [tr("{cura} sonríe: «Ya os disteis el sí ante el juez. Hoy venís a pedir que ese sí tenga raíces.»")],
    "frases_boda_religiosa_hecha": [tr("Os habéis casado por la iglesia en {iglesia}. {pareja} no deja de sonreír: ahora sí, como siempre lo soñasteis.")],
    # dos bandas tuyas
    "frases_barrio_otra_vida": [tr("{barrio} es de {banda}, la banda de tu otra vida, {n}. Mientras se respeten tus vidas, no se conquista.")],
    "frases_barrio_ganado_otra": [tr("{barrio} ya no es de {banda}: lo has ganado para tu banda. {n} se enterará al volver a su vida.")],
    "frases_aviso_perdido": [tr("Mientras no estabas, la banda de tu otra vida, {otro}, te quitó {barrio}.")],
})

ORDENES = ("", "cubrir", "atacar", "alto", "agachados")


# ====================================================================== tu pareja, en su coche
def _pareja(p, q=None):
    from . import recogida
    c = recogida.es_suyo(p)
    if c is None or (q is not None and c.get("pareja") != q["con"]):
        return None
    return c


def te_lleva(p, q):
    """¿Va tu pareja a por ti, o vais ya juntos en su coche, a esta cita? Entonces no hay plantón que valga."""
    c = _pareja(p, q)
    return c is not None and c["estado"] in ("espera", "viene", "contigo")


def hay_tiroteo(p, x=None, y=None, radio=None):
    """¿Hay tiros cerca? Alguien armado que ataca, o has disparado tú hace un momento."""
    if x is None:
        x, y = p.pos()
    radio = AJ("tiroteo_radio") if radio is None else radio
    if p.t - getattr(p, "_t_disparo_delito", -999.0) < 4:
        return True
    return any(e.hostil and not e.muerto and getattr(e, "activo", False) and getattr(e, "ha_resistido", False) and e.dist(x, y) < radio
               for e in p.personas)


def retrasar(p, q):
    """Ibais tarde y la hora ha pasado: la cita se corre y lo dice, según lo que os ha retrasado."""
    from . import encuentros
    c = _pareja(p, q)
    q["min"] = encuentros.ahora(p) + AJ.entero("retraso_minutos")
    q["avisado"] = True
    q["retrasos"] = int(q.get("retrasos", 0)) + 1
    if c is not None and c["estado"] == "contigo":
        clave = "frases_retraso_tiroteo" if p.t - c.get("t_tiroteo", -999.0) < 120 else "frases_retraso"
        p.decir(AJ.frase(clave, n=q["nombre"]))
    else:
        p.son("movil", cat="interfaz", vol=0.5)
        p.decir(AJ.frase("frases_retraso_viene", n=q["nombre"]))


def en_camino(p, dt=1.0):
    """Cada segundo, con tu pareja al volante: comenta el atasco y reacciona a un tiroteo."""
    c = _pareja(p)
    if c is None or c["estado"] != "contigo" or p.j.veh is not c.get("veh"):
        return
    v = c["veh"]
    n = c["nombre"]
    if hay_tiroteo(p, v.x, v.y):
        if p.t - c.get("t_tiroteo", -999.0) > AJ("comenta_cada"):
            c["t_tiroteo"] = p.t
            c["huye_hasta"] = p.t + AJ("huye_segundos")
            p.son("panico", vol=0.5)
            p.decir(AJ.frase("frases_tiroteo", n=n))
        return
    if p.gps and abs(v.vel) < AJ("atasco_vel"):
        c["parado"] = c.get("parado", 0.0) + dt
    else:
        c["parado"] = 0.0
    if c["parado"] >= AJ("atasco_segundos") and p.t - c.get("t_comenta", -999.0) > AJ("comenta_cada"):
        c["t_comenta"] = p.t
        c["parado"] = 0.0
        p.decir(AJ.frase("frases_atasco", n=n))


def huye(p):
    """¿Va tu pareja con prisa para salir de un tiroteo? El piloto corre más, pero para en los semáforos."""
    c = _pareja(p)
    return bool(c and c.get("huye_hasta", -1.0) > p.t)


# ====================================================================== quién va contigo y las órdenes
def aliados_contigo(p):
    """Los tuyos que viajan en tu vehículo: los de tu banda y tus guardaespaldas (no los que esperan ni los de un golpe)."""
    return [a for a in p.personas if a.tipo == "aliado" and not a.muerto and getattr(a, "puesto", None) is None and getattr(a, "espera", None) is None]


def aliados_esperando(p):
    return [a for a in p.personas if a.tipo == "aliado" and not a.muerto and getattr(a, "espera", None) is not None]


def _nombre(a):
    return getattr(a, "nombre", "") or tr("Uno de los tuyos")


def _orden(p, modo, clave):
    lista = aliados_contigo(p)
    p.orden_aliados = modo
    p.son("orden_acompanantes", cat="interfaz", vol=0.7)
    p.decir(AJ.frase(clave, n=_nombre(lista[0]) if lista else tr("Los tuyos")), True)


def _botin(p, activo):
    from . import botin_companeros
    botin_companeros.alternar_tuyos(p, activo)


def orden_policia(p, si):
    p.orden_policia = bool(si)
    lista = aliados_contigo(p) or aliados_esperando(p)
    p.son("orden_acompanantes", cat="interfaz", vol=0.7)
    p.decir(AJ.frase("frases_policia_si" if si else "frases_policia_no", n=_nombre(lista[0]) if lista else tr("Los tuyos")), True)


def bajar(p):
    lista = aliados_contigo(p)
    if not lista:
        return
    if p.j.veh is None:                                          # a pie: se quedan donde están (1.8.4, foro)
        for a in lista:
            a.espera = (a.x, a.y)
        p.son("orden_acompanantes", cat="interfaz", vol=0.7)
        p.decir(AJ.frase("frases_esperar_pie", n=_nombre(lista[0])) + " " + tr("Con Mayúsculas J, Venid conmigo, vuelven a tu lado."), True)
        return
    x, y = p.pos()
    for k, a in enumerate(lista):
        a.espera = p.mundo.punto_libre(x + 1.5 + k, y + 1.5)
        a.x, a.y = a.espera
    if p.j.veh is not None and hasattr(p, "pas_puertas"):
        p.pas_puertas(p.j.veh, cuantos=len(lista))
    p.son("orden_acompanantes", cat="interfaz", vol=0.7)
    p.decir(AJ.frase("frases_bajar", n=_nombre(lista[0])) + " " + tr("Con Mayúsculas J, cuando pases a su lado, vuelven a subir."), True)


def subir(p):
    lista = aliados_esperando(p)
    if not lista:
        return
    if p.j.veh is None:                                          # a pie: vuelven andando a tu lado, estén donde estén (1.8.4, foro)
        for a in lista:
            a.espera = None
        p.son("orden_acompanantes", cat="interfaz", vol=0.7)
        p.decir(AJ.frase("frases_venir_pie", n=_nombre(lista[0])), True)
        return
    x, y = p.pos()
    cerca = [a for a in lista if a.dist(x, y) <= AJ("recoger_metros")]
    if not cerca:
        a = min(lista, key=lambda a: a.dist(x, y))
        p.app.son("error")
        p.decir(tr("Los que esperan están lejos: {situar}. Acércate a menos de {m} metros.").format(
            situar=p.situar(a.espera[0], a.espera[1], tr("Están")), m=AJ.entero("recoger_metros")), True)
        return
    for a in cerca:
        a.espera = None
    if p.j.veh is not None and hasattr(p, "pas_puertas"):
        p.pas_puertas(p.j.veh, cuantos=len(cerca))
    p.son("orden_acompanantes", cat="interfaz", vol=0.7)
    p.decir(AJ.frase("frases_subir", n=_nombre(cerca[0])), True)


def _con_quien(p):
    """(pid, nombre) de tu pareja o de quien te acompaña de la vida social, si va contigo en el vehículo."""
    a = getattr(p, "acompanante", None)
    if a:
        return a["pid"], a["nombre"]
    c = _pareja(p)
    if c is not None and c["estado"] == "contigo" and p.j.veh is c.get("veh"):
        return c["pareja"], c["nombre"]
    return None, ""


def menu_viaje(p):
    """Mayúsculas J: hablar con quien va contigo y dar órdenes a los tuyos. En el vehículo y, desde la 1.8.4, también a pie,
    por la calle (foro): antes a pie la misma tecla solo miraba la ropa de otro jugador."""
    from .menus import Menu, Opcion
    app = p.app
    a_pie = p.j.veh is None
    if getattr(p, "en_servidor", False) and not aliados_contigo(p) and not aliados_esperando(p) and not a_pie:
        app.son("error")
        p.decir(tr("En un servidor en línea no viaja nadie de tu vida social contigo: las órdenes son para tu banda y tus guardaespaldas."), True)
        return None

    def cerrar_y(f):
        def g():
            app.cerrar(m)
            f()
        return g

    def ops():
        lista = p.sis.policia_servicio.opciones_emisora(Opcion, cerrar_y)      # de servicio como policía, la emisora: pedir refuerzos
        lista += p.sis.banda_chofer.opciones_viaje(cerrar_y)      # conduce uno de los tuyos: adónde, seguir, perder a la policía... (issue 139)
        if p.chofer_conduce() and not p.sis.banda_chofer.conduce():      # los de tu banda ya tienen sus órdenes
            lista.append(Opcion(tr("Pedirle que vaya más o menos deprisa"), p.chofer_pide_estilo,
                                ayuda=tr("Quien te lleva conduce a su manera: a velocidad de ciudad y parando en rojo. Cada vez que pulsas Intro cambia: deprisa, pero parando en rojo; a toda prisa, "
                                         "sin parar en los semáforos; o sin prisa otra vez. También con Mayúsculas Y. Vale para este viaje, y no toca cómo conduce el piloto del GPS.")))
        pid, nombre = _con_quien(p)
        if pid:
            from . import menus_adultos
            lista.append(Opcion(tr("Hablar con {n}").format(n=nombre), cerrar_y(lambda: menus_adultos.vida_social(p, directo=pid)),
                                ayuda=tr("La conversación de siempre, como en su ficha de Vida social: charlar un rato, decirle lo que quieras con tus palabras o proponer un plan.")))
        va = aliados_contigo(p)
        if va:
            actual = {"": tr("como siempre"), "cubrir": tr("cubriéndote"), "atacar": tr("disparando a los enemigos") if a_pie else tr("disparando por la ventanilla"),
                      "alto": tr("sin disparar"), "agachados": tr("agachados")}.get(getattr(p, "orden_aliados", ""), tr("como siempre"))
            lista.append(Opcion(tr("Van contigo {k} de los tuyos, {como}").format(k=len(va), como=actual),
                                ayuda=tr("Tu banda y tus guardaespaldas que van a tu lado, y la última orden que les has dado.") if a_pie else
                                tr("Tu banda y tus guardaespaldas que viajan en el vehículo, y la última orden que les has dado. Las órdenes siguen al bajar.")))
            lista += [
                Opcion(tr("Cubridme"), cerrar_y(lambda: _orden(p, "cubrir", "frases_cubrir")),
                       ayuda=tr("Solo disparan a quien se os echa encima, muy cerca. Así no empiezan ellos una pelea."))]
            lista += p.sis.arsenal.opciones_viaje(Opcion, cerrar_y)          # una orden para uno solo (arsenal_banda.py, 1.8.5)
            if a_pie:
                lista.append(Opcion(tr("Disparad a los enemigos"), cerrar_y(lambda: _orden(p, "atacar", "frases_atacar_pie")),
                                    ayuda=tr("Disparan a todos los enemigos que tengan a tiro, más lejos y con más puntería, también a los de una banda que aún no os ha visto.")))
            else:
                lista.append(Opcion(tr("Disparad a los enemigos por la ventanilla"), cerrar_y(lambda: _orden(p, "atacar", "frases_atacar")),
                                    ayuda=tr("Disparan a todos los enemigos que tengan a tiro, más lejos y con más puntería, también a los de una banda que aún no os ha visto.")))
            lista.append(Opcion(tr("No disparéis"), cerrar_y(lambda: _orden(p, "alto", "frases_alto")),
                                ayuda=tr("Nadie dispara hasta que des otra orden, aunque os ataquen.")))
            if not a_pie:
                lista.append(Opcion(tr("Agachaos"), cerrar_y(lambda: _orden(p, "agachados", "frases_agachados")),
                                    ayuda=tr("Se agachan en los asientos y no disparan: a los enemigos les cuesta más acertar al vehículo.")))
            lista.append(Opcion(tr("Como siempre: si os atacan, responded"), cerrar_y(lambda: _orden(p, "", "frases_normal")),
                                ayuda=tr("Lo de serie: disparan a quien os ataca, a una distancia normal.")))
            if a_pie:
                lista.append(Opcion(tr("Esperad aquí"), cerrar_y(lambda: bajar(p)),
                                    ayuda=tr("Se quedan donde están mientras tú sigues. Para que vuelvan a tu lado, elige Venid conmigo con Mayúsculas J.")))
            else:
                lista.append(Opcion(tr("Bajaos y esperad aquí"), cerrar_y(lambda: bajar(p)),
                                    ayuda=tr("Se bajan y se quedan donde estáis. Para que vuelvan a subir, pasa a su lado y elige Subid con Mayúsculas J.")))
        if va or aliados_esperando(p):
            if getattr(p, "orden_policia", False):
                lista.append(Opcion(tr("Dejad en paz a la policía"), cerrar_y(lambda: orden_policia(p, False)),
                                    ayuda=tr("Vuelven a lo que diga Opciones, Combate y dificultad: tus aliados y la policía.")))
            else:
                lista.append(Opcion(tr("Disparad también a la policía"), cerrar_y(lambda: orden_policia(p, True)),
                                    ayuda=tr("Atacan a los agentes que tengan a tiro. Lo que hagan por orden tuya cuenta para tu búsqueda como si lo hicieras tú.")))
        if a_pie and (va or getattr(p, "acompanante", None)):
            if getattr(p, "orden_recoge_botin", False):
                texto = tr("Deja de recoger lo que se caiga por el suelo") if not va else tr("Dejad de recoger lo que se caiga por el suelo")
                ayuda = tr("Vuelve a seguirte sin desviarse a por el botín. Lo que ya se haya echado al bolsillo, tuyo es.") if not va else \
                        tr("Vuelven a seguirte sin desviarse a por el botín. Lo que ya se hayan echado al bolsillo, tuyo es.")
                lista.append(Opcion(texto, cerrar_y(lambda: _botin(p, False)), ayuda=ayuda))
            else:
                texto = tr("Recoge lo que se caiga por el suelo") if not va else tr("Recoged lo que se caiga por el suelo")
                lista.append(Opcion(texto, cerrar_y(lambda: _botin(p, True)),
                                    ayuda=tr("A pie, tu pareja o quien te acompañe, y la gente de tu banda y tus guardaespaldas, recogen el dinero, la munición, las armas y los objetos de valor que haya cerca de ti. La munición solo si ya llevas el arma, y las armas solo si no las tenías. "
                                             "En un servidor en línea siguen las reglas del servidor: no aparecen armas ni objetos de valor caídos.")))
        esperan = aliados_esperando(p)
        if esperan and a_pie:
            lista.append(Opcion(tr("Venid conmigo: {k} de los tuyos te esperan").format(k=len(esperan)), cerrar_y(lambda: subir(p)),
                                ayuda=tr("Dejan de esperar y vuelven andando a tu lado, estén donde estén.")))
        elif esperan:
            lista.append(Opcion(tr("Subid: {k} de los tuyos te esperan").format(k=len(esperan)), cerrar_y(lambda: subir(p)),
                                ayuda=tr("Vuelven a subir los que esperan cerca, a menos de {m} metros.").format(m=AJ.entero("recoger_metros"))))
        if a_pie and hasattr(p, "online_activo") and p.online_activo():
            lista.append(Opcion(tr("Cómo va vestido el jugador de al lado"), cerrar_y(p.mirar_jugador),
                                ayuda=tr("Dice la ropa del jugador más cercano y, en un servidor con canales de rol, su ficha si la ha escrito.")))
        if not lista:
            lista.append(Opcion(tr("No va nadie contigo") if a_pie else tr("No va nadie contigo en el vehículo"),
                                ayuda=tr("Con alguien de tu vida social que te acompaña, tu banda o tus guardaespaldas a tu lado, aquí hablas con ellos o les das órdenes. "
                                         "Los guardaespaldas se llaman desde el móvil, en Servicios.") if a_pie else
                                tr("Con tu pareja, alguien de tu vida social, tu banda o tus guardaespaldas a bordo, aquí hablas con ellos o les das órdenes.")))
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return lista
    m = Menu(app, tr("Quién va contigo"), ops, intro=tr("Hablar con quien va contigo y dar órdenes a los tuyos") if a_pie else tr("Hablar con quien viaja contigo y dar órdenes a los tuyos"))
    app.abrir(m)
    return m


def hay_tuyos_a_pie(p, metros=None):
    """¿Va alguien contigo por la calle? Tu banda o tus guardaespaldas a tu lado (o esperando una orden), o quien te acompaña
    de la vida social. Con metros, solo si está a esa distancia o menos."""
    x, y = p.pos()
    if any(metros is None or a.dist(x, y) <= metros for a in aliados_contigo(p)):
        return True
    if metros is None and aliados_esperando(p):
        return True
    a = getattr(p, "acompanante", None)
    return bool(a) and (metros is None or math.hypot(a.get("x", x) - x, a.get("y", y) - y) <= metros)


def mayus_j_a_pie(p):
    """Mayúsculas J a pie (1.8.4, foro): las órdenes a los tuyos, como en el vehículo. Jugando con amigos o en un servidor y
    sin nadie tuyo cerca, lo de antes: cómo va vestido el jugador de al lado (que también está en el menú)."""
    if hasattr(p, "online_activo") and p.online_activo() and not hay_tuyos_a_pie(p):
        return p.mirar_jugador()
    return menu_viaje(p)


# ====================================================================== tus aliados en el combate
def radio_y_acierto(p):
    modo = getattr(p, "orden_aliados", "")
    if modo == "cubrir":
        return AJ("cubrir_radio"), AJ("normal_acierto") / 100.0
    if modo == "atacar":
        return AJ("atacar_radio"), AJ("atacar_acierto") / 100.0
    return AJ("normal_radio"), AJ("normal_acierto") / 100.0


def no_disparan(p):
    return getattr(p, "orden_aliados", "") in ("alto", "agachados")


def contra_policia(p, e):
    """¿Puede un aliado tuyo disparar a este agente? Si se lo has mandado, o según Opciones: nunca, si la policía os
    dispara (de serie), o siempre, como antes de la 1.8.3."""
    if getattr(p, "orden_policia", False):
        return True
    modo = p.cfg["aliados_policia"]
    if modo == "siempre":
        return True
    if modo == "defensa":
        return bool(getattr(e, "ha_resistido", False)) and p.j.estrellas >= 2
    return False


def es_deporte(p, e):
    """¿Es un rival de deporte o de una pelea a puñetazos? El del ring o la jaula del gimnasio (deportivo), cualquiera de una
    misión que se pelea solo con los puños (los torneos, la pelea clandestina), y al que solo hay que asustar o es inofensivo.
    Tus aliados no le disparan: antes los guardaespaldas le metían un tiro al rival del ring (1.8.3, foro)."""
    if getattr(e, "deportivo", False) or getattr(e, "inofensivo", False) or getattr(e, "intimidar", False):
        return True
    m = getattr(p, "mision", None)
    return bool(m and (m.get("def") or {}).get("solo_punos") and e.tipo == "enemigo")


def vale_como_blanco(p, a, e, radio):
    if not (e.hostil and not e.muerto and e.activo and e.dist(a.x, a.y) < radio):
        return False
    if es_deporte(p, e):
        return False
    modo = getattr(p, "orden_aliados", "")
    if e.tipo == "banda" and not getattr(e, "avisado", False) and modo != "atacar":
        return False
    if e.tipo == "policia":
        return contra_policia(p, e)
    if modo == "cubrir":
        return e.dist(*p.pos()) < radio
    return True


def aliado_a_policia(p, a, e):
    """Un aliado tuyo ha disparado a un agente: se dice y te cae la parte de búsqueda que toca."""
    ordenado = getattr(p, "orden_policia", False) or p.cfg["aliados_policia"] == "siempre"
    if p.t - getattr(p, "_t_aviso_aliado_policia", -999.0) > AJ("policia_cada"):
        p._t_aviso_aliado_policia = p.t
        por = tr("Lo has mandado tú: la policía te lo carga entero.") if ordenado else \
            tr("Se defienden porque la policía os dispara: te cae una parte de la búsqueda.")
        p.son("notificacion", cat="interfaz", vol=0.6)
        p.decir(AJ.frase("frases_aliado_policia", n=_nombre(a), por=por))
    factor = 1.0 if ordenado else AJ("policia_defensa_pct") / 100.0
    p.delito(factor, tr("tus aliados disparan a la policía") if ordenado else tr("tus aliados se defienden de la policía"), siempre=True)
    return factor


# ====================================================================== el laboratorio que arde sin ti
def incendio_sin_ti(p, f, l):
    """El laboratorio de una casa tuya ha ardido mientras cocinaba uno de los tuyos. Devuelve lo que se cuenta de la
    policía; la búsqueda te cae si estabas cerca y te han visto, o si te relacionan con él, según Opciones."""
    casa = p.nombre_lugar(l)
    modo = p.cfg["busqueda_laboratorio"]
    cerca = l.mapa == p.mundo.id and math.hypot(l.x - p.pos()[0], l.y - p.pos()[1]) < AJ("lab_cerca_metros")
    if modo == "nunca":
        relaciona = False
    elif modo == "siempre":
        relaciona = True
    else:
        from .capo import AJ as CAPO
        pct = AJ("lab_relaciona_pct") + (AJ("lab_desleal_pct") if int(f.get("lealtad", 50)) < CAPO("sisa_lealtad") else 0)
        relaciona = random.random() * 100 < pct
    if cerca and modo != "nunca":
        p.delito(AJ("lab_puntos"), tr("incendio en un laboratorio"))          # estabas allí: si alguien te ve, te ven
        return ""
    if not relaciona:
        return AJ.frase("frases_lab_investiga", casa=casa)
    p.delito(AJ("lab_puntos"), None, siempre=True)
    p._ultimo_delito = (tr("te relacionan con el laboratorio que ardió en {casa}").format(casa=casa), p.t)
    return AJ.frase("frases_lab_relaciona", casa=casa)


# ====================================================================== dos bandas tuyas, con varios protagonistas
def otra_vida_de_barrio(p, bid):
    """El otro protagonista cuya banda tiene ese barrio, o None."""
    if getattr(p, "en_servidor", False) or bid in p.j.territorios:
        return None
    for o in getattr(p, "vp_otros", None) or []:
        if bid in ((o.get("jugador") or {}).get("territorios") or []):
            return o
    return None


def banda_de_otra_vida(p, o):
    jd = o.get("jugador") or {}
    return str(jd.get("banda_nombre") or "") or tr("la banda de {n}").format(n=p.vp_nombre_otro(o))


def respetar(p):
    return p.cfg["barrios_otras_vidas"] != "rivales"


def motivo_barrio(p, b):
    """Por qué no puedes ir a por este barrio (es de tu otra vida y se respetan), o vacío."""
    o = otra_vida_de_barrio(p, b["id"])
    if o is None or not respetar(p):
        return ""
    return AJ.frase("frases_barrio_otra_vida", barrio=b["nombre"], banda=banda_de_otra_vida(p, o), n=p.vp_nombre_otro(o)) + " " + \
        tr("Lo puedes cambiar en Opciones, Vida, reputación y consecuencias: tus otras vidas en los barrios.")


def al_conquistar(p, bid, nombre=""):
    """Has ganado un barrio: si era de la banda de tu otra vida, lo pierde ella y se entera al volver a su vida."""
    o = otra_vida_de_barrio(p, bid) if bid not in p.j.territorios else None
    if o is None:
        for x in getattr(p, "vp_otros", None) or []:
            if bid in ((x.get("jugador") or {}).get("territorios") or []):
                o = x
                break
    if o is None:
        return ""
    jd = o["jugador"]
    jd["territorios"] = [t for t in jd.get("territorios") or [] if t != bid]
    mia = p.j.banda_nombre or tr("la banda de {n}").format(n=f"{p.j.nombre} {p.j.apellido}".strip())
    bb = jd.get("barrios_banda")
    if not isinstance(bb, dict):
        bb = jd["barrios_banda"] = {}
    bb[bid] = mia
    o.setdefault("avisos_vida", []).append(AJ.frase("frases_aviso_perdido", otro=f"{p.j.nombre} {p.j.apellido}".strip(), barrio=nombre or bid))
    texto = AJ.frase("frases_barrio_ganado_otra", barrio=nombre or bid, banda=banda_de_otra_vida(p, o), n=p.vp_nombre_otro(o))
    p.decir(texto)
    return texto


def avisos_al_volver(o):
    """Lo que le ha pasado a esta vida mientras llevabas otra (los barrios que le quitó tu otra banda). Se dice una vez."""
    avisos = [str(x) for x in (o.pop("avisos_vida", None) or []) if x]
    return " ".join(avisos)
