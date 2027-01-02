"""Opciones del juego: JSON con valores por defecto y escritura atómica."""
import json
import os
import shutil
import zlib

from . import VERSION, rutas

POR_DEFECTO = {
    "perfil_juego": "gusto",       # cómo quieres jugar: gusto | accion | completa (perfil_juego.py). La primera: al importar opciones, las demás van encima
    "perfil_previo": {},           # lo que había antes de poner el perfil: {opción: [antes, la del perfil]}
    "perfil_esconde": True,        # con «solo acción», el móvil esconde lo apagado
    "vol_maestro": 0.8,
    "vol_efectos": 1.0,
    "vol_ambiente": 0.6,
    "vol_ambiente_general": 1.0,   # el fondo propio de una localidad, debajo del de sus barrios (ambiente_barrios.py)
    "ambiente_interiores": "normal",      # el fondo de dentro de cada sitio: normal | suave | fuerte | antes | no (ambiente_interiores.py)
    "disparos_estereo": "no",      # tus disparos, en estéreo y sin sitio: no | si | sin_eco (disparos_estereo.py)
    "ambiente_fundido": "suave",   # al cambiar de barrio, el fondo cambia: golpe | suave | muy_suave (ambiente_barrios.py)
    "vol_musica": 0.5,
    "musica_igualar": "normal",    # igualar el volumen de la música propia y la radio: no | suave | normal | fuerte (1.8.3, foro, musica.py)
    "vol_interfaz": 0.8,
    "musica_ambiente": True,
    "vol_ambiente_musical": 0.6,
    "pack_sonidos": "",            # subcarpeta de data/sonidos; vacío = los sonidos por defecto
    "pack_cambio": "al_pararse",   # al elegir pack con las flechas, cuándo se carga: al_pararse en uno | al_momento (1.8.4, foro)
    "igualar_volumen": True,       # lleva los sonidos cambiados al nivel de los originales
    "aprender_pack": "actual",     # el pack que se escucha en Aprender los sonidos (1.8.4, foro 861): "actual" = el que usas, "" = los de serie, o el id de un pack
    "pack_extendido": True,        # usar lo que trae de más un pack extendido (1.8.3, packs.py): de lejos, desde dentro, pitido de oídos
    "pack_ext_lejos": True,        # disparos y explosiones con su versión lejana, si el pack la trae
    "pack_ext_lejos_m": 120,       # a partir de cuántos metros suena la versión lejana
    "pack_ext_interior": True,     # dentro de un local, lo de fuera con su versión oída a través del muro
    "pack_ext_pitido": "normal",   # pitido de oídos tras un estallido cercano: normal | solo_muy_cerca | a_menudo | no
    "vol_sonidos": {},             # ajuste del jugador por sonido: nombre -> factor
    "adultos": False,
    "movimiento": "brujula",       # brujula | giro
    "conduccion": "asistida",      # asistida | libre
    "punteria": "completa",        # completa | manual | a_mano (sin fijado, con el clic de la mira: amenazas.py, 1.8.3)
    "dificultad": "normal",        # facil | normal | dificil
    "direcciones": "cardinal",     # cardinal | reloj | relativa
    "anunciar_cruces": True,
    "anunciar_lugares": True,
    "anunciar_barrios": True,
    "anunciar_superficie": False,
    "piloto_gps": False,
    "piloto_estilo": "normal",     # normal | prisa | mucha_prisa | temerario: cómo conduce el piloto del GPS
    "piloto_trabajos": True,       # en los trabajos (taxi, ambulancia, autobús...), el piloto sigue solo al destino siguiente sin esperar a la Y
    "piloto_carreras_sin_parar": True,   # en las carreras, el piloto no para en los semáforos aunque lo tengas en normal (1.8.3)
    "piloto_huida": "con_prisa",   # con la policía detrás, el piloto no para en rojo: con_prisa (si va con prisa) | siempre | no (solo su modo)
    "piloto_avisos": "todo",       # con el piloto del GPS llevando el coche: todo (cruces, calles y barrios) | barrios | nada
    "paseo_sucesos": True,         # caminando solo (la U), pararse cuando pasa algo cerca (foro 1023); con no, solo se avisa (foro 1054)
    "sucesos_volante": "despacio",  # en un vehículo, pararse cuando pasa algo cerca: despacio (con el piloto o yendo despacio) | piloto | no (sucesos_volante.py)
    "paseo_esperar": True,         # caminando solo (la U), esperar en la acera a que pasen los vehículos y el tren (1.8.3)
    "semaforos_coche": True,       # al conducir tú, el semáforo del próximo cruce: si está en rojo o en verde
    "armas_categorias": True,      # la armería y el armero de tu banda, por categorías (armas_categorias.py)
    "compra_espacio": "normal",    # cuánta compra cabe encima: poco | normal | mucho | muchisimo (bolsas_compra.py)
    "semaforos_duracion": "normal",   # cuánto dura cada luz de los semáforos: corta | normal | larga (semaforos.py)
    "frenada_auto": True,
    "piloto_frena": "todos",       # ante quién frena el piloto de tu coche y la frenada automática: todos | policia | nadie (issue 228)
    "motor_al_subir": True,        # al subir a un vehículo, el motor arranca solo; con no, se arranca con Mayúsculas E (issue 61)
    "sucesos": True,
    "limpieza_agua": True,         # el agua limpia (issue 67): la basura que pescas va a una bolsa, el trabajo de limpieza y el agua que mejora o empeora
    "contaminadores": True,
    "mercado_negro": True,         # el mercado negro (1.8.1, tactica.py): encargos de suministro, receptadores de coches y reventa por barrio
    "aspecto_personal": True,      # la vida del protagonista (1.8.2): peluquería, barbería, estética (1.8.3) y tatuajes, el pelo que crece y lo que comenta la gente
    "cuerpo_cambia": False,        # el cuerpo cambia (1.8.2): comer mucho engorda y te hace más lento; entrenar te pone en forma y pega más
    "red_social_movil": True,      # la red social El Muelle y la aplicación de citas Brava Cita en el móvil (1.8.2)
    "varios_protagonistas": True,  # hasta tres protagonistas en la misma partida, cada uno con su dinero, sus casas y su historia (1.8.2)
    "barrios_otras_vidas": "respetar",  # respetar | rivales: el barrio de la banda de tu otra vida se respeta o se pelea como otro (1.8.3)
    "preguntar_cambio_protagonista": True,   # al cambiar de protagonista, preguntar antes si se guarda o no (1.8.3, menus_vida_prot.cambiar_a)
    "permitir_trucos": False,      # los trucos (1.8.2): la sección Trucos del móvil; la partida que los usa no gana logros (trucos.py)
    "trucos_amigos": False,        # dejar usar trucos en la partida que abres a tus amigos (trucos.py)
    "vehiculos_aspecto": "aparte",  # cómo son los vehículos por fuera: aparte (cuando lo pides) | siempre (seguido) | no (solo lo que escribas tú) (aspecto_vehiculos.py)
    "coches_a_la_vista": True,     # coches aparcados con algo de valor a la vista, sin el seguro echado o con algún golpe (tactica.py)        # a veces un barco o un camión tira basura cerca del agua donde estás: denunciarlo o encargarte tú
    "sucesos_apagados": [],        # los sucesos callejeros que no quieres que salgan, por su id (Opciones, La calle)
    "servidores": [],
    "comp_sin_interes": [],        # categorías de componentes que no quieres ver ni que te avisen: idioma, voces, documentacion, sonidos, mod              # servidores en línea guardados: nombre, dirección y huella de su certificado
    "mando_vibracion": True,
    "mando_ps_completo": True,     # los mandos de PlayStation sin cable, con el botón del micrófono y la vibración (entrada_compatible.py)
    "mando_textos": True,          # con un mando conectado, decir los botones en lugar de las teclas
    "mando_nombres": "auto",       # cómo se llaman los botones del mando: auto | xbox | ps | nintendo | posicion (1.8.4)
    "invulnerable": False,
    "sin_policia": False,
    "baliza": True,
    "baliza_frente": True,         # la baliza del GPS da un segundo tono limpio cuando el punto queda delante (1.8.3, orientacion.py)
    "cuatro_lados": "uno_a_uno",   # Mayúsculas K: lo de cada lado uno a uno, desde su lado, o de_golpe en una frase (1.8.3, orientacion.py)
    "exploracion": "premio",       # los tramos de calle pisados: no, contar, premio o premio_toque (un toque en cada calle nueva) (1.8.3, orientacion.py)
    "protector_bordes": "impedir", # el borde del muelle, la vía y el andén: no, avisar o impedir (no te deja caer salvo que insistas) (1.8.3, orientacion.py)
    "botin_suena": "todo",         # lo que sueltan los enemigos suena con su timbre: no, todo, dinero o armas (y munición) (1.8.3, orientacion.py)
    "balizas_varias": False,       # además del GPS, las balizas de tu casa, tu marcador elegido y quien va contigo (1.8.3, orientacion.py)
    "baliza_casa": True,           # con balizas_varias: la de tu casa de esta localidad
    "baliza_marcador": True,       # con balizas_varias: la del marcador que elijas como baliza
    "baliza_companero": True,      # con balizas_varias: la de quien va contigo o un amigo en línea
    "volante_carril": "no",        # conducción libre: el motor (motor) o un tono (tono) se va hacia el borde del carril al que te acercas (1.8.3, volante.py)
    "volante_cuenta": True,        # conducción libre: tres pitidos antes de cada giro del GPS, se gira tras el último (1.8.3, volante.py)
    "volante_frenada": True,       # conducción libre: un tono que sube cuanto más hay que frenar antes de una curva o un rojo (1.8.3, volante.py)
    "copiloto": "normal",          # en carreras y persecuciones canta las curvas y los peligros: no, poco, normal o mucho (1.8.3, volante.py)
    "avisos_amenaza": "todo",      # el golpe que viene y quién te apunta: no, golpes, todo o todo_voz (1.8.3, amenazas.py)
    "gps_voz": True,
    "sonar": True,
    "semaforos": True,
    "localizador": True,
    "voz_sapi": False,
    "voz_velocidad": 0,            # con la voz de Windows: de -10 a 10
    "voz_tono": 0,                 # de -10 a 10
    "voz_volumen": 100,            # de 0 a 100
    "voz_canal_policia": "lector", # la radio de la policía: por el lector (lector) o por una voz de Windows aparte (windows), voz.py
    "voz_canal_policia_velocidad": 0,
    "voz_canal_policia_volumen": 100,
    "voz_canal_gps": "lector",     # el GPS (indicaciones, cruces, llegada y piloto): lector o windows, como la radio
    "voz_canal_gps_velocidad": 0,
    "voz_canal_gps_volumen": 100,
    "voz_canal_policia_voz": "",   # qué voz de Windows habla en cada canal, por su nombre; vacío, la que tenga puesta Windows
    "voz_canal_gps_voz": "",
    "voz_canal_cruces": "lector",  # los cruces y las calles, los avisos de lo que pasa y el combate: lector o windows. Los tres comparten
    "voz_canal_avisos": "lector",  # una sola voz de Windows, la de los avisos, con su cola (voz.py)
    "voz_canal_combate": "lector",
    "voz_canal_avisos_voz": "",
    "voz_canal_avisos_velocidad": 0,
    "voz_canal_avisos_volumen": 100,
    "avisos_detalle": "completos", # los avisos de lo que pasa: completos | cortos (solo lo que ha pasado; el resto, al historial), avisos_voz.py
    "voz_prioridad": "no",         # con prisa, lo urgente primero: no | persecuciones (y peleas) | conducir (también siempre al volante), voz_turnos.py
    "distancias": "metros",        # cómo se dicen las distancias: metros | pies (y millas), distancias.py
    "detalle_voz": "normal",       # cuánto explica el juego al hablar: mucho, normal o poco
    "opciones_todas": False,       # en Opciones, ver también las opciones que ahora no tienen efecto (1.8.3, opciones_dep.py)
    "opciones_partida": "avisar",  # al cargar una partida, sus opciones de juego: avisar | recuperar (ponerlas) | no (1.8.3, opciones_dep.py)
    "opciones_marcas": "nuevas",   # en Opciones, decir al final de cada opción si es nueva, si está cambiada o de serie: nuevas | cambiadas | todas | no (opciones_serie.py)
    "opciones_nuevas": [],         # las claves de las opciones que no estaban en las opciones guardadas por la versión que jugabas antes (opciones_serie.py)
    "act_fuente_revisada": False,  # ya se ha pasado, una sola vez, de «servidor», que era lo de serie hasta la 1.8.8, a «ambas»
    "opciones_version": "",        # la versión del juego con la que se apuntaron las opciones nuevas
    "opciones_propias": False,     # cada partida con sus propias opciones de juego, sin tocar las generales (opciones_propias.py)
    "guardado_por_ranura": True,
    "guardado_emergencia_aparte": True,      # el guardado de un cierre inesperado o de antes de actualizar va aparte, sin pisar la ranura (1.8.3, recuperado.py)
    "ranuras_partidas": "10",      # cuántas ranuras para partidas hay en Guardar y Cargar partida (menus_partidas.poner_ranuras)
    "guardar_confirmar": "otra",   # al guardar encima de una ranura ocupada, preguntar: otra (si es de otra partida) | siempre | nunca
    "exportar_donde": "documentos",  # dónde van las partidas exportadas: documentos (Documentos, Puerto Bravo) | juego (data, partidas_exportadas)
    "orden_lugares": "alfabetico", # la lista de lugares del móvil: alfabetico | cercania (de lo más cerca a lo más lejos)
    "cuenta_lugares": False,       # la lista de lugares dice cuántos hay en cada grupo (categorias_lugar.py)
    "dia_semana": "ambos",         # cómo se dicen los días: numero (día 22) | nombre (lunes) | ambos (lunes, día 22)
    "pasos_alternos": True,        # tus pasos, uno a cada lado (izquierda y derecha); con no, todos al centro
    "callar_sin_foco": True,       # con el juego en segundo plano no habla: no interrumpe a tu lector en otra ventana
    "act_instalar_solo": False,    # al arrancar, si hay versión nueva, se descarga e instala sin preguntar
    "act_al_reabrir": "delante",   # al reabrirse tras actualizar: delante (se pone en primer plano) | avisar (parpadea en la barra y avisa, sin quitar el foco). Issue 208
    "act_descarga": "cambios",     # al actualizar: cambios (solo se descarga lo que cambia desde tu versión, si hay paquete) | completa (siempre el juego entero). 1.8.9
    "act_musica_radio": "nueva",   # al instalar una versión: nueva (su música y su radio sustituyen las de serie) | mias (lo que tienes no se toca; solo se añade lo nuevo). PR 107
    "comp_instalar_solo": False,   # al arrancar, los componentes nuevos de las categorías que te interesan se instalan solos   # desde la 1.7.4: cada partida en su ranura, con su guardado automático y el rápido dentro
    "historial_menus": False,      # lo que se lee al moverse por los menús también va al historial (antes de la 1.7.3, siempre)
    "historial_al_final": True,    # cada mensaje nuevo lleva el historial (Re Pág y Av Pág) al final; con no, se queda donde lo dejaste
    "vol_senales": 1.0,            # volumen propio de balizas, radar, tonos de puntería y sonidos de los lugares
    "red_upnp": True,              # al abrir tu partida, intentar abrir el puerto del router automáticamente
    "mod_enemigos": False,         # modificador: los enemigos aguantan la mitad más
    "mod_policia": False,          # modificador: los delitos cuentan la mitad más
    "mod_dinero": False,           # modificador: las misiones pagan la mitad
    "noche_por_pasos": True,       # contenido para adultos: la noche con alguien se juega paso a paso
    "escenas_directas": False,     # contenido para adultos: la noche se cuenta con escenas privadas y relatos de cada persona (escenas_privadas.py); solo en solitario
    "minijuego_laboratorio": True,  # contenido para adultos: cada tanda del laboratorio se juega con el minijuego de oído; con no, sale al momento
    "busqueda_laboratorio": "relacionan",  # nunca | relacionan | siempre: si arde un laboratorio tuyo sin ti, cuándo te busca la policía (1.8.3)
    "multas": True,                # con poca búsqueda, al cogerte puedes pagar la multa o intentar un soborno
    "fuego_amigo": True,           # tus balas y tus explosivos hieren también a tu perro, a tus guardaespaldas y a tu banda
    "caos_peatones": True,         # puedes atacar a la gente de la calle (1.8.4, issue 92, caos.py)
    "caos_vehiculos": True,        # puedes golpear y destrozar vehículos de la calle (caos.py)
    "caos_reacciones": "variadas", # cómo reacciona la gente a la que atacas: variadas, huyen o valientes (caos.py)
    "caos_consecuencias": "normal",  # dureza de las consecuencias del caos: normal, suave o dura (caos.py)
    "aliados_policia": "defensa",  # nunca | defensa | siempre: cuándo disparan tus aliados a la policía sin que se lo ordenes (1.8.3)
    "aviso_acierto": True,         # un toque y una vibración cuando das en el blanco
    "acierto_segun_vida": False,   # el toque del acierto, más agudo cuanto menos le queda (1.8.3, ayudas_juego.py)
    "fijado_estado": "normal",     # decir cómo va el enemigo fijado: normal (al fijar y al cambiar) | poco (al fijar) | nada (solo con Inicio)
    "disparo_alterno": False,      # armas automáticas: una pulsación empieza la ráfaga y otra la para (1.8.3)
    "crucero": True,               # al volante, en la asistida: Fin fija la velocidad (1.8.3)
    "agenda_avisos": "normal",     # los avisos de la agenda: normal | pronto | solo_tuyos | nada (1.8.3, agenda.py)
    "agenda_al_cargar": True,      # al cargar la partida, decir lo que queda de hoy en la agenda
    "vista_letra": "normal",       # la ventana para baja visión (1.8.3, baja_vision.py): normal | grande | muy_grande | enorme
    "vista_colores": "clasico",    # clasico | amarillo_negro | blanco_azul | negro_blanco | blanco_negro
    "vista_ventana": "normal",     # normal | grande | completa
    "vista_estado": False,         # una línea de estado fija: salud, dinero, búsqueda, hora y GPS
    "correr_alternar": False,      # correr con una pulsación de Mayúsculas en vez de mantenerla
    "aguante_correr": "normal",    # cansarse al correr (1.8.3): normal, poco, mucho o sin cansancio (aliento.py)
    "respiracion_volumen": "normal",   # la respiración agitada al cansarte: normal, baja, alta o apagada (aliento.py)
    "respiracion_frecuencia": "normal",  # y cada cuánto se oye: normal, lenta o rápida (aliento.py)
    "caidas_moto": "normal",       # caerse de la moto al chocar (1.8.3): normal, leve, realista o sin caída (motos.py)
    "choques": "normal",           # choques entre vehículos: normal, realista (según el peso; quien va en moto se cae) o suave (motos.py)
    "motos_calle": True,           # las motos nuevas de la 1.8.3 también por la calle, en el tráfico y aparcadas (motos.py)
    "puertas_pasajeros": True,     # las puertas de los que suben o bajan contigo, cada una desde su asiento (pasajeros.py)
    "asiento_en_linea": "preguntar",   # en línea, al subir al vehículo de otra persona: preguntar | primero | delante | detras (asientos.py)
    "puerta_autobus": True,        # la puerta neumática de los autobuses en las paradas y al subir y bajar (vehiculos_electricos.py, issue 169)
    "electricos_calle": True,      # el taxi, el turismo y el autobús eléctricos también por la calle (vehiculos_electricos.py)
    "carga_en_casa": True,         # con el combustible, los eléctricos se cargan durmiendo con ellos en el garaje de casa
    "tutorial_visto": False,
    "asistente_visto": False,      # el asistente del primer arranque ya ha salido (1.8.3, asistente.py); vuelve desde Opciones
    "velocidad_juego": 100,        # la velocidad del juego como ayuda (1.8.3, accesibilidad.py): 100 es la normal; solo baja, nunca sube
    "tiempo_extra": 100,           # más tiempo en las pruebas contra el reloj y en los minijuegos de reflejos, por ciento (1.8.3)
    "reflejos_solos": False,       # los minijuegos de reflejos que no son el centro del juego se resuelven solos, con un resultado medio (1.8.3)
    "informe_tras_fallo": True,    # tras un cierre inesperado, al volver a abrir el juego, ofrecer preparar el informe del fallo (1.8.3, informe_fallo.py)
    "fallo_avisado": "",           # la sesión del último cierre inesperado por la que ya se ha preguntado
    "entrada_compatible": "auto",  # modo compatible del teclado y el mando: auto | si | no (1.8.4, foro 914, entrada_compatible.py)
    "entrada_compatible_puesta": False,   # en automático, se puso solo tras un cierre al leer el teclado
    "radar_filtro": "todo",
    "emisora": 1,
    "radio_una_parada": True,      # «Mi música» es una sola parada en la R; Alt punto y Alt coma pasan de canción (radio_propia.py)
    "noticias_a_pie": "movil",     # las noticias de la radio a pie: movil (si la dejaste en El Faro Noticias) | auriculares (solo con ellos)
    "taxi_llaves": True,           # alquilar un taxi en la parada: te dan las llaves, empiezas a trabajar y lo devuelves (taxi_alquilado.py)
    "grua_llaves": True,           # alquilar una grúa con sus llaves en el negocio de grúas, para trabajar y devolverla (taxi_alquilado.py, issue 224)
    "cuadro_windows": "f2",        # escribir en el cuadro de texto de Windows: f2 (F2 lo abre) | siempre | no (cuadro_windows.py, foro 1052)
    "radio_pausa": True,           # al bajarte o cambiar de emisora, la canción se queda en pausa y sigue luego por donde iba;
                                   # con no, la emisora sigue «sonando» sin ti, como una radio de verdad
    "ia_activa": False,            # modo IA al hablar con la gente
    "ia_servicio": "auto",         # auto | local | gemini | otro | openai | anthropic
    "ia_local_arranque": "normal", # el modelo local al abrir el juego: normal (arranca, salvo en un equipo justo: avisa y espera a usarlo) | siempre | al_usar (1.8.4, ia.py)
    "ia_url_otro": "",             # dirección de un servicio compatible con OpenAI; vacío = OpenRouter
    "ia_modelo_otro": "",          # modelo de ese servicio; vacío = lo elige el juego
    "teclas_menus": False,         # las teclas cambiadas valen también en los menús y los diálogos
    "teclas": {},                  # teclas cambiadas: función original -> tecla física
    "viajes_trayecto": True,       # en taxi y autobús se oye el trayecto durante un rato; con no, se llega al momento
    "motor_sonido": "clasico",
    "sonido_marchas": "marchas",   # marchas | sin_golpe | continuo: cómo suena el motor al acelerar (foro, 1.8.1)
    "recoger_al_pasar": True,      # lo que sueltan los enemigos (dinero, armas, munición y objetos de valor) se recoge al pasar por encima; con no, con Intro
    "salida_sonido": "",           # por dónde suena el juego: vacío = la salida de Windows, siguiéndola si cambia; o el nombre de una
    "salida_extra": "",            # una segunda salida con lo mismo, para grabar o retransmitir (solo con el motor clásico)
    "eco_lugares": True,           # con el motor envolvente, cada sitio tiene su eco: calle, nave, interior, campo     # clasico | envolvente (binaural con OpenAL Soft; se aplica al abrir el juego)
    "tinnitus": False,
    "vol_vehiculos": 1.0,
    "vol_combate": 1.0,
    "vol_dialogo": 1.0,
    "sonido_mono": False,          # los dos oídos oyen lo mismo
    "sonido_interfaz_estereo": True,   # los sonidos de menús y avisos, en estéreo si su archivo lo es (issue 207, packs.py)
    "sonido_holgado": False,       # con el motor clásico, un búfer de sonido más grande: quita chasquidos y cortes en equipos justos
    "sonidos_a_la_vez": "normal",  # cuántos sonidos a la vez, con prioridad para lo importante: normal | reducido | minimo (1.8.4, audio.py)
    "sonidos_propios": True,       # tus pasos, tus disparos y los golpes que recibes nunca se quedan sin sitio por el tope (audio.py)
    "atenuar_al_hablar": True,     # bajar ambiente y música mientras habla la voz
    "describir_zonas": True,       # la primera vez que entras en un barrio, lo describe
    "menu_posicion": False,        # decir «3 de 9» al moverse por los menús
    "vibracion_fuerza": 1.0,       # intensidad de la vibración del mando, de 0.2 a 1
    "voces_grabadas": True,        # en las escenas, usar las voces grabadas que haya en data/voces
    "voces_subtitulos": "no",      # con una voz grabada, que tu lector lea también el texto: no | otro_idioma | siempre (1.8.4, foro, voces.py)
    "voces_seguidas": True,        # las escenas con voces grabadas siguen solas hasta el final, sin el sonido de cada frase (1.8.4, foro, menus.Dialogo)
    "voces_propias": True,         # con un personaje propio, generar en este equipo las frases que dicen su nombre
    "voces_idioma": "auto",        # idioma de las voces grabadas (1.8.3): auto (el del juego o, si no hay, inglés) o un código fijo: es, en, pl...
    "atraccion": "todos",          # contenido para adultos: quién te atrae
    "social_solo_atrae": False,    # en Vida social solo sale quien te atrae (Me atraen); con no, quien no te atrae sale como amistad
    "mi_genero": "x",              # contenido para adultos: cómo te ven los demás (x = no dicho)
    "vida_realista": False,        # hambre y sueño
    "combustible": False,          # los vehículos gastan combustible y hay que repostar
    "averias": False,              # pinchazos y revisiones: los vehículos se desgastan con los kilómetros
    "robo_vehiculos": "moderado",  # te pueden robar el vehículo aparcado en la calle: moderado | bajo | alto | no (1.8.4, foro, robo_vehiculos.py)
    "robo_vehiculos_recuperar": "mixto",  # al ir a por él: mixto (a veces lo han dejado tirado) | pacifico | duro
    "normas_trafico": False,       # multas y carné por puntos por saltarte semáforos o correr delante de la policía
    "ventanillas": "realista",     # las ventanillas con Mayúsculas P: realista | sencillo | no (1.8.5, foro 976, ventanillas.py)
    "elecciones_votar": "todo",    # votar y ser miembro de mesa en las elecciones: todo | votar | no (1.8.5, issue 114, votar.py)
    "ir_al_bano": "sin_apuros",    # con la vida realista, las ganas de ir al baño: sin_apuros | realista | no (bano.py)
    "muelle_gente": True,          # tu pareja y tus conocidos también publican en El Muelle (1.8.5, foro 979, muelle_gente.py)
    "aspecto_gente": "detallado",  # cómo es la gente: detallado | completo | breve | no (issue 213, aspecto_gente.py)
    "social_por_ciudad": "localidad",   # Vida social: gente por conocer de tu localidad | todas (1.8.8, PR 223, menus_adultos.py)
    "atropello_escena": True,   # el atropello deja escena: herido en el suelo, cadáver y botín (1.8.8, PR 226, vehiculos_calle.py)
    "persona_esquiva": "dificil",  # la persona que no se deja conquistar: dificil | muy_dificil | normal | no (1.8.5, foro 999 a 1001, esquiva.py)
    "joyas_puestas": "riesgo",     # las joyas que llevas puestas: riesgo | elegancia | adorno (1.8.5, foro 1012, joyas_puestas.py)
    "arsenal_banda": "municion",   # las armas de tu banda: municion | sin_municion | no (1.8.5, foro 1012, arsenal_banda.py)
    "arsenal_recarga": "armero",   # los tuyos recargan del armero cuando se les acaba lo que llevan: armero | callado | no (arsenal_banda.py, foro)
    "avisos_taller_banda": True,   # en un servidor, decir al momento lo que saca el taller de la banda de jugadores (arsenal_red.py)
    "golpes_en_linea": "preguntar",      # cuando te proponen un golpe grande en línea: preguntar | aceptar | no (golpes_red.py)
    "taller_armas_modelos": "modelos",   # el taller de armas: modelos | antes (1.8.5, foro 1012, taller_modelos.py)
    "ascensos_espera": "paciencia",      # los que esperan un ascenso que no cabe: paciencia | quejas | se_van (1.8.5, foro 1013, ascensos.py)
    "prestigio_tope": "sin_tope",        # el prestigio pasa de 100, cada punto más caro: sin_tope | cien (prestigio_vivo.py)
    "prestigio_olvido": "lento",         # los vecinos olvidan tus buenas obras si dejas de hacerlas: no | lento | normal | rapido (prestigio_vivo.py)
    "intereses_banco": "realistas",      # los intereses del banco: realistas | generosos | no (1.8.5, banco_intereses.py)
    "aviso_intereses": True,             # decir en el parte de la noche lo que te da el banco (banco_intereses.py, issue 163)
    "plazos_fijos": "realistas",         # los plazos fijos del banco: realistas | generosos | no (plazos_fijos.py, issue 258)
    "riesgo_banco": "raro",              # que el banco pueda tener problemas con tus plazos fijos: raro | a_veces | no (riesgo_banco.py)
    "aviso_a_tiro": True,          # un tono al entrar y salir del alcance de tu arma quien va a por ti (1.8.5, avisos_juego.py)
    "voz_tras_sonido": True,       # en los avisos importantes, la voz espera a que acabe el sonido (avisos_juego.py)
    "parte_noche": "agrupado",     # lo de medianoche: agrupado | resumen | uno_a_uno (avisos_juego.py)
    "retos_semana": True,          # los retos de la semana, con su premio (avisos_juego.py)
    "negocios_mundo": True,        # tus negocios notan el tiempo, la estación y las fiestas (1.8.5, apagones.py)
    "apagones": True,              # los apagones de un barrio, con un temporal o alguna vez sin más (apagones.py)
    "sedes_mapa": "mapa",          # las sedes de tu banda: mapa | antes (1.8.5, foro 1013, sedes_banda.py)
    "llamadas_desconocidos": "si",  # llamadas de desconocidos al móvil: si | pocas | no (movil_vivo.py, 1.8.6, issue 141)
    "movil_bateria": "avisa",      # la batería del móvil: avisa (nunca se apaga) | apaga | no (movil_vivo.py)
    "robo_casas": True,            # robar en casas con sigilo y de oído (robo_casas.py, issue 143)
    "cara_nueva": True,            # la clínica clandestina: una cara nueva (bajos_fondos.py, issue 143)
    "condena_por_otro": True,      # ofertas por cumplir condena en lugar de otro (bajos_fondos.py)
    "recursos_juicio": True,       # recurrir la sentencia desde la cárcel (bajos_fondos.py)
    "sociedad_carcel": True,       # negocios del patio y motines (bajos_fondos.py)
    "infiltrados": True,           # infiltrados de la policía en tu banda (bajos_fondos.py)
    "sotano_mercancia": True,      # mover mercancía en el sótano de los bajos fondos, una escena privada en un servidor (bajos_fondos.py)
    "infiltrado_comisaria": "normal",   # tu infiltrado en la comisaría: normal | desconfiada | confiada | no (tratos_hampa.py)
    "abogado_banda": "normal",     # el abogado de la banda: normal | exigente | no (tratos_hampa.py)
    "tratos_casino": "normal",     # tratos con el dueño del casino: normal | traicionero | no (tratos_hampa.py)
    "golpes_policia": True,        # asaltar el almacén de pruebas y emboscar el furgón de las pruebas (tratos_hampa.py)
    "heridas_zonas": True,         # dónde te dan: cabeza, pecho, brazo, pierna (heridas.py, issue 143)
    "hemorragia": "normal",        # hemorragias y shock: normal | suave | no (heridas.py)
    "proteccion_modo": "piezas",   # chalecos, cascos y demás, cada uno con su zona, o un solo número: piezas | sencilla (proteccion_piezas.py, issue 312)
    "proteccion_reparar": "desgaste",   # reparar la protección en la armería: desgaste (aguanta menos desde la tercera vez) | sin_desgaste | no
    "proteccion_peso": "normal",   # lo que pesa la protección por piezas frena, cansa y hace ruido: normal | suave | no
    "proteccion_vista": "normal",  # la policía y la gente se fijan en la protección que se ve: normal | suave | realista (y en algunos sitios no te dejan pasar) | no
    "enemigos_casco": "algunos",   # enemigos con casco: algunos | muchos | no (proteccion_piezas.py)
    "silenciador_gasta": True,     # el silenciador se gasta (heridas.py)
    "municion_especial": True,     # munición perforante, expansiva y subsónica (heridas.py)
    "armas_a_la_vista": True,      # las armas largas no se esconden a pie (heridas.py)
    "rebotes": True,               # balas que rebotan (heridas.py)
    "supresion": True,             # fuego de supresión (heridas.py)
    "viento_francotirador": True,  # el viento desvía la bala del francotirador (heridas.py)
    "polvora_ropa": True,          # pólvora en la ropa (heridas.py)
    "cruces": True,                # los sistemas se cruzan: tiempo y vuelos, heridas y trabajo, antecedentes y banco... (cruces.py, issues 147 y 148)
    "ciudad_adultos": True,        # la ciudad para adultos, con el contenido para adultos (adultos_ciudad.py, issue 141)
    "suenos_noche": "normal",      # sueños al dormir: normal | pocas | muchas | cada_noche | no (suenos_noche.py)
    "suenos_modo": "jugar",        # cómo se viven: jugar | solo | preguntar
    "suenos_mundo": True,          # algunos se juegan en el mundo, en una partida aparte (suenos_noche_mundo.py)
    "suenos_pesadillas": "normal", # normal | pocas | muchas | no
    "suenos_sin_logica": True,     # giros sin lógica en mitad del sueño
    "suenos_cortes": "normal",     # sueños que se cortan de golpe: normal | pocos | muchos | no
    "suenos_ruidos": True,         # ruidos de donde duermes que te despiertan
    "suenos_huella": "nada",       # al despertar, el sueño se nota: nada | animo
    "suenos_diario": True,         # el diario de sueños, en el móvil
    "suenos_eroticos": "a_veces",  # con el contenido para adultos: a_veces | a_menudo | no (nunca explícitos)
    "suenos_humedos": True,        # algunos eróticos acaban en sueño húmedo
    "drogas_voluntad": "suave",    # sustancias que quitan la voluntad un rato: suave | completa | no (voluntad.py)
    "marli": True,                 # Marli, la curandera de Fuentefría (marli.py)
    "marli_protecciones": "normal",      # sus protecciones: normal | suaves | no
    "marli_llamadas": True,        # te llama de noche, al café y en el aniversario
    "marli_rumores": True,         # se habla de ella en las tabernas, por la calle y en El Muelle
    "marli_coqueteo": True,        # coquetear con ella, si os atraéis
    "historias_delicadas": True,   # «El secreto de los niños desaparecidos»: desapariciones y trata (marli_historia.py)
    "marli_reloj": "agenda",       # el reloj sigue a la historia de Marli: agenda | siempre | no (marli_historia.py)
    "plantilla_oficina": "normal",  # la Oficina de Empleo manda gente a tus negocios: normal | suave | dura | no (plantilla_oficina.py)
    "licitaciones": "normal",      # concursos grandes para tu empresa: normal | limpias | duras | no (licitaciones.py)
    "charla_antecedentes": "servicio",      # lo que cuentas a la policía si tienes antecedentes: servicio | elegir | recompensa (charla_pasajeros.py)
    "charla_pasajeros": "normal",  # lo que se oye de taxista o de repartidor: normal | pocas | muchas | no (charla_pasajeros.py)
    "puesto_mercado": True,        # tu puesto en el mercado y tu equipo (puesto_mercado.py)
    "reloj_sistema": True,         # con el día de tiempo real, el reloj del juego va con la hora del ordenador (tiempo_real.py)
    "viajes_reales": False,        # con el día de tiempo real, los viajes duran lo de verdad (tiempo_real.py)
    "origen": True,        # historia_mas.py (1.8.6, issue 145)
    "relaciones": True,     # historia_mas.py (1.8.6, issue 145)
    "casos_investigacion": True,# historia_mas.py (1.8.6, issue 145)
    "historias_generadas": True,# historia_mas.py (1.8.6, issue 145)
    "enciclopedia_sonidos": True,  # la enciclopedia de sonidos (sonido_mas.py, issue 144)
    "subtitulos_sonidos": False,   # subtítulos de los sonidos del entorno (sonido_mas.py)
    "silbar": True,                # silbar al perro, a un taxi o a los tuyos (sonido_mas.py)
    "grabadora": True,             # la grabadora y los paisajes sonoros (sonido_mas.py)
    "perdida_oido": False,         # la pérdida de oído (sonido_mas.py)
    "viajes": True,         # mundo_vida.py (1.8.6, issue 144)
    "granja": True,         # mundo_vida.py (1.8.6, issue 144)
    "agronomia": True,      # el silo de grano, la calidad de la cosecha y los pedidos mayoristas (agronomia.py)
    "sanidad_cultivos": "normal",  # el suelo y las plagas de la parcela: no, suave, normal o exigente (sanidad_cultivos.py)
    "ayuda_cultivos": True,  # la ayuda semanal de buenas prácticas de la cooperativa (sanidad_cultivos.py)
    "huerto": True,         # el huerto de la granja, con su invernadero (huerto.py)
    "frutales": True,       # los frutales, olivos y viñas de la granja (huerto.py)
    "agroindustria": True,  # el obrador de la granja y vender lo elaborado (agroindustria.py)
    "registro_productos": True,    # el cuaderno de campo: lo que tienes del campo y los lotes vendidos (registro_productos.py)
    "certificacion_campo": True,   # la inspección sanitaria y los sellos ecológico y de origen (certificacion_campo.py)
    "merma_campo": "normal",       # lo fresco de la granja se estropea: normal | poca | no (certificacion_campo.py)
    "agua_riego": True,            # la concesión de agua de riego de la parcela (agua_campo.py)
    "desastres_campo": "normal",   # la sequía, las heladas y el granizo: normal | pocos | muchos | no (agua_campo.py)
    "despensa_campo": "todo",  # lo de tu granja fuera de ella: todo | casa (la cesta y el compost) | no (despensa_campo.py)
    "ganaderia": True,      # la ganadería de la granja: pienso, crías, pastoreo, veterinario, seguro y lo que da (ganaderia.py)
    "retirada_veterinaria": True,  # lo que cura el veterinario no se vende ni se sacrifica unos días (ganaderia.py)
    "ganado_aprovechar": True,     # pieles, plumas, despiece y sebo, compost, heno, pienso de tu trigo y biogás (ganado_aprovecha.py)
    "apicultura": "normal",        # las colmenas de la granja: normal | tranquila | no (apicultura.py)
    "riesgos_campo": "normal",     # los riesgos de trabajar en el campo: normal | pocos | no (riesgos_campo.py)
    "campo_vida": True,     # la vida rural: concurso, verbena, rescates, catástrofes y prestigio en la cooperativa (campo_vida.py)
    "servicios_rurales": True,  # el voluntariado del pueblo, en la cooperativa del campo (servicios_rurales.py)
    "emergencias_campo": "normal",      # las emergencias del campo: normal | pocas | no (emergencias_campo.py)
    "farmacia_clinica": True,      # el botiquín de casa: caducidad, una dosis al día, el sueño y las mezclas (farmacia_clinica.py)
    "casa_rural": "normal",      # las casas rurales: normal | tranquila | no (campo_vida.py)
    "campo_conflictos": "normal",      # cuatreros, jabalíes y robar ganado: normal | pocos | no (campo_conflictos.py)
    "campo_crimen": "normal",      # los delitos del campo: normal | suave | realista | no (campo_crimen.py)
    "salidas": True,        # mundo_vida.py (1.8.6, issue 144)
    "sociedad": True,       # mundo_vida.py (1.8.6, issue 144)
    "catastrofes": True,    # mundo_vida.py (1.8.6, issue 144)
    "sueno_calidad": True,  # vida_mas.py (1.8.6, issue 144)
    "credito": True,        # vida_mas.py (1.8.6, issue 144)
    "seguros": True,        # vida_mas.py (1.8.6, issue 144)
    "directo": True,        # vida_mas.py (1.8.6, issue 144)
    "cronicas": True,       # vida_mas.py (1.8.6, issue 144)
    "cronicas_origen": "causas",   # de dónde salen las crónicas: causas (hábitos, edad, heridas...; el chequeo solo encuentra lo que hay) | azar (enfermedades_cronicas.py)
    "tu_casa": True,        # vida_mas.py (1.8.6, issue 144)
    "aficiones": True,      # vida_mas.py (1.8.6, issue 144)
    "aficiones_material": True,    # las aficiones piden su material: la guitarra, la cámara, pinturas, semillas (vida_mas.py, issue 224)
    "ciudad_gente": True,          # cruceros, ferias y barrios de moda (ciudad_mas.py, issue 144)
    "mercadillo": True,            # el mercadillo de los domingos (ciudad_mas.py)
    "contaminacion": True,         # la contaminación (ciudad_mas.py)
    "compras_internet": True,      # comprar por internet y el paquete robado (ciudad_mas.py)
    "pesca_real": True,            # la pesca de verdad: mareas, vedas, subasta, vivero y turistas (pesca_mas.py, issue 144)
    "pesca_detalle": "normal",     # cuánto se dice de lo que pescas: como_antes | corto | normal | completo (pesca_capturas.py)
    "mar_abierto": "normal",       # alta mar, más allá del Mar de Poniente: no (acaba donde siempre) | tranquilo | normal | duro (mar_abierto.py)
    "mar_abierto_guia": "normal",  # la radiobaliza que te guía a la costa: no | normal | siempre (mar_abierto.py)
    "piratas": "normal",           # las tripulaciones piratas de alta mar: no | suave | normal | duro (piratas.py)
    "acuicultura": "normal",       # el estanque de engorde de la lonja: normal (con enfermedades y temporales) | tranquila | no (acuicultura.py)
    "acuicultura_cuidados": True,  # el agua del estanque se ensucia y cada especie se siembra en su época (acuicultura.py)
    "conservera": "normal",        # curar la pesca en salazón, al humo o en lata: normal | corta (la mitad de espera) | no (conservera.py)
    "litoral": "normal",           # el marisco con permiso, las algas, la salina: normal (con golpes de mar) | sin_riesgos | no (litoral.py)
    "bosque": "normal",            # la parcela forestal de la cooperativa: normal (con incendios en verano) | sin_incendios | no (bosque.py)
    "silvicultura": "normal",      # lo que dan los árboles sin talarlos y lo que se elabora: normal (con plagas) | sin_plagas | no (silvicultura.py)
    "maquinaria_campo": "normal",  # la maquinaria agrícola de la granja: normal | tranquila | no (maquinaria_campo.py)
    "criptas": "normal",           # bajar a las criptas del cementerio: normal | suave (la mitad de derrumbes y de que te pillen) | no (criptas.py)
    "criptas_salas": "todas",      # las criptas, con todas sus salas y atajos: todas | corta (un solo nicho) (criptas.py)
    "criptas_trampas": "oido",     # las trampas de las criptas: oido | dicho (se dice por dónde se pasa) | no (criptas_escena.py)
    "criptas_restaurar": "oido",   # restaurar las piezas de las criptas: oido | dicho (se dice si está limpia) | encargo | no (criptas_museo.py)
    "criptas_equipo": "normal",    # el equipo de las criptas (linterna, aire viciado, pilas, mascarilla y cuerda): normal | suave | no (criptas.py)
    "criptas_permiso": True,       # pedir en un museo un permiso para bajar legalmente (criptas_museo.py)
    "criptas_compania": True,      # bajar a las criptas con tu perro o con uno de tu banda (criptas.py)
    "ring_calle": "normal",        # el ring clandestino de noche y denunciarlo: normal | suave (la mitad de redadas y represalias) | no (ring_calle.py)
    "negocios_vivos": True,        # reseñas, limpieza, inspecciones, críticos, plantilla, rivales, traspaso y premios (negocios_vivos.py, issue 144)
    "cambio_manual": False,        # conducir con marchas: Mayúsculas flechas (vehiculos_mas.py, issue 143)
    "carretera_conducir": "preguntar",   # las carreteras entre localidades se conducen: preguntar | siempre | viaje | nunca (carretera.py)
    "carretera_largo": "larga",    # lo largas que son al conducirlas: normal | larga | muy_larga
    "carretera_trafico": "normal", # el tráfico al conducirlas: normal | poco | mucho | sin
    "trailers": True,              # tráileres y encargos de carga en las centrales de cargas
    "trailer_peso": "realista",    # lo que carga el tráiler se nota en los frenos y las cuestas: realista | suave | no
    "basculas": True,              # las básculas abiertas multan el sobrepeso, y los controles a quien se las salta
    "contrabando_trailer": True,   # las bandas esconden su mercancía en tu tráiler cargado (contrabando_pesado.py)
    "retenes": "normal",           # los retenes de la carretera con algo escondido: normal | blandos | duros | sin
    "contrabando_avion": True,     # cargamentos por avión desde tu almacén, sobornando a los agentes de la pista
    "trastiendas": True,           # trastiendas ocultas en tus negocios para guardar cajas del almacén
    "banda_confianza": True,       # si pierdes la mercancía de una banda, se fía menos de ti y te reclama una parte
    "carretera_vida": "normal",    # puentes, túneles, pasos a nivel y cruces en las carreteras: normal | poca | mucha | no (carretera_entorno.py)
    "carretera_esperas": "realista",   # parar ante las barreras y en los cruces: realista | suave (sin golpes ni multas) | no
    "carretera_tiempo": "completo",    # la lluvia, la noche y el tiempo en la carretera: completo | oir (sin alargar la frenada) | no
    "carretera_frente": "normal",  # el tráfico que viene de frente: normal | poco | mucho | no
    "tren_sucesos": "normal",      # cuántas cosas pasan al conducir el tren o el tranvía: normal | pocos | muchos | no (ferrocarril_sucesos.py)
    "tren_sucesos_graves": True,   # entre ellas, gente en un paso a nivel y peleas a bordo
    "carretera_bajarse": True,     # en la carretera, apartarse al arcén y bajarse a explorar a pie (carretera_a_pie.py)
    "carretera_bajarse_multa": True,   # si te alejas mucho y tardas, una patrulla multa el vehículo mal parado
    "carretera_ventanillas": True, # las ventanillas se bajan también en la carretera, y entonces se oye más de fuera
    "piloto_todos": True,          # el piloto del GPS lleva también barcos y aeronaves (piloto_vehiculos.py)
    "parque_rampas": True,         # el parque de rampas de La Colina (parque_rampas.py)
    "peso_carga": True,            # lo que llevas hace que acelere menos (vehiculos_mas.py)
    "firme": True,                 # por tierra, arena o hierba se va más despacio (vehiculos_mas.py)
    "suciedad_coche": True,        # la suciedad del vehículo y el lavado (vehiculos_mas.py)
    "localizador_corte": True,     # el localizador de los coches robados corta el motor (vehiculos_mas.py)
    "rodear_a_pie": "rodear",      # caminando solo con la U, un obstáculo: rodear | parar, como antes (rodeos.py)
    "rodear_parados": "siempre",   # la conducción asistida adelanta al que está parado: siempre | piloto | no
    "cruzar_aviso": "avisar",      # a pie, al bajar a la calzada si viene alguien: avisar | parar | no
    "gps_tras_desvio": "seguir",   # al acabar un desvío, el GPS: seguir | pausa | esperar a la G
    "viaje_gps": "preguntar",      # a otra localidad: preguntar | carretera | transporte | como_antes (viaje_gps.py)
    "aparcar_acera": "maniobra",   # Mayúsculas F al volante aparca junto a la acera: maniobra (unos segundos) | momento | no (aparcado.py)
    "multas_aparcar": True,        # una patrulla te multa si dejas tu vehículo en mitad de la calzada y, si reincides, la grúa se lo lleva al depósito (mal_aparcado.py)
    "registro_maletero": True,     # la policía mira el maletero al pararte (vehiculos_mas.py)
    "fondear": True,               # el ancla y la marea (vehiculos_mas.py)
    "palmares_valor": True,        # las carreras que ha ganado un vehículo suben lo que paga el desguace (palmares.py, issue 158)
    "palmares_policia": True,      # los piques ganados hacen más reconocible un coche robado (palmares.py)
    "clasificaciones": True,       # la clasificación local y el Salón de la Fama sin conexión (clasificaciones.py, issue 165)
    "clasif_permiso": "preguntar", # cómo apareces en las clasificaciones de un servidor nuevo: preguntar | nombre | anonimo | no
    "alcaldia_red_noticias": "todas",  # las noticias de la alcaldía de un servidor: todas | importantes | no (alcaldia_red.py, issue 171)
    "rehenes": True,               # rehenes y escudo humano (combate_mas.py, issue 143)
    "remates": True,               # remates contra lo que hay alrededor (combate_mas.py)
    "aturdidoras": True,           # la pistola aturdidora en la armería (defensa.py, issue 143)
    "sucesos_fases": "normales",   # los sucesos que duran varios días: normales | pocos | muchos | no (sucesos_fases.py)
    "sucesos_fases_efecto": "normal",   # cuánto se notan: normal | suave (la mitad) | nada (solo se cuentan)
    "acciones_lugar": True,        # las acciones de los sitios escritas en los datos y en los mods (acciones_lugar.py)
    "reglas_mundo": True,          # las reglas del mundo de los datos y los mods: cuándo, si, qué pasa (reglas.py, issues 146 a 148)
    "familia_prota": True,         # tu familia: madre, hermanos y primos en los pueblos (familia_prota.py, issue 141)
    "alquiler_oficio_dias": True,  # el taxi y la grúa alquilados con sus llaves se pagan cada medianoche (taxi_alquilado.py)
    "alquileres": True,            # alquilar coche, bici, scooter o moto de agua (alquileres.py, issue 141)
    "metas_vida": "semana",        # metas de vida y resumen: semana | estacion | no (metas.py, issue 141)
    "deportes": True,              # deportes que juegas tú: fútbol, surf y caballo (deportes.py, issue 141)
    "trabajos_turbios": True,      # trabajos turbios: carterismo, pirateo, estafas, secuestros... (oficios_jugados.py, issue 143)
    "oficios_jugados": True,       # oficios que se juegan: enfermero, médico, abogado, periodista... (oficios_jugados.py, issue 141)
    "rescates_graves": "normal",   # guardias de emergencias graves que se juegan de oído: normal | facil | dificil | no (emergencias.py)
    "rescates_reconocen": True,    # el barrio donde sacaste a alguien te reconoce, confía y te avisa (emergencias.py)
    "juicios_orales": "normal",    # vistas orales como defensa, fiscal o juez: normal | facil | dificil | no (juicios_orales.py)
    "juicios_revision": True,      # revisiones de presos inocentes sin dinero (juicios_orales.py)
    "informante_prensa": "si",     # pruebas contra los corruptos a tu contacto de la redacción: si | represalias | no (informante.py)
    "informante_calle": True,      # la calle comenta lo que publicas (informante.py)
    "periodismo": "si",            # trabajar de periodista con el título: si | sin_riesgos | no (periodismo.py)
    "furgon_blindado": "si",       # el furgón blindado robado: si (baliza y tinta) | facil | no, solo reventarlo (furgon_blindado.py)
    "estilos_juego": True,         # un estilo en cada camino: tu banda, la vida honrada y la policía (estilos.py)
    "estilos_intensidad": "normales",  # cuánto se notan sus efectos: normales | suaves | marcados (estilos.py)
    "adicciones_pareja": "si",     # adicciones en tu vida social: si | sin_sustancias | no (adicciones_pareja.py)
    "pareja_complice": "si",       # proponerle a tu pareja el lado malo: si | sin_denuncias | no (pareja_complice.py)
    "pareja_altibajos": "normales",  # rachas buenas y malas en la pareja: normales | suaves | no (pareja_altibajos.py)
    "pareja_infiel": "rara_vez",   # que tu pareja te sea infiel: rara_vez | a_veces | no (pareja_altibajos.py)
    "pareja_banda": "si",          # proponerle a tu pareja entrar en tu banda: si | sin_enfados | no (pareja_banda.py)
    "fin_cita": "elegir",          # al acabar una cita: elegir | avisar | no (fin_cita.py)
    "vida_en_casa": "normal",      # tu pareja y los hermanos en casa: normal | poca | mucha | no (vida_en_casa.py)
    "pareja_dia": "normal",        # los mensajes de tu pareja según lo que habéis vivido hoy: normal | pocos | muchos | no (pareja_dia.py)
    "pareja_charla": "completa",   # hablar de lo vuestro con tu pareja en el menú de la banda: completa | sencilla | no (pareja_dia.py)
    "armas_casa": "segun_arma",    # entrar armado en casa: segun_arma | suave | estricta | no (armas_en_casa.py)
    "cocinar_comer": "preguntar",  # el plato que cocinas: preguntar | comer | guardar (cocina_raciones.py)
    "cocinar_pareja": True,        # quien vive contigo come de lo que cocinas si está en casa (cocina_raciones.py)
    "embarazo_mimos": "si",        # antojos y cuidados del embarazo: si | sin_prisa | no (vida_en_casa.py)
    "pareja_invita": "a_veces",    # tu pareja te invita a salir: a_veces | a_menudo | no (vida_en_casa.py)
    "carcel_fuera": "suave",       # tu pareja, tu banda y tus barrios mientras estás en la cárcel: suave | congelada | dura (prision_fuera.py)
    "pareja_oficio": "normal",     # cómo vive tu pareja tu oficio arriesgado: normal | suave | no (pareja_banda.py)
    "conocidos_mas": True,         # mensajes, regalos, ayudar y favores con tus conocidos (conocidos_mas.py)
    "planes_amigos": True,         # planes de amigos con tus conocidos: el cine, un paseo, el gimnasio, invitarle a casa... (amistades.py)
    "celos_pareja": "normales",    # cuándo se pone celosa tu pareja: normales (las salidas de amigos, poco) | solo_ligue | nunca (amistades.py)
    "padrinos": True,              # padrinos y madrinas de tus ceremonias (padrinos.py)
    "naturaleza": True,            # pasear, observar animales y escuchar en los sitios de naturaleza (naturaleza.py, issue 203)
    "caza_calidad": True,          # la calidad de cada pieza de caza, de 1 a 5 estrellas, y el despiece en la caseta del coto (ocio.py)
    "encargos_caza": True,         # los encargos del coto y la patrulla contra furtivos (encargos_caza.py)
    "rastreo_caza": True,          # seguir el rastro de una presa, a pie, con el perro del coto o con el tuyo, y el rastro de sangre (rastreo_caza.py)
    "caza_mayor": True,            # el rececho de los animales jefe y las batidas del coto (caza_mayor.py)
    "caza_embestidas": "normales",  # la pieza grande herida o acorralada que se te echa encima: normales | suaves | no (caza_mayor.py)
    "caza_trofeos": True,          # los trofeos de caza: el taxidermista, los coleccionistas o colgarlos en casa (caza_mayor.py)
    "caza_guisos": True,           # guisar la carne de caza en la taberna y vendérsela (caza_mayor.py)
    "caza_furtiva": "todo",        # el mercado negro de la caza furtiva: todo | piezas | no (caza_furtiva.py)
    "naturaleza_sonidos": "normales",  # los sonidos sueltos de las zonas de naturaleza: normales | pocos | muchos | no (naturaleza.py)
    "naturaleza_avistamientos": "normales",  # lo fácil que es ver un animal: normales | faciles | dificiles (naturaleza.py)
    "sucesos_entorno": True,       # cada suceso callejero, solo en sus entornos (sucesos_entorno.py)
    "sucesos_campo": "normales",   # los sucesos del campo: normales | pocos | muchos | nunca (sucesos_entorno.py)
    "sucesos_mar": "normales",     # los sucesos del mar: normales | pocos | muchos | nunca (sucesos_entorno.py)
    "casas_encargo": True,         # encargar una casa llave en mano en una inmobiliaria o en urbanismo (casa_encargo.py, issue 203)
    "carnes": "realista",          # carnés y licencias: realista (moto y armas se sacan) | desde_cero (también el de coche) | no (carnes.py, issue 141)
    "fiestas_mas": True,           # lo que se vive en las fiestas: Navidad, enamorados, Todos los Santos... (fiestas_mas.py, issue 141)
    "enfermedades": "normales",    # enfermedades comunes: normales | suaves | no (salud.py, 1.8.6, issue 141)
    "banda_viva": True,            # una banda viva: charlas, relaciones, peleas, la sede que se oye, llamadas, opiniones y momentos juntos (1.8.6, issue 139)
    "llamadas_banda": "todas",     # los tuyos te llaman: todas | pocas | no (banda_viva.py)
    "banda_encargos": True,        # mandar a los tuyos a un encargo por su cuenta, que vuelven con el resultado (banda_encargos.py)
    "encargos_riesgo": "normal",   # el riesgo cuando un encargo sale mal: normal | bajo | alto
    "encargos_celos": True,        # los que no mandas a los encargos se sienten desplazados
    "banda_tareas_mas": True,      # más tareas para tu banda: robar coches, seguir, cobrar, reclutar, carteles, sacar, venganza, entrenar... (banda_tareas.py)
    "banda_romance": True,         # romance con alguien de tu banda, con el contenido para adultos (banda_romance.py)
    "banda_chofer": True,          # que conduzca uno de los tuyos, con órdenes desde el asiento de al lado (banda_chofer.py)
    "banda_negocios": "cuenta",    # los tuyos llevan tus negocios: cuenta (lo hecho a tu banco) | caja (a la caja de la banda) | no (1.8.6, issue 140)
    "banda_tope": "sedes",         # el tope de tu banda: sedes (crece con cada sede de más) | fijo | sin (1.8.6, foro 1066, banda_propia.tope)
    "asaltos_sede": "raros",       # asaltos a tus sedes: raros | normales | frecuentes | no (sedes_banda.py)
    "sedes_barrio": "elegir",      # en qué barrio está cada sede: elegir | trasladar | auto (sedes_banda.py)
    "coaliciones_bandas": "normales",      # bandas que se alían contra ti cuantos más barrios tienes: normales | raras | frecuentes | no (coaliciones.py)
    "llamada_excepcional": True,   # en un asalto a gran escala acuden más de los tuyos (coaliciones.py)
    "asociacion_bandas": True,     # la asociación de bandas: cuota, congresos y acuerdos (asociacion_bandas.py)
    "grupo_golpes": True,          # un grupo pequeño para dar golpes, sin barrios (grupo_golpes.py)
    "grupo_tamano": "normal",      # cuántos caben: pequeno | normal | grande
    "grupo_crecer": "trabajos",    # trabajos (uno más con cada trabajo que sale bien) | directo
    "grupo_reparto": "papeles",    # papeles | iguales | generoso | tacano
    "grupo_lealtad": "trabajos",   # trabajos (solo cambia con ellos) | fija | enfria
    "grupo_traslados": "avisan",   # avisan | callados | no (grupo_traslados.py)
    "grupo_sin_barrios": "disuelve",   # una banda que pierde todos sus barrios: disuelve | grupo
    "locales_bandas": "como_ahora",    # que una banda te quite un local tomado: como_ahora | plazo | no (locales_perdidos.py)
    "recuperar_locales": "normal",     # recuperar un negocio que te han quitado: normal | facil | dificil | no
    "asociacion_fondo": True,      # su fondo común para sobornar a la policía (asociacion_bandas.py)
    "banda_ajena": "invitaciones",   # entrar en una banda que ya existe: invitaciones | presentarte | no (banda_ajena.py)
    "banda_ajena_ritmo": "normal",   # su dureza: suave | normal | exigente
    "seguridad_privada": True,     # seguridad contratada en casas y negocios, y almacenes que se amplían (1.8.5, seguridad_privada.py)
    "ritmo_experiencia": "normal", # lo deprisa que suben las habilidades: normal | lento | rapido (1.8.5, habilidades_mas.py)
    "mascotas_mas": True,          # el perro espera y vigila el coche, su salud, y un gato en casa (mascotas_mas.py)
    "desgaste_armas": "suave",     # las armas se ensucian: suave | realista | no (desgaste.py)
    "ninera": "suave",             # la niñera y la guardería: suave | normal | no (ninera.py, issue 114)
    "instituto": "normal",         # el instituto de tus hijos adolescentes: normal | suave | no (instituto.py, issue 224)
    "cursos_escolares": "normal",  # el colegio y el instituto de tus hijos, por cursos: normal | suave | exigente | no (cursos_hijos.py)
    "examenes_hijos": "repaso",    # ayudarles con los exámenes: repaso | jugar | solos (cursos_hijos.py)
    "cursos_propios": "clases",    # sacarte tú el título de instituto: clases | ano | no (cursos_adultos.py)
    "viajes_familia": "normal",    # viajes con tu pareja y tus hijos: normal | tranquilos | movidos | no (viaje_familia.py)
    "vacaciones_trabajo": "normal",   # las vacaciones de tu empleo fijo: normal | generosas | estrictas | no (vacaciones.py)
    "permiso_salir": "normal",     # tus hijos adolescentes te piden permiso para salir: normal | rebeldes | tranquilos | no (instituto.py, issue 224)
    "ropa_hijos": True,            # ropa para tus hijos en las tiendas de ropa (ropa_hijos.py, issue 114)
    "banda_recupera": "normal",    # los tuyos recuperan salud: no | dormir | normal (banda_heridos.py)
    "banda_heridos": "noqueados",  # los tuyos reciben en los tiroteos: noqueados | realista | no (banda_heridos.py, foro 1047)
    "negocios_mas": True,          # los negocios nuevos con lo suyo: flota, programas, producción, servicios y juegos (negocios_mas.py, 1.8.6, issue 135)
    "tragaperras": "variadas",     # las tragaperras: variadas (cada sitio las suyas) | clasica (la de siempre) (tragaperras.py, issue 135)
    "clientela_negocios": "viva",  # la clientela de tus negocios: viva | sencilla (sin sonidos) | no (clientela.py, 1.8.6, issue 134)
    "reparto_negocios": "repartidor",   # el género que encargas: repartidor | al_momento
    "llamadas_plantilla": "todas",      # llamadas de tu plantilla: todas | urgentes | no
    "clientela_repone": "pregunta",     # cuando se acaba el género: pregunta | solo (repone tu encargado) | nadie
    "cocina_negocios": "sencillo",      # el género de tus bares y restaurantes por ingredientes: sencillo | completo | no (cocina_negocios.py)
    "cocina_avisos": "todos",           # los avisos de tus cocinas: todos | platos (solo cuando deja de servirse uno) | no
    "encargos_comida": "normal",        # los encargos de comida que te hacen: normal | pocos | no (encargos_comida.py)
    "gestion_stock": True,              # la gestión de stock: políticas, caja común y almacenes (gestion_locales.py)
    "mensajeria_propia": True,          # tu mensajería lleva el género de tus almacenes y cobra el flete (almacenes_locales.py)
    "taller_piezas_solas": True,        # el encargado de tu taller pide también las piezas de la estantería (gestion_locales.py)
    "limpieza_automatica": True,        # el encargado limpia al cierre por debajo del umbral de cada local (gestion_locales.py)
    "produccion_legal": True,           # tus plantas producen cada noche para tus tiendas (produccion_legal.py)
    "clientela_escala": "realista",     # cuánta gente entra en tus negocios: realista (cada clase la suya) | antes (afluencia.py)
    "eventos_negocios": True,           # organizar eventos en tus negocios: conciertos, rebajas, el partido... (afluencia.py)
    "paciencia_clientes": "normal",     # atendiendo tú detrás del mostrador, cuánto esperan los clientes: normal | poca | mucha | sin_prisa (dependiente.py)
    "llamar_encargados": True,     # llamar a tus encargados desde el móvil y mandarles cosas (llamar_encargado.py)
    "averias_locales": True,       # averías en tus casas y negocios (desgaste.py)
    "mercado_vivo": True,          # vender mucho de lo mismo baja su precio, y la bolsa nota tus compras (mercado_vivo.py)
    "mercado_precios": "consulta",  # el mercado de casas, negocios, armas y vehículos: no | consulta | vivo (mercado_precios.py)
    "bolsa_ritmo": "normal",       # cuánto se mueve la bolsa: normal | tranquila | loca (mercado_vivo.py)
    "negocios_vida": True,         # plantilla con nombres, especialidad y nivel de barrio (negocios_vida.py)
    "mundo_se_abre": False,        # algunas localidades se abren al cumplir algo (1.8.5, mundo_abierto.py)
    "localidades_ocultas": "mod",  # las localidades que un mod esconde hasta acabar una misión: mod | vista (localidades_mods.py)
    "conexiones_mods": "mod",      # con qué localidades conecta la de un mod y por qué medios: mod | todas (localidades_mods.py)
    "autoguardado_minutos": "no",  # guardar sola cada tanto: no | 10 | 20 | 30 (mundo_abierto.py)
    "mientras_no_estabas": False,  # al volver tras días, tus negocios han dado algo (mundo_abierto.py)
    "llaves_puerta": "si",         # subirte sin robar al vehículo de la puerta de tu negocio, o de un servicio en el que trabajas: si | negocios | no (vehiculo_puerta.py)
    "confirmar_robo": "preguntar", # preguntar antes de robar un vehículo con la F: preguntar | no (1.8.5, foro 1023, novatos.py)
    "pregunta_ayuda": True,        # Mayúsculas F1, pregúntale al juego (novatos.py)
    "ritmo_necesidades": "suave",  # lo deprisa que suben el hambre, la sed y el sueño: suave | muy_suave | realista (necesidades.py)
    "ventanillas_amortiguar": "normal",   # con ellas subidas, la calle se oye: no | poco | normal | mucho
    "golpes_vehiculo": "realista",       # los golpes a mano contra quien va en un vehículo: realista | suave | antes (ventanillas.py)
    "desarmar": "normal",          # con los puños, la E le quita el arma a quien te ataca: normal | facil | dificil | no (desarme.py)
    "noquear": "agresores",        # con los puños, el golpe que tumba deja KO: agresores | todos | no (noqueo.py)
    "noqueo_duracion": "normal",   # cuánto dura el KO: normal | corto | largo (noqueo.py)
    "calle_ausencia": "acecho",    # al pasar horas dentro, quien te atacaba se va: acecho | retirar | no (calle_ausencia.py)
    "reducir_agresores": True,     # Intro junto a quien te ha atacado y está KO, cegado o rendido le reduce y llama al 112 (noqueo.py)
    "atracos_noche": "a_veces",    # de noche, los atracadores llevan a veces armas pesadas: no | a_veces | a_menudo (defensa.py)
    "detector_aviso": "todo",      # el detector de radares del taller: todo | pitido | voz | no (1.8.4, foro, tuneo.py)
    "atascos_salida": "normal",    # salir de un atasco: normal | rapido | paciente | no (1.8.4, foro, atascos.py)
    "defensa_propia": True,        # defenderte de quien te ataca primero no es delito, y los agentes van también a por él
    "frases_reacciones": True,     # el lector dice cuándo alguien huye o se aparta (sin saturar)
    "charla_peatones": "pocas",    # frases que se oyen al pasar junto a dos personas: nada | pocas | algunas | muchas
    "soltar_municion": True,       # los enemigos caídos sueltan munición del arma que llevaban, si tú llevas una igual
    "soltar_armas": False,         # dificultad: a veces sueltan el arma entera
    "patrullas_calle": True,       # coches patrulla que circulan aunque no te busquen
    "ambulancias": True,           # tras un tiroteo o un atropello acude una ambulancia
    "ambulancia_camilla": True,    # en el trabajo de la ambulancia, la X despliega y recoge la camilla para subir y bajar al herido (1.8.3)
    "margen_x": "amplio",          # margen de las acciones con la X en un vehículo: amplio | normal | estricto (1.8.5, issue 100, vehiculos_calle.py)
    "guia_x": True,                # con la X en un vehículo, si lo que buscas queda lejos, se dice a cuántos metros y hacia dónde (1.8.5, issue 100)
    "atropellos_realistas": True,  # el atropello según la masa y la velocidad: un camión o un tren matan, una moto rompe huesos (vehiculos_calle.py)
    "coches_obstaculo": True,      # a pie, los vehículos parados no se atraviesan: se chocan como una pared de chapa, con aviso antes
    "bomberos_acuden": True,       # los restos de un vehículo que revienta arden un rato y acude un camión de bomberos a apagarlos
    "bomberos_manguera": True,     # de bombero, o en un camión de bomberos, el fuego al que acudes sigue hasta que lo apagas tú con la manguera (1.8.3)
    "policia_moto": True,          # en los pueblos que lo dicen, la patrulla sale en moto o en cuatrimoto de la policía (policia_mapa.py)
    "fuego_extiende": "normal",   # el fuego salta a lo que tiene al lado: no | poco | normal | mucho (fuego_vecino.py)
    "temblores": "no",            # temblores de tierra: no | leves | normales | fuertes (temblores.py)
    "temblores_danos": True,      # los temblores dejan grietas en tus casas y negocios, que se arreglan (temblores.py)
    "helicoptero_dispara": True,   # ese helicóptero también dispara, avisando antes, según policia_dureza (helicoptero_ataque.py, foro)
    "fijar_filtro": "todos",       # a quién fija la Q: todos | bandas | policia | peatones; Alt Q lo cambia (fijar_filtro.py, foro)
    "cielo_ambiente": "normal",    # aviones y helicópteros que cruzan el cielo, solo de oído: no | pocos | normal | muchos (cielo_ambiente.py, foro)
    "cielo_avisos": "primera",     # decir qué aparato pasa: primera | siempre | no
    "nombres_peatones": "no",      # peatones con los nombres de tu lista: no | pocos | mitad | todos (nombres_gente.py, issue 304)
    "nombres_lista": [],           # esa lista: [{"n": nombre, "g": "h", "m" o ""}]
    "conocidos_calle": "normal",   # cruzarte por la calle con gente que conoces: no | pocas | normal | muchas (gente_conocida.py, issue 304)
    "helicoptero_policia": False,  # con el nivel de búsqueda más alto, un helicóptero te localiza desde el aire
    "ventaja_mision": True,        # tras ser detenido o caer, al volver a un tramo de despistar a la policía, unos segundos antes de que te busquen
    "controles_pinchos": True,     # con mucha búsqueda, la policía corta la calle por delante con un control y tira bandas de pinchos (persecucion.py)
    "perros_policia": True,        # a pie y con búsqueda alta, la policía suelta un perro que te persigue
    "unidades_especiales": True,   # con el nivel más alto: furgones blindados, lanchas en el mar y controles en las salidas de la localidad
    "policia_golpes": "detener",   # en los golpes, la policía intenta detenerte: detener | como_antes (1.8.4, issue 90, policia_golpes.py)
    "redadas_agencia": "normal",   # redadas sorpresa en agencias clandestinas como El Purgatorio: normal | frecuentes | nunca (contratos.py)
    "golpes_condenas": "normales", # dureza del castigo si te cogen en un golpe: normales | blandas | duras
    "golpes_alarma": "como_ahora",   # cuándo se entera la policía de un atraco: como_ahora | margen (cuanto más limpio, más tarda) | sin_margen (alarma_golpes.py)
    "golpes_botin": "como_ahora",    # lo que hay en las cajas, y lo dura que es la búsqueda: como_ahora | alto | muy_alto (alarma_golpes.py)
    "disfraz_policia": "normal",   # el disfraz de policía de las tiendas de ropa: normal | suave | atentos | no (1.8.4, foro, suplantacion.py)
    "placa_policia": "normal",     # coger la placa de un agente muerto y usarla: normal | creible | dudosa | no (1.8.4, foro)
    "placa_busqueda": "normal",    # la búsqueda especial cuando se descubre la placa robada: normal | suave | dura (1.8.4, foro)
    "golpes_negociador": "a_veces",  # el negociador en un cerco: a_veces | siempre | pocas | nunca
    "radio_policia": True,         # con un escáner o en una patrulla robada, se oye la radio de la policía cuando te buscan
    "policia_jurisdiccion": True,  # buscado donde no hay policía, la búsqueda se pierde enseguida: te has ido de su jurisdicción (jurisdiccion.py)
    "guerra_calle": False,         # modo: las bandas se ven por la calle y los barrios se conquistan peleando allí
    "gente_actua": True,           # la gente con la que hablas puede seguirte un rato, pegarte tras una discusión, denunciarte o hacerte un favor
    "ia_acciones": False,          # con el modo IA: el modelo puede proponer una acción de una lista cerrada, y el juego decide si pasa
    "pareja_convive": False,       # contenido para adultos: poder pedirle a tu pareja que se venga a vivir contigo
    "escolta_misiones": "moderado",  # las misiones se ajustan a tu escolta: no | moderado | fuerte
    "mision_fallida_margen": "normal",  # al fallar una misión, el Espacio no elige nada un momento: no | corto | normal | largo (1.8.4, foro, misiones.py)
    "mision_al_entrar": "preguntar",  # Intro en la puerta de un sitio con misión: preguntar | directa (como antes) | marcada (solo la del móvil) (1.8.4, foro, mision_al_entrar.py)
    "ayuda_persecucion": True,     # persecuciones: avisos más seguidos de por dónde va quien huye, cada giro, y afloja antes si te quedas atrás
    "vuelo_real": True,            # helicópteros y avionetas con altura, y travesías de verdad entre localidades; con no, como antes: un salto desde el helipuerto
    "vuelo_asistido": True,        # en una travesía, al acercarte al campo el aparato baja y se encara solo
    "vuelo_combustible": True,     # con el vuelo real, las aeronaves gastan combustible y hay que repostar
    "torre_h": "torre",            # la H en una aeronave: torre (la radio con la torre de control, torre.py) | claxon
    "coche_funebre": "normal",     # el trabajo con el coche fúnebre (coche_funebre.py): normal | exigente | tranquilo | no
    "sepulturero": True,           # el turno de sepulturero o sepulturera en el cementerio (sepulturero.py)
    "sepulturero_noche": "normal",  # su turno de noche: normal (con sucesos) | tranquila | no
    "carpinteria_ataudes": True,   # el taller de ataúdes de la funeraria (carpinteria_ataudes.py)
    "funeraria_negocio": True,     # tu propia funeraria: almacén, familias y atenderlas (funeraria_propia.py)
    "funeraria_turbia": True,      # el lado turbio de tu funeraria: encargos de los bajos fondos e investigación
    "reconquista": "normal",       # sin conexión, las bandas vencidas intentan recuperar tus barrios: apagado | tranquilo | normal | duro
    "tope_ingresos": "normal",     # el tope diario de efectivo que se ingresa en cajeros y, con dinero negro, en el banco: normal | alto | muy_alto | sin_tope (capo.py)
    "consecuencias": "suave",      # vida, reputación y consecuencias: apagado | suave | normal | exigente
    "impuestos_facturas": True,    # facturas de tus casas e impuestos de tus propiedades y negocios, cada cierto tiempo y con aviso
    "antecedentes": True,          # las detenciones y las multas dejan antecedentes penales, que caducan
    "vida_en_persona": True,       # la vida social se vive en persona: desde el móvil se llama, se escribe y se queda (encuentros.py)
    "idioma": "auto",              # idioma del juego: auto (el del sistema) o un código, es, en... (i18n.py); vale al reiniciar
    "horarios": "apagado",         # horarios: apagado, solo de la gente, o de la gente y de los locales
    "detenidos_banda": True,       # sacar a los tuyos cuando los detienen (1.8.3): fianza, abogado, esperar o asaltar el furgón o la comisaría (detenidos.py)
    "funerales_banda": True,       # despedir a los tuyos que caen (1.8.3): el entierro en el cementerio (funeraria.py)
    "precio_proteccion": True,     # poner el precio de la protección en tus barrios, con sus consecuencias (1.8.3, proteccion_barrios.py)
    "proteccion_consecuencias": "normales",  # cuánto pesan: normales | suaves | duras | ninguna (foro_banda.json)
    "proteccion_revueltas": True,  # con un precio abusivo y poca lealtad, el barrio se puede rebelar
    "proteccion_ayuda": True,      # los barrios donde no cobras, o con contratos voluntarios, te ayudan (proteccion_vecinos.py)
    "proteccion_prensa": True,     # al cobrar, algún comerciante habla con la prensa: fama y ventas del barrio (proteccion_vecinos.py)
    "prestar_vehiculos": True,     # prestar coche, lancha, helicóptero o avioneta a uno de tu banda para llevar mercancía a otra localidad (1.8.3, prestamo_vehiculos.py)
    "prestamo_riesgo": "normal",   # el riesgo del viaje: normal | bajo | alto
    "prestamo_fugas": True,        # el poco leal puede escaparse con el vehículo y la mercancía
    "tareas_en_grupo": True,       # dar o quitar una tarea a varios de tu banda a la vez, con casillas (1.8.3, tareas_grupo.py)
    "tareas_grupo_orden": "rango", # cómo se ordena la lista: rango | nombre | lealtad | tarea
    "tareas_grupo_confirmar": True,  # pedir confirmación antes de cambiar la tarea a varios
    "antiguo_dueno": True,         # tener a raya al antiguo dueño de un local tomado: visita, silencio, susto, trabajo, parte o sus pandilleros (1.8.3, antiguo_dueno.py)
    "antiguo_dueno_denuncias": "normal",  # si te denuncia: normal | pocas | muchas | nunca
    "astillero": True,             # el astillero (1.8.3): mejoras para tu barco en las náuticas (astillero.py)
    "espectaculos": True,          # teatro y conciertos (1.8.3): cartelera, funciones vividas y planes de Vida social (espectaculos.py)
    "vida_estadio": True,          # el estadio y el Atlético Bravo (1.8.1): partidos vividos, apuestas y una temporada con ascensos (estadio.py)
    "estadio_lados": True,         # la grada suena distinto con el Atlético y con el rival (grada.py)
    "estadio_aficion": True,       # la camiseta, la bufanda y la gorra del Atlético en las tiendas de ropa, y que se note (grada.py)
    "estadio_vuvuzela": "normal",  # la vuvuzela en la grada: normal | tolerante | estricta | no (grada.py)
    "estadio_tambor": "normal",    # el tambor en la grada: suave | normal | exigente | solo | no (tambor_grada.py)
    "estadio_lesiones": "normales",  # lesiones graves que paran el partido: no | pocas | normales | muchas (partido_parado.py)
    "estadio_lluvia": "todo",      # la lluvia en el estadio: no | paradas | todo (partido_parado.py)
    "estadio_broncas": "normales", # lanzar cosas al campo y los altercados en la grada: normales | leves | duras | no (grada.py)
    "vida_universidad": True,      # la universidad (1.8.1): carreras, clases, exámenes y títulos que abren mejores trabajos (universidad.py)
    "vida_biblioteca": True,       # la biblioteca (1.8.1): audiolibros, libros para aprender y préstamos (biblioteca.py)
    "vida_museos": True,           # los museos y el cementerio (1.8.1): audioguía, planetario, citas, el oficio de conservador y la tumba del padre con sus recuerdos
    "vida_talleres": True,         # el oficio de mecánico jugado y tu propio taller (1.8.1, issue 72, talleres.py): con no, el trabajo rápido de siempre
    "taller_avisos": True,         # en un servidor, de mecánico, recibir los avisos de avería de otros jugadores (1.8.1, taller_red.py)
    "taller_formas": "todas",      # más formas de trabajar de mecánico (1.8.4, issue 89, mecanico_mas.py): todas, de_dia (sin noche) o solo_turno
    "taller_domicilio": "normal",  # llamadas al móvil para ir de mecánico a domicilio: normal, a_menudo, pocas o nunca
    "taller_chapuzas": "normal",   # chapuzas que te piden los vecinos: normal, a_menudo, pocas o nunca
    "taller_orden": "normal",      # la revisión del jefe de las herramientas al acabar: normal, estricto, relajado o no
    "taller_desgaste": "normal",   # el desgaste de las herramientas de tu caja: normal, rapido, lento o no
    "encargado_vende_restaurados": True,   # el encargado de tu concesionario vende los coches que restauras (taller_restaurar.py, locales.py)
    "taller_pista": "aprendiz",    # decir la herramienta de cada paso en el taller: aprendiz (mientras aprendes) | siempre | nunca (1.8.6, issue 133, taller_pistas.py)
    "justicia_carcel": False,      # el juicio y la cárcel (1.8.1): fianza, abogado, juicio vivido, la vida en Monteferro, fugas y contactos; con no, la detención de siempre
    "ceder_negocios": True,        # ceder un negocio tuyo y devolverlo a como estaba, con su recompensa (issue 74, 1.8.2, ceder.py)
    "separacion_divorcio": True,   # al romper un matrimonio, separación y divorcio con su reparto; con no, como antes (1.8.2, divorcio.py)
    "contrato_boda": "azar",       # el contrato prematrimonial: azar (a veces tu pareja lo pide) | siempre | no (1.8.6, foro 1112, contrato_boda.py)
    "juicio_divorcio": True,       # un divorcio contencioso sin contrato (o impugnado) va a juicio y te defiendes (1.8.6, foro 1112, contrato_boda.py)
    "noche_casa_pareja": "nunca",  # con otra persona, la casa que compartes con tu pareja: nunca | riesgo (si está, os encuentra) (1.8.6, foro 1075, noches.py)
    "pareja_se_entera": "realista",  # cómo se entera tu pareja de lo que haces a sus espaldas: realista | al_momento | dificil (1.8.4, foro, pareja_se_entera.py)
    "cafeina": "normal",           # el café y las bebidas energéticas contra el sueño: normal | suave | fuerte | apagado (1.8.4, foro, cafeina.py)
    "venta_casas": "normal",       # vender tus casas: normal | barata | cara | no (1.8.4, foro, venta_casa.py)
    "inquilinos_trato": "normal",  # el trato con quien vive en tus casas alquiladas: normal | tranquilo | animado | apagado (1.8.4, foro, inquilinos_trato.py)
    "mudanza_pareja": "ambos",     # mudarte a casa de tu pareja: ambos (también te lo pide), tu (solo si se lo pides) o no (1.8.3, issue 83, mudanza.py)
    "mudanza_normas": "normales",  # las normas de su casa: normales, suaves, estrictas o ninguna (mudanza.py)
    "mudanza_gastos": "mitad",     # tu parte de los gastos de su casa cada semana: mitad, poco o nada (mudanza.py)
    "tener_hijos": False,          # los hijos de las parejas (1.8.3, issue 78, familia.py): embarazo o adopción, crianza, custodia
    "familia_ritmo": "normal",     # cuánto duran el embarazo y las etapas de los hijos: normal, rapido o lento (familia.py)
    "familia_tiempo": "juntos",    # mientras crecen tus hijos, tú y tu pareja cumplís los mismos años (juntos) o los hijos van más deprisa (hijos_deprisa) (vida_sigue._vs_anios_en)
    "hijos_max": "datos",          # cuántos hijos como mucho: datos (los de los datos, 4) | 1 | 2 | 3 | 6 | 8 | sin (familia_tope.py)
    "momentos_hijos": "todos",     # los ratos con tus hijos: todos | basicos (sin los extra de los datos) (familia_tope.py)
    "ninera_fija": "normal",       # una niñera fija con sueldo: normal | tranquila (te espera si no cobra) | no (ninera_fija.py)
    "nietos": "normal",            # nietos: normal | pocos | muchos | no (nietos.py)
    "nietos_cuidar": "a_veces",    # que te pidan cuidar de ellos: a_veces | a_menudo | no (nietos.py)
    "abuelos_cuidan": "normal",    # pedir a los abuelos que se queden con tus hijos: normal | siempre | no (abuelos_cuidan.py)
    "herencia_elegir": "preguntar",  # al heredar, con qué te quedas: preguntar | todo (herencia_eleccion.py)
    "casa_hijos": "normal",        # dar una casa a tus hijos mayores: normal (desde la edad de los datos) | adulto | no (casa_hijos.py)
    "casa_hijos_enfado": "normal",  # si está enfadado, en su casa: normal (no abre y con el tiempo se va) | suave (no abre) | no (casa_hijos.py)
    "familia_cuidados": "normal",  # cuánto te necesitan tus hijos: normal, poco, mucho o nada (familia.py)
    "citas_vuelven": "normal",     # Brava Cita: cuándo vuelven los perfiles que pasaste (normal, pronto, tarde o nunca) (1.8.3, issue 82)
    "mascotas_perdidas": "normal", # las mascotas perdidas de El Muelle: normal, a_menudo, poco o nunca (1.8.3, issue 82, mascotas.py)
    "perro_defensa": "guardianes", # tu perro ataca a quien te agrede, si se lo ordenas: guardianes, todos o no (1.8.4, foro, perros.py)
    "perro_adiestramiento": "normal",  # lo que aprende tu perro en cada sesión: normal, rapido, lento o sin (ya lo sabe todo) (perros.py)
    "animales_traslado": "preguntar",  # al alquilar una casa con animales: preguntar adónde van, o solo (mascotas_hogar.py)
    "perros_max": 3,               # cuántos perros puedes tener: 3, 1 o 6 (perros_guardia.py)
    "perros_guardan": "normal",    # tus perros guardan tus sitios: normal, fiero, ladra o no (perros_guardia.py)
    "perro_rastreo": "normal",     # tu perro rastrea a personas: normal, fino o no (perros_guardia.py)
    "gato_comida": "racion",       # dar de comer a tu gato gasta una ración comprada (racion) o siempre hay en casa (siempre) (gato_casa.py)
    "gato_trucos": "normal",       # enseñarle trucos a tu gato: normal, listo (aprende enseguida) o no (gato_casa.py)
    "gato_aranazo": "normal",      # si está muy descuidado, tu gato puede arañarte (normal), solo bufa o no (gato_casa.py)
    "mascotas_escapan": "no",      # si los descuidas mucho, tus animales se escapan a la protectora: no, normal o paciente (mascotas_escapan.py)
    "vecino_animales": True,       # un vecino de confianza cuida de tus animales (mascotas_hogar.py)
    # la vida social del foro (1.8.3, social_foro.py y sus módulos)
    "llevar_conocidos": "amigos",  # quién te lleva en coche si se lo pides: amigos (tu pareja y tus amistades), pareja, conocidos o no (llevar_conocido.py)
    "llevar_confianza": "normal",  # la confianza que hace falta para pedírselo: normal, baja o alta (llevar_conocido.py)
    "llevar_espera": "normal",     # te esperan en el coche cuando te bajas: normal | mucho | no, se despiden (llevar_conocido.py)
    "llevar_charla": "normal",     # la charla por el camino: normal, poca, mucha o no (llevar_conocido.py)
    "agresion_conocidos": "todo",  # si atacas a alguien de tu vida social (su coche, con esa persona dentro): todo | sin_muertes | no (agresion_social.py, foro)
    "prestar_coche": True,         # tu pareja te presta su coche, y a veces te pide el tuyo (coche_pareja.py)
    "prestar_coche_plazo": "normal",  # cuánto tiempo te lo deja: normal, corto o largo (coche_pareja.py)
    "prestar_coche_enfado": "normal",  # cuánto se enfada si se lo devuelves mal: normal, suave o fuerte (coche_pareja.py)
    "prestar_coche_pide": "normal",  # cada cuánto te pide el tuyo: normal, pocas, a_menudo o nunca (coche_pareja.py)
    "prestar_coche_cuales": "todos",  # qué coches tuyos te puede pedir: todos (garaje y calle) o garaje (coche_pareja.py)
    "prestar_coche_reclamar": True,  # si te lo devuelve mal: reclamarle, que pague el arreglo o dejarlo pasar (coche_pareja.py)
    "suenos_gente": True,          # los sueños de la gente de tu vida social, y ayudarles a cumplirlos (suenos.py)
    "suenos_orgullo": "normal",    # lo que les cuesta aceptar tu ayuda: normal, facil o dificil (suenos.py)
    "suenos_plazo": "unos_dias",   # cuánto tarda en cumplirse un sueño pagado del todo: unos_dias, al_momento o una_semana (suenos.py, 1.8.4, issue 85)
    "regalo_recuperar": "normal",  # comprar o negociar el negocio que regalaste para un sueño: normal, facil, dificil o no (recuperar_regalo.py)
    "suenos_nuevos": "normal",     # cada cuánto tienen un sueño nuevo tras cumplir uno: normal, rapido, lento o nunca (suenos.py)
    "dormir_calle": True,          # dormir en la calle o en tu coche, con sus riesgos (dormir_calle.py)
    "dormir_calle_riesgo": "normal",  # el riesgo de dormir en la calle: normal, bajo o alto (dormir_calle.py)
    "dormir_calle_donde": "todo",  # dónde se puede: todo (la calle y tu coche), calle o coche (dormir_calle.py)
    "contactos_carcel": True,      # con el juicio y la cárcel: llamar a tus contactos, quedar, favores y soplos (contactos_carcel.py)
    "contactos_carcel_favores": "normal",  # cada cuánto te piden favores o te dan soplos: normal, pocas, a_menudo o nunca (contactos_carcel.py)
    # golpes, oficios y encargos (1.8.3, golpes_oficios.py y sus módulos)
    "golpe_reconocimiento": "no",  # preparar el golpe escuchando: no (como siempre) o si (reconocimiento.py)
    "disfraces": "normal",         # disfraces y uniformes: normal, suave, atentos o no (disfraces.py)
    "duelos_navaja": "normal",     # duelos a navaja por oído: normal, facil, dificil o no (duelos.py)
    "oficio_detective": True,      # el oficio de detective privado y las grabaciones por capas (grabaciones.py)
    "sitios_abandonados": True,    # recuperar sitios abandonados (sitios_abandonados.py)
    "fraude_seguro": "normal",     # fraude al seguro: normal, suave, realista o no (fraude_seguro.py)
    "recados_vecinos": "normal",   # recados de los vecinos: normal, a_menudo, poco o nunca (recados.py)
    "rituales_oficio": "normal",   # rituales con los compañeros: normal, a_menudo, poco o nunca (rituales.py)
    "asignaturas_sueltas": True,   # asignaturas sueltas de la universidad que abren algo (asignaturas.py)
    "carreras_ilegales": "normal", # carreras callejeras ilegales: normal, muchas, pocas o nunca (carreras_ilegales.py)
    "carreras_riesgo": "normal",   # cuánto aparece la policía en las carreras ilegales: normal, mucha o poca (carreras_ilegales.py)
    "joyeria": "normal",           # joyería, oro y piedras preciosas: normal, generosa, exigente o no (1.8.4, foro, joyeria.py)
    "joyeria_seguridad": "normal", # la seguridad de las joyerías al atracarlas: normal, baja o alta (joyeria.py)
    "joyeria_investigacion": "normal",  # cuánto investiga la policía las joyas robadas: normal, poca, mucha o nunca (joyeria.py)
    "constructor": "normal",       # modo constructor: normal, sencillo, exigente o no (1.8.4, issue 91, constructor.py)
    "constructor_inspecciones": "normal",  # el inspector en las obras sin permiso: normal, pocas, muchas o nunca (constructor.py)
    "constructor_tiempo": "normal",  # lo que tardan las obras y los permisos: normal, rapido o lento (constructor.py)
    "constructor_descarga": "normal",  # descargar en la obra con la X, desde la cabina: normal, momento o no (descarga_obra.py)
    "constructor_precios": "normales",  # lo que cuesta construir y lo que rinde: normales, baratos o caros (constructor.py)
    # la mente y la vida que sigue (1.8.3, mente.py y vida_sigue.py)
    "voces_interiores": "clave",   # las voces interiores y los pensamientos: no, clave (solo en momentos clave) o siempre (mente.py)
    "estres": "suave",             # el estrés, sus crisis, sus hábitos y sus secuelas: no, suave o fuerte (mente.py)
    "diario_personal": True,       # el diario que se escribe solo cada noche, en el móvil (mente.py)
    "gustos_cumples": True,        # los gustos de cada persona, los cumpleaños y la chispa o el frenazo al hablar (vida_sigue.py)
    "ropa_olor": "suave",          # la ropa que se mancha y se gasta, y el olor en el sigilo: no, suave o realista (vida_sigue.py)
    "ropa_sangre": "explica",      # la sangre de la ropa ante la policía: explica (la tuya, de servicio o en defensa no cuenta) | siempre | nunca (foro)
    "ropa_arreglos": True,         # zurcir en casa y los arreglos de costura de la ropa gastada (ropa_usada.py)
    "cesta_ropa": "flechas",       # varias prendas y pagar una vez: flechas (Intro compra al momento; flecha derecha, a la cesta) | siempre | no (cesta_ropa.py)
    "puerta_sucio": "no",          # no dejarte entrar en algunos sitios con mala pinta: no | suave | realista (puerta_sucio.py)
    "patio_casa": "normal",        # el patio de tus casas: no | facil | normal (patio_casa.py)
    "venta_patio": "normal",       # vender en mercados y tiendas lo que da tu casa: no | sin_encargos | normal (venta_patio.py)
    "patio_cria": "normal",        # que haya pollitos en el patio: no | facil | normal (patio_casa.py)
    "patio_gallo": "normal",       # el canto de tu gallo: no | sin_quejas | normal (patio_casa.py)
    "establo_casa": "normal",      # el establo de tus casas con terreno: no | facil | normal (establo_casa.py)
    "establo_ciudad": "normal",    # el establo en casas de ciudad y las mejoras: no | facil | normal (establo_obra.py)
    "limpieza_convive": "normal",  # que limpien también quienes viven contigo: no | normal | mucho (casa_limpia.py)
    "persecucion_agua": "normal",  # que la policía te siga si te tiras al agua: no | suave | normal (huida_agua.py)
    "asaltos_locales": "normales", # los asaltos a casas y comercios: nunca | pocos | normales | muchos (asaltos.py)
    "mascaras": "normal",          # taparse la cara al delinquir: no | facil | normal (mascaras.py)
    "mascaras_gente": "normal",    # con la cara tapada, la gente: normal (no te reconoce y lo comenta) | callada | no (te saluda igual) (cara_tapada.py, foro)
    "mascaras_agente": "pide",     # con la cara tapada, los agentes: pide (que te descubras) | busca (sin preguntar) (cara_tapada.py, foro)
    "captura_bandas": "normal",    # que te secuestre una banda que te odia: no | rara | normal | a_menudo (captura.py)
    "captura_trato": "normal",     # y cómo te tratan: suave | normal | duro (captura.py)
    "animales_sueltos": "espaciado",     # lo que suena un animal extraviado: espaciado | solo_cerca | seguido (sucesos_entorno.py)
    "devolver_perdido": "en_persona",    # devolver un móvil o una cartera: en_persona | al_momento (sucesos_entorno.py)
    "anuncio_radio": "normal",     # la publicidad de tus negocios en tu emisora: no | normal | fuerte (negocios_mas.py)
    "limpiar_casa": "no",          # tus casas se ensucian y se limpian: no | suave | realista (casa_limpia.py)
    "peinarse": "suave",           # el pelo revuelto al dormir (suave) y también con la lluvia, el casco o el mar (realista), o no (peinado.py)
    "envejecer": "despacio",       # cumplir años: no, despacio o normal (vida_sigue.py)
    "muerte_permanente": False,    # al morir, se lee el testamento y sigue tu heredero; si no hay, acaba la partida (vida_sigue.py)
    "muerte_permanente_relevo": "preguntar",   # con la muerte permanente, al morir: preguntar (quién sigue de los que pueden, partida nueva o fin) o seguir directamente con el heredero de serie (vida_sigue.py)
    "fans_prensa": True,           # con muchos seguidores, fans por la calle y titulares de tus citas en El Muelle (vida_sigue.py)
    # el crimen tiene memoria (1.8.3, crimen_memoria.py y sus módulos)
    "testigos": "momento",         # quien ve un delito: al momento (como antes), corren a denunciar (con unos segundos para alcanzarle) o no denuncian (testigos.py)
    "rivales": "normal",           # enemigos que se te escapan y vuelven a por ti: nunca, pocos, normal o muchos (rivales.py)
    "pruebas_crimen": "grandes",   # huellas, casquillos, cámaras y el coche: no (como antes), grandes (solo los golpes grandes) o todo (pruebas_crimen.py)
    "rumores_calle": "normal",     # lo que haces se cuenta por la calle, con versiones por barrio: nunca, pocos, normal o muchos (rumores.py)
    "conspiraciones": "normal",    # las bandas preparan golpes contra lo tuyo y hay guerras de sucesión: nunca, pocas, normal o muchas (conspiraciones.py)
    "familia_peligro": "normal",   # tu vida delictiva pone en peligro a tu pareja y a tus hijos: amenazas y secuestros: normal, a_menudo, pocas o nunca (familia_peligro.py, issue 83)
    "secuestro_hijos": False,      # con «Tu familia en peligro», también pueden ir a por tus hijos (niños o adolescentes, nunca bebés); de serie, no (familia_peligro.py)
    "precios_receptador": "semana",  # los receptadores pagan según su semana (semana) o como antes (fijos) (mercado_semana.py)
    "localizador_receptadores": True,  # en el móvil, Intro sobre un modelo de Receptadores lo busca aparcado y lo marca en el GPS (buscar_aparcados.py)
    "vigilancia_fondo": "normal",  # cuánto se fija la policía en ti aunque no te busque: no, suave, normal o fuerte (vigilancia.py)
    "grupos_ciudad": True,         # pescadores, moteros, estudiantes... cada grupo con su opinión de ti (grupos_ciudad.py)
    # el poder en la ciudad (1.8.3, poder.py y politica.py)
    "secretos_favores": True,      # los secretos y favores de los poderosos: descubrirlos, chantajear, la prensa, y quien te chantajea a ti (poder.py)
    "politica_municipal": "efectos",  # elecciones a la alcaldía y el pleno: no, noticias (cambia la ciudad sin que intervengas) o efectos (y puedes intervenir) (politica.py)
    "alcaldia": "todo",            # ser alcalde o alcaldesa: todo, candidatura (solo presentarte) o no (1.8.4, issue 87, alcaldia.py)
    "alcaldia_campana": "normal",  # la dificultad de la campaña: normal, facil o dificil (alcaldia.py)
    "alcaldia_crisis": "normal",   # las crisis de la localidad que gobiernas: normal, a_menudo, pocas o nunca (alcaldia.py)
    "alcaldia_asuntos": "normal",  # los asuntos del despacho: normal, muchos o pocos (alcaldia.py)
    "alcaldia_corrupcion": "normal",  # lo deprisa que avanza una investigación por corrupción: normal, alto o bajo (alcaldia.py)
    "alcaldia_sin_elecciones": True,  # tomar el ayuntamiento con un títere o una moción de censura (alcaldia.py)
    "alcaldia_confirmar_gasto": True,  # confirmar lo que sale de las arcas antes de decidir (menus_alcaldia._confirmar_arcas)
    "movil_decisiones": True,      # «Decisiones pendientes» en el móvil (decisiones_pendientes.py)
    "confesion_misa": "esperar",   # si falta poco para la misa, el sacerdote te pide que vuelvas al terminar (esperar) o te confiesa igual (libre) (1.8.3, issue 82)
    "mesa_brisca": True,           # los juegos de mesa (1.8.3, ocio_mesa.py): cada uno se juega o no en los bares, los casinos y en casa
    "mesa_tute": True,
    "mesa_mus": True,
    "mesa_parchis": True,
    "mesa_ajedrez": True,
    "mesa_truco": True,            # el truco, el chinchón, la escoba y la guerra (mesa_truco.py y los demás, con ocio_mesa.py)
    "mesa_chinchon": True,
    "mesa_escoba": True,
    "mesa_guerra": True,
    "bingo": "marca_solo",         # el bingo de los casinos (bingo.py): marca_solo, a_mano, todo_solo o no
    "tragaperras_historia": True,  # las tragaperras con historia por capítulos (tragaperras_historia.py)
    "casino_caballos": True,       # la sala de apuestas a los caballos de los casinos (ocio.py)
    "mesa_dificultad": "rival",    # el nivel de los rivales de mesa: el de cada rival (rival) o uno fijo: facil, normal o dificil
    "mesa_apuestas": True,         # en los juegos de mesa de los bares y casinos se apuesta dinero (con no, se juega sin dinero)
    "mus_senas": True,             # en el mus, tu compañero te dice por señas lo mejor que lleva
    "karaoke": True,               # el karaoke de los bares que lo tienen (1.8.3, karaoke.py)
    "torneos": "normal",           # los torneos con calendario: no, pocos, normal o muchos (1.8.3, torneos.py)
    # el mundo cuenta lo que pasa, y el tiempo y el calendario (1.8.3, mundo_cuenta.py y sus módulos)
    "narrador_sucesos": "como_hoy",  # el ritmo de los sucesos callejeros: como_hoy (como siempre), tranquilo, escalada o loco (narrador.py)
    "narrador_buenos_dias": True,  # el narrador da los buenos días por la mañana (menos el de como siempre)
    "calma_peligro": "corta",      # tras una persecución larga o un tiroteo, un rato sin sucesos: corta, larga o no (narrador.py)
    "periodico_manana": True,      # el Diario de Puerto Bravo de cada mañana, con efectos, la redacción y comprar el periódico (periodico.py)
    "tertulia_radio": True,        # la tertulia de la noche en la emisora de noticias, y llamar desde el móvil (periodico.py)
    "cronica_ciudad": True,        # la crónica de Puerto Bravo y el título de tu vida (cronica.py)
    "tiempo_variado": "como_hoy",  # el tiempo: como_hoy (solo lluvia), variado o muy_variado (clima.py)
    "duracion_dia": "normal",      # cuánto dura un día en minutos reales: normal 48 | corto 36 | largo 72 | muy_largo 96 | a_tu_gusto (1.8.3, duracion_dia.py); en un servidor, el del servidor
    "duracion_dia_minutos": 60,    # a tu gusto: minutos reales por día (20 a 240)
    "temporales": True,            # con el tiempo variado, también temporal en la costa y gota fría (clima.py)
    "niebla_radar": False,         # con niebla, el radar y el escáner alcanzan menos (clima.py)
    "estaciones_ciudad": True,     # las estaciones del año en toda la ciudad: turistas en verano, costa vacía en invierno (clima.py)
    "fiestas_calendario": True,    # las fiestas con fecha de cada localidad (fiestas.py)
    "nochevieja_plaza": "completa",  # la Nochevieja vivida en la plaza del Ayuntamiento, con los tuyos: completa | corta | no (1.8.4, foro, nochevieja.py)
    "modo_guardar": "libre",       # guardar la partida: libre (de serie), casa (solo durmiendo en casa) o casa_sitios (en casa y en sitios contados) (1.8.3, guardar_escaso.py)
    "embarazo_imprevisto": "normal",  # sin protección, una noche con tu pareja puede acabar en embarazo: normal | poco | mucho | no (embarazo_imprevisto.py)
    "hijos_noches": "noches",      # con el contenido para adultos: buscar un bebé se decide en cada noche juntos (noches) o llega solo con los días (aparte) (1.8.3)
    "salidas_hijos": "normal",     # salidas en familia con los hijos: normal, tranquilas (sin sucesos por el camino), movidas o no (1.8.4, issue 96, familia_vida.py)
    "hijos_adultos": "normal",     # la vida de los hijos adultos: normal, tranquila, agitada o no (solo hablar) (1.8.4, issue 96, familia_vida.py)
    "lecciones_clase": 3,          # lecciones que cuenta el profesor en cada clase de la universidad: 2, 3 o 4 (1.8.4, issue 96, universidad.py)
    "combates_gimnasio": "deporte",  # lo que dan los combates del gimnasio: deporte (prestigio y forma) o calle (fama en la calle, como antes) (1.8.4, issue 96)
    "guardias_robo": False,        # los vigilantes de una misión de sigilo te persiguen al coger lo que guardaban (1.8.2, robo_guardias.py)
    "vida_iglesias": True,         # la vida en las iglesias (1.8.1): misa, confesión, fiestas, coro, boda por la iglesia y, por el lado oscuro, el cepillo y la congregación
    "boda_iglesia_casados": True,  # casarse por la iglesia también después de la boda civil, con su ceremonia aparte (1.8.3)
    "trabajos_mundo": True,        # la mina de Monteferro, el campo de Villaseca con su parcela y el ferry a las islas (1.8.1, trabajos_mundo.py)
    "pareja_familiar": True,       # relaciones sentimentales aptas para todos: conocerse, citas, compromiso, convivir y boda
    "citas_interactivas": False,   # al llegar a una cita, elegir cómo pasar el rato y si pagáis a medias; con Escape, irte sin gastar
    "oficio_policia": False,       # modo: poder ingresar en la policía y trabajar de agente
    "policia_guia": True,          # de servicio: avisos de distancia, pitido del rastro y recordatorios al parar a un conductor (1.8.3, agente.py)
    "agente_especial": True,       # agente especial de reserva: encargos por el móvil con paga y placas (1.8.3, reserva_policia.py)
    "encargos_especiales": "normal",  # cuántos encargos: normal | pocos | muchos
    "reserva_cubre": True,         # en un encargo especial, ni multas ni denuncias por la persecución, y luz con sirena (foro 1145)
    "avisos_suben": "normal",      # los avisos de servicio suben de dificultad y de paga: normal | suave | no
    "policia_tope": "suspension",  # al llegar al tope de apercibimientos: expulsion | suspension | curso (1.8.3, foro, agente.py)
    "policia_suspension_dias": 3,  # días de suspensión de empleo y sueldo (con curso, la mitad)
    "policia_caducan": "normal",   # los apercibimientos caducan: nunca | lento | normal | rapido (vida.json, policia_oficio)
    "policia_rigor": "normal",     # el rigor de asuntos internos: normal | estricto | tolerante (1.8.4, foro, agente.py)
    "policia_aviso_plazo": "normal",   # cerrar solo un aviso con sospechosos que no avanza: no | largo | normal | corto (aviso_pendientes.py, foro)
    "policia_refuerzos": True,     # de servicio, pedir refuerzos por la emisora (agente_servicio.py)
    "policia_traslado": "unidad",  # los detenidos: unidad (se los lleva una unidad) | tu (los llevas tú a comisaría)
    "policia_calabozo": "entero",  # si los llevas tú, al llegar: entero (bajarles y hasta la celda) | corto (bajarles y a la puerta) | no (se entregan al parar) (calabozo.py, foro)
    "policia_fugas": "normal",     # los detenidos que se escapan al bajarles: normal | pocas | muchas | no (calabozo.py, foro)
    "policia_turno_dentro": "normal",  # turnos en el mostrador de la comisaría: no | corto | normal | largo (turno_comisaria.py, foro)
    "policia_decisiones": "cuentan",   # lo que decides en ellos: cuentan | suave | no (turno_comisaria.py, foro)
    "policia_taquilla": True,      # la taquilla de la comisaría: uniforme y dotación del turno
    "policia_companero": "no",     # patrullar con compañero: no | al_azar | companero | companera (policia_equipo.py)
    "policia_rango": True,         # lo que da el rango: patrulla fija, equipo, escuadrón, detenidos vivos e informe (policia_equipo.py)
    "policia_camara": False,       # la cámara corporal y las denuncias (policia_equipo.py)
    "policia_denuncias": "normal", # con la cámara: cada cuánto te denuncian: pocas | normal | muchas
    "policia_ordenes": True,       # de agente, dar órdenes por la emisora a quien patrulla contigo (patrulla_ordenes.py)
    "policia_companero_ayuda": "ayuda",  # quien patrulla contigo: ayuda (te defiende y ayuda a reducir) | defiende | no (patrulla_ordenes.py, foro)
    "policia_arma_servicio": "reserva",  # el arma de servicio al entrar de servicio: reserva | cargador | no (policia_equipo.py, foro)
    "policia_pruebas": "pruebas",  # de agente, lo que sueltan los caídos y lo que quitas al desarmar: pruebas (a la comisaría) | armas (solo las armas) | no (policia_pruebas.py, foro)
    "policia_patrulla_operacion": True,  # de agente, en las operaciones contra las bandas te dan un coche patrulla (patrulla_operacion.py, foro)
    "policia_conductor_marcha": True,  # de agente, el conductor multado o avisado se va con su coche (agente_servicio.py)
    "policia_academia": "normal",  # cómo se entra en la policía: directo | corta | normal | larga (academia_policia.py)
    "policia_dureza": "normal",    # lo dura que es la policía cuando te dispara: suave | normal | dura | implacable (policia_dureza.py)
    "policia_bandas": True,        # de agente, operaciones contra las bandas: infiltrarte, redadas y cabecillas (1.8.4, foro, policia_bandas.py)
    "policia_sobornos": "normal",  # de agente, sobornos de las bandas y el compañero corrupto: normal | pocos | muchos | nunca
    "policia_represalias": "normal",  # de agente, represalias contra ti y los tuyos: normal | pocas | muchas | nunca
    "epoca_equipo": "todo",        # al cruzar a otra época (New Calder, 1929): todo | armas | epoca, lo que no es de allí se queda en el baúl (1.8.4, epocas.py)
    "epoca_reacciones": "a_veces",  # la gente comenta lo que llevas y no es de su época: a_veces | a_menudo | no
    "epoca_coleccion": True,       # en el presente, el empeño paga más por las piezas de otra época
    "epoca_guia": "primera",       # al llegar a otra época, el diario dice qué se puede hacer: primera | siempre | no
    "epoca_baul_casa": True,       # el baúl de la herencia se puede llevar de la notaría a una de tus casas (1.8.4, foro, epocas.py)
    "epoca_misiones": "epoca",     # la lista de misiones y el diario: solo las de la época en la que estás | todas (1.8.4, foro, epocas.py)
    "epoca_presente": "pausa",     # mientras estás en otra época, el presente: pausa | sigue (1.8.5, foro 965, presente_pausa.py)
    "aparatos_reparto": "los_dos",  # dónde van las aplicaciones del móvil que no has movido a mano: los_dos | recomendado (1.8.4, portatil.py)
    "portatil_bateria": "normal",  # la batería del portátil: normal | larga | corta | no
    "portatil_perdida": "normal",  # te pueden robar el portátil (en la calle durmiendo o en casa): normal | a_menudo | no
    "cocina_vacia": "come",        # Intro en la cocina de casa sin nada guardado: come | menu (menus_cocina.usar_cocina, PR 255)
    "dinero_sin_decir": "no_dichos",   # si se te va dinero y nadie ha dicho cuánto: no_dichos | todos | no (dinero_movimientos.py)
    "avisos_importantes": "todo",       # lo urgente y lo que espera respuesta: todo (sonido propio y vibración) | sonido | vibracion | no (avisar.py)
    "urgentes_siempre": False,          # lo urgente suena aunque el móvil esté en no molestar
    "avisos_donde": True,               # cuando alguien te pide algo, decir que se contesta en Por contestar (por_contestar.py)
    "oficios_oido": True,          # electricista, cerrajero, veterinario, centralita y locutor (oficios_oido.py)
    "oido_dificultad": "normal",   # lo difíciles que son: facil | normal | dificil
    "oido_reloj": "con_tiempo",    # sus plazos: con_tiempo | mucho | sin_prisa
    "oido_palabras": "tecla",      # decir con palabras lo que suena: tecla (con la H) | siempre
    "oido_consecuencias": "normales",   # los accidentes y los errores graves: no | suaves | normales
    "oido_empresa": True,          # tu propia empresa de un oficio (empresa_oficio.py)
    "turnos_hosteleria": "pasos",  # los turnos de cocinero y de camarero: pasos (jugados enteros) | casos (como antes) (turnos_hosteleria.py)
    "turnos_dificultad": "normal",  # lo difíciles que son: facil | normal | dificil
    "turnos_reloj": "con_tiempo",  # su reloj: con_tiempo | mucho (el doble) | sin_prisa
    "cuenta_negocios": "noche",    # de dónde sale lo que da cada negocio: noche (y avisa si da mucho menos) | menu | no (cuenta_negocio.py)
    "ampliar_negocios": "averias",  # máquinas e instalaciones para tus negocios: averias | sin_averias | no (ampliar_negocios.py)
    "pagar_negocios": "bolsillo",  # comprar y mejorar negocios y los sobornos: bolsillo | banco (cuál se usa primero) | encima (pagar_de.py)
    "pagar_medianoche": "banco",   # lo que se cobra solo a medianoche: banco | bolsillo (cuál primero) | antes (pagar_de.py)
    "gasolinera_coste": True,      # repostar a precio de coste en tu gasolinera (gasolinera_propia.py)
    "taller_perdidos": "a_veces",  # lo que se pierde en tu taller por no tener una máquina: a_veces | siempre | no (encargos_taller.py)
    "taller_niveles": True,        # los clientes de tu taller piden piezas mejores y las pagan (encargos_taller.py)
    "cabina_pintura": "completa",  # la cabina de pintura de tu taller: completa | sencilla | no (cabina_pintura.py)
    "genero_piezas": True,         # pasar género del mostrador de tu taller a piezas y al revés (genero_piezas.py)
    "ataudes_distancia": "plazo",  # encargar ataúdes por teléfono para tu funeraria: plazo | momento | no (ataudes_distancia.py)
    "cocina_pasos": "no",          # cocinar haciendo tú los pasos: no | sencillo | completo (cocina_pasos.py)
    "ventanilla_comida": True,     # pedir comida sin bajarte del coche, en unos pocos sitios (ventanilla_comida.py)
    "movil_categorias": "lista",   # el móvil y el portátil: lista | categorias | categorias_ahora | dos_partes (issue 254, menus_movil.por_categorias)
    "movil_negocios": "ciudad",    # dónde salen tus negocios en el móvil: ciudad | calle (movil_apartados.py)
    "caza_pistas": True,           # cazarrecompensas: los vecinos dan pistas y la zona del GPS se estrecha con el tiempo (1.8.3, recompensas.py)
    "radio_coches": True,          # en un servidor, oír floja la emisora del juego que lleva el vehículo de otro jugador que está cerca
    "reconectar": True,            # en un servidor: si se corta o se reinicia, esperar y volver a entrar solo, con la partida tal cual
    "reconectar_minutos": 10,      # cuánto se le espera como mucho
    "notas_jugadores": "todas",    # en un servidor, oír las notas que dejan otros jugadores: todas, valoradas o nunca (1.8.3, social_red.py)
    "ecos_caidas": True,           # en un servidor, oír el eco de quien ha caído cerca hace poco (1.8.3, social_red.py)
    "encargos_avisos": "mios",     # en un servidor, oír los encargos entre jugadores: todos, mios (solo los tuyos) o nunca (1.8.9, encargos_red.py)
    "radio_pirata": "completa",    # en un servidor, la radio pirata (boletín y sucesos de temporada): completa, corta o nunca (1.8.3)
    "contenido_en_linea": "todo",  # en un servidor, lo de sin conexión que quieres jugar: todo lo que el servidor tenga | basico | a_medida (contenido.py)
    **{"en_linea_" + _c: True for _c in ("vida", "oficios", "negocios", "clientela", "pesca", "delitos", "historias", "azar", "ciudad", "fiestas",
                                          "reglas", "banda", "epocas", "vehiculos", "heridas")},      # con a_medida, cada capacidad (menus_contenido.py)
    "red_nombre": "",              # cómo te ven tus amigos; vacío = el nombre de tu personaje
    "red_puerto": 47810,
    "red_ultima": "",              # última dirección a la que te uniste
    "comp_auto": True,             # buscar componentes nuevos al arrancar: idiomas, voces, packs... (solo avisa)
    "act_auto": True,              # buscar una versión nueva al arrancar (solo avisa)
    "act_fuente": "ambas",         # servidor | github | ambas | personalizada. De serie, el servidor y GitHub: si uno no contesta, el otro (1.8.9)
    "act_url": "",                 # dirección de version.json para la fuente personalizada
}

OPCIONES = {
    "sanidad_cultivos": ["no", "suave", "normal", "exigente"],
    "voz_canal_policia": ["lector", "windows"],
    "voz_canal_gps": ["lector", "windows"],
    "voz_canal_cruces": ["lector", "windows"],
    "voz_canal_avisos": ["lector", "windows"],
    "voz_canal_combate": ["lector", "windows"],
    "avisos_detalle": ["completos", "cortos"],
    "voz_prioridad": ["no", "persecuciones", "conducir"],
    "distancias": ["metros", "pies"],
    "movimiento": ["brujula", "giro"],
    "conduccion": ["asistida", "libre"],
    "piloto_estilo": ["normal", "prisa", "mucha_prisa", "temerario"],
    "piloto_frena": ["todos", "policia", "nadie"],
    "dia_semana": ["ambos", "numero", "nombre"],
    "orden_lugares": ["alfabetico", "cercania"],
    "punteria": ["completa", "manual", "a_mano"],
    "cuatro_lados": ["uno_a_uno", "de_golpe"],
    "exploracion": ["premio", "premio_toque", "contar", "no"],
    "protector_bordes": ["impedir", "avisar", "no"],
    "botin_suena": ["todo", "dinero", "armas", "no"],
    "volante_carril": ["no", "motor", "tono"],
    "copiloto": ["normal", "poco", "mucho", "no"],
    "asiento_en_linea": ["preguntar", "primero", "delante", "detras"],
    "avisos_amenaza": ["todo", "todo_voz", "golpes", "no"],
    "caos_reacciones": ["variadas", "huyen", "valientes"],
    "caos_consecuencias": ["normal", "suave", "dura"],
    "dificultad": ["facil", "normal", "dificil"],
    "direcciones": ["cardinal", "reloj", "relativa"],
    "radar_filtro": ["todo", "lugares", "vehiculos", "personas", "objetos", "marcadores"],
    "fijado_estado": ["normal", "poco", "nada"],
    "agenda_avisos": ["normal", "pronto", "solo_tuyos", "nada"],
    "vista_letra": ["normal", "grande", "muy_grande", "enorme"],
    "vista_colores": ["clasico", "amarillo_negro", "blanco_azul", "negro_blanco", "blanco_negro"],
    "vista_ventana": ["normal", "grande", "completa"],
    "atraccion": ["todos", "mujeres", "hombres"],
    "mi_genero": ["x", "h", "m"],
    "charla_peatones": ["nada", "pocas", "algunas", "muchas"],
    "reconquista": ["apagado", "tranquilo", "normal", "duro"],
    "consecuencias": ["apagado", "suave", "normal", "exigente"],
    "horarios": ["apagado", "gente", "todo"],
    "escolta_misiones": ["no", "moderado", "fuerte"],
    "act_fuente": ["servidor", "github", "ambas", "personalizada"],
    "act_musica_radio": ["nueva", "mias"],
    "act_al_reabrir": ["delante", "avisar"],
    "act_descarga": ["cambios", "completa"],
    "motor_sonido": ["clasico", "envolvente"],
    "sonido_marchas": ["marchas", "sin_golpe", "continuo"],
    "aguante_correr": ["normal", "poco", "mucho", "sin"],
    "sucesos_volante": ["despacio", "piloto", "no"],
    "respiracion_volumen": ["normal", "baja", "alta", "apagada"],
    "respiracion_frecuencia": ["normal", "lenta", "rapida"],
    "caidas_moto": ["normal", "leve", "realista", "sin"],
    "choques": ["normal", "realista", "suave"],
    "clasif_permiso": ["preguntar", "nombre", "anonimo", "no"],
    "alcaldia_red_noticias": ["todas", "importantes", "no"],
    "opciones_partida": ["avisar", "recuperar", "no"],
    "aliados_policia": ["defensa", "nunca", "siempre"],
    "policia_tope": ["expulsion", "suspension", "curso"],
    "policia_suspension_dias": [1, 2, 3, 5, 7, 14],
    "policia_caducan": ["nunca", "lento", "normal", "rapido"],
    "policia_rigor": ["normal", "estricto", "tolerante"],
    "policia_traslado": ["unidad", "tu"],
    "policia_calabozo": ["entero", "corto", "no"],
    "policia_fugas": ["normal", "pocas", "muchas", "no"],
    "policia_turno_dentro": ["no", "corto", "normal", "largo"],
    "policia_decisiones": ["cuentan", "suave", "no"],
    "policia_companero": ["no", "al_azar", "companero", "companera"],
    "policia_companero_ayuda": ["ayuda", "defiende", "no"],
    "policia_arma_servicio": ["reserva", "cargador", "no"],
    "policia_pruebas": ["pruebas", "armas", "no"],
    "policia_denuncias": ["pocas", "normal", "muchas"],
    "policia_academia": ["directo", "corta", "normal", "larga"],
    "policia_aviso_plazo": ["no", "largo", "normal", "corto"],
    "fijar_filtro": ["todos", "bandas", "policia", "peatones"],
    "cielo_ambiente": ["no", "pocos", "normal", "muchos"],
    "cielo_avisos": ["primera", "siempre", "no"],
    "nombres_peatones": ["no", "pocos", "mitad", "todos"],
    "fuego_extiende": ["no", "poco", "normal", "mucho"],
    "temblores": ["no", "leves", "normales", "fuertes"],
    "conocidos_calle": ["no", "pocas", "normal", "muchas"],
    "policia_dureza": ["suave", "normal", "dura", "implacable"],
    "policia_sobornos": ["normal", "pocos", "muchos", "nunca"],
    "policia_represalias": ["normal", "pocas", "muchas", "nunca"],
    "robo_vehiculos": ["moderado", "bajo", "alto", "no"],
    "robo_vehiculos_recuperar": ["mixto", "pacifico", "duro"],
    "policia_golpes": ["detener", "como_antes"],
    "redadas_agencia": ["normal", "frecuentes", "nunca"],
    "calle_ausencia": ["acecho", "retirar", "no"],
    "rodear_a_pie": ["rodear", "parar"],
    "rodear_parados": ["siempre", "piloto", "no"],
    "cruzar_aviso": ["avisar", "parar", "no"],
    "gps_tras_desvio": ["seguir", "pausa", "esperar"],
    "viaje_gps": ["preguntar", "carretera", "transporte", "como_antes"],
    "aparcar_acera": ["maniobra", "momento", "no"],
    "golpes_condenas": ["normales", "blandas", "duras"],
    "vehiculos_aspecto": ["aparte", "siempre", "no"],
    "golpes_alarma": ["como_ahora", "margen", "sin_margen"],
    "localidades_ocultas": ["mod", "vista"],
    "conexiones_mods": ["mod", "todas"],
    "golpes_botin": ["como_ahora", "alto", "muy_alto"],
    "disfraz_policia": ["normal", "suave", "atentos", "no"],
    "placa_policia": ["normal", "creible", "dudosa", "no"],
    "placa_busqueda": ["normal", "suave", "dura"],
    "golpes_negociador": ["a_veces", "siempre", "pocas", "nunca"],
    "epoca_equipo": ["todo", "armas", "epoca"],
    "epoca_reacciones": ["a_veces", "a_menudo", "no"],
    "epoca_guia": ["primera", "siempre", "no"],
    "epoca_misiones": ["epoca", "todas"],
    "epoca_presente": ["pausa", "sigue"],
    "aparatos_reparto": ["los_dos", "recomendado"],
    "dinero_sin_decir": ["no_dichos", "todos", "no"],
    "avisos_importantes": ["todo", "sonido", "vibracion", "no"],
    "perfil_juego": ["gusto", "accion", "completa"],
    "movil_categorias": ["lista", "categorias", "categorias_ahora", "dos_partes"],
    "movil_negocios": ["ciudad", "calle"],
    "cocina_vacia": ["come", "menu"],
    "oido_dificultad": ["facil", "normal", "dificil"],
    "oido_reloj": ["con_tiempo", "mucho", "sin_prisa"],
    "oido_palabras": ["tecla", "siempre"],
    "oido_consecuencias": ["no", "suaves", "normales"],
    "turnos_hosteleria": ["pasos", "casos"],
    "turnos_dificultad": ["facil", "normal", "dificil"],
    "turnos_reloj": ["con_tiempo", "mucho", "sin_prisa"],
    "cocina_pasos": ["no", "sencillo", "completo"],
    "cuenta_negocios": ["noche", "menu", "no"],
    "ampliar_negocios": ["averias", "sin_averias", "no"],
    "pagar_negocios": ["bolsillo", "banco", "encima"],
    "pagar_medianoche": ["banco", "bolsillo", "antes"],
    "taller_perdidos": ["a_veces", "siempre", "no"],
    "cabina_pintura": ["completa", "sencilla", "no"],
    "ataudes_distancia": ["plazo", "momento", "no"],
    "limpiar_casa": ["no", "suave", "realista"],
    "patio_casa": ["no", "facil", "normal"],
    "venta_patio": ["no", "sin_encargos", "normal"],
    "patio_cria": ["no", "facil", "normal"],
    "patio_gallo": ["no", "sin_quejas", "normal"],
    "establo_casa": ["no", "facil", "normal"],
    "establo_ciudad": ["no", "facil", "normal"],
    "limpieza_convive": ["no", "normal", "mucho"],
    "locales_bandas": ["como_ahora", "plazo", "no"],
    "recuperar_locales": ["normal", "facil", "dificil", "no"],
    "grupo_tamano": ["pequeno", "normal", "grande"],
    "grupo_crecer": ["trabajos", "directo"],
    "grupo_reparto": ["papeles", "iguales", "generoso", "tacano"],
    "grupo_lealtad": ["trabajos", "fija", "enfria"],
    "grupo_traslados": ["avisan", "callados", "no"],
    "grupo_sin_barrios": ["disuelve", "grupo"],
    "persecucion_agua": ["no", "suave", "normal"],
    "asaltos_locales": ["nunca", "pocos", "normales", "muchos"],
    "mascaras": ["no", "facil", "normal"],
    "mascaras_gente": ["normal", "callada", "no"],
    "mascaras_agente": ["pide", "busca"],
    "captura_bandas": ["no", "rara", "normal", "a_menudo"],
    "captura_trato": ["suave", "normal", "duro"],
    "animales_sueltos": ["espaciado", "solo_cerca", "seguido"],
    "devolver_perdido": ["en_persona", "al_momento"],
    "anuncio_radio": ["no", "normal", "fuerte"],
    "puerta_sucio": ["no", "suave", "realista"],
    "cesta_ropa": ["flechas", "siempre", "no"],
    "portatil_bateria": ["normal", "larga", "corta", "no"],
    "pareja_se_entera": ["realista", "al_momento", "dificil"],
    "celos_pareja": ["normales", "solo_ligue", "nunca"],
    "casa_rural": ["normal", "tranquila", "no"],
    "despensa_campo": ["todo", "casa", "no"],
    "campo_conflictos": ["normal", "pocos", "no"],
    "merma_campo": ["normal", "poca", "no"],
    "desastres_campo": ["normal", "pocos", "muchos", "no"],
    "apicultura": ["normal", "tranquila", "no"],
    "riesgos_campo": ["normal", "pocos", "no"],
    "campo_crimen": ["normal", "suave", "realista", "no"],
    "embarazo_imprevisto": ["normal", "poco", "mucho", "no"],
    "tope_ingresos": ["normal", "alto", "muy_alto", "sin_tope"],
    "noche_casa_pareja": ["nunca", "riesgo"],
    "cafeina": ["normal", "suave", "fuerte", "apagado"],
    "estadio_vuvuzela": ["normal", "tolerante", "estricta", "no"],
    "estadio_tambor": ["suave", "normal", "exigente", "solo", "no"],
    "estadio_lesiones": ["no", "pocas", "normales", "muchas"],
    "estadio_lluvia": ["no", "paradas", "todo"],
    "estadio_broncas": ["normales", "leves", "duras", "no"],
    "venta_casas": ["normal", "barata", "cara", "no"],
    "inquilinos_trato": ["normal", "tranquilo", "animado", "apagado"],
    "mando_nombres": ["auto", "xbox", "ps", "nintendo", "posicion"],
    "portatil_perdida": ["normal", "a_menudo", "no"],
    "mision_fallida_margen": ["no", "corto", "normal", "largo"],
    "mision_al_entrar": ["preguntar", "directa", "marcada"],
    "nochevieja_plaza": ["completa", "corta", "no"],
    "voces_subtitulos": ["no", "otro_idioma", "siempre"],
    "entrada_compatible": ["auto", "si", "no"],
    "musica_igualar": ["no", "suave", "normal", "fuerte"],
    "pack_ext_pitido": ["normal", "solo_muy_cerca", "a_menudo", "no"],
    "busqueda_laboratorio": ["relacionan", "nunca", "siempre"],
    "barrios_otras_vidas": ["respetar", "rivales"],
    "familia_ritmo": ["normal", "rapido", "lento"],
    "familia_tiempo": ["juntos", "hijos_deprisa"],
    "mudanza_pareja": ["ambos", "tu", "no"],
    "taller_formas": ["todas", "de_dia", "solo_turno"],          # más formas de trabajar de mecánico (1.8.4, issue 89)
    "taller_domicilio": ["normal", "a_menudo", "pocas", "nunca"],
    "taller_chapuzas": ["normal", "a_menudo", "pocas", "nunca"],
    "taller_orden": ["normal", "estricto", "relajado", "no"],
    "taller_desgaste": ["normal", "rapido", "lento", "no"],
    "taller_pista": ["aprendiz", "siempre", "nunca"],
    "mudanza_normas": ["normales", "suaves", "estrictas", "ninguna"],
    "mudanza_gastos": ["mitad", "poco", "nada"],
    "familia_cuidados": ["normal", "poco", "mucho", "nada"],
    "hijos_max": ["datos", "1", "2", "3", "6", "8", "sin"],
    "momentos_hijos": ["todos", "basicos"],
    "ninera_fija": ["normal", "tranquila", "no"],
    "nietos": ["normal", "pocos", "muchos", "no"],
    "nietos_cuidar": ["a_veces", "a_menudo", "no"],
    "abuelos_cuidan": ["normal", "siempre", "no"],
    "herencia_elegir": ["preguntar", "todo"],
    "casa_hijos": ["normal", "adulto", "no"],
    "casa_hijos_enfado": ["normal", "suave", "no"],
    "hijos_noches": ["noches", "aparte"],
    "salidas_hijos": ["normal", "tranquilas", "movidas", "no"],
    "hijos_adultos": ["normal", "tranquila", "agitada", "no"],
    "lecciones_clase": [3, 4, 2],
    "combates_gimnasio": ["deporte", "calle"],
    "citas_vuelven": ["normal", "pronto", "tarde", "nunca"],
    "mascotas_perdidas": ["normal", "a_menudo", "poco", "nunca"],
    "perro_defensa": ["guardianes", "todos", "no"],
    "perro_adiestramiento": ["normal", "rapido", "lento", "sin"],
    "animales_traslado": ["preguntar", "solo"],
    "mascotas_escapan": ["no", "normal", "paciente"],
    "gato_comida": ["racion", "siempre"],
    "gato_trucos": ["normal", "listo", "no"],
    "gato_aranazo": ["normal", "bufa", "no"],
    "perros_max": [3, 1, 6],
    "perros_guardan": ["normal", "fiero", "ladra", "no"],
    "perro_rastreo": ["normal", "fino", "no"],
    "llevar_conocidos": ["amigos", "pareja", "conocidos", "no"],
    "llevar_confianza": ["normal", "baja", "alta"],
    "llevar_espera": ["normal", "mucho", "no"],
    "llevar_charla": ["normal", "poca", "mucha", "no"],
    "agresion_conocidos": ["todo", "sin_muertes", "no"],
    "prestar_coche_plazo": ["normal", "corto", "largo"],
    "prestar_coche_enfado": ["normal", "suave", "fuerte"],
    "prestar_coche_pide": ["normal", "pocas", "a_menudo", "nunca"],
    "prestar_coche_cuales": ["todos", "garaje"],
    "regalo_recuperar": ["normal", "facil", "dificil", "no"],
    "suenos_orgullo": ["normal", "facil", "dificil"],
    "suenos_nuevos": ["normal", "rapido", "lento", "nunca"],
    "suenos_plazo": ["unos_dias", "al_momento", "una_semana"],
    "dormir_calle_riesgo": ["normal", "bajo", "alto"],
    "dormir_calle_donde": ["todo", "calle", "coche"],
    "contactos_carcel_favores": ["normal", "pocas", "a_menudo", "nunca"],
    "notas_jugadores": ["todas", "valoradas", "nunca"],
    "encargos_avisos": ["todos", "mios", "nunca"],
    "radio_pirata": ["completa", "corta", "nunca"],
    "golpe_reconocimiento": ["no", "si"],
    "disfraces": ["normal", "suave", "atentos", "no"],
    "duelos_navaja": ["normal", "facil", "dificil", "no"],
    "fraude_seguro": ["normal", "suave", "realista", "no"],
    "recados_vecinos": ["normal", "a_menudo", "poco", "nunca"],
    "rituales_oficio": ["normal", "a_menudo", "poco", "nunca"],
    "carreras_ilegales": ["normal", "muchas", "pocas", "nunca"],
    "carreras_riesgo": ["normal", "mucha", "poca"],
    "joyeria": ["normal", "generosa", "exigente", "no"],
    "joyeria_seguridad": ["normal", "baja", "alta"],
    "joyeria_investigacion": ["normal", "poca", "mucha", "nunca"],
    "constructor": ["normal", "sencillo", "exigente", "no"],
    "constructor_inspecciones": ["normal", "pocas", "muchas", "nunca"],
    "constructor_tiempo": ["normal", "rapido", "lento"],
    "constructor_descarga": ["normal", "momento", "no"],
    "constructor_precios": ["normales", "baratos", "caros"],
    "voces_interiores": ["clave", "siempre", "no"],
    "estres": ["suave", "fuerte", "no"],
    "ropa_olor": ["suave", "realista", "no"],
    "ropa_sangre": ["explica", "siempre", "nunca"],
    "peinarse": ["suave", "realista", "no"],
    "envejecer": ["despacio", "normal", "no"],
    "muerte_permanente_relevo": ["preguntar", "heredero"],
    "ranuras_partidas": ["10", "20", "30", "50"],
    "guardar_confirmar": ["otra", "siempre", "nunca"],
    "exportar_donde": ["documentos", "juego"],
    "testigos": ["momento", "corren", "no"],
    "rivales": ["normal", "muchos", "pocos", "nunca"],
    "pruebas_crimen": ["grandes", "todo", "no"],
    "rumores_calle": ["normal", "muchos", "pocos", "nunca"],
    "conspiraciones": ["normal", "muchas", "pocas", "nunca"],
    "familia_peligro": ["normal", "a_menudo", "pocas", "nunca"],
    "precios_receptador": ["semana", "fijos"],
    "vigilancia_fondo": ["normal", "fuerte", "suave", "no"],
    "politica_municipal": ["efectos", "noticias", "no"],
    "alcaldia": ["todo", "candidatura", "no"],
    "alcaldia_campana": ["normal", "facil", "dificil"],
    "alcaldia_crisis": ["normal", "a_menudo", "pocas", "nunca"],
    "alcaldia_asuntos": ["normal", "muchos", "pocos"],
    "alcaldia_corrupcion": ["normal", "alto", "bajo"],
    "confesion_misa": ["esperar", "libre"],
    "mesa_dificultad": ["rival", "facil", "normal", "dificil"],
    "torneos": ["normal", "pocos", "muchos", "no"],
    "modo_guardar": ["libre", "casa", "casa_sitios"],
    "narrador_sucesos": ["como_hoy", "tranquilo", "escalada", "loco"],
    "calma_peligro": ["corta", "larga", "no"],
    "tiempo_variado": ["como_hoy", "variado", "muy_variado"],
    "torre_h": ["torre", "claxon"],
    "coche_funebre": ["normal", "exigente", "tranquilo", "no"],
    "sepulturero_noche": ["normal", "tranquila", "no"],
    "acuicultura": ["normal", "tranquila", "no"],
    "conservera": ["normal", "corta", "no"],
    "bosque": ["normal", "sin_incendios", "no"],
    "silvicultura": ["normal", "sin_plagas", "no"],
    "litoral": ["normal", "sin_riesgos", "no"],
    "pesca_detalle": ["como_antes", "corto", "normal", "completo"],
    "mar_abierto": ["no", "tranquilo", "normal", "duro"],
    "mar_abierto_guia": ["no", "normal", "siempre"],
    "piratas": ["no", "suave", "normal", "duro"],
    "maquinaria_campo": ["normal", "tranquila", "no"],
    "emergencias_campo": ["normal", "pocas", "no"],
    "criptas": ["normal", "suave", "no"],
    "sucesos_fases": ["normales", "pocos", "muchos", "no"],
    "sucesos_fases_efecto": ["normal", "suave", "nada"],
    "criptas_salas": ["todas", "corta"],
    "criptas_trampas": ["oido", "dicho", "no"],
    "criptas_restaurar": ["oido", "dicho", "encargo", "no"],
    "criptas_equipo": ["normal", "suave", "no"],
    "ring_calle": ["normal", "suave", "no"],
    "proteccion_consecuencias": ["normales", "suaves", "duras", "ninguna"],
    "encargos_riesgo": ["normal", "bajo", "alto"],
    "prestamo_riesgo": ["normal", "bajo", "alto"],
    "tareas_grupo_orden": ["rango", "nombre", "lealtad", "tarea"],
    "antiguo_dueno_denuncias": ["normal", "pocas", "muchas", "nunca"],
    "encargos_especiales": ["normal", "pocos", "muchos"],
    "avisos_suben": ["normal", "suave", "no"],
    "duracion_dia": ["normal", "corto", "largo", "muy_largo", "a_tu_gusto", "tiempo_real"],
    "ia_servicio": ["auto", "local", "gemini", "otro", "openai", "anthropic"],
    "pack_cambio": ["al_pararse", "al_momento"],
    "ia_local_arranque": ["normal", "siempre", "al_usar"],
    "ambiente_fundido": ["golpe", "suave", "muy_suave"],
    "ambiente_interiores": ["normal", "suave", "fuerte", "antes", "no"],
    "disparos_estereo": ["no", "si", "sin_eco"],
    "sonidos_a_la_vez": ["normal", "reducido", "minimo"],
    "detector_aviso": ["todo", "pitido", "voz", "no"],
    "ventanillas": ["realista", "sencillo", "no"],
    "piloto_huida": ["con_prisa", "siempre", "no"],
    "piloto_avisos": ["todo", "barrios", "nada"],
    "noticias_a_pie": ["movil", "auriculares"],
    "ventanillas_amortiguar": ["no", "poco", "normal", "mucho"],
    "golpes_vehiculo": ["realista", "suave", "antes"],
    "elecciones_votar": ["todo", "votar", "no"],
    "ir_al_bano": ["sin_apuros", "realista", "no"],
    "ritmo_necesidades": ["suave", "muy_suave", "realista"],
    "persona_esquiva": ["dificil", "muy_dificil", "normal", "no"],
    "aspecto_gente": ["detallado", "completo", "breve", "no"],
    "social_por_ciudad": ["localidad", "todas"],
    "joyas_puestas": ["riesgo", "elegancia", "adorno"],
    "arsenal_banda": ["municion", "sin_municion", "no"],
    "arsenal_recarga": ["armero", "callado", "no"],
    "golpes_en_linea": ["preguntar", "aceptar", "no"],
    "taller_armas_modelos": ["modelos", "antes"],
    "ascensos_espera": ["paciencia", "quejas", "se_van"],
    "intereses_banco": ["realistas", "generosos", "no"],
    "plazos_fijos": ["realistas", "generosos", "no"],
    "riesgo_banco": ["raro", "a_veces", "no"],
    "compra_espacio": ["poco", "normal", "mucho", "muchisimo"],
    "semaforos_duracion": ["corta", "normal", "larga"],
    "prestigio_tope": ["sin_tope", "cien"],
    "prestigio_olvido": ["no", "lento", "normal", "rapido"],
    "cronicas_origen": ["causas", "azar"],
    "parte_noche": ["agrupado", "resumen", "uno_a_uno"],
    "sedes_mapa": ["mapa", "antes"],
    "ritmo_experiencia": ["normal", "lento", "rapido"],
    "desgaste_armas": ["suave", "realista", "no"],
    "banda_heridos": ["noqueados", "realista", "no"],
    "banda_recupera": ["no", "dormir", "normal"],
    "tragaperras": ["variadas", "clasica"],
    "bingo": ["marca_solo", "a_mano", "todo_solo", "no"],
    "clientela_negocios": ["viva", "sencilla", "no"],
    "reparto_negocios": ["repartidor", "al_momento"],
    "llamadas_plantilla": ["todas", "urgentes", "no"],
    "clientela_repone": ["pregunta", "solo", "nadie"],
    "cocina_negocios": ["no", "sencillo", "completo"],
    "cocina_avisos": ["todos", "platos", "no"],
    "encargos_comida": ["normal", "pocos", "no"],
    "clientela_escala": ["realista", "antes"],
    "paciencia_clientes": ["normal", "poca", "mucha", "sin_prisa"],
    "infiltrado_comisaria": ["normal", "desconfiada", "confiada", "no"],
    "abogado_banda": ["normal", "exigente", "no"],
    "tratos_casino": ["normal", "traicionero", "no"],
    "ninera": ["suave", "normal", "no"],
    "cursos_escolares": ["normal", "suave", "exigente", "no"],
    "examenes_hijos": ["repaso", "jugar", "solos"],
    "cursos_propios": ["clases", "ano", "no"],
    "viajes_familia": ["normal", "tranquilos", "movidos", "no"],
    "vacaciones_trabajo": ["normal", "generosas", "estrictas", "no"],
    "instituto": ["normal", "suave", "no"],
    "permiso_salir": ["normal", "rebeldes", "tranquilos", "no"],
    "bolsa_ritmo": ["normal", "tranquila", "loca"],
    "mercado_precios": ["consulta", "vivo", "no"],
    "autoguardado_minutos": ["no", "10", "20", "30"],
    "llaves_puerta": ["si", "negocios", "no"],
    "confirmar_robo": ["preguntar", "no"],
    "asaltos_sede": ["raros", "normales", "frecuentes", "no"],
    "sedes_barrio": ["elegir", "trasladar", "auto"],
    "coaliciones_bandas": ["normales", "raras", "frecuentes", "no"],
    "banda_ajena": ["invitaciones", "presentarte", "no"],
    "banda_ajena_ritmo": ["normal", "suave", "exigente"],
    "banda_tope": ["sedes", "fijo", "sin"],
    "banda_negocios": ["cuenta", "caja", "no"],
    "llamadas_banda": ["todas", "pocas", "no"],
    "enfermedades": ["normales", "suaves", "no"],
    "llamadas_desconocidos": ["si", "pocas", "no"],
    "movil_bateria": ["avisa", "apaga", "no"],
    "carnes": ["realista", "desde_cero", "no"],
    "metas_vida": ["semana", "estacion", "no"],
    "desarmar": ["normal", "facil", "dificil", "no"],
    "noquear": ["agresores", "todos", "no"],
    "noqueo_duracion": ["normal", "corto", "largo"],
    "hemorragia": ["normal", "suave", "no"],
    "proteccion_modo": ["piezas", "sencilla"],
    "proteccion_reparar": ["desgaste", "sin_desgaste", "no"],
    "proteccion_peso": ["normal", "suave", "no"],
    "proteccion_vista": ["normal", "suave", "realista", "no"],
    "enemigos_casco": ["algunos", "muchos", "no"],
    "cuadro_windows": ["f2", "siempre", "no"],
    "contrato_boda": ["azar", "siempre", "no"],
    "atracos_noche": ["no", "a_veces", "a_menudo"],
    "atascos_salida": ["normal", "rapido", "paciente", "no"],
    "margen_x": ["amplio", "normal", "estricto"],
    "carretera_conducir": ["preguntar", "siempre", "viaje", "nunca"],
    "carretera_largo": ["normal", "larga", "muy_larga"],
    "carretera_trafico": ["normal", "poco", "mucho", "sin"],
    "carretera_vida": ["normal", "poca", "mucha", "no"],
    "carretera_esperas": ["realista", "suave", "no"],
    "carretera_tiempo": ["completo", "oir", "no"],
    "carretera_frente": ["normal", "poco", "mucho", "no"],
    "tren_sucesos": ["normal", "pocos", "muchos", "no"],
    "trailer_peso": ["realista", "suave", "no"],
    "retenes": ["normal", "blandos", "duros", "sin"],
    "contenido_en_linea": ["todo", "basico", "a_medida"],
    "suenos_noche": ["normal", "pocas", "muchas", "cada_noche", "no"],      # los sueños al dormir (suenos_noche.py)
    "suenos_modo": ["jugar", "solo", "preguntar"],
    "suenos_pesadillas": ["normal", "pocas", "muchas", "no"],
    "suenos_cortes": ["normal", "pocos", "muchos", "no"],
    "suenos_huella": ["nada", "animo"],
    "suenos_eroticos": ["a_veces", "a_menudo", "no"],
    "drogas_voluntad": ["suave", "completa", "no"],      # las sustancias que quitan la voluntad (voluntad.py)
    "marli_protecciones": ["normal", "suaves", "no"],      # las protecciones de Marli (marli.py)
    "marli_reloj": ["agenda", "siempre", "no"],            # el reloj en la historia de Marli (marli_historia.py)
    "plantilla_oficina": ["normal", "suave", "dura", "no"],      # la gente de la Oficina de Empleo (plantilla_oficina.py)
    "licitaciones": ["normal", "limpias", "duras", "no"],        # los concursos de tu empresa (licitaciones.py)
    "charla_antecedentes": ["servicio", "elegir", "recompensa"],
    "charla_pasajeros": ["normal", "pocas", "muchas", "no"],     # lo que se oye trabajando (charla_pasajeros.py)
    "rescates_graves": ["normal", "facil", "dificil", "no"],      # los rescates graves (emergencias.py)
    "juicios_orales": ["normal", "facil", "dificil", "no"],       # los juicios orales (juicios_orales.py)
    "informante_prensa": ["si", "represalias", "no"],             # el informante del periódico (informante.py)
    "periodismo": ["si", "sin_riesgos", "no"],                    # trabajar de periodista (periodismo.py)
    "furgon_blindado": ["si", "facil", "no"],                     # el furgón blindado robado (furgon_blindado.py)
    "estilos_intensidad": ["normales", "suaves", "marcados"],      # los estilos de juego (estilos.py)
    "adicciones_pareja": ["si", "sin_sustancias", "no"],          # las adicciones en tu vida social (adicciones_pareja.py)
    "pareja_complice": ["si", "sin_denuncias", "no"],             # el lado malo con tu pareja (pareja_complice.py)
    "pareja_altibajos": ["normales", "suaves", "no"],             # los altibajos de tu pareja (pareja_altibajos.py)
    "pareja_infiel": ["rara_vez", "a_veces", "no"],               # que tu pareja te sea infiel (pareja_altibajos.py)
    "pareja_banda": ["si", "sin_enfados", "no"],                  # tu pareja en tu banda (pareja_banda.py)
    "fin_cita": ["elegir", "avisar", "no"],                       # al acabar una cita (fin_cita.py)
    "vida_en_casa": ["normal", "poca", "mucha", "no"],            # la vida en casa con tus hijos (vida_en_casa.py)
    "pareja_dia": ["normal", "pocos", "muchos", "no"],            # los mensajes de tu pareja según el día (pareja_dia.py)
    "pareja_charla": ["completa", "sencilla", "no"],              # hablar de lo vuestro en el menú de la banda (pareja_dia.py)
    "armas_casa": ["segun_arma", "suave", "estricta", "no"],      # entrar armado en casa (armas_en_casa.py)
    "cocinar_comer": ["preguntar", "comer", "guardar"],           # el plato que cocinas (cocina_raciones.py)
    "embarazo_mimos": ["si", "sin_prisa", "no"],                  # antojos y cuidados del embarazo (vida_en_casa.py)
    "pareja_invita": ["a_veces", "a_menudo", "no"],               # tu pareja te invita a salir (vida_en_casa.py)
    "carcel_fuera": ["suave", "congelada", "dura"],               # lo tuyo mientras estás en la cárcel (prision_fuera.py)
    "pareja_oficio": ["normal", "suave", "no"],                   # tu pareja y tu oficio arriesgado (pareja_banda.py)
    "naturaleza_sonidos": ["normales", "pocos", "muchos", "no"],   # los sonidos sueltos de la naturaleza (naturaleza.py)
    "naturaleza_avistamientos": ["normales", "faciles", "dificiles"],      # los animales que se dejan ver (naturaleza.py)
    "caza_embestidas": ["normales", "suaves", "no"],      # las piezas que se te echan encima (caza_mayor.py)
    "caza_furtiva": ["todo", "piezas", "no"],             # el mercado negro de la caza furtiva (caza_furtiva.py)
    "opciones_marcas": ["nuevas", "cambiadas", "todas", "no"],      # lo que dice cada opción al final (opciones_serie.py)
    "sucesos_campo": ["normales", "pocos", "muchos", "nunca"],      # los sucesos del campo (sucesos_entorno.py)
    "sucesos_mar": ["normales", "pocos", "muchos", "nunca"],        # los sucesos del mar (sucesos_entorno.py)
}

# Lo que no es una preferencia: no sale en «Lo que has cambiado» ni entre las opciones nuevas, ni se exporta ni se importa.
PRIVADAS = ("idioma", "servidores", "red_nombre", "red_ultima", "red_puerto", "act_url", "ia_url_otro", "ia_modelo_otro", "ia_servicio",
            "tutorial_visto", "asistente_visto", "fallo_avisado", "comp_sin_interes", "emisora", "radar_filtro", "salida_sonido", "salida_extra",
            "aprender_pack", "entrada_compatible_puesta", "opciones_nuevas", "opciones_version", "act_fuente_revisada", "perfil_previo")
# Opciones que al ponerse hacen algo más que guardar su valor: {clave: función(cfg, valor)}. Se apunta el módulo de cada una.
AL_CAMBIAR = {}


class Config:
    def __init__(self, archivo=None):
        self.archivo = archivo or rutas.archivo_config("config")
        self.v = {k: (dict(v) if isinstance(v, dict) else v) for k, v in POR_DEFECTO.items()}
        self.aviso = None                                 # lo que hay que decir al jugador al arrancar (un archivo dañado)
        self.generales = None                             # con opciones propias de cada partida, las de juego generales (opciones_propias.py)
        self.cargar()

    def cargar(self):
        from . import cifrado
        origen = self.archivo
        if not os.path.exists(origen):                # opciones guardadas con la otra forma (antes o después de compilar)
            base = os.path.splitext(origen)[0]
            origen = next((base + e for e in (".json", rutas.EXT_CONFIG) if os.path.exists(base + e)), origen)
        if not os.path.exists(origen):
            self.v["opciones_version"] = VERSION      # la primera vez: las opciones de serie, y ninguna es nueva
            self.v["act_fuente_revisada"] = True
            return
        try:
            datos = cifrado.leer_json(origen)
            if not isinstance(datos, dict):                   # editado a mano y no es un objeto: como si no hubiera (1.8.3)
                raise ValueError("config no es un objeto")
            for k, val in datos.items():
                if k in POR_DEFECTO and isinstance(val, type(POR_DEFECTO[k])):
                    self.v[k] = val
                elif k in POR_DEFECTO and isinstance(POR_DEFECTO[k], float) and isinstance(val, (int, float)):
                    self.v[k] = float(val)
            for k, ops in OPCIONES.items():
                if self.v[k] not in ops:
                    self.v[k] = POR_DEFECTO[k]
            self._revisar_fuente()
            self._apuntar_nuevas(datos)
        except (OSError, ValueError, zlib.error) as e:
            self._apartar_danado(origen, e)

    def _revisar_fuente(self):
        """Hasta la 1.8.8 las actualizaciones se buscaban de serie solo en el servidor, y el archivo guarda siempre todas las
        opciones: sin esto, quien ya jugaba se quedaría para siempre sin GitHub cuando el servidor no contesta. Se pasa una
        sola vez de «servidor» a «ambas»; GitHub y la dirección personalizada, que hay que elegirlas a mano, no se tocan, y
        quien vuelva a elegir «servidor» lo conserva. La firma se comprueba igual venga de donde venga."""
        if not self.v["act_fuente_revisada"]:
            self.v["act_fuente_revisada"] = True
            if self.v["act_fuente"] == "servidor":
                self.v["act_fuente"] = "ambas"

    def _apuntar_nuevas(self, datos):
        """Las opciones que no estaban en el archivo son las que ha traído esta versión: el archivo se guarda siempre con
        todas las que conocía la versión que lo escribió. Al cambiar de versión se apuntan esas; en la misma versión se
        conservan las apuntadas (Opciones, Opciones nuevas de esta versión; opciones_serie.py)."""
        faltan = [k for k in POR_DEFECTO if k not in datos and k not in PRIVADAS]
        if self.v["opciones_version"] != VERSION:
            self.v["opciones_nuevas"] = faltan
            self.v["opciones_version"] = VERSION
        else:
            self.v["opciones_nuevas"] = list(self.v["opciones_nuevas"]) + [k for k in faltan if k not in self.v["opciones_nuevas"]]

    def _apartar_danado(self, origen, e):
        """El archivo de opciones existe pero no se puede leer: antes de que el guardado al salir lo pise con las opciones
        de serie, se copia aparte como config.bad, se registra y se avisa al jugador al arrancar (issue 119, B3)."""
        from . import registro
        from .i18n import tr
        malo = os.path.splitext(origen)[0] + ".bad"
        try:
            shutil.copy2(origen, malo)
            apartado = True
        except OSError:
            apartado = False
            registro.excepcion("opciones", "No se pudo apartar el archivo de opciones dañado")
        registro.error("opciones", "El archivo de opciones no se puede leer: se usan las de serie", error=type(e).__name__, apartado=apartado)
        self.aviso = (tr("Aviso: el archivo de tus opciones está dañado y no se ha podido leer. Esta vez se usan las opciones de serie. "
                         "El archivo dañado se ha guardado aparte, en la carpeta data, con el nombre {nombre}.").format(nombre=os.path.basename(malo))
                      if apartado else
                      tr("Aviso: el archivo de tus opciones está dañado y no se ha podido leer. Esta vez se usan las opciones de serie."))

    def guardar(self):
        try:
            from . import cifrado
            v = dict(self.v)
            v.update(getattr(self, "temporales", {}))            # lo que se ha cambiado solo para esta sesión no se guarda
            v.update(getattr(self, "generales", None) or {})     # jugando con opciones propias, al archivo van las generales (opciones_propias.py)
            cifrado.escribir_json(self.archivo, v, sangria=2)          # protegido en el juego compilado
            return True
        except OSError:
            from . import registro
            registro.excepcion("opciones", "No se pudieron guardar las opciones")
            return False

    # Lo que es tuyo y no una preferencia: no se toca al restablecer las opciones de serie.
    CONSERVAR = ("idioma", "servidores", "red_nombre", "red_ultima", "act_url", "ia_url_otro", "ia_modelo_otro", "ia_servicio", "tutorial_visto",
                "asistente_visto", "fallo_avisado", "entrada_compatible_puesta", "opciones_nuevas", "opciones_version", "act_fuente_revisada")

    def restablecer(self):
        """Todas las opciones como vienen de serie, menos lo de CONSERVAR."""
        guardado = {k: self.v[k] for k in self.CONSERVAR if k in self.v}
        self.v = {k: (dict(v) if isinstance(v, dict) else list(v) if isinstance(v, list) else v) for k, v in POR_DEFECTO.items()}
        self.v.update(guardado)
        self.generales = None                     # las de juego de la partida que juegas, también de serie (opciones_propias.py)

    def __getitem__(self, k):
        return self.v[k]

    def __setitem__(self, k, val):
        if k in AL_CAMBIAR:
            AL_CAMBIAR[k](self, val)
        else:
            self.v[k] = val
