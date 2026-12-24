"""La voz de Windows (SAPI 5) del juego: la de accessible_output2, pero sin que algunas voces lean en alto la marca del tono.

La biblioteca envuelve cada frase en una marca con el tono, también con el tono normal, y hay voces que no la entienden y
acaban la frase leyendo el cierre. Aquí, con el tono normal la frase va tal cual, sin marcas; con otro tono, la marca
va sola delante, sin nada que cerrar. Y suena por la misma salida que el juego (llevar_a): por su cuenta, esta voz usa la
que tenga puesta en el Panel de control o la que había al abrirla, que pueden ser los altavoces mientras el juego va por los
cascos. También dice qué voces hay instaladas. La usan la voz del juego y sus canales
(voz.py) y el lector de respaldo (lector.py)."""
import time
from xml.sax.saxutils import escape

from . import registro, salidas

ASINCRONA = 1            # las marcas de SAPI (SpeechVoiceSpeakFlags): hablar sin esperar, y si el texto lleva marcas o no
CON_XML = 8
SIN_XML = 16
REINTENTO = 2.0          # segundos entre un intento y otro si la salida aún no está en la lista de la voz
INTENTOS = 5             # y cuántos, antes de dejar la voz donde estaba

_CLASE = []
_VOCES = []


def clase():
    """La clase de la voz de Windows del juego. Se hace la primera vez que se pide: la biblioteca solo se puede importar
    con la voz de Windows (el servidor y las pruebas sin sonido no la necesitan)."""
    if not _CLASE:
        from accessible_output2.outputs.sapi5 import SAPI5

        class VozWindows(SAPI5):
            por, _pedida, _intentos, _t_intento = "", "", 0, -1e9       # la salida por la que suena, la que se le ha pedido y lo intentado

            def llevar_a(self, nombre, ahora=None):
                """Que suene por esa salida (el nombre que da el motor de sonido, entero o corto). Se llama en cada
                fotograma: si ya está, no hace nada. Devuelve si suena por ella."""
                if not nombre or nombre == self.por:
                    return bool(nombre)
                ahora = time.monotonic() if ahora is None else ahora
                if nombre != self._pedida:
                    self._pedida, self._intentos, self._t_intento = nombre, 0, -1e9
                if self._intentos >= INTENTOS or ahora - self._t_intento < REINTENTO:
                    return False
                self._intentos, self._t_intento = self._intentos + 1, ahora
                try:
                    lista = self.object.GetAudioOutputs()
                    for i in range(lista.Count):
                        if salidas.coincide(lista.Item(i).GetDescription(), nombre):
                            self.object.AudioOutput = lista.Item(i)
                            self.por = nombre
                            registro.info("voz", "La voz de Windows suena por la salida del juego", salida=nombre)
                            return True
                except Exception:
                    if self._intentos == 1:
                        registro.excepcion("voz", "No se pudo llevar la voz de Windows a la salida del juego")
                return False

            def speak(self, text, interrupt=False):
                if interrupt:
                    self.silence()
                tono = round(self._pitch)
                if tono:
                    self.object.Speak('<pitch absmiddle="%d"/>%s' % (tono, escape(text)), ASINCRONA | CON_XML)
                else:
                    self.object.Speak(text, ASINCRONA | SIN_XML)
        _CLASE.append(VozWindows)
    return _CLASE[0]


def nueva():
    return clase()()


def voces():
    """Los nombres de las voces que Windows ofrece a los programas, en su orden. Lista vacía si no se puede saber."""
    if not _VOCES:
        try:
            _VOCES.extend(nueva().list_voices())
        except Exception:
            registro.excepcion("voz", "No se pudo leer la lista de las voces de Windows")
    return list(_VOCES)
