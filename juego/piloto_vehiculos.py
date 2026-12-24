"""El piloto del GPS en todos los vehículos (issue 156): barcos, lanchas, helicópteros y avionetas, no solo en tierra.

El piloto del GPS de los coches (conduccion.py) va por las calles. Para lo que navega o vuela está este: el barco va solo
hasta el destino rodeando la tierra, y el aparato en el aire vuela hasta él y se para encima. Con la opción
«piloto_todos», que es lo de serie, funciona sin trucos (con sus trucos, también): se pone con la Y y se marca el destino
en el GPS. Despegar y aterrizar siguen siendo cosa tuya; en una travesía en vuelo entre localidades está su propio piloto
automático, el Tabulador.

Su estado es explícito (Piloto, en v.piloto_gps): la ruta que le queda, el punto al que va, el radio de llegada, el rumbo
que quiere, el tope del acelerador y, si se ha parado o quitado, por qué. Así se comporta igual en un servidor en línea,
donde la posición del barco puede cambiar sin que la mueva el piloto (al volver tras un corte, si el servidor lo tenía en
otro sitio, un golpe contra otro):
- el timón y el acelerador van suaves, con un giro y un cambio de velocidad máximos por segundo, así que un salto de la
  posición no le hace dar bandazos;
- si el barco aparece lejos de donde lo dejó, retoma la ruta por el punto más cercano que tenga por delante, o la
  vuelve a calcular desde donde está, sin volver atrás;
- cualquier flecha o el Espacio le quitan el mando al momento (motivo «mano»); la Y lo vuelve a poner;
- espera, diciéndolo, si el motor está apagado o el ancla echada, y sigue solo al arrancar o levarla;
- se para, diciéndolo, si delante hay poca agua o algo que cortaría el paso, si el barco está muy dañado, si se queda sin
  combustible o si no hay camino hasta el destino, y sigue solo cuando se puede;
- al volver a un servidor tras un corte, sigue desde un punto seguro de la ruta o se quita, y lo dice (al_volver).
"""
import math

import pygame

from .i18n import tr

MANUAL = (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT, pygame.K_SPACE)
LIMITE = 0.7                 # el tope del acelerador, en tanto por uno de la velocidad máxima
GIRO = 75.0                  # grados por segundo que gira como mucho el timón
FRENO = 2.0                  # cuántas veces su aceleración frena como mucho
RADIO_PUNTO = 3.0            # metros a los que da por pasado un punto de la ruta, a poca velocidad
TOLERANCIA = 4.0             # metros de diferencia con lo que movió él para saber que alguien ha movido el barco
LEJOS = 40.0                 # metros desde la ruta a los que ya no la retoma: la calcula otra vez
DANADO = 0.2                 # por debajo de esta salud, en tanto por uno, el barco no sigue solo
REINTENTO = 2.0              # segundos entre un intento y otro de buscar camino cuando está parado
MARGEN = 1.5                 # metros de agua que deja a cada lado al acortar la ruta: más cerca de la costa hay poca agua
ORILLA = 4.0                 # metros de agua que deja, si puede, entre la ruta y la costa


def activo(p):
    try:
        return p.cfg["piloto_todos"] is True
    except (KeyError, TypeError):
        return True


def aviso_y(p, v):
    """Lo que se dice al poner el piloto del GPS con la Y en el agua o en el aire. None si no es para esto."""
    if not activo(p):
        return None
    if v.modelo.get("vuela"):
        texto = tr("Piloto del GPS activado: ya en el aire, el aparato vuela solo hasta el destino que marques y se para encima. Para aterrizar, la F. "
                   "Las flechas te devuelven el mando.")
        if p.vuelo_real():
            texto += " " + tr("En las travesías entre localidades está el piloto automático del vuelo, con el Tabulador.")
        return texto
    return tr("Piloto del GPS activado: el barco navega solo hasta el destino que marques en el GPS, rodeando la tierra. Las flechas y Espacio te devuelven el mando.")


class Piloto:
    """Lo que lleva el piloto de un barco o un aparato en cada momento."""

    def __init__(self):
        self.estado = "navega"           # navega, pausado, llegado o cancelado
        self.motivo = ""                 # por qué está pausado o cancelado: motor_apagado, ancla, poca_agua, danado, sin_combustible, sin_camino, mano, sin_destino
        self.clave = None                # el destino para el que es la ruta
        self.destino = None              # (x, y)
        self.ruta = []                   # los puntos que le quedan; el primero es al que va ahora
        self.radio = RADIO_PUNTO         # a cuántos metros da por pasado el punto al que va
        self.rumbo_deseado = None        # hacia dónde quiere ir, en grados
        self.limite = LIMITE             # el tope del acelerador
        self.esperado = None             # dónde dejó el barco en el último paso: si está en otro sitio, lo han movido
        self.correcciones = 0            # cuántas veces lo han movido sin él
        self.t_reintento = 0.0
        self.dicho = ""                  # el último estado que se ha dicho, para no repetirlo
        self.ruta_agua = None            # cómo se busca una ruta por el agua (trucos_mundo._ruta_agua), para rehacerla al volver

    @property
    def punto(self):
        return self.ruta[0] if self.ruta else None


def de(v):
    """El piloto de un vehículo, o None si no lo ha llevado nunca."""
    return getattr(v, "piloto_gps", None)


def _angulo(a, b):
    """De a b, el giro más corto, en grados (de -180 a 180)."""
    return (b - a + 180.0) % 360.0 - 180.0


def _libre(mundo, aire, x, y):
    if aire:
        return True
    if mundo.tipo == "mar":
        return mundo.transitable(x, y)
    return mundo.superficie(x, y) == "agua"


def _paso_libre(mundo, aire, x0, y0, x1, y1, cada=1.0, margen=0.0):
    """¿Se puede ir en línea recta de un punto a otro? Con margen, dejando esos metros de agua a cada lado."""
    n = max(1, int(math.hypot(x1 - x0, y1 - y0) / cada))
    lados = ((0.0, 0.0),) + (((margen, 0.0), (-margen, 0.0), (0.0, margen), (0.0, -margen)) if margen else ())
    return all(_libre(mundo, aire, x0 + (x1 - x0) * k / n + a, y0 + (y1 - y0) * k / n + b) for k in range(1, n + 1) for a, b in lados)


def _decir(p, pil, clave, texto):
    """Dice un cambio de estado una sola vez."""
    if pil.dicho != clave:
        pil.dicho = clave
        p.decir(texto, True, canal="gps")


def _pausar(p, v, pil, motivo, texto):
    if pil.estado != "pausado" or pil.motivo != motivo:
        pil.estado, pil.motivo = "pausado", motivo
        p.app.son("error")
        _decir(p, pil, "pausa:" + motivo, texto)


def _reanudar(p, pil):
    if pil.estado == "pausado":
        pil.estado, pil.motivo = "navega", ""
        _decir(p, pil, "navega", tr("El piloto sigue hacia el destino."))


def _alisar(mundo, aire, desde, ruta):
    """Quita de la ruta los puntos que sobran: desde cada punto, va derecho al más lejano que se ve sin tocar tierra. La rejilla
    de la ruta va en escalera, y seguirla punto a punto haría dar al timón un bandazo en cada peldaño."""
    out, x, y, i = [], desde[0], desde[1], 0
    while i < len(ruta):
        j = i
        while j + 1 < len(ruta) and _paso_libre(mundo, aire, x, y, ruta[j + 1][0], ruta[j + 1][1], margen=MARGEN):
            j += 1
        out.append(ruta[j])
        x, y = ruta[j]
        i = j + 1
    return out


def _calcular(p, v, pil, aire, ruta_agua):
    if aire:
        pil.ruta = [pil.destino]
    else:                                                        # lejos de la costa si se puede; si no (un puerto estrecho), como se pueda
        ruta = ruta_agua(p.mundo, (v.x, v.y), pil.destino, margen=ORILLA) or ruta_agua(p.mundo, (v.x, v.y), pil.destino)
        pil.ruta = _alisar(p.mundo, aire, (v.x, v.y), list(ruta or []))
    pil.t_reintento = REINTENTO
    return bool(pil.ruta)


def _retomar(p, v, pil, aire, ruta_agua):
    """Alguien ha movido el barco: sigue por el punto de la ruta más cercano que tenga por delante, o la calcula de nuevo."""
    pil.correcciones += 1
    if not pil.ruta:
        return _calcular(p, v, pil, aire, ruta_agua)
    cerca = min(range(len(pil.ruta)), key=lambda i: math.hypot(pil.ruta[i][0] - v.x, pil.ruta[i][1] - v.y))
    px, py = pil.ruta[cerca]
    if math.hypot(px - v.x, py - v.y) > LEJOS or not _paso_libre(p.mundo, aire, v.x, v.y, px, py):
        return _calcular(p, v, pil, aire, ruta_agua)
    if cerca + 1 < len(pil.ruta):                               # si ya ha pasado ese punto, al siguiente
        nx, ny = pil.ruta[cerca + 1]
        if math.hypot(nx - v.x, ny - v.y) < math.hypot(nx - px, ny - py) and _paso_libre(p.mundo, aire, v.x, v.y, nx, ny):
            cerca += 1
    del pil.ruta[:cerca]
    return True


def quitar(p, v, motivo, texto=None):
    """El piloto deja el mando: el barco sigue con la velocidad que llevaba, y lo llevas tú."""
    pil = de(v)
    if pil is None or pil.estado == "cancelado":
        return False
    pil.estado, pil.motivo = "cancelado", motivo
    pil.esperado = None
    if texto:
        _decir(p, pil, "cancelado:" + motivo, texto)
    return True


def reanudar(p, v):
    """La Y, con el piloto quitado a mano en este barco o aparato y el piloto del GPS aún puesto: vuelve a llevarlo. True si lo ha hecho."""
    pil = de(v)
    if pil is None or pil.estado != "cancelado" or not p.cfg["piloto_gps"] or not p.gps:
        return False
    pil.estado, pil.motivo, pil.clave, pil.dicho = "navega", "", None, ""
    p.decir(tr("El piloto vuelve a llevarlo hacia {nombre}.").format(nombre=p.gps.get("nombre", tr("el destino"))), True, canal="gps")
    return True


def paso(p, v, dt, teclas, ruta_agua):
    """Un fotograma del piloto en el agua o en el aire. True si este fotograma conduce él."""
    aire = bool(v.modelo.get("vuela"))
    pil = de(v)
    if not p.piloto_puesto() or not p.gps:
        if pil is not None and pil.estado in ("navega", "pausado"):
            quitar(p, v, "sin_destino")
            v.vel = 0.0
        return False
    if pil is None:
        pil = v.piloto_gps = Piloto()
    pil.ruta_agua = ruta_agua
    if any(k in teclas for k in MANUAL):                         # tus manos mandan, al momento y sin pelear
        quitar(p, v, "mano", tr("Tomas el mando: el piloto se quita. La Y lo vuelve a poner."))
        return False
    if pil.estado == "cancelado":
        if pil.motivo == "mano":
            return False
        pil.estado, pil.motivo = "navega", ""                    # se quitó al quitar el destino o el piloto: con los dos puestos, sigue
    if aire and p.vuelo_real() and getattr(v, "fase", "vuelo") != "vuelo":
        return False                                             # despegar y aterrizar, a mano
    g = p.gps
    sigue = g.get("sigue") or g.get("cosa")
    meta = (sigue.x, sigue.y) if sigue is not None and hasattr(sigue, "x") else tuple(g["dest"])
    clave = (p.mundo.id, aire)
    if pil.clave != clave or pil.destino is None or math.hypot(meta[0] - pil.destino[0], meta[1] - pil.destino[1]) > 8.0:
        pil.clave, pil.destino = clave, (float(meta[0]), float(meta[1]))     # un destino que se mueve poco no recalcula nada
        pil.estado, pil.motivo, pil.esperado = "navega", "", None
        if not _calcular(p, v, pil, aire, ruta_agua):
            _pausar(p, v, pil, "sin_camino", tr("El piloto no encuentra un camino por el agua hasta ese destino."))
    elif pil.esperado is not None and math.hypot(v.x - pil.esperado[0], v.y - pil.esperado[1]) > TOLERANCIA and pil.estado != "llegado":
        _retomar(p, v, pil, aire, ruta_agua)
    if pil.estado == "llegado":
        v.vel = 0.0
        pil.esperado = (v.x, v.y)
        return True
    # lo que le hace parar
    vmax = float(v.modelo["vel_max"])
    parar = None
    if not pil.ruta:
        pil.t_reintento -= dt
        if pil.t_reintento <= 0 and _calcular(p, v, pil, aire, ruta_agua):
            _reanudar(p, pil)
        else:
            parar = ("sin_camino", tr("El piloto no encuentra un camino por el agua hasta ese destino."))
    elif getattr(v, "motor_apagado", False):
        parar = ("motor_apagado", tr("El piloto espera: el motor está apagado. {tecla} lo arranca.").format(tecla=p.tecla_motor_txt()))
    elif getattr(v, "ancla", False):
        parar = ("ancla", tr("El piloto espera: el ancla está echada."))
    elif not aire and getattr(v, "salud_max", 0) and v.salud < DANADO * v.salud_max:
        parar = ("danado", tr("El piloto se para: el barco está muy dañado para seguir solo. Llévalo tú a reparar."))
    elif not aire and not p.gastar_combustible(v, dt):
        parar = ("sin_combustible", tr("El piloto se para: no queda combustible."))
    if parar is None and pil.ruta:
        px, py = pil.ruta[0]
        d = math.hypot(px - v.x, py - v.y)
        mira = min(d, max(3.0, abs(v.vel) * 1.5))                # lo que tiene delante, camino del punto al que va
        ex, ey = (v.x + (px - v.x) / d * mira, v.y + (py - v.y) / d * mira) if d > 0.01 else (px, py)
        bloqueado = not aire and not _paso_libre(p.mundo, aire, v.x, v.y, ex, ey)
        if bloqueado and pil.motivo != "poca_agua":
            pil.t_reintento = REINTENTO / 4                      # acaba de verlo: busca otro camino enseguida
        if pil.estado == "pausado" and pil.motivo == "poca_agua" or bloqueado:
            pil.t_reintento -= dt                                # parado por poca agua, no sigue hasta tener otra ruta que esté libre
            bloqueado = True
            if pil.t_reintento <= 0 and _calcular(p, v, pil, aire, ruta_agua):
                px, py = pil.ruta[0]
                d = math.hypot(px - v.x, py - v.y)
                mira = min(d, 3.0)
                bloqueado = d > 0.01 and not _paso_libre(p.mundo, aire, v.x, v.y, v.x + (px - v.x) / d * mira, v.y + (py - v.y) / d * mira)
        if bloqueado:
            parar = ("poca_agua", tr("El piloto se para: delante hay poca agua o algo que corta el paso. Busca otro camino."))
    if parar is not None:
        _pausar(p, v, pil, *parar)
        v.vel = max(0.0, abs(v.vel) - float(v.modelo["acel"]) * FRENO * dt)
        pil.esperado = (v.x, v.y)
        return True
    _reanudar(p, pil)
    # el punto al que va: el radio crece con la velocidad, para no dar vueltas alrededor de un punto que no alcanza girando
    pil.radio = max(RADIO_PUNTO, abs(v.vel) / math.radians(GIRO) * 1.2)
    while len(pil.ruta) > 1 and math.hypot(pil.ruta[0][0] - v.x, pil.ruta[0][1] - v.y) < pil.radio:
        pil.ruta.pop(0)
    tx, ty = pil.ruta[0]
    fx, fy = pil.ruta[-1]
    d = math.hypot(tx - v.x, ty - v.y)
    falta = math.hypot(fx - v.x, fy - v.y)
    if len(pil.ruta) == 1 and falta <= float(g.get("radio") or 12.0):
        v.vel = 0.0
        pil.estado, pil.motivo, pil.esperado = "llegado", "", (v.x, v.y)
        pil.dicho = "llegado"
        p.app.son("llegada")
        p.decir(tr("El piloto se detiene en {nombre}.").format(nombre=g.get("nombre", "")) + (tr(" Para aterrizar, la F.") if aire else ""), True, canal="gps")
        return True
    # el timón: hacia el punto, con un giro máximo por segundo
    pil.rumbo_deseado = math.degrees(math.atan2(tx - v.x, ty - v.y)) % 360
    giro = _angulo(v.rumbo, pil.rumbo_deseado)
    v.rumbo = (v.rumbo + max(-GIRO * dt, min(GIRO * dt, giro))) % 360
    # el acelerador: hasta su tope, más despacio al girar mucho y al acercarse al final, sin tirones
    obj = vmax * pil.limite * (0.35 if abs(giro) > 60 else 1.0)
    obj = min(obj, max(3.0, falta * 0.8))
    acel = float(v.modelo["acel"])
    vel = abs(v.vel)
    vel = min(obj, vel + acel * dt) if vel < obj else max(obj, vel - acel * FRENO * dt)
    v.vel = vel
    paso_ = min(d, vel * dt) if abs(giro) < 1.0 else vel * dt
    rad = math.radians(v.rumbo)
    nx, ny = v.x + math.sin(rad) * paso_, v.y + math.cos(rad) * paso_
    if not _libre(p.mundo, aire, nx, ny):                        # girando, el casco rozaría tierra: recto al punto, que es agua
        nx, ny = v.x + (tx - v.x) / max(d, 0.01) * min(d, paso_), v.y + (ty - v.y) / max(d, 0.01) * min(d, paso_)
    if _libre(p.mundo, aire, nx, ny):
        v.x, v.y = nx, ny
        p.j.stats["metros_coche"] += paso_
    pil.esperado = (v.x, v.y)
    if v.canal:
        v.canal.tono(v.modelo["tono"] * (0.6 + 1.3 * abs(v.vel) / max(1, v.modelo["vel_max"])))
    return True


def al_volver(p):
    """Al volver a un servidor tras un corte: el piloto sigue desde un punto seguro de la ruta, o se quita. Lo que se dice."""
    v = p.j.veh
    pil = de(v) if v is not None else None
    if pil is None or pil.estado not in ("navega", "pausado"):
        return ""
    aire = bool(v.modelo.get("vuela"))
    pil.esperado = None
    if pil.destino is not None and pil.ruta_agua is not None and _calcular(p, v, pil, aire, pil.ruta_agua):
        pil.estado, pil.motivo, pil.dicho = "navega", "", "navega"
        return tr("El piloto sigue hacia el destino desde donde estás.")
    quitar(p, v, "sin_camino")
    v.vel = 0.0
    return tr("El piloto se ha quitado: desde donde estás no encuentra un camino seguro. El barco está parado; llévalo tú o marca otro destino.")


def opciones(si_no):
    return [si_no("piloto_todos", tr("El piloto del GPS también en barcos y aeronaves"),
                  tr("Con sí, que es lo de serie, el piloto del GPS, que se pone con la Y, lleva también los barcos, las lanchas, los helicópteros y las avionetas: "
                     "marca un destino en el GPS y el barco navega solo hasta él rodeando la tierra, o el aparato, ya en el aire, vuela hasta él y se para encima. "
                     "Despegar y aterrizar, con la F, siguen siendo cosa tuya. Las flechas o el Espacio te devuelven el mando al momento, y la Y se lo vuelve a dar. "
                     "Si delante hay poca agua, el barco está muy dañado, se queda sin combustible o no hay camino, se para y lo dice, y sigue solo cuando puede. "
                     "En un servidor en línea, si la posición del barco cambia sin que la mueva él, o al volver tras un corte, sigue desde un punto seguro de la ruta "
                     "o se quita diciéndolo. Con no, el piloto del GPS solo conduce en tierra."))]


def opcion_huida(lista_p, depende=None):
    """En Movimiento y conducción: si el piloto pasa en rojo con la policía detrás (conduccion.piloto_huye)."""
    return lista_p("piloto_huida", tr("Con la policía detrás, el piloto del GPS"),
                   {"con_prisa": tr("con prisa, no para en rojo"), "siempre": tr("no para en rojo en ningún modo"), "no": tr("hace lo que diga su modo, como antes")},
                   tr("Cuando te busca la policía y el piloto del GPS lleva el coche. Con con prisa, que es lo de serie, si lo tienes en el modo con prisa tampoco espera "
                      "en los semáforos, para poder escapar, y lo dice al empezar; en normal sigue parando en rojo. Con no para en rojo en ningún modo, ni en normal: "
                      "corre como con prisa y no espera. Con hace lo que diga su modo, como antes: solo con mucha prisa o temerario se salta los semáforos. "
                      "Con la policía detrás no hay multa por saltarte un semáforo. El modo se cambia con Mayúsculas Y al volante."), depende=depende)


def opcion_avisos(lista_p, depende=None):
    """En Orientación y avisos: lo que se anuncia mientras el piloto del GPS lleva el coche (conduccion.piloto_calla)."""
    return lista_p("piloto_avisos", tr("Con el piloto del GPS llevando el coche, anunciar"),
                   {"todo": tr("los cruces, las calles y los barrios"), "barrios": tr("solo los cambios de barrio"), "nada": tr("ni cruces, ni calles, ni barrios")},
                   tr("Mientras el piloto del GPS conduce hasta un destino, qué se sigue diciendo por el camino. Con los cruces, las calles y los barrios, que es lo de serie, "
                      "como siempre: el cruce que viene, la calle a la que gira y el barrio en el que entras. Con solo los cambios de barrio, se callan los cruces y las calles. "
                      "Con ni cruces, ni calles, ni barrios, el viaje va en silencio hasta llegar. A pie y conduciendo tú se anuncia todo, según las opciones de cruces y de barrios. "
                      "Las indicaciones del GPS, los semáforos y la llegada se siguen diciendo: las primeras tienen su propia opción."), depende=depende)
