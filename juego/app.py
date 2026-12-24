"""Aplicación: ventana, bucle principal y pila de pantallas."""
from .i18n import tr
import os
import sys

import pygame

from . import NOMBRE, VERSION, rutas
from . import menus_juego, mundo, opciones_dep, opciones_propias, packs, registro, sintesis
from .audio import Mezclador
from .config import Config
from .mando import Mando
from .musica import MusicaAmbiente, Radio
from .voz import Voz


# FlashWindowEx: el botón de la barra de tareas y el título parpadean hasta que se vuelve a la ventana (issue 208).
_FLASHW_ALL, _FLASHW_TIMERNOFG = 0x3, 0xC


def parpadear_en_la_barra(u32, hwnd):
    """Aviso sin robar el teclado: el botón del juego parpadea en la barra de tareas hasta que se vuelve a la ventana."""
    import ctypes

    class PARPADEO(ctypes.Structure):                   # FLASHWINFO
        _fields_ = [("cbSize", ctypes.c_uint), ("hwnd", ctypes.c_void_p), ("dwFlags", ctypes.c_ulong),
                    ("uCount", ctypes.c_uint), ("dwTimeout", ctypes.c_ulong)]
    f = PARPADEO()
    f.cbSize = ctypes.sizeof(f)
    f.hwnd = hwnd
    f.dwFlags = _FLASHW_ALL | _FLASHW_TIMERNOFG
    f.uCount = 0
    f.dwTimeout = 0
    u32.FlashWindowEx(ctypes.byref(f))


def al_frente(modo="delante"):
    """Tras actualizar abre el juego el instalador, que va escondido, y Windows no deja que se ponga delante solo: quien
    juega con lector se quedaría en otra ventana sin saberlo. Con modo «delante» (lo de serie) la ventana pasa a primer
    plano. Con «avisar» (Opciones, Actualizaciones, issue 208) no quita el foco, que podría llevarse lo que se escribe en
    otro programa: el botón parpadea en la barra de tareas, y la voz y un sonido avisan (menus_actualizar.al_arrancar)."""
    if os.name != "nt":
        return
    try:
        import ctypes
        u32, k32 = ctypes.windll.user32, ctypes.windll.kernel32
        hwnd = pygame.display.get_wm_info().get("window")
        if not hwnd:
            return
        if modo == "avisar":
            parpadear_en_la_barra(u32, hwnd)
            registro.info("arranque", "Reabierto tras actualizar: aviso en la barra de tareas, sin quitar el foco")
            return
        if u32.SetForegroundWindow(hwnd):
            return
        delante = u32.GetForegroundWindow()
        suyo = u32.GetWindowThreadProcessId(delante, None) if delante else 0
        mio = k32.GetCurrentThreadId()
        unido = bool(suyo and suyo != mio and u32.AttachThreadInput(mio, suyo, True))
        try:
            u32.ShowWindow(hwnd, 9)                           # SW_RESTORE
            u32.BringWindowToTop(hwnd)
            u32.SetForegroundWindow(hwnd)
        finally:
            if unido:
                u32.AttachThreadInput(mio, suyo, False)
        registro.info("arranque", "Ventana al frente tras actualizar", conseguido=u32.GetForegroundWindow() == hwnd)
    except Exception as e:
        registro.aviso("arranque", "No se pudo poner la ventana al frente: " + str(e))


def sin_letras_que_no_llegan(eventos):
    """Lo que se escribe es lo que Windows manda como texto (TEXTINPUT). Con una tecla muerta (el acento grave, el
    circunflejo, la virgulilla, el apóstrofo del teclado internacional), la pulsación trae el signo en «unicode» aunque
    Windows no escribe nada todavía: la letra llega con la tecla siguiente, ya acentuada (`, a: à). A una pulsación sin
    texto detrás se le quita esa letra, para que el cuadro de texto del juego no escriba «`à». Devuelve la lista."""
    for n, ev in enumerate(eventos):
        if ev.type != pygame.KEYDOWN or not getattr(ev, "unicode", ""):
            continue
        siguiente = next((e for e in eventos[n + 1:] if e.type in (pygame.KEYDOWN, pygame.TEXTINPUT)), None)
        if siguiente is None or siguiente.type != pygame.TEXTINPUT:
            ev.unicode = ""
    return eventos


class EventoFalso:
    def __init__(self, key, mod=0, unicode=""):
        self.key = key
        self.mod = mod
        self.unicode = unicode


class App:
    def __init__(self, pruebas=False):
        self.pruebas = pruebas
        from . import vozgen
        vozgen.reanudar_prueba()
        from . import enlinea
        _perfil = enlinea.perfil()                          # solo en las copias de pruebas: cada instancia, sus opciones
        self.cfg = Config(os.path.join(rutas.DATA, "config_pruebas.json") if pruebas else (rutas.archivo_config("config_" + _perfil) if _perfil else None))
        if pruebas:
            from .config import POR_DEFECTO
            self.cfg.v = dict(POR_DEFECTO)
            self.cfg.guardar = lambda: None
        self.voz = Voz(self.cfg["voz_sapi"], muda=pruebas)
        self.voz.cfg = self.cfg                             # para la opción del historial
        from . import voces as _voces
        opciones_dep.usar_app(self)                         # para las opciones que abren su propio menú
        _voces.usar_config(self.cfg)                        # el idioma de las voces grabadas sale de las opciones
        if not pruebas:
            from . import voces
            if os.path.isdir(voces.carpeta_puente()):         # son miles de archivos y tarda: que no parezca colgado (1.8.9)
                self.voz.decir(tr('{NOMBRE}. Cargando, espera un momento.').format(NOMBRE=(NOMBRE)), True)
            voces.recoger_puente()                            # las voces que llegan tras actualizar desde una versión anterior
            voces.limpiar_antigua()                           # la carpeta de voces de las versiones anteriores ya no se usa
            voces.quitar_sin_idioma()                         # y las carpetas de historia sin idioma, de antes de la 1.7.2
            from . import i18n
            i18n.quitar_docs_sin_idioma()                     # manual.html y los demás, de antes de la 1.7.2: ahora van por idioma
            i18n.quitar_leemes_viejos()                       # LEEME_en.txt y los demás, de antes de la 1.7.3: ahora README_en.txt
            from . import actualizador
            actualizador.anotar_mods_de_serie()               # cómo vienen los mods de serie, para no pisar los que cambies (issue 119)
        from . import audio_al
        self.mez = audio_al.crear(self.cfg, pruebas)          # el motor envolvente si se ha elegido y se puede; si no, el clásico
        self.voz.por_donde = lambda: self.mez.nombre_salida   # las voces de Windows, por la misma salida que el juego (1.8.9)
        self.aplicar_volumenes()
        self.pila = []
        self.subtitulo = None                                # (escena, frase): lo que dice la escena abierta, para la ventana (menus.Dialogo, 1.8.4)
        self.teclas = set()
        self.activo = True
        self.partida = None
        self.pantalla = None
        self.fuente = None
        self.fuente_g = None
        self.entrada_recien = False
        if not pruebas:                                       # el modo compatible del teclado y el mando, antes de abrir SDL (1.8.4)
            from . import entrada_compatible
            self.entrada_recien = entrada_compatible.aplicar(self.cfg)
        pygame.init()
        try:
            # pygame.init() abre también el sonido de SDL, con su propio hilo y su propia salida de Windows, que el juego
            # no usa (los motores son sounddevice y OpenAL). Era un hilo nativo más que podía caerse en un equipo con
            # poca memoria (1.8.4, foro: «access violation» en un hilo que no era el del juego).
            pygame.mixer.quit()
        except Exception:
            pass
        if not pruebas:
            self.pantalla = pygame.display.set_mode((900, 420))
            pygame.display.set_caption(NOMBRE)
            if "--tras-actualizar" in sys.argv or "--actualizacion-fallida" in sys.argv:
                al_frente(self.cfg["act_al_reabrir"])         # lo abre el instalador: sin esto, Windows lo deja detrás
            pygame.key.set_repeat(0)
            self.fuente = pygame.font.SysFont(__import__("juego.i18n", fromlist=["x"]).fuentes_ventana(), 26)
            self.fuente_g = pygame.font.SysFont(__import__("juego.i18n", fromlist=["x"]).fuentes_ventana(), 38, bold=True)
            from . import baja_vision
            if baja_vision.en_uso(self.cfg):                  # la ventana para baja visión: letra, colores y tamaño (1.8.3)
                baja_vision.aplicar_ventana(self)
            self._dibujar(tr("Cargando sonidos..."))
            self.voz.decir(tr('{NOMBRE}. Cargando, espera un momento.').format(NOMBRE=(NOMBRE)), True)
        registro.info("arranque", "Voz y mezclador listos", error_de_sonido=self.mez.error or "ninguno")
        self.info_sonidos = packs.cargar(self.mez, self.cfg)
        registro.info("arranque", "Sonidos cargados", cuantos=len(self.mez.sonidos), pack=self.cfg["pack_sonidos"] or "por defecto")
        from . import musica as _musica
        _musica.poner_igualar(self.cfg["musica_igualar"])       # cómo se iguala el volumen de cada canción (Opciones, Sonido)
        self.radio = Radio(self.mez, rutas.carpeta_data("radio"))
        self.ambiente = MusicaAmbiente(self.mez, rutas.carpeta_data("musica"))
        self.datos = mundo.cargar_datos()
        mundo.Lugar.cambiado = None                             # aún no hay partida que diga de quién es cada barrio
        self.mapas = mundo.crear_mapas(self.datos)
        self.mundo = self.mapas.get("puerto_bravo") or next(iter(self.mapas.values()))
        self.aplicar_adultos()
        registro.info("arranque", "Datos y mapas cargados", mapas=len(self.mapas), misiones=len(self.datos.get("misiones", [])),
                      errores_de_mods=len(self.datos["errores_mods"]))
        for e in self.datos["errores_mods"]:
            registro.aviso("mods", "Error en un mod: " + str(e))
        self.reloj = pygame.time.Clock()
        self.mando = Mando(self)
        self.t_estado = 0.0
        self.lentos = 0
        if registro.activo():
            try:
                registro.escribir_sistema(registro.datos_del_juego(self))
            except Exception:
                registro.excepcion("registro", "No se pudo escribir sistema.txt")
            registro.vigilar_estado(self.estado_registro)
        if self.mez.error and not pruebas:
            self.voz.decir(tr("Aviso: no se ha podido abrir la tarjeta de sonido. El juego funcionará sin audio."))
        for e in self.datos["errores_mods"]:
            self.voz.decir(tr("Error en un mod: ") + e)
        if self.cfg.aviso:                                  # el archivo de opciones estaba dañado (issue 119, B3)
            self.voz.decir(self.cfg.aviso)
        from . import i18n as _i18n
        if _i18n.catalogo_roto():                            # el catálogo del idioma no se ha podido leer (issue 123, B9c)
            self.voz.decir(tr("Aviso: el archivo de traducción de tu idioma está dañado y no se ha podido leer, así que el juego sigue en español. Vuelve a instalar el juego o el componente de tu idioma."))
        menus_juego.principal(self)
        from . import menus_actualizar
        menus_actualizar.al_arrancar(self)
        if self.cfg["ia_activa"] and self.cfg["ia_servicio"] in ("auto", "local") and not self.pruebas:
            from . import ia
            ia.al_abrir_el_juego(self)           # que vaya cargando, salvo en un equipo justo (1.8.4); al salir se cierra siempre

    # ------------------------------------------------------------------ audio
    def aplicar_volumenes(self):
        for k in ("maestro", "efectos", "ambiente", "musica", "interfaz", "senales"):
            self.mez.vols[k] = self.cfg["vol_" + k]
        self.voz.ajustar_sapi(self.cfg["voz_velocidad"], self.cfg["voz_tono"], self.cfg["voz_volumen"])
        self.mez.tinnitus = self.cfg["tinnitus"]
        self.mez.poner_limite(self.cfg["sonidos_a_la_vez"])        # cuántos sonidos a la vez (1.8.4, equipos modestos)
        self.mez.prioridad_propios = bool(self.cfg["sonidos_propios"])      # y tus propios sonidos, por delante en ese tope
        if not self.mez.tinnitus:
            self.mez.oido_hasta = 0.
        for grupo in ("vehiculos", "combate", "dialogo"):
            self.mez.vol_grupos[grupo] = self.cfg["vol_" + grupo]
        self.mez.mono = bool(self.cfg["sonido_mono"])
        self.mez.atenuar = bool(self.cfg["atenuar_al_hablar"])
        self.mez.eco_activo = bool(self.cfg["eco_lugares"])
        self.voz.al_hablar = self.mez.hablando

    def son(self, nombre, **kw):
        kw.setdefault("cat", "interfaz")
        return self.mez.sonar(nombre, **kw)

    def decir(self, texto, interrumpir=False, guardar=True, entero=None, prioridad="normal"):
        """Con `entero`, lo que se dice siempre entero aunque la voz vaya con poco detalle (voz.resumir). `prioridad` («urgente»,
        «normal» o «secundario») dice qué va antes cuando hay prisa, si se ha elegido (voz_turnos.py)."""
        self.voz.detalle = self.cfg["detalle_voz"]
        # En segundo plano, con la opción de serie, no habla: no interrumpe a tu lector en otra ventana. Lo dicho va igual
        # al historial, así que al volver lo repasas con Re Pág.
        hablar = getattr(self, "con_foco", True) or not self.cfg["callar_sin_foco"]
        md = getattr(self, "mando", None)
        if md is not None and isinstance(texto, str):
            texto = md.textos_fuera(texto)                       # en una pantalla aparte, con mando: sus botones en vez de las teclas (1.8.4)
            if isinstance(entero, str):
                entero = md.textos_fuera(entero)
        self.voz.decir(texto, interrumpir, guardar, hablar=hablar, entero=entero, prioridad=prioridad)

    def decir_menu(self, texto, entero=None):
        """Lo que se lee al abrir un menú o al moverse por él: se vuelve a oír volviendo, así que no llena el historial.
        `entero` es el nombre de la opción, que se dice siempre aunque empiece como una instrucción («Puedes...»)."""
        self.decir(texto, True, guardar=bool(self.cfg["historial_menus"]), entero=entero)

    def recargar_sonidos(self):
        """Vuelve a cargar los sonidos: tras elegir otro pack o cambiar el igualado de volumen."""
        self.recarga_pendiente = None
        self.info_sonidos = packs.cargar(self.mez, self.cfg)
        if hasattr(self.mez, "purgar_buffers"):
            self.mez.purgar_buffers()                    # el motor envolvente suelta las copias de los sonidos del pack anterior
        return self.info_sonidos

    ESPERA_PACK = 0.8                                    # segundos parado en un pack antes de cargarlo

    def recargar_sonidos_luego(self):
        """Carga los sonidos cuando el jugador se para en un pack: recorrer la lista no carga cada uno (1.8.4, foro)."""
        self.recarga_pendiente = self.ESPERA_PACK

    def _recarga_pendiente(self, dt):
        if getattr(self, "recarga_pendiente", None) is None:
            return
        self.recarga_pendiente -= dt
        if self.recarga_pendiente <= 0:
            self.recargar_sonidos()
            self.decir(tr("Pack de sonidos cargado."), False)

    def aplicar_adultos(self):
        """Muestra u oculta en todos los mapas los lugares del contenido para adultos."""
        for m in self.mapas.values():
            m.filtrar(self.cfg["adultos"])
        p = getattr(self, "partida", None)
        if p is not None:
            p.reconstruir_lugares()

    def _musica(self, dt):
        """Decide qué música de ambiente toca: ninguna si suena la radio del vehículo."""
        deseada = None
        if self.cfg["musica_ambiente"]:
            p = self.partida
            if p is None or p not in self.pila:
                deseada = "menu"
            elif not self.radio.sonando_ahora():                # con la radio puesta, en el vehículo, por los auriculares o en un local, calla
                deseada = p.estado_musica()
        self.ambiente.actualizar(dt, deseada, self.cfg["vol_ambiente_musical"] * 0.7)
        self.radio.actualizar(dt)
        if self.radio.aviso:
            texto, self.radio.aviso = self.radio.aviso, ""
            self.decir(texto)

    def vibrar(self, grave, agudo, ms):
        self.mando.vibrar(grave, agudo, ms)

    # ------------------------------------------------------------------- pila
    def estado_registro(self):
        """Foto del estado para el registro: sin nada personal."""
        cima = self.pila[-1] if self.pila else None
        d = {"pantalla": type(cima).__name__ if cima is not None else "ninguna", "pila": len(self.pila), "canales_de_sonido": len(self.mez.canales)}
        p = self.partida
        if p is not None:
            d.update(p.estado_registro())
        else:
            d["partida"] = "no"
        return d

    def abrir(self, pantalla):
        registro.pantalla("abre", pantalla)
        self.pila.append(pantalla)
        self.teclas.clear()
        pantalla.al_entrar()

    def cerrar(self, pantalla=None):
        if not self.pila:
            return
        if pantalla is None:
            pantalla = self.pila[-1]
        if pantalla not in self.pila:
            return
        era_cima = self.pila[-1] is pantalla
        registro.pantalla("cierra", pantalla)
        self.pila.remove(pantalla)
        self.teclas.clear()
        cima = self.pila[-1] if self.pila else None
        despues = getattr(pantalla, "cerrado_al_final", False)
        if hasattr(pantalla, "cerrado") and not despues:
            pantalla.cerrado()
        if era_cima and self.pila and self.pila[-1] is cima:
            cima.al_entrar()
        if despues:
            pantalla.cerrado()             # lo que diga la respuesta se oye después del menú, no tapado por él

    def empezar_partida(self, guardado, personaje=None, avisar=True):
        """Empieza una partida nueva o sigue una guardada. Con avisar=False (al cambiar de protagonista, 1.8.3) no suena
        «guardado» ni se dice «Partida cargada»: no se ha leído ni escrito nada en disco, y quien llama cuenta lo que pasa."""
        from .partida import Partida, PartidaMasNueva, migrar
        if guardado:
            try:
                guardado = migrar(guardado)            # las partidas de versiones anteriores se convierten al cargar
            except PartidaMasNueva as e:
                self.son("error")
                self.decir(str(e), True)
                return
        if self.partida:
            self.partida.silenciar()
        self.pila.clear()
        registro.info("partida", "Empieza una partida", cargada=bool(guardado), personaje=(personaje or {}).get("id", "") if isinstance(personaje, dict) else str(personaje or ""))
        if self.partida:
            self.partida.sv_salir()
        opciones_propias.al_empezar(self, guardado, sigue=not avisar)      # con opciones propias, las de esta partida
        try:
            self.partida = Partida(self, guardado, personaje)
        except Exception:                                    # una partida con algo que no se puede leer: se dice, no se cierra el juego (1.8.3)
            if not guardado:
                raise
            registro.excepcion("partida", "No se pudo cargar la partida")
            self.partida = None
            opciones_propias.quitar(self)
            menus_juego.principal(self)
            self.son("error")
            self.decir(tr("No se pudo cargar la partida: tiene algo que esta versión del juego no sabe leer. "
                          "El fallo queda en el registro de la sesión."), True)
            return
        from . import vozgen
        vozgen.al_jugar(self.partida)                    # con un personaje propio, se le van generando las voces que le nombran
        self.mez.mundo_pausado = False
        self.pila.append(self.partida)
        enlace, self.enlace = getattr(self, "enlace", None), None
        if enlace is not None:                               # la partida es de un servidor en línea
            self.partida.sv_entrar(enlace)
        self.partida.sis.tiempo_real.al_abrir()             # con el tiempo real, la hora del ordenador antes de decirla (tiempo_real.py)
        if guardado and avisar:
            self.son("guardado")
            p = self.partida
            self.decir(tr('Partida cargada. {describir}. Son las {hora_txt}. {objetivo_txt}').format(describir=(p.mundo.describir(p.j.x, p.j.y)), hora_txt=(p.hora_txt()), objetivo_txt=(p.objetivo_txt())) + p.agenda_al_cargar_txt(), True)      # y lo pendiente de hoy en la agenda (1.8.3)
            aviso = opciones_propias.aviso_al_cargar(self, guardado)
            if aviso:
                self.decir(aviso)
        self.partida.al_entrar()

    def volver_al_menu(self):
        registro.info("partida", "Vuelta al menú principal")
        from . import vozgen
        vozgen.generador.detener()
        if self.partida:
            self.partida.sv_salir()
            self.partida.silenciar()
        self.partida = None
        self.pila.clear()
        opciones_propias.quitar(self)                    # sin partida, las opciones generales
        self.cfg.guardar()
        menus_juego.principal(self)

    def salir(self):
        self.activo = False

    # ------------------------------------------------------------------ bucle
    def _jugando(self):
        return bool(self.pila) and type(self.pila[-1]).__name__ == "Partida"

    def _teclas_propias(self):
        """¿Se aplican aquí las teclas cambiadas? Jugando, siempre. En menús y diálogos, si el jugador lo ha pedido.
        Nunca al escribir texto ni al elegir una tecla nueva."""
        if self._jugando():
            return True
        if getattr(self.pila[-1], "teclas_crudas", False) if self.pila else False:
            return False                                      # aprender las teclas: recibe la tecla física y la traduce ella (aprender_teclas.py)
        if not self.cfg["teclas_menus"] or not self.pila:
            return False
        return type(self.pila[-1]).__name__ not in ("EntradaTexto", "Captura")

    def evento_tecla(self, ev):
        if ev.key == pygame.K_F4 and (getattr(ev, "mod", 0) or 0) & pygame.KMOD_ALT and not getattr(ev, "mando", False):
            return                                               # Alt+F4 cierra la ventana: no es la F4 del juego (quitaba la baliza al cerrar)
        if self.cfg["teclas"] and not getattr(ev, "mando", False) and self._teclas_propias():      # lo del mando ya viene como función, no como tecla física
            # cada tecla hace la función que el jugador le haya puesto
            from . import teclado
            k = teclado.traducir(self.cfg, ev.key)
            mod = getattr(ev, "mod", 0) or 0
            mod2 = teclado.modificadores(self.cfg, mod, self.teclas | {k})
            if k != ev.key or mod2 != mod:
                ev = EventoFalso(k, mod2, getattr(ev, "unicode", ""))
        if self.partida is not None and self.partida.sis.voluntad.bloquea(ev):
            return                                               # una sustancia te ha quitado la voluntad (voluntad.py)
        self.teclas.add(ev.key)
        if registro.activo():
            from .menus import EntradaTexto
            if ev.key == pygame.K_F12 and not (self.pila and (isinstance(self.pila[-1], EntradaTexto) or getattr(self.pila[-1], "teclas_crudas", False))):
                registro.marca()
                self.son("guardado")
                self.decir(tr("Marca añadida al registro de la sesión."), True)
                return
            en_texto = bool(self.pila) and isinstance(self.pila[-1], EntradaTexto)
            try:
                nombre = pygame.key.name(ev.key) or str(ev.key)
            except Exception:
                nombre = str(ev.key)
            mod = getattr(ev, "mod", 0) or 0
            prefijo = ("ctrl+" if mod & pygame.KMOD_CTRL else "") + ("mayús+" if mod & pygame.KMOD_SHIFT else "") + ("alt+" if mod & pygame.KMOD_ALT else "")
            registro.tecla(prefijo + nombre.replace(" ", "_"), en_texto)
        if self.pila:
            self.pila[-1].tecla(ev)

    def evento_texto(self, texto):
        """Lo que escribe el teclado como texto. Con teclas muertas (los acentos), con algunas distribuciones de teclado o
        con un método de entrada, la letra llega solo así, y no con la pulsación: antes el cuadro de texto se quedaba vacío."""
        if self.pila and hasattr(self.pila[-1], "texto_tecleado"):
            self.pila[-1].texto_tecleado(texto)

    def paso(self, dt):
        if registro.activo():
            if dt > 0.25:
                self.lentos += 1
                if self.lentos <= 40:
                    registro.aviso("rendimiento", f"Fotograma lento: {dt * 1000:.0f} ms")
            self.t_estado += dt
            if self.t_estado >= registro.CADA_ESTADO:
                self.t_estado = 0.0
                registro.estado()
        self._recarga_pendiente(dt)                              # el pack de sonidos en el que te has parado (1.8.4)
        self.voz.paso()                                          # la radio de la policía y el GPS con su propia voz de Windows
        for tarea in list(getattr(self, "tareas_fondo", ())):    # descargas que siguen mientras juegas
            if tarea.paso_fondo():
                self.tareas_fondo.remove(tarea)
        prueba = getattr(self, "voz_prueba", None)
        if prueba is not None:                           # una prueba de voz pedida desde un menú, ya generada
            self.voz_prueba = None
            from . import voces
            if not prueba or voces.sonar(self, prueba) is None:
                self.son("error")
                self.decir(tr("No se ha podido generar la prueba."), True)
        if self.pila:
            cima = self.pila[-1]
            self.mez.mundo_pausado = getattr(cima, "pausa_mundo", True)
            self.mando.actualizar(dt)
            cima.actualizar(dt)
            if self.partida is not None:
                self.partida.red_paso(dt)          # los amigos conectados siguen oyéndote aunque tengas un menú abierto
            self._musica(dt)
            if getattr(self, "act_aviso", None) is not None or getattr(self, "comp_aviso", 0):
                from . import menus_actualizar
                menus_actualizar.paso(self)
        self.mez.actualizar()

    def inyectar(self, key, mod=0, unicode="", soltar=True):
        """Simula una pulsación (pruebas automáticas)."""
        self.evento_tecla(EventoFalso(key, mod, unicode))
        if soltar:
            self.teclas.discard(key)
            if self.cfg["teclas"]:
                from . import teclado
                self.teclas.discard(teclado.traducir(self.cfg, key))

    def texto_ventana(self):
        """Lo que se ve en la ventana: con una escena abierta encima de todo, la frase que suena, como unos subtítulos
        (1.8.4, foro: con el doblaje, la ventana no debe quedarse sin el texto); si no, el último mensaje."""
        sub = getattr(self, "subtitulo", None)
        if sub and self.pila and self.pila[-1] is sub[0]:
            return sub[1]
        return self.voz.ultimo()

    def _dibujar(self, forzar=None):
        if not self.pantalla:
            return
        from . import baja_vision
        if baja_vision.en_uso(self.cfg):                         # letra, colores, ventana y línea de estado (1.8.3)
            baja_vision.dibujar(self, forzar or self.texto_ventana(), NOMBRE)
            return
        self.pantalla.fill((0, 0, 0))
        self.pantalla.blit(self.fuente_g.render(NOMBRE, True, (255, 220, 0)), (20, 14))
        texto = forzar or self.texto_ventana()
        y = 80
        palabras = texto.split(" ")
        linea = ""
        for w in palabras:
            if self.fuente.size(linea + " " + w)[0] > 860:
                self.pantalla.blit(self.fuente.render(linea, True, (255, 255, 255)), (20, y))
                y += 32
                linea = w
                if y > 380:
                    break
            else:
                linea = (linea + " " + w).strip()
        if linea and y <= 380:
            self.pantalla.blit(self.fuente.render(linea, True, (255, 255, 255)), (20, y))
        pygame.display.flip()

    def bucle(self):
        ultimo = None
        try:
            while self.activo:
                dt = self.reloj.tick(60) / 1000.0
                if self.atender(pygame.event.get()):
                    ultimo = None                                  # la ventana grande, agrandada a mano: se vuelve a pintar
                self.paso(dt)
                self.t_dibujo = getattr(self, "t_dibujo", 0.0) - dt
                if self.texto_ventana() != ultimo or (self.cfg["vista_estado"] and self.t_dibujo <= 0):
                    ultimo = self.texto_ventana()
                    self.t_dibujo = 0.5                            # la línea de estado se pone al día sola
                    self._dibujar()
        except Exception:
            self._registrar_error()
        finally:
            self.cerrar_todo()

    def atender(self, eventos):
        """Los eventos de un fotograma: teclas, texto, mando y ventana. Devuelve si hay que volver a pintar la ventana."""
        repintar = False
        for ev in sin_letras_que_no_llegan(eventos):
            if self.mando.evento(ev):
                continue
            if ev.type == pygame.QUIT:
                self.activo = False
            elif ev.type == pygame.KEYDOWN:
                self.evento_tecla(ev)
            elif ev.type == pygame.TEXTINPUT:
                self.evento_texto(ev.text)
            elif ev.type == pygame.KEYUP:
                self.teclas.discard(ev.key)
                if self.cfg["teclas"]:
                    from . import teclado
                    self.teclas.discard(teclado.traducir(self.cfg, ev.key))
            elif ev.type in (pygame.WINDOWFOCUSLOST,):
                self.teclas.clear()
                self.con_foco = False
            elif ev.type in (pygame.WINDOWFOCUSGAINED,):
                self.con_foco = True
            elif ev.type == pygame.VIDEORESIZE:
                repintar = True
        return repintar

    def _registrar_error(self):
        registro.excepcion("juego", "El juego se ha cerrado por un error inesperado")
        hecho = False
        if self.partida and not self.partida.mision:
            try:
                hecho = menus_juego.guardar_por_si_acaso(self.partida)      # de serie aparte, sin pisar la ranura (recuperado.py); si no, a la ranura
            except Exception:                                # frontera: el juego ya se cae; se registra y se sigue cerrando (issue 123)
                registro.excepcion("guardado", "No se pudo hacer el guardado de emergencia tras el error")
        sesion = os.path.basename(registro.carpeta_sesion() or "")
        guardado = (tr("Lo que llevabas se ha guardado aparte, sin tocar tu ranura: al volver a abrir el juego te preguntará si lo recuperas. ") if hecho == "aparte" else
                    tr("Tu partida se ha guardado automáticamente. ") if hecho else "")
        self.voz.decir(tr("Ha ocurrido un error inesperado y el juego debe cerrarse. ") + guardado +
                       (tr("Al volver a abrirlo te ofrecerá preparar el informe del fallo, sin datos personales, para ayudar a arreglarlo.") +
                        (" " + tr("Es la sesión {sesion}, en data, logs.").format(sesion=sesion) if sesion else "") if self.cfg["informe_tras_fallo"] else
                        tr("Para ayudar a arreglarlo, comprime la carpeta de esta sesión, que está dentro de data, logs") + (tr(', y se llama {sesion}').format(sesion=(sesion)) if sesion else "") +
                        tr(", y envíala. No contiene datos personales.")), True)
        if not self.pruebas:
            pygame.time.wait(9000)

    def cerrar_todo(self):
        try:
            if self.partida:
                self.partida.sv_salir()                  # en un servidor: guardar y despedirse
        except Exception:                                # frontera: al cerrar, nada debe impedirlo; se registra (issue 123)
            registro.excepcion("red", "No se pudo hacer el último guardado en el servidor al salir")
        registro.estado()
        registro.vigilar_estado(None)
        try:
            from . import vozgen
            vozgen.parar_prueba()                            # si se estaba probando el motor de voz en un proceso aparte, no se queda abierto
        except Exception:
            pass
        self.cfg.guardar()
        for cargador in (self.radio, self.ambiente):       # si aún están cargando música, se paran antes de cerrar
            try:
                cargador.cancelar()
            except Exception:
                pass
        try:
            from . import ia
            ia.parar_local()
        except Exception:
            pass
        self.mez.cerrar()
        pygame.quit()
        if not self.pruebas:
            registro.cerrar()
