"""Vehículos: conducción del jugador (asistida o libre), tráfico, policía motorizada."""
from .i18n import tr
import math
import random

import pygame

from . import gente as G
from . import mundo as M
from . import piloto_vehiculos
from . import vehiculos_electricos as EL
from .entidades import Persona, Vehiculo


# De serie, por si faltan en los datos (vida.json, sección ambiente): el volumen de la radio por los auriculares y como
# música de fondo de un local, y los tipos de local donde suena.
NIVEL_WALKMAN = 0.7
NIVEL_HILO = 0.3
LOCALES_CON_MUSICA = ("tienda", "comida", "pizzeria", "bar", "taberna", "ropa", "gimnasio", "club", "casino", "taller", "concesionario",
                      "feria", "empenos", "nautica", "armeria")

# Los estilos del piloto del GPS, en el orden en que los recorre Mayúsculas Y.
ESTILOS_PILOTO = ("normal", "prisa", "mucha_prisa", "temerario")


def texto_estilo_piloto(estilo):
    """Lo que dice el juego al elegir un estilo del piloto."""
    if estilo == "prisa":
        return tr("Piloto con prisa: corre más, pero espera en los semáforos.")
    if estilo == "mucha_prisa":
        return tr("Piloto con mucha prisa: a toda velocidad y sin parar en los semáforos. Para huir de la policía; si no te buscan, te pueden multar.")
    if estilo == "temerario":
        return tr("Piloto temerario: a toda la velocidad del vehículo, sin parar en los semáforos y sin frenar por el que va delante. Choca a menudo.")
    return tr("Piloto normal: velocidad de ciudad, y para en los semáforos.")



def _ajustes_motor(datos):
    """Lo de arrancar y apagar el motor, de vehiculos_propios en vida.json, con una copia de serie por si falta el dato:
    por debajo de qué velocidad cuenta como parado (m/s) y, por debajo de qué estado (por ciento), puede no arrancar y
    con qué probabilidad."""
    c = next((x for x in (datos or {}).get("vehiculos_propios", []) if isinstance(x, dict)), {})
    try:
        return {"parado": float(c.get("motor_parado", 1.0)), "danado": float(c.get("motor_danado_pct", 15)),
                "fallo_pct": float(c.get("motor_fallo_pct", 50)), "puente": max(0.0, float(c.get("motor_puente_segundos", 3.0)))}
    except (TypeError, ValueError):
        return {"parado": 1.0, "danado": 15.0, "fallo_pct": 50.0, "puente": 3.0}

class Conduccion:
    # ------------------------------------------------------------- utilidades
    def modo_asistido(self):
        v = self.j.veh
        if v is not None and v.modelo.get("vuela"):
            return False
        return (self.cfg["conduccion"] == "asistida" or self.chofer_conduce()) and not self.libre_temp and self.mundo.tipo != "mar"

    def _alinear(self, v):
        """Coloca el vehículo en el sentido de la vía más cercana. False si está fuera de la calzada."""
        t, idx, dist = self.mundo.via_cercana(v.x, v.y)
        if dist > M.ACERA + 1:
            return False
        r = v.rumbo % 360
        if t == "H":
            v.dir = 1 if 0 <= r < 180 else 3
        else:
            v.dir = 0 if (r < 90 or r >= 270) else 2
        v.rumbo = v.dir * 90.0
        return True

    def preparar_conduccion(self):
        v = self.j.veh
        if not v:
            return
        if self.mundo.tipo == "mar" or v.modelo.get("vuela"):
            self.libre_temp = False
        elif self.cfg["conduccion"] == "asistida" or self.chofer_conduce():
            self.libre_temp = not self._alinear(v)
            if self.libre_temp:
                self.decir(tr("Estás fuera de la calzada: conducción libre hasta que vuelvas a una calle."))
        else:
            self.libre_temp = False
        v.aviso_cruce = None

    @staticmethod
    def _golpe(v):
        """Cuánto daño le hace un choque a este vehículo respecto a uno de serie: menos con la suspensión reforzada."""
        from . import sistemas
        return sistemas.factor_golpes(v)

    # ------------------------------------------------------------ arrancar y apagar el motor (issue 48)
    def tecla_motor_txt(self):
        from . import teclado
        return teclado.textos(self.cfg, tr("Mayúsculas E"))

    def alternar_motor(self):
        """Mayúsculas E, o el menú de acciones del mando: con el vehículo parado, apaga el motor; apagado, lo arranca.
        Apagado no gasta combustible ni anda, y no se oye: para esperar en silencio, vigilar u oír la radio aparcado."""
        v = self.j.veh
        if v is None:
            return
        AJ = _ajustes_motor(self.datos)
        if v.modelo.get("motor") == "motor_bici" or v.modelo.get("sin_motor"):
            self.son("error", cat="interfaz")
            return self.decir(tr("No tiene motor."), True)
        if self.chofer_conduce():
            self.son("error", cat="interfaz")
            return self.decir(tr("Conduce tu chófer: el motor es cosa suya."), True)
        if not getattr(v, "motor_apagado", False):
            if v.modelo.get("vuela") and (self.vuelo_alt() > 0 or getattr(v, "fase", "tierra") not in ("tierra", None)):
                self.son("error", cat="interfaz")
                return self.decir(tr("En el aire no se apaga el motor. Aterriza antes."), True)
            if abs(v.vel) > AJ["parado"]:
                self.son("error", cat="interfaz")
                return self.decir(tr("Para el vehículo antes de apagar el motor."), True)
            if getattr(v, "robado", False) and self.t - getattr(v, "t_arrancado", -99.0) < 5.0:
                # uno robado, recién arrancado: quien pulsa ahora suele querer hacerle el puente, no apagarlo
                v.t_arrancado = -99.0
                self.son("menu_borde", cat="interfaz")
                return self.decir(tr('El motor ya está en marcha. Si quieres apagarlo, pulsa {tecla} otra vez.').format(tecla=self.tecla_motor_txt()), True)
            v.motor_apagado = True
            v.vel = 0.0
            if v.canal:
                v.canal.parar()
                v.canal = None
            self.son("motor_apagar", vol=0.6)
            return self.decir(tr("Motor apagado."), True)
        if self.gasta(v) and self.litros(v) <= 0:
            self.son("motor_seco", cat="interfaz")
            return self.decir(EL.frase("frases_no_arranca") if EL.electrico(v.modelo) else tr("No arranca: no queda combustible."), True)
        if getattr(v, "arranque_hasta", None) is not None:
            return self.decir(tr("Ya lo estás arrancando: un momento."), True)
        estado = v.salud / max(1.0, v.salud_max)
        if estado < AJ["danado"] / 100.0 and random.random() * 100 < AJ["fallo_pct"]:
            self.son("motor_seco", cat="interfaz")
            return self.decir(tr("El motor tose y no arranca: está muy dañado. Prueba otra vez, o llévalo al taller."), True)
        if getattr(v, "puente", False) and AJ["puente"] > 0:     # forzado, sin llave: hay que hacerle el puente (issue 61)
            v.puente = False
            v.arranque_hasta = self.t + AJ["puente"]
            self.son("ganzua", vol=0.5)
            return self.decir(tr("No hay llave: le haces el puente. Tarda un momento."), True)
        self._arrancar_ya(v)

    def _arrancar_ya(self, v):
        v.arranque_hasta = None
        v.puente = False
        v.motor_apagado = False
        v.t_arrancado = self.t
        self.son("arranque", vol=0.6)
        self._motor(v, True)
        self.decir(tr("Motor en marcha."), True)

    def _motor(self, v, propio):
        if v.canal is None:
            if propio:
                from . import sistemas
                v.canal = self.son(v.modelo["motor"], bucle=True, vol=0.42 * sistemas.factor_motor_volumen(v), tono=v.modelo["tono"] * 0.6)
            else:
                v.canal = self.son(v.modelo["motor"], bucle=True, xy=(v.x, v.y), ref=7, maxd=95, vol=0.85, tono=v.modelo["tono"] * 0.6)

    @staticmethod
    def _linea_cruzada(a0, a1):
        if a1 > a0:
            k = math.floor(a1 / M.B)
            return k if k > math.floor(a0 / M.B) or (a0 < k * M.B <= a1) else None
        if a1 < a0:
            k = math.ceil(a1 / M.B)
            return k if k < math.ceil(a0 / M.B) else None
        return None

    def _mover_via(self, v, dt, lat_obj, decidir):
        m = self.mundo
        dx, dy = M.DIRS[v.dir]
        if dx == 0:
            i = m._idx(v.x, m.NX)
            obj = m.carril("V", i, v.dir, lat_obj)
            v.x += max(-6 * dt, min(6 * dt, obj - v.x))
            a0 = v.y
            v.y += dy * v.vel * dt
            if v.vel > 0:
                linea = self._linea_cruzada(a0, v.y)
                if linea is not None and 0 <= linea < m.NY:
                    self._en_cruce(v, i, linea, decidir)
            if v.dir in (0, 2) and (v.y < 0 or v.y > m.alto):    # el borde del mapa para a quien sigue de frente, no a quien acaba de girar en la última calle
                v.y = max(0.0, min(m.alto, v.y))
                v.vel = 0.0
        else:
            jj = m._idx(v.y, m.NY)
            obj = m.carril("H", jj, v.dir, lat_obj)
            v.y += max(-6 * dt, min(6 * dt, obj - v.y))
            a0 = v.x
            v.x += dx * v.vel * dt
            if v.vel > 0:
                linea = self._linea_cruzada(a0, v.x)
                if linea is not None and 0 <= linea < m.NX:
                    self._en_cruce(v, linea, jj, decidir)
            if v.dir in (1, 3) and (v.x < 0 or v.x > m.ancho):
                v.x = max(0.0, min(m.ancho, v.x))
                v.vel = 0.0
        v.rumbo = v.dir * 90.0

    def _en_cruce(self, v, i, j, decidir):
        antes = v.dir
        nd = decidir(v, i, j)
        if nd != v.dir:
            v.dir = nd
            m = self.mundo
            # El giro se hace en el centro del cruce, y el carril de quien gira a la derecha queda tres metros más atrás:
            # un coche del tráfico que gira así sale ya dentro de su calle nueva, no de vuelta en el morro del que le seguía.
            jv = self.j.veh
            av = 1.0
            if v is not jv and nd == (antes + 1) % 4:
                av = M.CARRIL + 4.5                              # a más de un coche de distancia del carril que deja
                if jv is not None:                               # salvo que justo ahí, en la calle nueva, esté tu vehículo: entonces gira como siempre y frena detrás de ti
                    ndx, ndy = M.DIRS[nd]
                    ox, oy = jv.x - i * M.B, jv.y - j * M.B
                    if abs(ox * ndy - oy * ndx - M.CARRIL) < 2.6 and av - 3.6 < ox * ndx + oy * ndy < av + 8.0:
                        av = 1.0
            if nd in (0, 2):
                v.x = m.carril("V", i, nd)
                v.y = j * M.B + M.DIRS[nd][1] * av
            else:
                v.y = m.carril("H", j, nd)
                v.x = i * M.B + M.DIRS[nd][0] * av
            v.rumbo = nd * 90.0

    def _validas(self, v, i, j, atras=False):
        ops = [d for d in (v.dir, (v.dir + 1) % 4, (v.dir - 1) % 4) if self.mundo.dir_valida(i, j, d)]
        if not ops or atras:
            ops.append((v.dir + 2) % 4)
        return ops

    def _viene_de_frente(self, v):
        """¿Viene tu vehículo de frente por esta misma calle, a punto de pasar por el cruce? Quien gira a la izquierda cruza
        tu carril: como en la calle de verdad, no se gira delante de quien viene."""
        jv = self.j.veh
        if jv is None or jv is v or jv.muerto or jv.vel < 1.0 or jv.dir != (v.dir + 2) % 4 or getattr(jv, "volando", False):
            return False
        dx, dy = M.DIRS[v.dir]
        a = (jv.x - v.x) * dx + (jv.y - v.y) * dy
        lat = abs((jv.x - v.x) * dy - (jv.y - v.y) * dx)
        return lat < 2 * M.CALZADA and -2.0 < a < 10.0 + jv.vel * 1.5

    def _decidir_trafico(self, v, i, j):
        ops = self._validas(v, i, j)
        if len(ops) > 1 and (v.dir - 1) % 4 in ops and self._viene_de_frente(v):
            ops.remove((v.dir - 1) % 4)
        if v.dir in ops and random.random() < 0.6:
            return v.dir
        return random.choice(ops)

    def _decidir_policia(self, v, i, j):
        px, py = self.pos()
        ops = self._validas(v, i, j)
        return min(ops, key=lambda d: abs((i + M.DIRS[d][0]) * M.B - px) + abs((j + M.DIRS[d][1]) * M.B - py) + random.uniform(0, 20))

    def _decidir_huida(self, v, i, j):
        px, py = self.pos()
        ops = self._validas(v, i, j)
        return max(ops, key=lambda d: math.hypot((i + M.DIRS[d][0]) * M.B - px, (j + M.DIRS[d][1]) * M.B - py) + random.uniform(0, 70))

    def _decidir_jugador(self, v, i, j):
        m = self.mundo
        g = v.giro
        if g == 0 and self.piloto_puesto():
            g = self.giro_gps()
        cand = {-1: (v.dir - 1) % 4, 1: (v.dir + 1) % 4, 2: (v.dir + 2) % 4}.get(g, v.dir)
        forzado = False
        if not m.dir_valida(i, j, cand):
            forzado = True
            cand = next(d for d in (v.dir, (v.dir + 1) % 4, (v.dir - 1) % 4, (v.dir + 2) % 4) if m.dir_valida(i, j, d))
        v.giro = 0
        self._parar_intermitente()
        self.cruce_act = (i, j)
        self.infraccion_semaforo(v, i, j)
        if cand != v.dir:
            if abs(v.vel) > 15:
                self.son("frenazo", vol=0.6)
                if abs(v.vel) > 30:
                    self.danar_vehiculo(v, 4)
                    self.decir(tr("¡Derrapas!"), prioridad="urgente")
                v.vel *= 0.6
            via = m.avenidas[i] if cand in (0, 2) else m.calles[j]
            if forzado or not self.piloto_calla("cruces"):           # con el piloto, la calle a la que gira, según Opciones
                self.decir((tr("Fin de la vía. ") if forzado else "") + tr('{via}, hacia el {v}.').format(via=(via), v=(M.NOMBRE_DIR[cand])), canal="cruces_gps")
        return cand

    def _parar_intermitente(self):
        c = getattr(self, "intermitente", None)
        if c:
            c.parar()
        self.intermitente = None

    # ---------------------------------------------------- entrar y salir
    def entrar_salir(self):
        if getattr(self, "pasajero", None) is not None:
            self.bajar_de_amigo()
            return
        if not self.j.veh and self.subir_con_amigo():
            return
        self._entrar_salir()

    def _entrar_salir(self):
        j = self.j
        if self.truco_entrar():                                  # la F te sube al vehículo fijado, esté donde esté (trucos.py)
            return
        if self.mundo.tipo == "mar" and j.veh:
            if j.veh.modelo.get("vuela"):
                self.decir(tr("No puedes bajarte de un helicóptero sobre el mar.") if not self.vuelo_real() else tr("No puedes posarte sobre el mar."), True)
                return
            if abs(j.veh.vel) > 3:
                self.decir(tr("Frena antes de tirarte al agua."), True)
                return
            self.salir_vehiculo()                               # te tiras al agua: el barco se queda donde está
            self.empezar_a_nadar(tr("Te tiras al agua."))
            return
        if j.veh:
            if j.veh.modelo.get("vuela") and self.vuelo_real() and self.vuelo_aterrizar(j.veh):
                return                                           # en el aire: la F aterriza, y al tocar tierra te bajas
            if abs(j.veh.vel) > 3:
                self.decir(tr("Frena antes de bajarte."), True)
                return
            if j.veh.modelo.get("vuela") and not self.mundo.transitable(j.veh.x, j.veh.y):
                self.decir(tr("No puedes aterrizar aquí: debajo hay un edificio. Busca una calle o un espacio abierto; la tecla C te dice sobre qué estás."), True)
                return
            self.salir_vehiculo()
            return
        if self.forzando:
            self.forzando["canal"].parar()
            self.forzando = None
            self.decir(tr("Dejas de forzar la cerradura."), True)
            return
        cerca = [v for v in self.vehiculos if not v.muerto and v.dist(j.x, j.y) <= 5.5 and not getattr(v, "volando", False)]
        from . import ferrocarril                                # un tranvía parado en su parada o un tren parado en la estación: te lo llevas
        if ferrocarril.robar_cercano(self, min((v.dist(j.x, j.y) for v in cerca), default=None)):
            return
        if not cerca:
            self.decir(tr("No hay ningún vehículo a tu lado. Usa el radar con Tabulador para encontrar uno."), True)
            return
        # Si con el radar (Tabulador) has dejado elegido un vehículo que está al alcance, la F sube a ese y no a otro;
        # pero si al lado está el vehículo de la misión, una elección del radar que no es él no le gana.
        elegido = self.radar_lista[self.radar_idx][3] if 0 <= self.radar_idx < len(self.radar_lista) else None
        de_mision = [v for v in cerca if v.tag == "mision"]
        if isinstance(elegido, Vehiculo) and any(v is elegido for v in cerca) and (not de_mision or any(v is elegido for v in de_mision)):
            v = elegido
        else:
            v = min(cerca, key=lambda v: (v.tag != "mision", not self._tuyo_para_subir(v), v.dist(j.x, j.y)))
        if v.ardiendo >= 0:
            self.decir(tr("¡Ese vehículo está ardiendo!"), True)
            return
        if self.sv_pedir_vehiculo(v):                            # lo dejó ahí otro jugador: el servidor dice quién se lo lleva
            return
        if self.vg_forcejeo_camuflado(v):                        # el coche camuflado lleva dos ocupantes de verdad (vigilancia.py)
            return
        if v.ia == "policia" and not v.desplegado and v.ocupado:
            self.decir(tr("Ese coche patrulla está lleno de policías."), True)
            return
        if v.ia == "enemigos" and v.ocupado:
            self.decir(tr("Ese vehículo está lleno de enemigos."), True)
            return
        if v.ia == "ambulancia":
            self.decir(tr("Los sanitarios están trabajando y no te dejan subir."), True)
            return
        if v.ia == "bomberos":                                   # el camión que acude a un fuego (vehiculos_calle.py)
            self.decir(tr("Los bomberos están trabajando y no te dejan subir."), True)
            return
        if getattr(v, "remolcado_por", None) is not None:        # el que lleva enganchado una grúa
            self.decir(tr("Ese coche va enganchado a una grúa."), True)
            return
        if v.ia == "chofer":                                     # tu chófer, que todavía está llegando: para y te recoge
            self._chofer_llega(v)
        elif self.sis.novatos.preguntar_robo(v, self._entrar_salir):      # si no es tuyo, antes se pregunta (novatos.py, foro 1023)
            return
        if v.ia in ("trafico", "huida") and v.ocupado:
            if abs(v.vel) > 6:
                self.decir(tr("Va demasiado rápido para abrir la puerta."), True)
                return
            self.son_puerta(v, xy=(v.x, v.y))
            p = Persona("civil", *self.mundo.punto_libre(v.x + 2, v.y + 2), nombre=tr("Conductor"))
            p.estado = "huye"
            p.t_estado = 12
            self.personas.append(p)
            self.voz_persona(p, "grito", vol=1.0)
            self.cm_suceso("robo_coche", v.x, v.y)                # pruebas, rumores, grupos y vigilancia (crimen_memoria.py)
            self.delito(2, tr("robo de vehículo con violencia"))
            v.ocupado = False
            v.en_marcha = True                                   # se lo quitas a su conductor: el motor sigue en marcha (issue 61)
            self._subir(v, True)
            return
        if v.cerrado:
            con_ganzua = j.objetos.get("ganzua", 0) > 0
            self.forzando = {"veh": v, "t": 1.5 if con_ganzua else 3.5, "ganzua": con_ganzua,
                             "canal": self.son("ganzua", bucle=True, vol=0.7)}
            self.decir(tr('Fuerzas la cerradura de {nombre}').format(nombre=(v.nombre)) + (tr(" con la ganzúa.") if con_ganzua else tr(". No te muevas.")), True)
            return
        prestado = getattr(v, "prestado", False)                 # el de una misión que te lo dejan: con la llave puesta y sin contarlo como robado (foro 1123)
        if v.ia == "aparcado" and not getattr(v, "propio", False) and not getattr(v, "en_marcha", False) and not prestado:
            v.puente = True                                      # aparcado y sin cerrar, pero la llave no está puesta: también hay que hacerle el puente
        self._subir(v, v.ia == "policia" or (not getattr(v, "propio", False) and not prestado))

    def _tuyo_para_subir(self, v):
        """Con varios vehículos pegados, la F prefiere el tuyo, o al que te lleva el GPS, al de un desconocido."""
        g = self.gps or {}
        return (self.es_mio(v) or v is getattr(self, "ultimo_veh", None) or getattr(v, "traido", False) or getattr(v, "red_dueno", False)
                or v is g.get("cosa") or v is g.get("sigue"))

    def son_puerta(self, v, xy=None):
        """Subir o bajar no suena igual en todo: una moto y una bici no tienen puerta, un barco es una cubierta,
        la puerta de un camión pesa y la de un deportivo es ligera."""
        return self.son_puerta_modelo(v.modelo, xy)

    def son_puerta_modelo(self, modelo, xy=None):
        """La puerta de un modelo de vehículo (también el de otro jugador, que aquí no es un vehículo del mundo)."""
        from .motos import dos_ruedas
        motor = modelo.get("motor", "")
        kw = {"xy": xy} if xy else {}
        if self.pas_puerta_autobus(modelo, xy):                 # la puerta neumática de los autobuses (pasajeros.py, issue 169)
            return None
        if dos_ruedas(modelo):
            return self.son("levantarse", vol=0.7, tono=1.25 if motor == "motor_bici" else 0.9, **kw)
        if modelo.get("barco"):
            return self.son("paso_muelle0", vol=0.9, tono=0.8, **kw)
        tono = {"motor_camion": 0.7, "motor_furgoneta": 0.82, "motor_tractor": 0.75, "motor_deportivo": 1.15,
                "motor_helicoptero": 1.3, "motor_avioneta": 1.3}.get(motor, 1.0)
        return self.son("puerta_coche", tono=tono, **kw)

    def _forzar(self, dt):
        f = self.forzando
        v = f["veh"]
        if v.muerto or v.dist(self.j.x, self.j.y) > 6:
            f["canal"].parar()
            self.forzando = None
            return
        f["t"] -= dt
        if f["t"] <= 0:
            f["canal"].parar()
            self.forzando = None
            v.cerrado = False
            if f["ganzua"]:
                self.j.objetos["ganzua"] -= 1
            elif v.con_alarma:
                v.alarma = self.son("alarma", bucle=True, xy=(v.x, v.y), ref=8, maxd=110, vol=0.8)
                v.t_alarma = 18.0
                self.decir(tr("¡Salta la alarma!"))
                self.delito(1.2, tr("robo de vehículo"), siempre=bool(v.tag))
            else:
                self.delito(0.5, tr("robo de vehículo"))
            if not v.tag:
                self.moc_botin("guantera")                       # a veces hay algo en la guantera (mochila.py)
            v.puente = True                                      # forzado: sin llave, arrancarlo a mano lleva un momento (issue 61)
            self._subir(v, True)

    def _subir(self, v, robado, callar=False):
        j = self.j
        if getattr(v, "tag", None) == "camuflado":              # por cualquier otra vía: deja de ser un coche camuflado
            self._vg_soltar(v)
        if getattr(self, "nadando", False):                  # sales del agua
            self._fin_agua()
            self.son("salpicadura", vol=0.6)
        if v.sirena:
            v.sirena.parar()
            v.sirena = None
        if v.canal:
            v.canal.parar()
            v.canal = None
        if v.plaza is not None:
            self.plazas_usadas.add(v.plaza)
            self.plazas_activas.pop(v.plaza, None)
            v.plaza = None
        if v.ia == "policia":
            self.delito(3, tr("robo de un coche patrulla"), siempre=True)
        v.ia = None
        v.ocupado = False
        v.vel = 0.0
        if robado and not getattr(v, "propio", False):
            j.stats["vehiculos_robados"] += 1
            v.robado = True                                      # para el desguace: no es tuyo, con papeles, hasta que lo mejores
            self.ventanilla_al_robar(v)                          # lo que se veía dentro, a la mochila (tactica.py)
        v.propio = True
        j.veh = v
        if v.modelo.get("vuela") and self.vuelo_real():
            self.vuelo_prep(v)                                   # altura, fase y combustible (vuelo.py)
        con_chofer = self.chofer_al_subir(v)                     # si lo trae tu chófer, vas de pasajero
        j.agachado = False
        self.oy_rumbo = v.rumbo
        self.ultimo_veh = None
        self.son_puerta(v)
        # El motor al subir (issues 48 y 61): en marcha si ya lo estaba (en un golpe, o quitado a su conductor) o si conduce
        # otro (tu chófer, tu pareja, alguien que te lleva: lo arranca quien conduce, también con el arranque a mano de
        # Mayúsculas E); si no, arranca solo con la opción «Arrancar el motor al subir», salvo que lo dejaras apagado con
        # Mayúsculas E. Sin motor, nada.
        sin_motor = v.modelo.get("motor") == "motor_bici" or bool(v.modelo.get("sin_motor"))
        en_marcha = bool(getattr(v, "en_marcha", False))
        dejado_apagado = bool(getattr(v, "motor_apagado", False)) and not en_marcha
        arranca = sin_motor or en_marcha or con_chofer or (self.cfg["motor_al_subir"] and not dejado_apagado)
        # Robado aparcado: sin llave no arranca solo, ni con «Arrancar el motor al subir»: el puente se hace antes de andar.
        sin_llave = not con_chofer and not sin_motor and not en_marcha and bool(getattr(v, "puente", False)) and _ajustes_motor(self.datos)["puente"] > 0
        if sin_llave:
            arranca = False
        if arranca:
            if not sin_motor and not en_marcha:
                self.son("arranque", vol=0.6)
            v.motor_apagado = False
            v.t_arrancado = self.t
            self._motor(v, True)
        else:
            v.motor_apagado = True
        v.en_marcha = False
        v.marcha_audio = 1
        v.arranque_hasta = None
        puente_solo = sin_llave and self.cfg["motor_al_subir"] and not dejado_apagado
        if puente_solo:                                          # con «Arrancar el motor al subir», el puente se empieza solo
            v.puente = False
            v.arranque_hasta = self.t + _ajustes_motor(self.datos)["puente"]
            self.son("ganzua", vol=0.5)
        self.piloto_en_pausa = False
        self.rodadura = self.son("rodadura", bucle=True, vol=0.0)
        self.preparar_conduccion()
        self.sv_subido(v)
        radio = self.app.radio
        self._hilo = False
        if self.j.walkman and radio.sonando_ahora() and radio.actual == self.cfg["emisora"] % len(radio.emisoras):
            radio.poner_nivel(1.0)                               # ya la venías oyendo por los auriculares: sigue sin cortarse
            r = radio.nombre()
        else:
            radio.poner_nivel(1.0)
            r = radio.sintonizar(self.cfg["emisora"])
        moto_antes, moto_despues = (self.mt_al_subir(v, "\x00").split("\x00") + [""])[:2]      # levantarla del suelo y el casco (motos.py)
        if callar:
            return
        if con_chofer:
            self.decir(moto_antes + self.chofer_texto_subir(v), True)
            return
        suyo = tr(', tu {nombre}').format(nombre=(v.modelo['nombre'])) if v.nombre != v.modelo["nombre"] and getattr(v, "mio", False) else ""      # con nombre propio: se dice también qué es
        txt = tr('Subes a {nombre}{suyo}. Estado {int} por ciento. Miras al {cardinal}.').format(nombre=(v.nombre), suyo=(suyo), int=(int(100 * v.salud / v.salud_max)), cardinal=(M.cardinal(v.rumbo)))
        txt = moto_antes + txt
        if puente_solo:
            txt += " " + tr("No hay llave: le haces el puente. Tarda un momento.")
        elif sin_llave:
            txt += " " + tr('Motor apagado y sin llave: {tecla} le hace el puente.').format(tecla=self.tecla_motor_txt())
        elif not arranca:
            txt += " " + tr('Motor apagado. {tecla} lo arranca.').format(tecla=self.tecla_motor_txt())
        if v.modelo.get("trabajo"):
            txt += tr(" Pulsa J para trabajar con este vehículo.")
        if v.modelo.get("sirena"):
            txt += tr(" La tecla P enciende la sirena.")
        if v.modelo.get("vuela"):
            txt += self.vuelo_texto_subir(v) if self.vuelo_real() else tr(" Vuelas por encima de todo: izquierda y derecha giran, arriba acelera. Para bajarte, detente sobre una calle o un espacio abierto.")
        elif self.cfg["piloto_gps"] and not v.modelo.get("barco") and self.mundo.tipo != "mar":
            # el piloto se puede dejar puesto en Opciones: que se sepa por qué no arranca solo
            if not self.modo_asistido():
                txt += tr(" Tienes el piloto del GPS puesto, pero solo conduce en conducción asistida, y ahora vas en libre.")
            elif self.gps:
                txt += tr(' El piloto del GPS te lleva a {nombre}: no toques las flechas.').format(nombre=(self.gps['nombre']))
            else:
                txt += tr(" El piloto del GPS está puesto: marca un destino y te lleva solo.")
        self.decir(txt + moto_despues, True)
        if self.app.radio.id_actual() != "apagada":
            self.decir(r)

    # ------------------------------------------------------------ la radio a pie y en los locales
    def ambiente_cfg(self):
        """Los ajustes de la radio a pie y en los locales, de los datos del juego."""
        d = next((x for x in self.datos.get("ambiente", []) if isinstance(x, dict)), {})
        try:
            return {"locales": tuple(d.get("locales_con_musica") or LOCALES_CON_MUSICA),
                    "walkman": max(0.05, min(1.0, float(d.get("volumen_auriculares", NIVEL_WALKMAN * 100)) / 100.0)),
                    "hilo": max(0.02, min(1.0, float(d.get("volumen_local", NIVEL_HILO * 100)) / 100.0))}
        except (TypeError, ValueError):
            return {"locales": LOCALES_CON_MUSICA, "walkman": NIVEL_WALKMAN, "hilo": NIVEL_HILO}

    def walkman_puesto(self):
        return bool(self.j.walkman) and self.j.objetos.get("walkman", 0) > 0

    def walkman(self):
        """Mayúsculas R, a pie: el reproductor con auriculares. Cada pulsación pasa a la emisora siguiente; una de ellas es apagado."""
        j = self.j
        radio = self.app.radio
        if not j.objetos.get("walkman"):
            self.app.son("error")
            self.decir(tr("No tienes reproductor con auriculares. Se compra en las tiendas."), True)
            return
        self._hilo = False
        if not j.walkman:
            j.walkman = True                                     # al encenderlo, la emisora en la que lo dejaste
            if radio.emisoras[self.cfg["emisora"] % len(radio.emisoras)]["id"] == "apagada":
                self.cfg["emisora"] = (self.cfg["emisora"] + 1) % len(radio.emisoras)
        else:
            self.cfg["emisora"] = (self.cfg["emisora"] + 1) % len(radio.emisoras)
        self.app.son("radio_cambio")
        radio.poner_nivel(self.ambiente_cfg()["walkman"])
        texto = radio.sintonizar(self.cfg["emisora"])
        if radio.id_actual() == "apagada":
            j.walkman = False
            self.decir(tr("Reproductor apagado. Te quitas los auriculares."), True)
        else:
            self.decir(tr("Auriculares puestos. ") + texto, True)

    def walkman_al_empezar(self):
        """Al cargar una partida en la que ibas con los auriculares puestos, sigue sonando."""
        if self.walkman_puesto() and not self.j.veh:
            self.app.radio.poner_nivel(self.ambiente_cfg()["walkman"])
            self.app.radio.sintonizar(self.cfg["emisora"])

    def hilo_musical(self, l):
        """Al entrar en un local con música: suena una emisora del juego, bajita, como en las tiendas de verdad. Cada local
        tiene la suya. Si ya llevas los auriculares puestos, sigues oyendo lo tuyo."""
        radio = self.app.radio
        if self.j.veh or self.walkman_puesto() and radio.sonando_ahora():
            return False
        amb = self.ambiente_cfg()
        if l.get("sin_musica") or not (l.get("musica") or l.tipo in amb["locales"]):
            return False
        musicales = radio.musicales()
        if not musicales:
            return False
        import zlib
        radio.poner_nivel(amb["hilo"])
        radio.sintonizar(musicales[zlib.crc32(l.id.encode("utf-8")) % len(musicales)])
        self._hilo = True
        return True

    def fin_hilo_musical(self):
        if getattr(self, "_hilo", False):
            self._hilo = False
            self.app.radio.apagar()

    def salir_vehiculo(self, forzado=False):
        j = self.j
        v = j.veh
        if not v:
            return
        j.veh = None
        self._parar_intermitente()
        if v.canal:
            v.canal.parar()
            v.canal = None
        if getattr(self, "rodadura", None):
            self.rodadura.parar()
            self.rodadura = None
        if self.walkman_puesto() and self.app.radio.id_actual() != "apagada":
            self.app.radio.poner_nivel(self.ambiente_cfg()["walkman"])            # te bajas con los auriculares puestos: sigue sonando
        else:
            self.app.radio.apagar()
        if self.sirena_propia:
            self.sirena_propia.parar()
            self.sirena_propia = None
        v.vel = 0.0
        v.ia = None
        if getattr(v, "fase", None) is not None:                 # una aeronave que dejas, la dejas posada
            v.fase, v.alt = "tierra", 0.0
        rad = math.radians(v.rumbo + 90)
        for lado in (3.0, -3.0, 5.0, -5.0, 0.0):
            x, y = v.x + math.sin(rad) * lado, v.y + math.cos(rad) * lado
            if self.mundo.transitable(x, y):
                j.x, j.y = x, y
                break
        if not self.mundo.transitable(j.x, j.y):
            j.x, j.y = self.mundo.punto_libre(v.x, v.y)
        j.rumbo = v.rumbo
        self.libre_temp = False
        if self.trabajo and self.trabajo.get("veh") is v:
            self.terminar_trabajo(tr("Dejas el vehículo de trabajo: se acaba el servicio.") + (tr(" La carga se queda sin entregar. Para volver a empezar, sube al camión y pulsa J.") if self.trabajo.get("tipo") == "camion" else ""))
        if not v.tag and not v.muerto:
            self.ultimo_veh = v
            self.veh_fuera = None                                # el que cuenta es el último del que te bajas
            self.ultimo_veh_trabajo = None
            for d in self.mis_lejos:
                d.pop("ultimo", None)
        elif not v.muerto and getattr(v, "de_trabajo", False):   # el coche patrulla del turno y los demás que te prestan para trabajar (foro, 1.8.4): Mayúsculas L lo encuentra
            self.ultimo_veh_trabajo = v
        self.sv_bajado(v)
        self.mt_al_bajar(v)                                      # te quitas el casco (motos.py)
        if not forzado:
            self.son_puerta(v)
            aviso = ""
            if v.modelo.get("vuela") and not self.es_mio(v) and self.puede_ser_mio(v) and not getattr(v, "avisado_suyo", False):
                v.avisado_suyo = True                            # un helicóptero robado se pierde si coges otro (foro, 1.7.6): se avisa una vez
                aviso = tr(" No es tuyo: si coges otro vehículo o te alejas, se pierde. Para quedártelo, ponlo a tu nombre en el móvil, en Mis vehículos.")
            self.decir(tr('Te bajas. {describir}.').format(describir=(self.mundo.describir(j.x, j.y))) + aviso, True)

    # ------------------------------------------------------ teclas al volante
    def tecla_coche(self, ev, mayus):
        k = ev.key
        v = self.j.veh
        if k == pygame.K_j and mayus:                            # hablar con quien va contigo y dar órdenes a los tuyos (foro_183c.py, 1.8.3)
            from . import foro_183c
            foro_183c.menu_viaje(self)
            return
        if self.chofer_tecla(k, mayus):                                 # conduce tu chófer: las teclas de conducir no hacen nada
            return
        if self.crucero_tecla(k, mayus) or self.sis.vehiculos_mas.tecla(k, mayus):      # la velocidad fija (ayudas_juego.py) o el cambio manual (vehiculos_mas.py)
            return
        if k in (pygame.K_LEFT, pygame.K_RIGHT) and self.modo_asistido():
            g = 1 if k == pygame.K_RIGHT else -1
            self._parar_intermitente()
            if v.giro == g:
                v.giro = 0
                self.decir(tr("Intermitente quitado. Seguirás recto."), True)
            else:
                v.giro = g
                self.intermitente = self.son("intermitente", bucle=True, pan=0.7 * g, vol=0.6)
                self.decir(tr("Girarás a la ") + (tr("derecha") if g > 0 else tr("izquierda")) + tr(" en el próximo cruce."), True)
        elif k == pygame.K_u:
            if abs(v.vel) > 6:
                self.decir(tr("Frena para dar media vuelta."), True)
            elif self.modo_asistido():
                v.dir = (v.dir + 2) % 4
                v.rumbo = v.dir * 90.0
                v.aviso_cruce = None
                self.decir(tr('Media vuelta. Ahora vas hacia el {v}.').format(v=(M.NOMBRE_DIR[v.dir])), True)
            else:
                v.rumbo = (v.rumbo + 180) % 360
                self.decir(tr('Media vuelta. Vas hacia el {cardinal}.').format(cardinal=(M.cardinal(v.rumbo))), True)
        elif k == pygame.K_s and mayus:
            self.saltar_del_aparato()                            # saltar en paracaídas del helicóptero o la avioneta (acrobacias.py)
        elif k == pygame.K_s:
            self.usar_nitro()                                    # el nitro del taller (tuneo.py)
        elif k == pygame.K_h:
            if self.sis.torre.tecla_h(v):                        # en una aeronave, la radio con la torre de control (torre.py)
                return
            self.son(self.claxon_de(v), vol=0.8)                 # el claxon que elegiste en el taller, o el suyo
            self.enviar_evento("claxon")
            self.eventos.emitir("claxon", veh=v)                # el coche fúnebre lo nota (coche_funebre.py)
            for p in self.personas:
                if p.tipo == "civil" and not p.muerto and p.dist(v.x, v.y) < 18 and p.estado == "pasea":
                    self.asustar(p, 4, "aparta", grito=0.15)
        elif k == pygame.K_r:
            self.sis.radio_propia.tecla_r(mayus)                 # emisora siguiente o apagada; Mi música, una parada (radio_propia.py)
        elif k == pygame.K_e and mayus:
            self.alternar_motor()
        elif k == pygame.K_e:
            if not self.modo_asistido():
                v.rumbo = round(v.rumbo / 90.0) * 90 % 360
                self.decir(tr('Enderezas hacia el {cardinal}.').format(cardinal=(M.cardinal(v.rumbo))), True)
        elif k == pygame.K_j:
            if not self.sis.ventanillas.hablar():                # con la ventanilla bajada, hablar con quien está junto al coche (ventanillas.py)
                self.alternar_trabajo()
        elif k == pygame.K_w and mayus:
            self.decir(self.vehiculo_estado_txt(v), True)
        elif k == pygame.K_w:
            self.decir(tr('{int} kilómetros por hora.').format(int=(int(abs(v.vel) * 3.6))) + self.altura_txt(v), True)
        elif k == pygame.K_y and mayus:
            self.cambiar_estilo_piloto()
        elif k == pygame.K_y and getattr(self, "piloto_en_pausa", False) and self.cfg["piloto_gps"]:
            self.piloto_en_pausa = False                         # el piloto esperaba tras llegar: sigue hacia el destino nuevo (issue 62)
            self.decir(tr('El piloto sigue hacia {nombre}.').format(nombre=(self.gps or {}).get("nombre", tr("el destino"))) if self.gps
                       else tr("Piloto del GPS activado. Marca un destino en el GPS y el coche irá solo."), True)
        elif k == pygame.K_y and piloto_vehiculos.reanudar(self, v):
            pass                                                 # el barco o el aparato al que le quitaste el mando: el piloto vuelve a llevarlo
        elif k == pygame.K_y:
            self.piloto_en_pausa = False
            self.cfg["piloto_gps"] = not self.cfg["piloto_gps"]
            v.piloto_gps = None                                  # el piloto del agua y del aire empieza de cero (piloto_vehiculos.py)
            if not self.cfg["piloto_gps"]:
                self.decir(tr("Piloto del GPS desactivado."), True)
            elif (v.modelo.get("barco") or v.modelo.get("vuela") or self.mundo.tipo == "mar") and piloto_vehiculos.activo(self):
                self.decir(piloto_vehiculos.aviso_y(self, v), True)              # también en el agua y en el aire (issue 156)
            elif v.modelo.get("barco") or self.mundo.tipo == "mar":
                self.decir(tr("Piloto del GPS activado, pero en el agua no conduce: solo en tierra."), True)
            elif v.modelo.get("vuela"):
                self.decir(tr("Piloto del GPS activado para cuando conduzcas en tierra. En el aire no lleva los mandos")
                           + (tr(": para eso está el piloto automático del vuelo.") if self.vuelo_real() else "."), True)
            elif not self.modo_asistido():
                self.decir(tr("Piloto del GPS activado, pero solo funciona en conducción asistida. Cámbiala en Opciones, Movimiento y conducción."), True)
            elif not self.gps:
                self.decir(tr("Piloto del GPS activado. Marca un destino en el GPS y el coche irá solo: acelera, frena, gira y para en los semáforos."), True)
            else:
                self.decir(tr('Piloto del GPS activado: el coche va solo hasta {nombre}. Con cualquier flecha o el espacio mandas tú.').format(nombre=(self.gps['nombre'])), True)

    def estilo_piloto(self):
        """Cómo conduce el piloto del GPS: normal, prisa, mucha_prisa o temerario (Opciones, o Mayúsculas Y al volante)."""
        if self.chofer_conduce():                                # quien te lleva conduce a su manera, no con tu modo del piloto (foro, 1.8.9)
            e = self.chofer.get("estilo", "normal")
        else:
            e = self.cfg["piloto_estilo"]
        return e if e in ESTILOS_PILOTO else "normal"

    def cambiar_estilo_piloto(self):
        orden = list(ESTILOS_PILOTO)
        self.cfg["piloto_estilo"] = orden[(orden.index(self.estilo_piloto()) + 1) % len(orden)]
        self.cfg.guardar()
        self._piloto_prisa = None                                # que diga cómo va con el estilo nuevo
        self.son("menu_mover", cat="interfaz", vol=0.6)
        self.decir(texto_estilo_piloto(self.estilo_piloto()), True)

    def piloto_huye(self):
        """¿Pasa el piloto en rojo porque te persigue la policía? Según la opción «Con la policía detrás, el piloto»: con
        prisa (lo de serie), si va con prisa; siempre, en cualquier modo; no, manda solo el modo, como antes. Tu chófer no."""
        modo = self.cfg["piloto_huida"]
        if not self.j.estrellas or modo == "no" or self.chofer_conduce():
            return False
        return modo == "siempre" or self.estilo_piloto() == "prisa"

    def piloto_calla(self, que):
        """Con el piloto del GPS llevando el coche, ¿se callan los cruces y las calles («cruces») o los barrios («barrios»)?
        Según la opción «Con el piloto del GPS, anunciar»: todo (lo de siempre), solo los barrios, o nada. A pie y
        conduciendo tú, se anuncia todo como siempre."""
        modo = self.cfg["piloto_avisos"]
        if modo == "todo" or self.j.veh is None or not self.piloto_completo():
            return False
        return modo == "nada" or que == "cruces"

    def piloto_puesto(self):
        """El piloto del GPS está activado, o conduce tu chófer, que usa el mismo piloto."""
        return bool(self.cfg["piloto_gps"]) or self.chofer_conduce()

    def piloto_completo(self):
        """¿Conduce el coche solo? Con el piloto del GPS activado, en conducción asistida, en tierra y con un destino marcado.
        Tras llegar a un destino, si el GPS se pone solo con otro, el piloto espera parado a que se lo digas (issue 62)."""
        v = self.j.veh
        return bool(self.piloto_puesto() and self.gps and v and self.modo_asistido() and self.mundo.tipo != "mar"
                    and not v.modelo.get("barco") and not v.modelo.get("vuela") and not getattr(self, "piloto_en_pausa", False))

    def hace_falta_vuelta(self, v, ruta=None):
        """¿Queda el siguiente punto de la ruta detrás del vehículo? La misma cuenta para la voz del GPS y para el piloto,
        que es quien la hace cuando conduce (issue 62): más de 8 metros y más de 120 grados."""
        ruta = (self.gps or {}).get("ruta") if ruta is None else ruta
        if not ruta or v is None:
            return False
        px, py = ruta[0]
        return math.hypot(px - v.x, py - v.y) > 8 and abs(M.norm180(M.rumbo_a(px - v.x, py - v.y) - v.rumbo)) > 120

    def pausar_piloto(self, nombre):
        """Has llegado y el GPS se pone solo con el destino siguiente (el de antes del desvío, el paso siguiente de una misión):
        el piloto no arranca hacia allí sin preguntar. Se para, dice adónde iría y espera a la tecla del piloto."""
        v = self.j.veh
        if v is None or not self.piloto_puesto() or not self.modo_asistido() or v.modelo.get("vuela") or v.modelo.get("barco") or self.chofer_conduce():
            return False
        self.piloto_en_pausa = True
        from . import teclado
        self.decir(tr('El piloto se para aquí. El siguiente destino es {nombre}: {tecla} sigue con el piloto, o conduce tú.').format(
            nombre=nombre, tecla=teclado.textos(self.cfg, tr("la Y"))), canal="gps")
        return True

    def piloto_en_carrera(self):
        """¿Vas corriendo una carrera, de una misión (ya con la salida dada) o de las del sitio de carreras?"""
        ms = self.mision
        if ms and (ms.get("carrera") or {}).get("fase") == "corre":
            pasos = ms["def"].get("pasos") or []
            if 0 <= ms.get("paso", -1) < len(pasos) and pasos[ms["paso"]].get("tipo") == "carrera":
                return True
        return bool(self.trabajo and self.trabajo.get("tipo") == "carrera")

    def piloto_en_ruta(self):
        """¿Vas por los puntos de un paso de ruta de una misión, en vehículo? (1.8.4, foro: en La caja de la huelga y en
        las demás misiones de repartir por varios sitios, el piloto se paraba en cada punto y había que pulsar otra vez la
        Y. Los puntos de una ruta son un mismo paso: se pasa por ellos y se sigue.)"""
        ms = self.mision
        if not ms or self.j.veh is None:
            return False
        pasos = ms["def"].get("pasos") or []
        if not 0 <= ms.get("paso", -1) < len(pasos):
            return False
        p = pasos[ms["paso"]]
        return p.get("tipo") == "ruta" and ms.get("ruta_i", 0) < len(p.get("puntos") or [])

    def piloto_sigue_solo(self):
        """¿El destino nuevo es el siguiente de una carrera o de un trabajo con vehículo? Entonces el piloto no se para a
        preguntar (issue 62 era para las misiones y los desvíos): en una carrera, parar en un punto de control es perderla;
        y en el taxi, la ambulancia, el autobús o el reparto, el cliente o la parada siguiente esperan (foro, 1.8.1).
        En los trabajos se puede quitar en Opciones."""
        if self.piloto_en_carrera() or self.piloto_en_ruta():
            return True
        t = self.trabajo
        if not t or not self.cfg["piloto_trabajos"] or self.j.veh is None:
            return False
        # Los trabajos que se hacen con un vehículo suyo (taxi, ambulancia, moto de mensajería...) siguen con ese mismo; los
        # que valen con cualquiera (el reparto de pizzas, la limpieza, el turno de policía), con el que lleves, propio,
        # traído o de la empresa: antes el piloto se paraba en cada entrega de pizzas con un vehículo tuyo (foro, 1.8.3).
        return t.get("veh") is self.j.veh if "veh" in t else True

    def piloto_ritmo(self):
        """(prisa, salta los semáforos, carrera sin parar) del piloto ahora: manda el estilo que elige el jugador; solo la
        sirena propia y las carreras (si la opción lo deja) van sin parar en rojo. Ver _pilotar."""
        estilo = self.estilo_piloto()
        carrera_sin_parar = self.piloto_en_carrera() and bool(self.cfg["piloto_carreras_sin_parar"])
        salta = bool(self.sirena_propia) or estilo in ("mucha_prisa", "temerario") or carrera_sin_parar or self.piloto_huye()
        if self.chofer_conduce():
            from . import foro_183c
            if foro_183c.huye(self):                             # tu pareja sale de un tiroteo: corre más, pero para en rojo (1.8.3)
                return True, salta, carrera_sin_parar
        return salta or estilo == "prisa", salta, carrera_sin_parar

    def destino_en_calzada(self, g):
        """Adónde puede llegar de verdad un vehículo que va al destino g: el destino, o la calzada frente a él si el sitio
        queda lejos de la calle (una fuente en mitad de la plaza, una escombrera, una playa). Un coche no sale de la
        calzada: antes el piloto daba medias vueltas sin fin a treinta o cuarenta metros del sitio, y no llegaba nunca
        (1.8.4, revisión de las misiones tras el foro). En el mar, volando, o siguiendo a alguien, el destino tal cual."""
        dx, dy = g["dest"]
        v = self.j.veh
        if (v is None or g.get("sigue") is not None or self.mundo.tipo == "mar" or v.modelo.get("vuela") or v.modelo.get("barco")
                or not hasattr(self.mundo, "plaza_en")):
            return dx, dy
        if g.get("_calzada_de") != (dx, dy):
            cx, cy, _ = self.mundo.plaza_en(dx, dy)
            g["_calzada_de"] = (dx, dy)
            g["_calzada"] = (float(cx), float(cy)) if math.hypot(cx - dx, cy - dy) > 15 else (dx, dy)
        return g["_calzada"]

    def _llegado_a(self, g):
        """¿Está el vehículo en el destino g, o casi? (Si el sitio queda lejos de la calle, en la calzada de enfrente.)"""
        v = self.j.veh
        if v is None or g is None or g.get("sigue") is not None:
            return False
        dx, dy = self.destino_en_calzada(g)
        return math.hypot(dx - v.x, dy - v.y) <= max(16.0, float(g.get("radio") or 16)) * 1.5

    def _pilotar(self, v, dt, freno):
        """El piloto lleva los pedales: velocidad de ciudad, despacio al llegar y parado en rojo o con algo delante."""
        mo = v.modelo
        if getattr(v, "seco", False):                            # sin combustible no hay piloto que valga
            return
        dx, dy = self.destino_en_calzada(self.gps)               # si el sitio queda lejos de la calle, se para en la calzada de enfrente
        dist = math.hypot(dx - v.x, dy - v.y)
        # El estilo que eliges (Opciones, o Mayúsculas Y al volante) manda siempre: normal va a velocidad de ciudad y para en
        # rojo aunque la misión o el trabajo vayan contra el reloj (antes, en una misión con tiempo, el piloto decía que iba
        # con prisa y se saltaba los semáforos aunque lo tuvieras en normal; foro, 1.8.2). Con prisa corre más y espera en
        # rojo; con mucha prisa va a todo lo que da el vehículo y no para en los semáforos; el temerario, además, no frena por
        # el de delante (ver conducir). Todos frenan para las curvas.
        # Solo hay dos excepciones, y las dos se dicen: con tu sirena puesta, y en una carrera si en Opciones lo tienes
        # puesto (piloto_carreras_sin_parar, de serie sí), porque los rivales no esperan en rojo.
        estilo = self.estilo_piloto()
        prisa, salta, carrera_sin_parar = self.piloto_ritmo()
        # lo que da de verdad el vehículo: con sus mejoras, sus averías, su estado y tu habilidad, lo mismo que cuando conduces tú
        from . import sistemas
        tope = self.velocidad_maxima(v)
        if estilo in ("mucha_prisa", "temerario") or carrera_sin_parar:     # a toda velocidad; el temerario, además, sin la frenada automática (ver conducir)
            objetivo = tope
        else:
            objetivo = min(mo["vel_max"] * 0.85, 21.0) if prisa else min(mo["vel_max"] * 0.6, 14.0)
        quien = self.chofer["nombre"].split(",")[0] if self.chofer_conduce() else tr("El piloto")
        el_piloto = tr('el piloto') if quien in ('El piloto', tr('El piloto')) else quien
        estado = (prisa, salta, carrera_sin_parar)
        if prisa and getattr(self, "_piloto_prisa", None) != estado:
            if carrera_sin_parar and estilo not in ("mucha_prisa", "temerario"):
                self.decir(tr('Carrera: {v} va a toda velocidad y no para en los semáforos, como los rivales. Puedes quitarlo en Opciones, Movimiento y conducción.').format(v=el_piloto), canal="gps")
            elif self.sirena_propia and estilo not in ("mucha_prisa", "temerario"):
                self.decir(tr('Con la sirena puesta, {v} corre más y no espera en los semáforos.').format(v=el_piloto), canal="gps")
            elif self.piloto_huye() and estilo not in ("mucha_prisa", "temerario"):
                self.decir(tr('Con la policía detrás, {v} corre más y no espera en los semáforos. Puedes cambiarlo en Opciones, Movimiento y conducción.').format(v=el_piloto), canal="gps")
            else:
                self.decir(tr('Vas con prisa: {v} corre más').format(v=el_piloto) + (tr(" y no espera en los semáforos.") if salta else tr(", pero espera en los semáforos.")), canal="gps")
        elif not prisa and getattr(self, "_piloto_reloj", None) is not self.mision and self.mision and self.mision.get("limite") is not None:
            self._piloto_reloj = self.mision                     # una vez por misión: va contra el reloj, pero manda tu estilo
            from . import teclado
            self.decir(tr('Vas contra el reloj, pero {v} va en modo normal y para en los semáforos. Con {tecla} lo cambias.').format(
                v=el_piloto, tecla=teclado.textos(self.cfg, tr("Mayúsculas Y"))))
        self._piloto_prisa = estado if prisa else None
        objetivo = min(objetivo, self._piloto_curva(v, freno))
        sigue = self.gps.get("sigue")
        if sigue is not None and getattr(sigue, "no_embestir", False):
            # el conductor temerario al que das el alto, o el que ya ha parado (agente.py, 1.8.3): el piloto se queda
            # detrás, a unos diez metros, a su ritmo; antes se le echaba encima una y otra vez hasta reventarlo
            hueco = dist - 10.0
            objetivo = 0.0 if hueco <= 0 else min(objetivo, max(0.0, getattr(sigue, "vel", 0.0)) + hueco * 0.6)
        ruta = self.gps.get("ruta") or []
        if ruta and self.modo_asistido():                        # el destino ha quedado atrás (te has pasado, o el que persigues ha girado): media vuelta
            if self.hace_falta_vuelta(v, ruta):
                if v.vel > 6:
                    v.vel = max(0.0, v.vel - freno * dt)
                    return
                v.dir = (v.dir + 2) % 4
                v.rumbo = v.dir * 90.0
                v.aviso_cruce = None
                if self.t - getattr(self, "t_piloto_vuelta", -99) > 5:
                    self.t_piloto_vuelta = self.t
                    self.decir(tr('{quien} da media vuelta. Ahora vas hacia el {v}.').format(quien=(quien), v=(M.NOMBRE_DIR[v.dir])), canal="gps")
                return
        if self.gps.get("sigue") is None and not self.gps.get("de_paso"):      # a un sitio se llega y se para; a quien persigues, o a un punto de control de una carrera, no
            radio = self.gps.get("radio") or 16
            if dist < 45:
                objetivo = min(objetivo, max(2.0, dist * 0.3))
            if dist <= radio * 0.8:
                objetivo = 0.0                                   # ha llegado: se detiene, para que puedas entrar o entregar
                if v.vel > 0.5:
                    self._piloto_parado = False
                elif not getattr(self, "_piloto_parado", False):
                    self._piloto_parado = True
                    if self.chofer_conduce():
                        self.son("llegada", cat="interfaz", vol=0.6)
                        self._chofer_dice("chofer_frases_llegada", tr('{nombre}. Con F te bajas, y te espera.').format(nombre=(self.gps['nombre'])))
                    else:
                        self.decir(tr('El piloto se detiene: has llegado a {nombre}.').format(nombre=(self.gps['nombre'])), canal="gps")
            else:
                self._piloto_parado = False
        hasta_linea = None if salta else self._piloto_semaforo(v, freno)
        if hasta_linea is not None:
            # frena para quedarse en la línea, sea cual sea el vehículo: un autobús frena peor que un turismo y antes se metía en el cruce
            objetivo = min(objetivo, math.sqrt(2.0 * max(1.0, freno * 0.8) * max(0.0, hasta_linea - 0.6)))
            if objetivo < 0.8:
                objetivo = 0.0
            if self.t - getattr(self, "t_aviso_rojo", -99) > 20:
                self.t_aviso_rojo = self.t
                self.decir(tr('Semáforo en rojo. {quien} espera.').format(quien=(quien)), canal="gps")
        if estilo != "temerario":                                 # el temerario no mira a nadie: por eso choca
            hasta_paso = self._piloto_cede(v, freno)
            gente = self._piloto_gente(v)
            if gente is not None:
                hasta_paso = gente if hasta_paso is None else min(hasta_paso, gente)
            if hasta_paso is not None:
                objetivo = min(objetivo, math.sqrt(2.0 * max(1.0, freno * 0.8) * max(0.0, hasta_paso - 0.6)))
                if objetivo < 0.8:
                    objetivo = 0.0
        if v.vel < objetivo:
            v.vel = min(objetivo, v.vel + mo["acel"] * sistemas.factor_aceleracion(v) * 0.8 * dt)     # el motor mejorado también acelera más
        elif v.vel > objetivo:
            v.vel = max(objetivo, v.vel - freno * dt)

    def velocidad_maxima(self, v):
        """Lo más que puede ir este vehículo ahora: el modelo, sus mejoras de motor, sus averías, cómo está y tu habilidad.
        Es el tope al conducir tú y el objetivo del piloto cuando va a toda velocidad."""
        from . import sistemas
        return (v.modelo["vel_max"] * self.factor_averia_velocidad(v) * sistemas.factor_velocidad(v)
                * (0.55 + 0.45 * min(1.0, v.salud / (0.5 * v.salud_max))) * (1 + 0.01 * self.nivel("conduccion") + self.sis.habilidades.extra("velocidad")) * self.factor_nitro(v) * self.sis.desgaste.factor_vel(v) * self.sis.vehiculos_mas.factor_vel(v))

    # --------------------------------------------------------- conducir
    def conducir(self, dt):
        j = self.j
        v = j.veh
        t = self.app.teclas
        if self.chofer_conduce():                       # conduce tu chófer: los pedales y el volante son suyos
            t = frozenset()
        if self.truco_pilotar(v, dt, t):                         # el piloto del GPS para barcos y aviones (trucos_mundo.py)
            return
        mo = v.modelo
        velocidad_anterior, rumbo_anterior = abs(v.vel), v.rumbo
        if mo.get("vuela") and self.vuelo_real():       # volar de verdad: despegue, altura, combustible y aterrizaje (vuelo.py)
            t = self.vuelo_controles(v, dt, t)
        if self.salto_en_el_aire(v, dt):                # en el aire tras una rampa: sin mandos hasta caer (acrobacias.py)
            return
        t = self.crucero_teclas(t)                      # la velocidad fija: Mayúsculas con las flechas no acelera ni frena (ayudas_juego.py)
        self.crucero_vigilar(v, t)
        from . import sistemas                          # las mejoras del taller cambian cómo va el vehículo
        freno = mo["freno"] * (sistemas.factor_lluvia(v) if self.lluvia else 1.0) * sistemas.factor_frenada(v) * self.factor_averia_frenos(v)
        if getattr(v, "arranque_hasta", None) is not None and self.t >= v.arranque_hasta:
            self._arrancar_ya(v)                                 # el puente de un coche forzado ya está hecho (issue 61)
        apagado = bool(getattr(v, "motor_apagado", False))     # apagado con la llave: ni gasta ni anda (issue 48)
        con_motor = not apagado and self.gastar_combustible(v, dt)
        temerario = False                               # el piloto temerario se salta la frenada automática
        self.rodar(v, dt)
        self.vigilar_velocidad(v, dt)
        if v.ardiendo >= 0 or not con_motor:
            v.vel -= math.copysign(min(abs(v.vel), (6 if v.ardiendo >= 0 else 3.5) * dt), v.vel)
            if apagado and pygame.K_UP in t and self.t - getattr(self, "t_aviso_seco", -99) > 6:
                self.t_aviso_seco = self.t
                self.decir(tr('El motor está apagado. {tecla} lo arranca.').format(tecla=self.tecla_motor_txt()))
            elif not con_motor and not apagado and pygame.K_UP in t and self.t - getattr(self, "t_aviso_seco", -99) > 6:
                self.t_aviso_seco = self.t
                self.son("motor_seco", cat="interfaz")
                self.decir(tr("El motor no arranca: no queda combustible."))
        elif pygame.K_UP in t:
            v.vel += mo["acel"] * sistemas.factor_aceleracion(v) * self.sis.vehiculos_mas.factor_acel(v) * dt * (2.5 if v.vel < 0 else 1.0)
        elif pygame.K_DOWN in t:
            if v.vel > 0.3:
                v.vel = max(0.0, v.vel - freno * dt)
            else:
                v.vel = max(-6.0, v.vel - 4 * dt)
        elif self.piloto_completo() and pygame.K_SPACE not in t:
            self._pilotando = True
            temerario = self.estilo_piloto() == "temerario"     # lleva él los pedales y no frena por el que va delante
            self._pilotar(v, dt, freno)
        elif (getattr(self, "_pilotando", False) or self.chofer_conduce()) and self.piloto_puesto() and v.vel > 0                 and (not self.gps or getattr(self, "piloto_en_pausa", False)):     # en pausa también lo para: ya hay GPS nuevo (1.8.3)
            v.vel = max(0.0, v.vel - freno * dt)                 # el piloto ha llegado: no suelta el coche rodando, lo para
        elif self.crucero_paso(v, dt):
            pass                                                 # la velocidad fija la lleva el coche (ayudas_juego.py)
        else:
            v.vel -= math.copysign(min(abs(v.vel), 1.8 * dt), v.vel)
        if getattr(self, "_pilotando", False) and (v.vel <= 0 or pygame.K_UP in t or pygame.K_DOWN in t) and not self.piloto_completo():
            self._pilotando = False
        if pygame.K_SPACE in t and abs(v.vel) > 0:
            if abs(v.vel) > 9 and self.t - getattr(self, "t_frenazo", -9) > 1.2:
                self.t_frenazo = self.t
                self.son("frenazo", vol=0.5)
            v.vel -= math.copysign(min(abs(v.vel), freno * 1.7 * dt), v.vel)
        self.tuneo_paso(v, dt, t)                       # nitro, turbo, escape deportivo y detector (tuneo.py)
        v.vel = min(v.vel, self.velocidad_maxima(v))
        x0, y0 = v.x, v.y
        if self.modo_asistido():
            lat = -6.0 if pygame.K_a in t else 2.2 if pygame.K_d in t else 0.0
            if (self.cfg["frenada_auto"] or self.piloto_completo()) and v.vel > 0 and not temerario:
                self._frenada_auto(v, dt, freno)
            self._aviso_cruce(v)
            if not self.piloto_completo():
                self._aviso_semaforo(v)
            self._mover_via(v, dt, lat, self._decidir_jugador)
            if self.mundo.via_cercana(v.x, v.y)[2] > M.ACERA + 2:
                self.libre_temp = True
        else:
            self._conducir_libre(v, dt, t)
            self._aviso_semaforo(v)
        self.saltos_paso(v, x0, y0, dt)                 # las rampas escondidas (acrobacias.py)
        j.stats["metros_coche"] += math.hypot(v.x - x0, v.y - y0)
        self.ganar_xp("conduccion", math.hypot(v.x - x0, v.y - y0) / 60.0)
        ruedas = not (mo.get("vuela") or mo.get("barco") or mo["motor"] == "motor_bici")
        velocidad = abs(v.vel)
        carga = min(1., max(0., (velocidad - velocidad_anterior) / max(.01, dt * mo["acel"])))
        relacion = velocidad / max(1., mo["vel_max"])
        rpm = .6 + 1.3 * relacion
        if ruedas:
            marcha = getattr(v, "marcha_audio", 1)
            nueva = marcha
            if relacion > marcha * .2 + .03:
                nueva = min(5, marcha + 1)
            elif relacion < (marcha - 1) * .2 - .035:
                nueva = max(1, marcha - 1)
            como = self.cfg["sonido_marchas"]                    # con marchas, sin el golpe de la palanca o automático suave (Opciones, Sonido)
            if nueva != marcha and como == "marchas":
                self.son("marcha", vol=.24)
            v.marcha_audio = nueva
            if como == "continuo":
                rpm = .72 + .95 * relacion                       # sin marchas: el motor sube de tono poco a poco con la velocidad
            else:
                rpm = .66 + .55 * relacion + .65 * min(1., max(0., (relacion - (nueva - 1) * .2) * 5))
            antes = self.mundo.superficie(x0, y0)
            ahora = self.mundo.superficie(v.x, v.y)
            if antes != ahora and velocidad > 3 and self.t > getattr(v, "t_suspension", 0.):
                self.son("suspension", vol=min(.56, velocidad / 40))
                v.t_suspension = self.t + .35
        if v.canal:
            v.canal.tono(mo["tono"] * sistemas.factor_tono(v) * (rpm + .18 * carga))
        if getattr(self, "rodadura", None):
            rv, rt = sistemas.factor_rodadura(v)                 # unos neumáticos mejores ruedan más bajo y más graves
            giro = min(.3, abs(M.norm180(v.rumbo - rumbo_anterior)) / max(.01, dt) / 250) if ruedas else 0.
            self.rodadura.volumen(min(.72, velocidad / 50 * (1 + giro + .22 * self.lluvia)) * rv)
            superficie = self.mundo.superficie(v.x, v.y)
            friccion = .76 if superficie in ("arena", "hierba") else 1.12 if superficie in ("via", "muelle") else 1.
            self.rodadura.tono((.7 + velocidad / 40.) * rt * friccion)
        self._choques_jugador(v)
        self._sonar(v, dt)
        if (pygame.K_LCTRL in t or pygame.K_RCTRL in t or self.rafaga_activa(True)) and self.arma().get("automatica"):
            self.atacar()

    def _frenada_auto(self, v, dt, freno):
        """Asistente: frena solo para no embestir al vehículo que va delante en tu carril."""
        dx, dy = M.DIRS[v.dir]
        mejor = None
        # cuanto más rápido, más lejos mira: con mucha prisa no le daba tiempo a frenar en 40 metros (issue 228)
        alcance = max(40.0, v.vel * v.vel / max(1.0, 2.0 * freno * 1.6) + 12.0)
        # ante quién frena (Opciones, issue 228): tu chófer y quien conduce por ti, siempre ante todos
        ante = "todos" if self.chofer_conduce() else self.cfg["piloto_frena"]
        if ante == "nadie":
            self.t_atasco = 0.0
            return
        # al que cruza solo se le mira si el piloto se salta el semáforo: si respeta los semáforos, el que cruza para en su
        # rojo, y frenar por él en verde hacía que el de detrás te embistiera (test_181, rutas largas del piloto)
        cruces = self.piloto_completo() and self.piloto_ritmo()[1]
        for o in self.vehiculos:
            # las patrullas que te persiguen no cuentan; las que van de ronda son un coche más, y se frena tras ellas
            # una patrulla parada con los agentes fuera sí es un obstáculo, te busquen o no: antes el piloto la embestía una y otra vez
            # el conductor temerario al que das el alto, o el que ya ha parado, sí cuenta: no hay que embestirle (1.8.3)
            if o is v or o.muerto or ((o.tag == "objetivo" or o.ia == "huida") and not getattr(o, "no_embestir", False)) \
                    or (o.ia == "policia" and self.j.estrellas > 0 and not o.desplegado) or getattr(o, "volando", False) \
                    or (ante == "policia" and o.ia != "policia"):
                continue
            a = (o.x - v.x) * dx + (o.y - v.y) * dy
            lat = abs((o.x - v.x) * dy - (o.y - v.y) * dx)
            if 0 < a < alcance and lat < 2.3 and (mejor is None or a < mejor[0]):
                vel_o = o.vel * (1 if o.ia not in ("aparcado", None) and o.dir == v.dir else 0)
                mejor = (a, max(0.0, vel_o), o)
            elif cruces and 0 < a < alcance and o.dir % 2 != v.dir % 2 and abs(o.vel) > 1.0 and v.vel > 1.0:
                # el que cruza por delante: si va a llegar al cruce cuando llegas tú, se frena como ante uno parado. Con prisa
                # el piloto se salta los semáforos y antes embestía de lado a quien cruzaba con su verde, policía incluida (issue 228)
                odx, ody = M.DIRS[o.dir]
                falta = ((v.x + dx * a) - o.x) * odx + ((v.y + dy * a) - o.y) * ody
                if -3.0 < falta < 60.0 and abs(falta / abs(o.vel) - a / v.vel) < 1.5 and (mejor is None or a < mejor[0]):
                    mejor = (a, 0.0, o)
        if mejor is None:
            self.t_atasco = 0.0
            return
        a, vel_o, delante = mejor
        hueco = a - 5.5
        # lo que da para parar en ese hueco con la frenada del coche (con margen); la regla de antes, 0,9 por metro, dejaba ir
        # demasiado rápido de lejos: con 64 metros permitía 58 m/s, que necesitan más de cien para parar (issue 228)
        seguro = vel_o + min(max(0.0, hueco) * 0.9, math.sqrt(2.0 * freno * 1.6 * 0.8 * max(0.0, hueco)))
        if v.vel > seguro:
            v.vel = max(seguro if hueco > 0 else 0.0, v.vel - freno * 1.6 * dt)
        if v.vel < 0.5 and vel_o < 0.5:
            self.t_atasco = getattr(self, "t_atasco", 0.0) + dt
            # con tu pareja o tu chófer al volante no puedes adelantar con la A: ese aviso no es para ti (1.8.4)
            if self.t_atasco > 2.5 and not getattr(delante, "no_embestir", False) and self.t - getattr(self, "t_aviso_atasco", -99) > 25 \
                    and not self.chofer_conduce():
                self.t_aviso_atasco = self.t
                self.decir(tr("Tráfico detenido delante. Espera, o mantén pulsada la A para adelantar por la izquierda."))
        else:
            self.t_atasco = 0.0

    def _aviso_cruce(self, v):
        m = self.mundo
        dx, dy = M.DIRS[v.dir]
        a = v.y if dx == 0 else v.x
        s = dy if dx == 0 else dx
        idx = math.floor(a / M.B) + 1 if s > 0 else math.ceil(a / M.B) - 1
        tope = m.NY if dx == 0 else m.NX
        if not (0 <= idx < tope) or v.vel <= 0.5:
            return
        d = abs(idx * M.B - a)
        clave = (v.dir, idx)
        if d < max(32.0, v.vel * 3.2) and v.aviso_cruce != clave:
            v.aviso_cruce = clave
            if v.giro == 0 and self.piloto_puesto():
                g = self.giro_gps()
                if g in (-1, 1):
                    v.giro = g
            if self.cfg["anunciar_cruces"] and not self.piloto_calla("cruces"):
                via = m.calles[idx] if dx == 0 else m.avenidas[idx]
                i, jj = (m._idx(v.x, m.NX), idx) if dx == 0 else (idx, m._idx(v.y, m.NY))
                txt = tr('Cruce con {via}').format(via=(via))
                if v.giro:
                    txt += tr(", girarás a la ") + (tr("derecha") if v.giro > 0 else tr("izquierda"))
                elif not m.dir_valida(i, jj, v.dir):
                    txt += tr(", fin de la vía")
                self.son("cruce", cat="interfaz", vol=0.5)
                self.decir(txt + ".", canal="cruces_gps")

    def _conducir_libre(self, v, dt, t):
        giro = (1 if pygame.K_RIGHT in t else 0) - (1 if pygame.K_LEFT in t else 0)
        mar = self.mundo.tipo == "mar"
        if giro:
            antes = M.cardinal(v.rumbo)
            v.rumbo = (v.rumbo + giro * (55 if mar else 80) * dt * min(1.0, abs(v.vel) / 5.0 + (0.35 if mar else 0)) * (1 if v.vel >= 0 else -1)) % 360
            if M.cardinal(v.rumbo) != antes:
                self.decir(M.cardinal(v.rumbo).capitalize(), True)
        rad = math.radians(v.rumbo)
        sx, sy = math.sin(rad), math.cos(rad)
        nx, ny = v.x + sx * v.vel * dt, v.y + sy * v.vel * dt
        s = self.mundo.superficie(nx, ny)
        if v.modelo.get("vuela"):
            if s == "fuera" or (mar and not (0 <= nx <= self.mundo.ancho and 0 <= ny <= self.mundo.alto)):
                if self.vuelo_real():                            # el borde de la localidad: de aquí sale la travesía a otra
                    self.vuelo_borde(v)
                    return
                v.vel = 0.0
                self.decir(tr("Fin del mapa. Da la vuelta, o usa un helipuerto para volar a otra localidad."))
                return
            v.x, v.y = nx, ny
            v.dir = M.dir_de_rumbo(v.rumbo)
            return
        if mar:
            if s != "agua":
                imp = abs(v.vel)
                if imp > 2:
                    self.son("choque" if imp > 8 else "choque_leve")
                    self.danar_vehiculo(v, imp * 1.2 * self._golpe(v))
                    self.decir(tr("¡Encallas en la arena de una isla!") if s == "arena" else tr("Fin del mapa: aquí empieza el océano abierto. Da la vuelta."))
                v.vel = -v.vel * 0.2
                return
            v.x, v.y = nx, ny
            v.dir = M.dir_de_rumbo(v.rumbo)
            return
        if s in ("pared", "fuera"):
            imp = abs(v.vel)
            if imp > 2:
                fg = self._golpe(v)                              # con la suspensión reforzada el golpe hace menos daño, y suena más seco y más bajo
                self.son("choque" if imp > 8 else "choque_leve", vol=0.5 + 0.5 * fg, tono=0.8 + 0.2 * fg)
                self.danar_vehiculo(v, imp * 1.3 * fg)
                if self.mt_caida(v, imp):                        # en moto, sales despedid[o|a] (motos.py)
                    return
                if imp > 12:
                    self.danar_jugador(imp * 0.6 * fg, None)
                self.app.vibrar(min(1.0, imp / 12.0), 0.6, 350)
                self.decir(tr("¡Te estrellas contra una pared!") if s == "pared" else tr("Fin de la ciudad."), prioridad="urgente")
            v.vel = -v.vel * 0.25
            return
        v.x, v.y = nx, ny
        if s in ("hierba", "arena") and v.modelo["id"] != "todoterreno" and not v.modelo.get("campo"):      # los de campo, como la trail, no se frenan
            v.vel *= max(0.0, 1.0 - 0.8 * dt)
        v.dir = M.dir_de_rumbo(v.rumbo)
        # aviso de bordillo: suena por el lado en el que se acaba la calzada
        self.t_bordillo -= dt
        if self.t_bordillo <= 0 and abs(v.vel) > 2:
            self.t_bordillo = 0.3
            for lado in (-1, 1):
                lx = v.x + sx * 4 + sy * 3.5 * lado
                ly = v.y + sy * 4 - sx * 3.5 * lado
                if self.mundo.superficie(lx, ly) != "calzada":
                    self.son("bordillo", pan=0.85 * lado, vol=0.6, cat="interfaz")
                    self.app.vibrar(0.5 if lado < 0 else 0.0, 0.0 if lado < 0 else 0.5, 120)
        if self.libre_temp and s == "calzada" and self.cfg["conduccion"] == "asistida":
            t_, idx, dist = self.mundo.via_cercana(v.x, v.y)
            eje = 90 if t_ == "H" else 0
            desv = abs(M.norm180(v.rumbo - eje))
            if min(desv, 180 - desv) < 35 and dist < M.CALZADA:
                self.libre_temp = False
                self._alinear(v)
                v.aviso_cruce = None
                self.decir(tr('De nuevo en {nombre_via}. Conducción asistida.').format(nombre_via=(self.mundo.nombre_via(t_, idx))))

    def _sonar(self, v, dt):
        """Sensor de proximidad: pita más rápido cuanto más cerca está el obstáculo de delante."""
        if not self.cfg["sonar"] or abs(v.vel) < 1 or v.modelo.get("vuela"):
            return
        self.t_sonar -= dt
        if self.t_sonar > 0:
            return
        rad = math.radians(v.rumbo)
        sx, sy = math.sin(rad), math.cos(rad)
        mejor = None
        for o in self.vehiculos:
            if o is v or o.muerto or getattr(o, "volando", False):
                continue
            a = (o.x - v.x) * sx + (o.y - v.y) * sy
            lat = (o.x - v.x) * sy - (o.y - v.y) * sx
            if 0 < a < 45 and abs(lat) < 2.6 and (mejor is None or a < mejor[0]):
                mejor = (a, lat)
        if mejor is None:
            self.t_sonar = 0.15
            return
        self.son("sonar", pan=max(-1, min(1, mejor[1] / 2.6)), vol=0.5, tono=1.0 + (45 - mejor[0]) / 90.0, cat="interfaz")
        self.t_sonar = max(0.08, mejor[0] / 45.0 * 0.8)

    def _choques_jugador(self, v):
        if v.t_choque > self.t or v.modelo.get("vuela"):
            return
        for o in self.vehiculos:
            if o is v or o.muerto or getattr(o, "volando", False) or getattr(o, "remolcado_por", None) is v:
                continue
            if abs(o.x - v.x) < 4 and abs(o.y - v.y) < 4 and o.dist(v.x, v.y) < 3.4:
                rad = math.radians(v.rumbo)
                rel = v.vel - (o.vel * math.cos(math.radians(o.rumbo - v.rumbo)) if o.ia not in ("aparcado", None) else 0.0)
                imp = abs(rel)
                if imp < 1.5:
                    continue
                delante = (o.x - v.x) * math.sin(rad) + (o.y - v.y) * math.cos(rad)
                if (delante > 0.3 and rel < 0) or (delante < -0.3 and rel > 0):
                    continue                                     # se están separando: el de delante va más rápido, o tú dejas atrás al de detrás
                v.t_choque = self.t + 0.6
                fg = self._golpe(v)
                self.son("choque" if imp > 8 else "choque_leve", xy=(o.x, o.y), ref=10, vol=0.5 + 0.5 * fg, tono=0.8 + 0.2 * fg)
                self.app.vibrar(min(1.0, imp / 14.0), 0.5, 300)
                self.danar_vehiculo(v, imp * (0.4 if o.tag == "objetivo" else 0.6) * (1 - 0.03 * self.nivel("conduccion")) * (1 - self.sis.habilidades.extra("choques")) * fg)
                self.danar_vehiculo(o, imp * (2.2 if o.tag == "objetivo" and not getattr(o, "no_embestir", False) else 1.4))
                if self.mt_caida(v, imp):                        # en moto, sales despedid[o|a] (motos.py)
                    pass
                elif imp > 14:
                    self.danar_jugador(imp * 0.4 * fg, None)
                atras = -1 if v.vel > 0 else 1
                v.x += math.sin(rad) * 1.5 * atras
                v.y += math.cos(rad) * 1.5 * atras
                v.vel *= 0.35
                if o.ia in ("trafico", "huida", "policia"):
                    o.vel = max(o.vel, min(o.vel + imp * 0.4, 30)) if o.ia == "huida" else o.vel * 0.6
                if o.ia == "trafico":
                    self.son(o.modelo.get("claxon", "claxon"), xy=(o.x, o.y))
                if o.ia == "policia" and (delante > 0.3 or o.vel < 0.5):       # si es la patrulla la que te da por detrás, no es culpa tuya
                    self.delito(1, tr("chocar contra un coche patrulla"), siempre=True)
                return
        if abs(v.vel) > 3:
            for p in self.personas:
                if not p.muerto and p.tipo not in ("aliado", "perro") and abs(p.x - v.x) < 3 and abs(p.y - v.y) < 3 and p.dist(v.x, v.y) < 2.3:
                    if not self.cfg["atropello_escena"]:        # el golpe de antes, sin escena (opción, PR 226)
                        self.son("golpe", xy=(p.x, p.y))
                        self.danar_persona(p, abs(v.vel) * 8, atropello=True)
                        v.vel *= 0.8
                    else:
                        self.vc_atropellar(v, p)

    # ------------------------------------------------- vehículos del mundo
    def _obstaculo(self, v, alcance=13.0):
        dx, dy = M.DIRS[v.dir]
        j = self.j
        px, py = self.pos()
        cand = [(px, py, 2.4)] if ((j.veh and not self.en_el_aire()) or (not j.veh and self.mundo.superficie(px, py) == "calzada")) else []
        for o in self.vehiculos:
            if o is not v and o is not j.veh and o.ia != "aparcado" and not o.muerto and not getattr(o, "volando", False):
                # Uno parado que no conduce nadie (el que dejas al bajarte) solo estorba si ocupa el carril: arrimado a la
                # acera con la D se queda a unos dos metros del centro, y el tráfico pasa a su lado en vez de esperar detrás.
                quieto = o.ia is None and abs(getattr(o, "vel", 0.0)) < 0.5
                cand.append((o.x, o.y, 1.5 if quieto else 2.4))
        for cx, cy, ancho in cand:
            a = (cx - v.x) * dx + (cy - v.y) * dy
            lat = abs((cx - v.x) * dy - (cy - v.y) * dx)
            if 0.5 < a < alcance and lat < ancho:
                return True
        jv = j.veh
        if jv is not None and v is not jv and jv.dir % 2 != v.dir % 2 and not jv.modelo.get("vuela") and not jv.modelo.get("barco"):
            # Tú estás cruzando el cruce al que llega: espera a que salgas, aunque ya tenga el verde. El semáforo cambia sin
            # ámbar, y antes arrancaba con el coche del jugador (o su piloto) todavía en medio, de lado.
            m = self.mundo
            a = v.y if dx == 0 else v.x
            s = dy if dx == 0 else dx
            idx = math.floor(a / M.B) + 1 if s > 0 else math.ceil(a / M.B) - 1
            d = abs(idx * M.B - a)
            if 2.5 < d < 20.0:
                cx, cy = (m._idx(v.x, m.NX) * M.B, idx * M.B) if dx == 0 else (idx * M.B, m._idx(v.y, m.NY) * M.B)
                jdx, jdy = M.DIRS[jv.dir]
                falta = (cx - jv.x) * jdx + (cy - jv.y) * jdy          # lo que te queda hasta el centro del cruce (negativo: ya pasado)
                lado = abs((cx - jv.x) * jdy - (cy - jv.y) * jdx)
                # Dentro, o entrando lanzado. Parado en la línea de parada (a unos ocho metros y medio del centro) no está
                # cruzando: antes contaba como dentro, el otro esperaba en medio del cruce y tu piloto le cedía el paso a
                # él, los dos parados hasta que el del tráfico se desvanecía (foro, 1.8.4: atascos eternos de pasajero).
                entrando = jv.vel > 1.0 and falta < 10.0 + jv.vel * 0.8
                if lado < 10.0 and -10.0 < falta and (falta < 7.0 or entrando):
                    return True
        return False

    def _piloto_curva(self, v, freno):
        """La velocidad a la que puede ir el piloto para girar sin derrapar en el próximo cruce, si va a girar en él. Con
        prisa va muy por encima de lo que se gira bien: frena lo justo antes de la esquina y acelera al salir."""
        g = v.giro or (self.giro_gps() if self.piloto_puesto() else 0)
        if g not in (-1, 1):
            return 999.0
        dx, dy = M.DIRS[v.dir]
        a = v.y if dx == 0 else v.x
        s = dy if dx == 0 else dx
        idx = math.floor(a / M.B) + 1 if s > 0 else math.ceil(a / M.B) - 1
        d = abs(idx * M.B - a)
        segura = 13.0                                            # por encima de 15 se derrapa al girar (_decidir_jugador)
        return math.sqrt(segura * segura + 2.0 * max(1.0, freno * 0.8) * max(0.0, d - 2.0))

    def _aviso_semaforo(self, v):
        """Conduciendo tú (sin el piloto), el semáforo del próximo cruce: se dice una vez al acercarte si está en rojo o en
        verde, con su sonido, y si esperas en rojo, cuándo se pone en verde. Con la opción Semáforos al conducir."""
        if not self.cfg["semaforos_coche"] or self.mundo.tipo == "mar" or v.modelo.get("barco") or getattr(v, "volando", False):
            return
        m = self.mundo
        if self.modo_asistido():
            sentido = v.dir
        else:                                                    # en conducción libre, hacia donde apunta el morro
            sentido = M.dir_de_rumbo(v.rumbo)
            if abs(M.norm180(v.rumbo - sentido * 90.0)) > 25:  # en diagonal no hay un semáforo de frente
                return
        dx, dy = M.DIRS[sentido]
        a = v.y if dx == 0 else v.x
        s = dy if dx == 0 else dx
        idx = math.floor(a / M.B) + 1 if s > 0 else math.ceil(a / M.B) - 1
        if not (0 <= idx < (m.NY if dx == 0 else m.NX)):
            return
        d = abs(idx * M.B - a)
        if dx == 0:
            verde = m.verde_vertical(m._idx(v.x, m.NX), idx, self.t)
        else:
            verde = not m.verde_vertical(idx, m._idx(v.y, m.NY), self.t)
        clave = (sentido, idx)
        previo = getattr(v, "aviso_semaforo", None)
        if d < 8.5 or d > max(35.0, abs(v.vel) * 3.5):
            if previo and previo[0] != clave:
                v.aviso_semaforo = None
            return
        if previo is None or previo[0] != clave:
            if v.vel < 1.0 and verde:
                v.aviso_semaforo = (clave, True)                 # parado ante un verde: no hay nada que avisar
                return
            v.aviso_semaforo = (clave, verde)
            self.son("semaforo_verde" if verde else "semaforo_rojo", cat="interfaz", vol=0.6)
            self.decir(tr("Semáforo en verde.") if verde else tr("Semáforo en rojo."), prioridad="urgente")
        elif previo[1] != verde:                                 # ha cambiado mientras te acercabas o esperabas
            v.aviso_semaforo = (clave, verde)
            self.son("semaforo_verde" if verde else "semaforo_rojo", cat="interfaz", vol=0.6)
            self.decir(tr("Se pone en verde.") if verde else tr("Se pone en rojo."), prioridad="urgente")

    def _piloto_semaforo(self, v, freno):
        """El piloto ante el próximo cruce: los metros hasta la línea de parada si tiene que parar, o None si puede pasar.
        Para si está en rojo, y también si se pondrá en rojo antes de cruzarlo y le da para frenar (en el juego no hay
        ámbar). Mira tan lejos como haga falta para frenar a tiempo con lo que frena ese vehículo."""
        m = self.mundo
        dx, dy = M.DIRS[v.dir]
        a = v.y if dx == 0 else v.x
        s = dy if dx == 0 else dx
        idx = math.floor(a / M.B) + 1 if s > 0 else math.ceil(a / M.B) - 1
        if not (0 <= idx < (m.NY if dx == 0 else m.NX)):
            return None
        d = abs(idx * M.B - a)
        linea = d - 8.0                                          # la línea de parada, antes de la calzada que se cruza
        vel = max(0.0, v.vel)
        decel = max(1.0, freno * 0.8)
        parar = vel * vel / (2.0 * decel)
        if linea < -0.5 or d > max(17.0, parar + 12.0):
            return None
        if dx == 0:
            verde = m.verde_vertical(m._idx(v.x, m.NX), idx, self.t)
        else:
            verde = not m.verde_vertical(idx, m._idx(v.y, m.NY), self.t)
        if not verde:
            return max(0.0, linea) if linea > 0.5 or vel < 3 else None      # ya en la línea y lanzado: mejor despejar el cruce
        falta = 14.0 - ((self.t + getattr(m, "desfase_luces", 0.0)) % 14.0)
        if vel < 1:
            # Parado ante un verde que se acaba: si no le da tiempo a cruzar entero, espera al siguiente. Antes arrancaba
            # con el último segundo de verde y se quedaba en medio del cruce cuando los de la otra calle ya tenían el suyo.
            acel = max(1.0, v.modelo.get("acel", 4.0) * 0.8)
            if math.sqrt(2.0 * (d + 9.0) / acel) + 0.5 > falta:
                return max(0.0, linea)
            return None
        if linea <= parar + 1.0:
            return None                                          # verde y sin sitio para parar con suavidad: pasa
        if (d + 9.0) / vel > falta:                              # se pondrá en rojo antes de cruzarlo: se queda
            return linea
        return None

    def _piloto_gente(self, v):
        """Alguien a pie en tu carril, por delante (un agente que se ha bajado de su patrulla, quien cruza la calle): los
        metros que quedan para parar tres metros antes, o None. El piloto no frenaba por la gente y se llevaba a un agente."""
        dx, dy = M.DIRS[v.dir]
        mejor = None
        for q in self.personas:
            if q.muerto or abs(q.x - v.x) > 30 or abs(q.y - v.y) > 30:
                continue
            a = (q.x - v.x) * dx + (q.y - v.y) * dy
            lat = abs((q.x - v.x) * dy - (q.y - v.y) * dx)
            if 0.5 < a < 25.0 and lat < 2.0 and (mejor is None or a < mejor):
                mejor = a
        return None if mejor is None else max(0.0, mejor - 3.0)

    def _piloto_cede(self, v, freno):
        """El piloto mira a los lados antes de meterse en un cruce o en las vías: los metros que le quedan para parar si
        alguien se le va a cruzar, o None si el paso está libre. Los golpes del piloto en modo normal venían de aquí: el
        semáforo cambia sin ámbar, y el que entró con el verde todavía está cruzando cuando tú arrancas; una patrulla de
        ronda o un coche que gira no miran por ti; y el tranvía se te echaba encima en las vías. Se prevén las posiciones
        de los próximos segundos, cada uno siguiendo recto a su velocidad, y si alguno pasa a menos de cuatro metros y
        medio de por donde vas a pasar tú, se cede el paso."""
        m = self.mundo
        dx, dy = M.DIRS[v.dir]
        a = v.y if dx == 0 else v.x
        s = dy if dx == 0 else dx
        idx = math.floor(a / M.B) + 1 if s > 0 else math.ceil(a / M.B) - 1
        d = abs(idx * M.B - a)
        linea = d - 8.0                                          # la misma línea de parada que en el semáforo
        vel = max(v.vel, 4.0)                                    # parado, cuenta con lo que tardará en arrancar
        horizonte = 5.0                                           # lo que tarda en cruzar, con margen para quien viene lanzado
        otros = []                                               # (x, y, vx, vy, distancia que cuenta como golpe)
        if linea > -0.5 and d < 30.0:                            # antes de un cruce: los que lo cruzan de lado
            for o in self.vehiculos:
                if o is v or o.muerto or getattr(o, "volando", False) or o.ia in ("aparcado", None) or o.dir % 2 == v.dir % 2:
                    continue
                if abs(o.x - v.x) > 90 or abs(o.y - v.y) > 90:
                    continue
                cx, cy = (m._idx(v.x, m.NX) * M.B, idx * M.B) if dx == 0 else (idx * M.B, m._idx(v.y, m.NY) * M.B)
                if abs(o.vel) < 0.5 and not (abs(o.x - cx) < 9 and abs(o.y - cy) < 9):
                    continue                                     # parado fuera del cruce no estorba; parado dentro, sí
                if o.ia == "trafico" and self._semaforo_rojo(o):      # el que tiene el rojo va a parar en su línea
                    continue
                odx, ody = M.DIRS[o.dir]
                otros.append((o.x, o.y, odx * o.vel, ody * o.vel, 4.5, True))
        if getattr(m, "via_largo", 0):
            from . import transporte
            for t in getattr(self, "tranvias", []):
                if t.get("a_bordo"):
                    continue
                tx, ty = m.via_punto(t["s"])
                if abs(tx - v.x) > 50 or abs(ty - v.y) > 50:
                    continue
                anda = t.get("espera", 0) <= 0
                for k in range(0, 13, 3):                        # el tranvía es largo: su morro y lo que lleva detrás
                    px, py = m.via_punto((t["s"] - k) % m.via_largo)
                    if anda:
                        qx, qy = m.via_punto((t["s"] - k + transporte.VELOCIDAD) % m.via_largo)
                        otros.append((px, py, qx - px, qy - py, 5.0, False))
                    else:
                        otros.append((px, py, 0.0, 0.0, 5.0, False))
        if not otros:
            return None
        paso = 0.2
        for n in range(int(horizonte / paso) + 1):
            t = n * paso
            mx, my = v.x + dx * vel * t, v.y + dy * vel * t
            for ox, oy, vx, vy, lejos, de_lado in otros:
                if math.hypot(ox + vx * t - mx, oy + vy * t - my) < lejos:
                    hasta = vel * t - 5.0                        # para cinco metros antes de donde se cruzarían
                    if de_lado and linea > 0.5:
                        hasta = min(hasta, linea) if hasta > 0 else linea
                    if de_lado and hasta < 0 and v.vel > 3:      # ya encima y lanzado: frenar ahí le dejaría en medio del cruce
                        return None
                    return max(0.0, hasta)
        return None

    def _semaforo_rojo(self, v):
        m = self.mundo
        dx, dy = M.DIRS[v.dir]
        a = v.y if dx == 0 else v.x
        s = dy if dx == 0 else dx
        idx = math.floor(a / M.B) + 1 if s > 0 else math.ceil(a / M.B) - 1
        d = abs(idx * M.B - a)
        if not (7.5 < d < 17):
            return False
        if dx == 0:
            return 0 <= idx < m.NY and not m.verde_vertical(m._idx(v.x, m.NX), idx, self.t)
        return 0 <= idx < m.NX and m.verde_vertical(idx, m._idx(v.y, m.NY), self.t)

    def actualizar_vehiculos(self, dt):
        j = self.j
        px, py = self.pos()
        for v in list(self.vehiculos):
            if v.muerto:
                continue
            if v.ardiendo >= 0:
                v.ardiendo -= dt
                if v.fuego:
                    v.fuego.mover(v.x, v.y)
                if v is j.veh and v.ardiendo > 0 and int(v.ardiendo / 2.5) != int((v.ardiendo + dt) / 2.5):
                    # ardiendo ya no anda: se recuerda cómo salir, por encima de lo demás que se esté diciendo
                    self.decir(tr("¡Tu vehículo arde y no anda! Sal con F: explota en {s} segundos.").format(s=max(1, round(v.ardiendo))), True)
                if v.ardiendo <= 0:
                    self.explotar(v)
                    continue
            if v.alarma is not None:
                v.t_alarma = getattr(v, "t_alarma", 0) - dt
                v.alarma.mover(v.x, v.y)
                if v.t_alarma <= 0:
                    v.alarma.parar()
                    v.alarma = None
            if v is j.veh:
                continue
            d = v.dist(px, py)
            if v.ia in ("aparcado", None):
                if v.sirena:
                    v.sirena.mover(v.x, v.y)
                continue
            if v.ia in ("heli_policia", "lancha_policia"):       # el helicóptero de la policía lo mueve calle.py; las lanchas, persecucion.py
                continue
            if v.ia == "servidor":                               # tráfico común: lo mueve el servidor
                self.sv_trafico_paso(v, d, dt)
                continue
            if v.ia == "barco":
                tx, ty = v.destino
                if math.hypot(tx - v.x, ty - v.y) < 30:
                    v.destino = self.mundo.punto_libre(random.uniform(0, self.mundo.ancho), random.uniform(0, self.mundo.alto))
                desv = M.norm180(M.rumbo_a(tx - v.x, ty - v.y) - v.rumbo)
                v.rumbo = (v.rumbo + max(-30 * dt, min(30 * dt, desv))) % 360
                v.vel += max(-2 * dt, min(2 * dt, v.vel_obj - v.vel))
                rad = math.radians(v.rumbo)
                nx, ny = v.x + math.sin(rad) * v.vel * dt, v.y + math.cos(rad) * v.vel * dt
                if self.mundo.transitable(nx, ny):
                    v.x, v.y = nx, ny
                else:
                    v.rumbo = (v.rumbo + 90) % 360
                if d < 220:
                    if v.canal is None:
                        v.canal = self.son(v.modelo["motor"], bucle=True, xy=(v.x, v.y), ref=10, maxd=220, vol=0.8)
                        v.canal.alto = 35.0 if v.modelo.get("vuela") else 0.0          # un helicóptero suena por encima
                    v.canal.mover(v.x, v.y)
                    v.canal.tono(v.modelo["tono"] * (0.7 + v.vel / 20.0))
                elif v.canal:
                    v.canal.parar()
                    v.canal = None
                continue
            obj = v.vel_obj
            decidir = self._decidir_trafico
            if v.ardiendo >= 0:
                obj = 0.0
            elif v.ia == "trafico":
                if self._obstaculo(v) or self._semaforo_rojo(v):
                    obj = 0.0
                    v.t_parado += dt
                    if v.t_parado > 3 and self.t > v.t_claxon and d < 30 and self._obstaculo(v, 9):
                        v.t_claxon = self.t + random.uniform(3, 6)
                        self.son(v.modelo.get("claxon", "claxon"), xy=(v.x, v.y), ref=8)
                else:
                    v.t_parado = 0.0
            elif v.ia == "huida":
                decidir = self._decidir_huida
                obj = v.vel_obj * (0.6 + 0.4 * max(0.0, v.salud / v.salud_max))
                if d > 160:
                    obj *= 0.55        # espera un poco al jugador para que la persecución no se pierda
            elif v.ia == "policia":
                obj, decidir = self._ia_patrulla(v, d, dt)
            elif v.ia == "enemigos":
                obj, decidir = self._ia_enemigos(v, d, dt)
            elif v.ia == "chofer":
                obj, decidir = self._ia_chofer(v, d, dt)
                if v.ia != "chofer":                             # acaba de llegar: ya está parado a tu lado
                    continue
            elif v.ia == "ambulancia":
                obj, decidir = self._ia_ambulancia(v, d, dt)
            elif v.ia == "bomberos":                             # el camión de bomberos que acude a un fuego (vehiculos_calle.py)
                obj, decidir = self._ia_bomberos(v, d, dt)
            v.vel += max(-v.modelo["freno"] * dt, min(v.modelo["acel"] * dt, obj - v.vel))
            if v.vel > 0.05:
                self._mover_via(v, dt, getattr(v, "lat_obj", 0.0), decidir)
            if d < 100:
                self._motor(v, False)
                v.canal.mover(v.x, v.y)
                v.canal.tono(v.modelo["tono"] * (0.6 + 1.3 * abs(v.vel) / v.modelo["vel_max"]))
            elif v.canal:
                v.canal.parar()
                v.canal = None
            if v.sirena:
                v.sirena.mover(v.x, v.y)
            # atropello del jugador a pie (quien va de pasajero con otro jugador no está en la calzada)
            if not j.veh and v.vel > 3 and d < 2.4 and self.t > v.t_choque and v.ia not in ("ambulancia", "bomberos") and getattr(self, "pasajero", None) is None:
                v.t_choque = self.t + 1.5
                self.vc_atropello(v)                             # según su masa y su velocidad, o lo de siempre (vehiculos_calle.py)
        from . import atascos
        atascos.paso(self, dt)                                   # quien lleva demasiado parado sin un semáforo delante sale del atasco (1.8.4)

    def _ia_patrulla(self, v, d, dt):
        j = self.j
        if j.estrellas == 0:                                     # no te buscan: hace su ronda, o acude a una pelea (calle.py)
            return self.patrulla_sin_busqueda(v, d, dt)
        v.auxilio = None
        if v.sirena is None:
            # Con varias patrullas, cada sirena suena más floja: juntas no deben tapar ni saturar todo lo demás.
            otras = sum(1 for o in self.vehiculos if o is not v and o.sirena is not None)
            v.sirena = self.son("sirena", bucle=True, xy=(v.x, v.y), ref=14, maxd=260, vol=0.8 / (1 + 0.6 * otras))
        if v.desplegado:
            return 0.0, self._decidir_policia
        vel_j = abs(j.veh.vel) if j.veh else 0.0
        px, py = self.pos()
        if (d < 14 or (not j.veh and self.no_se_acerca(v, d, 60))) and vel_j < 4:      # dentro de una manzana: se bajan y van a pie
            if v.vel < 1.0:
                v.desplegado = True
                v.ocupado = False
                e = getattr(v, "agentes", None) or G.agentes_nivel(j.estrellas)      # qué agentes trae: lo dice la tabla de la policía de los datos
                for k in range(e["ocupantes"]):
                    x, y = self.mundo.punto_libre(v.x + random.uniform(-3, 3), v.y + random.uniform(-3, 3))
                    f = G.enemigo({"clase": e["clase"]}) if k and e["clase"] else e      # cada agente, su arma, si el tipo trae varias
                    p = G.vestir(Persona("policia", x, y, f["nombre"]), f)
                    p.hostil = True
                    p.estado = "ataca"
                    p.coche = v
                    self.personas.append(p)
                self.son("puerta_coche", xy=(v.x, v.y))
            return 0.0, self._decidir_policia
        dx, dy = M.DIRS[v.dir]
        a = (px - v.x) * dx + (py - v.y) * dy
        lat = abs((px - v.x) * dy - (py - v.y) * dx)
        if a < -15 and lat < 20 and self.t > v.t_giro:
            v.t_giro = self.t + 3
            v.dir = (v.dir + 2) % 4
        if j.veh and d < 4.6 and self.t > v.t_choque and not j.veh.modelo.get("vuela") and not self.rendido:      # rendido, no te embiste
            v.t_choque = self.t + 2.5
            self.son("choque_leve")
            self.danar_vehiculo(j.veh, 7)
            j.veh.vel *= 0.75
            v.vel *= 0.5
        lim = v.modelo["vel_max"] * (0.62 + 0.06 * j.estrellas)
        if d < 30:
            lim = min(lim, max(8.0, vel_j + 3))
        return lim, self._decidir_policia

    # ------------------------------------------------- enemigos que llegan en un vehículo
    def llegar_en_vehiculo(self, modelo_id, gente, x=None, y=None):
        """Un grupo de enemigos llega en un vehículo: sale a unos doscientos metros, viene por la calle hacia ti con la
        misma conducción que una patrulla, para cerca y se bajan. «gente» son las personas ya creadas, que no están en la
        calle hasta que se bajan. Devuelve el vehículo, o None si aquí no puede venir ninguno (en el mar, o un modelo
        que no existe o no es de tierra): entonces quien llama los pone a pie."""
        mo = self.modelos.get(modelo_id)
        if not gente or mo is None or mo.get("barco") or mo.get("vuela"):
            return None
        px, py = self.pos() if x is None else (x, y)
        pos = self._punto_llegada(px, py)
        if pos is None:
            return None
        v = Vehiculo(mo, pos[0], pos[1], pos[2], "enemigos")
        v.nombre = tr('{nombre} con {len} enemigos').format(nombre=(mo['nombre']), len=(len(gente))) if len(gente) > 1 else tr('{nombre} de {nombre2}').format(nombre=(mo['nombre']), nombre2=(gente[0].nombre))
        v.ocupado = v.hostil = True
        v.vel = 11.0
        v.tag = "enemigos"
        v.pasajeros = list(gente)
        v.t_llegada = self.t + 50.0                              # si para entonces no te ha alcanzado, se bajan donde estén
        for q in gente:
            q.x, q.y = v.x, v.y
        self.vehiculos.append(v)
        self.son("frenazo", xy=(v.x, v.y), ref=30, maxd=320, vol=0.6)      # se le oye arrancar derrapando, a lo lejos
        return v

    def bajar_enemigos(self, v):
        """El vehículo de los enemigos ha llegado: se bajan y van a por ti. El vehículo se queda ahí, vacío."""
        gente = [q for q in getattr(v, "pasajeros", []) if not q.muerto]
        v.pasajeros = []
        v.desplegado, v.ocupado, v.hostil, v.tag, v.ia, v.vel = True, False, False, None, "aparcado", 0.0
        if v.canal:
            v.canal.parar()
            v.canal = None
        for q in gente:
            q.x, q.y = self.mundo.punto_libre(v.x + random.uniform(-3, 3), v.y + random.uniform(-3, 3))
            q.t_disparo = random.uniform(1.2, 2.4)
            self.personas.append(q)
        if self.objetivo is v:
            self.objetivo = None
        if not gente:
            return
        self.son("puerta_coche", xy=(v.x, v.y))
        self.decir(tr('{v} de {nombre}. {situar}. Pulsa Q para fijar al más cercano.').format(v=(tr('Se baja uno') if len(gente) == 1 else tr('Se bajan {len}').format(len=(len(gente)))), nombre=(v.modelo['nombre']), situar=(self.situar(v.x, v.y, tr('Está')))))
        if self.cfg["punteria"] == "completa":
            self.fijar(callar=True)

    def _ia_enemigos(self, v, d, dt):
        """Un vehículo con enemigos dentro: viene a por ti como una patrulla, sin sirena; al alcanzarte, para y se bajan."""
        j = self.j
        vel_j = abs(j.veh.vel) if j.veh else 0.0
        if (d < 16 and vel_j < 4) or self.t > getattr(v, "t_llegada", 1e18):
            if v.vel < 1.0:
                self.bajar_enemigos(v)
            return 0.0, self._decidir_policia
        px, py = self.pos()
        dx, dy = M.DIRS[v.dir]
        a = (px - v.x) * dx + (py - v.y) * dy
        lat = abs((px - v.x) * dy - (py - v.y) * dx)
        if a < -15 and lat < 20 and self.t > v.t_giro:           # te ha pasado de largo: da la vuelta
            v.t_giro = self.t + 3
            v.dir = (v.dir + 2) % 4
        if j.veh and d < 4.6 and self.t > v.t_choque and not j.veh.modelo.get("vuela"):      # te embiste
            v.t_choque = self.t + 2.5
            self.son("choque_leve")
            self.danar_vehiculo(j.veh, 6)
            j.veh.vel *= 0.8
            v.vel *= 0.5
        lim = v.modelo["vel_max"] * 0.7
        if d < 30:
            lim = min(lim, max(8.0, vel_j + 3))
        return lim, self._decidir_policia

    def crear_vehiculo(self, modelo_id, x, y, d, ia="aparcado", nombre=None, tag=None):
        if modelo_id not in self.modelos and isinstance(modelo_id, str):         # de una partida que lo perdió al cargarse (el taxi)
            from . import i18n
            modelo_id = i18n.identificador_perdido(modelo_id, self.modelos) or modelo_id
        v = Vehiculo(self.modelos.get(modelo_id, self.modelos["utilitario"]), x, y, d, ia)
        if nombre:
            v.nombre = nombre
        v.tag = tag
        self.vehiculos.append(v)
        return v
