"""Salida de voz y braille mediante el lector de pantalla (NVDA, JAWS...) o SAPI."""
from .i18n import tr
import re
import time
from collections import deque

from . import distancias, formato, genero, palabras, registro, sapi
from .voz_turnos import Turnos

# Mientras repasas el historial, los mensajes que llegan no te llevan al final: si no, con el GPS o los partes del día
# hablando, Re Pág se quedaba siempre en el mismo mensaje. Se deja de repasar al llegar al último o tras este rato quieto.
REPASO_PAUSA = 20.0
# Lo mismo que lo último, dicho otra vez antes de estos segundos, no vuelve a entrar en el historial: una tecla que
# contesta siempre lo mismo («Pared.») lo llenaba y tapaba lo que se quería repasar.
REPETIDO = 10.0


# Con poco detalle se quitan las frases que solo explican qué tecla pulsar: quien ya conoce el juego no las necesita.
_INSTRUCCION = re.compile(tr(r"^(Pulsa |Usa las flechas|Abre el móvil|Con la tecla|Intro para|Escape para|Flechas |F1 |Cámbialo|Elige |Para |Puedes |Recuerda)"), re.I)
# Y las demás: las que empiezan por la tecla («Intro lo abre», «La T la apaga», «Con la X subes») o por lo que hay que hacer
# con ella («Mantén Mayúsculas», «Acércate y pulsa»). Al traducirla, como la de arriba: es una expresión regular, y tienen
# que casar solo los principios de frase que nombran una tecla, no «Mantén la calma» ni «Control de la policía».
_CON_TECLA = re.compile(tr(r"^(Mantén (pulsad|Mayúsculas|Control|Intro|Espacio|Tabulador|flecha|la [A-ZÑ]\b)|Cualquier (flecha|tecla)|Usa (el radar|las? teclas?|la [A-ZÑ]\b)"
                           r"|(También |Y )?con (la [A-ZÑ]\b|las flechas|flecha|Mayúsculas|Control [A-Z0-9]|Control y|Control\+|Alt |Intro|Escape|el espacio|Espacio|Tabulador|F\d)|También sirven? (la |Escape|Intro|Espacio|Control|Tabulador)"
                           r"|(Intro|Escape(?! de)|Tabulador|Retroceso|Suprimir|Mayúsculas|Re Pág|Av Pág|Espacio(?! libre| abierto| para (mucha|guardar))|F\d+) |Control (y |con )?([A-Z0-9]\b|F\d|Re |Av |Intro|flecha|la )"
                           r"|Flecha |La (tecla )?[A-ZÑ]\b |La tecla |(Acércate|Ponte|Quédate|Cuando )[^.,]*,? (y )?pulsa )"), re.I)


def partir_frases(texto):
    """Las frases de un mensaje, por donde acaba cada una; en chino, detrás de su punto no hay espacio."""
    return [f for f in re.split(r"(?<=[.!?])\s+|(?<=[。！？])\s*", texto) if f]


def primera_frase(texto):
    """Lo que ha pasado, sin lo que viene detrás a explicarlo."""
    return next(iter(partir_frases(texto)), texto)


# Los canales que pueden hablar con una voz de Windows aparte, en paralelo al lector de pantalla: la radio de la policía
# (la del escáner y la emisora de servicio) y el GPS (indicaciones, cruces, llegada y piloto). Cada uno con su opción
# voz_canal_<nombre> («lector» o «windows») y su velocidad y volumen (voz_canal_<nombre>_velocidad, _volumen).
CANALES = ("policia", "gps")
# Y lo demás que pasa, por si se quiere oír aunque el lector se calle al pulsar teclas: los cruces, los avisos y el combate.
# Cada uno se elige aparte (voz_canal_cruces, _avisos, _combate), pero los tres comparten una sola voz, la de «avisos»,
# con su cola: tres voces a la vez no se entenderían.
CANALES_AVISOS = ("cruces", "avisos", "combate")
# Los canales de opción que se miran, en orden, para un canal: un cruce al volante lo dice la voz de los cruces, si se ha
# elegido, y si no, la del GPS.
_ELIGE = {"cruces_gps": ("cruces", "gps")}
# Cuántos segundos vale un aviso que espera turno en su canal, y si lo nuevo deja sin valor lo que espera (el GPS solo
# necesita su última indicación; la radio de la policía dice cosas distintas y no se pierde ninguna mientras valga).
CANAL_CADUCA = {"policia": 30.0, "gps": 8.0, "avisos": 20.0}
CANAL_SOLO_ULTIMO = {"policia": False, "gps": True}
CANAL_COLA = 6                   # avisos esperando como mucho en un canal: si llegan más, se va el más antiguo


_AVISADOS = set()


def _anotar(clave, texto):
    """Apunta en el registro un fallo de la voz solo la primera vez: estas comprobaciones se hacen en cada fotograma."""
    if clave not in _AVISADOS:
        _AVISADOS.add(clave)
        registro.excepcion("voz", texto)


def _sapi_hablando(salida):
    """¿Está hablando esa voz de Windows? None si no se puede saber."""
    try:
        return int(salida.object.Status.RunningState) == 2         # 1, ha acabado; 2, está hablando (SAPI)
    except Exception:
        _anotar("estado", "No se puede saber si la voz de Windows de un canal está hablando")
        return None


def _llevar(salida, por_donde):
    """Lleva una voz de Windows a la salida por la que suena el juego (sapi.py). Un lector de pantalla no tiene con qué: va
    por la suya, salvo la voz de Windows que haga de lector cuando no hay ninguno abierto."""
    if por_donde is None or salida is None:
        return
    for s in getattr(salida, "outputs", None) or (salida,):
        llevar = getattr(s, "llevar_a", None)
        if llevar is not None:
            llevar(por_donde())


class CanalVoz:
    """Un canal con su propia voz de Windows, aparte del lector de pantalla: habla a la vez que él, sin cortarle ni que
    él le corte. Tiene su cola: un aviso espera a que acabe el anterior del canal, salvo que se pida interrumpir, y se
    tira el que ya no vale (ha esperado más de lo que vale, o, en el GPS, ha llegado una indicación más nueva)."""

    def __init__(self, nombre, crear=None):
        self.nombre = nombre
        self.caduca = CANAL_CADUCA.get(nombre, 15.0)
        self.solo_ultimo = CANAL_SOLO_ULTIMO.get(nombre, False)
        self.cola = deque()
        self.salida = None
        self.ajustes = None
        self._crear = crear or sapi.nueva
        self._fallo = False
        self.voz = ""                   # qué voz de Windows, por su nombre; vacío, la que tenga puesta Windows
        self.por_donde = None           # función() que dice por qué salida suena el juego: la voz va por la misma

    def abrir(self):
        """La voz de Windows del canal, abierta la primera vez que hace falta. None si no se puede abrir."""
        if self.salida is None and not self._fallo:
            try:
                self.salida = self._crear()
            except Exception:
                registro.excepcion("voz", "No se pudo abrir la voz de Windows del canal %s; va por el lector" % self.nombre)
                self._fallo = True
                return None
            self.seguir_salida()                 # antes de hablar: la primera frase, también por los cascos
            if self.ajustes is not None:
                a, self.ajustes = self.ajustes, None
                self.ajustar(*a)
            if self.voz:
                try:
                    self.salida.set_voice(self.voz)
                except Exception:                # se desinstaló, o las opciones vienen de otro equipo: habla la de Windows
                    registro.excepcion("voz", "No está la voz de Windows elegida para el canal %s; habla la de Windows" % self.nombre)
        return self.salida

    def seguir_salida(self):
        _llevar(self.salida, self.por_donde)

    def elegir_voz(self, nombre):
        """Cambia la voz del canal: se vuelve a abrir con ella la próxima vez que hable."""
        if nombre != self.voz:
            self.callar()
            self.voz, self.salida = nombre, None

    def ajustar(self, velocidad, tono, volumen):
        if (velocidad, tono, volumen) == self.ajustes:
            return
        self.ajustes = (velocidad, tono, volumen)
        s = self.salida
        if s is None:
            return
        for poner, valor, minimo, maximo in ((getattr(s, "set_rate", None), velocidad, -10, 10), (getattr(s, "set_pitch", None), tono, -10, 10),
                                             (getattr(s, "set_volume", None), volumen, 0, 100)):
            try:
                if poner is not None:
                    poner(max(minimo, min(maximo, int(valor))))
            except Exception:
                _anotar("ajuste", "La voz de Windows de un canal no acepta su velocidad, tono o volumen")

    def poner(self, texto, interrumpir=False, ahora=None, delante=False):
        """Un aviso al canal; con `delante`, antes que los que esperan. Devuelve False si la voz del canal no se puede abrir (entonces lo dice el lector)."""
        if self.abrir() is None:
            return False
        ahora = time.monotonic() if ahora is None else ahora
        if interrumpir:
            self.cola.clear()
            return self._hablar(texto, True)
        if self.solo_ultimo:
            self.cola.clear()                                    # lo que esperaba ya no vale: va lo nuevo
        if delante:
            self.cola.appendleft((texto, ahora))
        else:
            self.cola.append((texto, ahora))
        while len(self.cola) > CANAL_COLA:
            if delante:
                self.cola.pop()                                  # lo que llega con prioridad no puede ser lo que se tire
            else:
                self.cola.popleft()
        self.avanzar(ahora)
        return True

    def avanzar(self, ahora=None):
        """Si el canal está callado, dice el siguiente aviso que aún vale. Se llama en cada fotograma (Voz.paso)."""
        if not self.cola or self.salida is None or _sapi_hablando(self.salida):
            return
        ahora = time.monotonic() if ahora is None else ahora
        while self.cola:
            texto, t = self.cola.popleft()
            if ahora - t <= self.caduca:
                self._hablar(texto, False)
                return

    def _hablar(self, texto, interrumpir):
        try:
            self.salida.speak(texto, interrupt=interrumpir)
            return True
        except Exception:
            registro.excepcion("voz", "La voz de Windows del canal %s falló al hablar" % self.nombre)
            return True

    def callar(self):
        self.cola.clear()
        if self.salida is not None:
            try:
                self.salida.silence()
            except Exception:
                _anotar("callar_" + self.nombre, "La voz de Windows del canal %s no se pudo callar" % self.nombre)


def _pulir(texto):
    texto = genero.resolver(str(texto))          # «Bienvenid[o|a]» queda como le corresponde al protagonista
    texto = palabras.pulir(texto)                # en otro idioma, ninguna palabra suelta en español
    return formato.en_moneda(texto)              # el dinero, en la moneda de donde estás (sin una propia, tal cual)


def resumir(texto, entero=None):
    """El mismo mensaje sin las frases de instrucciones. Si todo eran instrucciones, se deja como estaba.
    Lo que va en `entero` se dice siempre, aunque empiece como una instrucción: el nombre de la opción de un menú
    («Puedes atacar a la gente de la calle: sí») o la explicación que se ha pedido con F1."""
    hueco = "\x00"
    if entero and entero in texto:
        texto = texto.replace(entero, hueco, 1)
    else:
        entero = None
    partes = partir_frases(texto)
    quedan = [f for f in partes if hueco in f or not (_INSTRUCCION.match(f) or _CON_TECLA.match(f))]
    dicho = ("" if texto.endswith(("。", "！", "？")) else " ").join(quedan) if quedan and len(quedan) < len(partes) else texto
    return dicho.replace(hueco, entero) if entero else dicho


class Voz:
    def __init__(self, sapi=False, muda=False):
        self.historial = deque(maxlen=300)
        self.cursor = 0
        self.repaso_t = -1e9         # cuándo se pulsó por última vez Re Pág o Av Pág
        # Aparte, solo lo que dicen los demás jugadores y el servidor (chat, avisos, quién entra y sale): se repasa con
        # Mayúsculas Re Pág y Av Pág sin que se mezcle con las teclas y los menús.
        self.mensajes = deque(maxlen=100)
        self.cursor_msj = 0
        self.muda = muda
        self.salida = None
        self.registro = []          # usado por las pruebas
        self.al_hablar = None       # función(texto): el juego baja el ambiente mientras se habla
        self.detalle = "normal"     # mucho, normal o poco
        self.sapi = sapi
        self._ajustes = (0, 0, 100)
        self.canales = {}            # nombre: CanalVoz, los que hablan con su propia voz de Windows
        self.turnos = Turnos(self)   # con prisa, lo urgente primero (voz_turnos.py)
        self.guardado_t = -1e9       # cuándo entró lo último en el historial
        self.por_donde = None        # función() que dice por qué salida suena el juego (app.py)
        self.crear_canal = None      # para las pruebas: función() que devuelve la voz de Windows de un canal
        if not muda:
            self._iniciar(sapi)

    def _iniciar(self, con_windows):
        try:
            if con_windows:
                self.salida = sapi.nueva()
                self.sapi = True
                self.ajustar_sapi(*self._ajustes)
                self.seguir_salida()
            else:
                # Con su propia caché de COM y sin rendirse si JAWS falla: prueba NVDA, SAPI... (juego/lector.py)
                from . import lector
                self.salida = lector.crear_salida(avisar=lambda nombre, mensaje, e: registro.aviso(
                    "voz", "Salida de voz %s: %s" % (nombre, mensaje), error="%s: %s" % (type(e).__name__, e)))
                self.sapi = False
                if not self.salida.outputs:
                    registro.aviso("voz", "Ningún lector de pantalla disponible; se usa la voz de Windows")
                    self._iniciar(True)
        except Exception:
            registro.excepcion("voz", "No se pudo abrir la salida de voz")
            self.salida = None
            if not con_windows:
                try:                             # último recurso: la voz de Windows
                    self._iniciar(True)
                except Exception:
                    pass

    def cambiar(self, sapi):
        self.callar()                    # que la voz de antes no se quede a media frase con su hilo de sonido en marcha
        self.callar_canales()
        self._iniciar(sapi)

    def seguir_salida(self):
        """Las voces de Windows, por la misma salida que el juego: la elegida en las opciones o la de Windows, y a la nueva si
        cambia al enchufar o quitar unos auriculares."""
        _llevar(self.salida, self.por_donde)
        for c in self.canales.values():
            c.seguir_salida()

    def canal_aparte(self, canal):
        """El CanalVoz por el que va ese canal, o None si va por la voz de siempre: con su opción en «windows» y solo si
        el juego habla con un lector de pantalla (con la voz de Windows de siempre, todo sigue por ella, sin dos voces de
        Windows a la vez)."""
        cfg = getattr(self, "cfg", None)
        if not canal or cfg is None or self.sapi or self.salida is None:
            return None
        try:
            canal = next((c for c in _ELIGE.get(canal, (canal,)) if cfg["voz_canal_" + c] == "windows"), None)
            if canal is None:
                return None
            if canal in CANALES_AVISOS:
                canal = "avisos"                                 # los tres, por la misma voz
            ajustes = (cfg["voz_canal_%s_velocidad" % canal], cfg["voz_tono"], cfg["voz_canal_%s_volumen" % canal])
            voz = cfg["voz_canal_%s_voz" % canal]
        except KeyError:
            return None
        c = self.canales.get(canal)
        if c is None:
            c = self.canales[canal] = CanalVoz(canal, self.crear_canal)
            c.por_donde = self.por_donde
        c.elegir_voz(voz)
        c.ajustar(*ajustes)
        return c

    def paso(self):
        """En cada fotograma: cada canal aparte, y la cola de los turnos, dicen lo siguiente cuando acaba lo anterior."""
        self.turnos.paso()
        self.seguir_salida()
        for c in self.canales.values():
            c.avanzar()

    def callar_canales(self):
        for c in self.canales.values():
            c.callar()

    def ajustar_sapi(self, velocidad, tono, volumen):
        """Velocidad, tono y volumen de la voz de Windows. Con un lector de pantalla no hace nada: eso se ajusta en el lector."""
        self._ajustes = (velocidad, tono, volumen)
        s = self.salida
        if not self.sapi or s is None or self.muda:
            return
        for poner, valor, minimo, maximo in ((getattr(s, "set_rate", None), velocidad, -10, 10), (getattr(s, "set_pitch", None), tono, -10, 10),
                                             (getattr(s, "set_volume", None), volumen, 0, 100)):
            try:
                if poner is not None:
                    poner(max(minimo, min(maximo, int(valor))))
            except Exception:
                _anotar("ajuste", "La voz de Windows de un canal no acepta su velocidad, tono o volumen")

    def _a_punto(self, texto):
        """El texto tal como se va a decir: el género, la moneda y las distancias en la unidad elegida."""
        cfg = getattr(self, "cfg", None)
        return distancias.en_unidad(_pulir(texto), cfg["distancias"] if cfg is not None else "metros")

    def decir(self, texto, interrumpir=False, guardar=True, hablar=True, canal=None, entero=None, prioridad="normal", completo=None):
        """Dice un texto. Los avisos del juego no interrumpen; los menús sí. Con canal («policia», «gps»), si su opción
        lo manda a la voz de Windows, lo dice esa voz aparte, sin cortar al lector; interrumpir solo corta a su canal.
        Con poco detalle se quitan las instrucciones, pero nunca lo que va en `entero` (el nombre de una opción).
        `prioridad` («urgente», «normal», «secundario») solo cuenta con su opción y con prisa (voz_turnos.py). `completo` es
        lo que se guarda en el historial cuando se dice algo más corto."""
        if not texto:
            return
        texto = self._a_punto(texto)
        if self.detalle == "poco":
            texto = resumir(texto, self._a_punto(entero) if entero else None)
        aparte = self.canal_aparte(canal) if canal and not self.muda else None
        registro.voz(texto, canal if aparte is not None else None)
        if guardar:
            self._guardar(self._a_punto(completo) if completo else texto)
        turnos = self.turnos.activos()
        if aparte is None and turnos and (hablar or self.muda):
            self.turnos.poner(texto, interrumpir, prioridad, canal)
            return
        if self.al_hablar is not None:
            self.al_hablar(texto)
        if aparte is None or not hablar:
            if hablar or self.muda:
                self._emitir(texto, interrumpir)
            return
        if aparte.poner(texto, interrumpir, delante=turnos and prioridad == "urgente"):
            try:
                self.salida.braille(texto)                       # al braille, como lo demás; el lector no lo lee
            except Exception:
                _anotar("braille", "El lector no acepta el braille de lo que dice un canal de voz")
            return
        self._emitir(texto, interrumpir)                         # la voz del canal no se puede abrir: el lector

    def hablar(self, texto, interrumpir=False):
        """Dice ya un texto que estaba esperando su turno (voz_turnos.py): está pulido y en el historial."""
        if self.al_hablar is not None:
            self.al_hablar(texto)
        self._emitir(texto, interrumpir)

    def apuntar(self, texto):
        """Solo al historial y al registro, sin decirlo: lo que no se dice con los avisos cortos se puede repasar igual."""
        if texto:
            texto = self._a_punto(texto)
            registro.voz(texto)
            self._guardar(texto)

    def _emitir(self, texto, interrumpir):
        if self.muda:
            self.registro.append(texto)
            if len(self.registro) > 2000:
                del self.registro[:1000]
            return
        if self.salida is None:
            return
        try:
            self.salida.speak(texto, interrupt=interrumpir)
            try:
                self.salida.braille(texto)
            except Exception:
                pass
        except Exception:
            pass

    def mostrar(self, texto):
        """Para cuando suena una voz grabada: el texto no se lee, pero va al braille, al historial y al registro."""
        texto = self._a_punto(texto)
        registro.voz(texto)
        self._guardar(texto)
        if self.muda:
            self.registro.append(texto)
            return
        self.callar()
        if self.salida is not None:
            try:
                self.salida.braille(texto)
            except Exception:
                pass

    def hablando(self):
        """¿Sigue hablando la voz de Windows? True o False. None si no se puede saber: con un lector de pantalla, el juego
        no sabe cuándo acaba de hablar (las escenas seguidas le dan el rato de leer la frase, menus.Dialogo)."""
        if self.muda or not self.sapi or self.salida is None:
            return None
        try:
            return int(self.salida.object.Status.RunningState) == 2         # 1, ha acabado; 2, está hablando (SAPI)
        except Exception:
            return None

    def callar(self):
        if self.salida is not None and not self.muda:
            try:
                if hasattr(self.salida, "callar"):
                    self.salida.callar()         # el lector, con su orden de silencio: sin el «en blanco» de NVDA (issue 136)
                else:
                    self.salida.speak("", interrupt=True)
            except Exception:
                pass

    def _guardar(self, texto):
        """Un mensaje al historial. Con la opción de seguir al final (la de siempre), el repaso salta a él; si no, y
        estabas repasando, te quedas en el mismo mensaje. Lo mismo dos veces seguidas en poco rato entra una sola vez."""
        ahora = time.monotonic()
        if self.historial and self.historial[-1] == texto and ahora - self.guardado_t < REPETIDO:
            self.guardado_t = ahora
            return
        self.guardado_t = ahora
        al_final = self.cursor >= len(self.historial) - 1
        lleno = len(self.historial) == self.historial.maxlen
        self.historial.append(texto)
        cfg = getattr(self, "cfg", None)
        if self.repasando():
            if lleno:
                self.cursor = max(0, self.cursor - 1)           # el más antiguo se ha ido: el tuyo está un puesto antes
        elif al_final or cfg is None or cfg["historial_al_final"]:
            self.cursor = len(self.historial) - 1
        elif lleno:
            self.cursor = max(0, self.cursor - 1)               # el más antiguo se ha ido: el tuyo está un puesto antes

    def apuntar_mensaje(self, texto):
        """Un mensaje de otro jugador o del servidor, a su historial aparte. Se dice como siempre; esto solo lo guarda."""
        if not texto:
            return
        texto = palabras.pulir(genero.resolver(str(texto)))
        al_final = self.cursor_msj >= len(self.mensajes) - 1
        self.mensajes.append(texto)
        if al_final:
            self.cursor_msj = len(self.mensajes) - 1

    def repasar_mensajes(self, delta):
        """Mayúsculas Re Pág, Av Pág y punto: el anterior, el siguiente o el último de los mensajes de los jugadores y del
        servidor. Lo que se dice al repasar no entra en ningún historial."""
        if not self.mensajes:
            self.decir(tr("Todavía no hay mensajes de otros jugadores ni del servidor."), True, False)
            return
        if delta == 0:
            self.cursor_msj = len(self.mensajes) - 1
            self.decir(tr("Último mensaje. ") + self.mensajes[self.cursor_msj], True, False)
            return
        nuevo = self.cursor_msj + delta
        if nuevo < 0 or nuevo >= len(self.mensajes):
            self.decir((tr("Primer mensaje. ") if nuevo < 0 else tr("Último mensaje. ")) + self.mensajes[self.cursor_msj], True, False)
            return
        self.cursor_msj = nuevo
        self.decir(self.mensajes[nuevo], True, False)

    def repasando(self):
        return time.monotonic() - self.repaso_t < REPASO_PAUSA

    def _marcar_repaso(self):
        """Al llegar al último mensaje dejas de repasar: los nuevos vuelven a llevarte al final."""
        self.repaso_t = -1e9 if self.cursor >= len(self.historial) - 1 else time.monotonic()

    def repasar_extremo(self, al_final):
        """Control Re Pág y Control Av Pág: el primer mensaje del historial, o el último."""
        if not self.historial:
            self.decir(tr("No hay mensajes."), True, False)
            return
        self.cursor = len(self.historial) - 1 if al_final else 0
        self._marcar_repaso()
        self.decir((tr("Último. ") if al_final else tr("Primero. ")) + self.historial[self.cursor], True, False)

    def repasar(self, delta):
        """Recorre el historial de mensajes (delta -1 anterior, +1 siguiente, 0 repetir)."""
        if not self.historial:
            self.decir(tr("No hay mensajes."), True, False)
            return
        nuevo = self.cursor + delta
        self.cursor = max(0, min(len(self.historial) - 1, nuevo))
        self._marcar_repaso()
        # Si ya no hay más, se dice: así se sabe que la tecla ha llegado al borde y no que no responde.
        borde = tr("Primero. ") if nuevo < 0 else tr("Último. ") if delta > 0 and nuevo > self.cursor else ""
        self.decir(borde + self.historial[self.cursor], True, False)

    def ultimo(self):
        return self.historial[-1] if self.historial else ""
