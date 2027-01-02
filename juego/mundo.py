"""La ciudad: calles, manzanas, barrios, lugares, rutas y carga de datos.

Coordenadas en metros: x crece hacia el este, y hacia el norte. Las avenidas
van de sur a norte y las calles de oeste a este, separadas B metros.
Los rumbos son grados en sentido horario desde el norte.
"""
from .i18n import tr
import heapq
import json
import math
import os
import random

from . import ambito, campos_mods, categorias_lugar, choques_mods, conexiones_localidades, ficha_mod, formato, policia_mapa, registro, reparto, rutas, salida_agua, tipos_lugar, venta_lugares

B = 90.0          # separación entre vías
CALZADA = 6.0     # media anchura de la calzada
ACERA = 9.0       # distancia del eje de la vía al final de la acera
CARRIL = 3.0
APARCA = 6.7       # distancia del eje a la que se aparca (pegado al bordillo, fuera del carril)
DIRS = [(0, 1), (1, 0), (0, -1), (-1, 0)]       # norte, este, sur, oeste
NOMBRE_DIR = [tr("norte"), tr("este"), tr("sur"), tr("oeste")]                     # solo se dicen
CARDINAL8 = [tr("norte"), tr("noreste"), tr("este"), tr("sureste"), tr("sur"), tr("suroeste"), tr("oeste"), tr("noroeste")]
SUPERFICIE_TXT = {"via": tr("vías del tranvía"), "via_tren": tr("vías del tren"), "calzada": tr("calzada"), "acera": tr("acera"), "hierba": tr("césped"), "arena": tr("arena"),
                  "plaza": tr("plaza"), "muelle": tr("muelle"), "pared": tr("pared"), "fuera": tr("límite de la ciudad")}


def norm180(a):
    return (a + 180.0) % 360.0 - 180.0


def rumbo_a(dx, dy):
    return math.degrees(math.atan2(dx, dy)) % 360.0


def cardinal(grados):
    return CARDINAL8[int(((grados % 360) + 22.5) // 45) % 8]


def dir_de_rumbo(grados):
    return int(((grados % 360) + 45) // 90) % 4


def texto_relativo(rel):
    """Describe un ángulo relativo (-180..180) en palabras."""
    a = abs(rel)
    lado = tr("derecha") if rel > 0 else tr("izquierda")
    if a <= 22:
        return tr("delante")
    if a <= 67:
        return tr("delante a la ") + lado
    if a <= 112:
        return tr("a la ") + lado
    if a <= 157:
        return tr("detrás a la ") + lado
    return tr("detrás")


def texto_reloj(rel):
    h = int(round((rel % 360) / 30.0)) % 12
    return tr("a las ") + ("12" if h == 0 else str(h))


def metros(d):
    d = int(round(d))
    return _metry_pl(d) if _pl() else (tr("1 metro") if d == 1 else tr('{d} metros').format(d=(d)))


def _leer_json(ruta_archivo):
    """Lee un archivo de datos. En el código fuente es nombre.json; en el juego compilado, nombre.pbd, protegido."""
    from . import cifrado
    if not os.path.exists(ruta_archivo) and ruta_archivo.lower().endswith(".json"):
        protegido = ruta_archivo[:-5] + rutas.EXT_DATOS
        if os.path.exists(protegido):
            ruta_archivo = protegido
    return cifrado.leer_json(ruta_archivo)


def _es_dato(nombre):
    return nombre.lower().endswith((".json", rutas.EXT_DATOS))


SECCIONES_VIDA = ("recogida_pareja", "sucesos", "ajuste_sucesos_entorno", "ajuste_sucesos_volante", "entornos_suceso", "prendas", "complementos", "protecciones", "proteccion_piezas", "jornadas", "combates", "combustible", "muebles", "mejoras", "realismo", "ambiente", "tarifas", "vehiculos_propios", "calle", "guerra_barrios",
                  "carta_domicilio", "cartas", "domicilio", "atracos", "pactos", "reconquista", "contratos", "reacciones", "planes_pareja", "convivencia", "alquiler", "desguace", "mochila", "objetos_valor", "encuentros", "horarios_locales", "calzado", "vestuario", "bolsa", "bolsa_empresas", "necesidades", "capo", "policia_oficio", "policia_equipo", "policia_academia", "policia_dureza", "avisos_policia", "policia_persecucion", "cazarrecompensas", "buscados",
                  "pasillos", "productos", "tipos_tienda", "tipos_lugar", "recetas", "cocina", "escolta_misiones", "persecuciones", "golpes", "papeles_golpe", "vuelo", "aeronaves", "mapa_aire", "torre",
                  "vida_honrada", "titulos", "empleos_fijos", "mejoras_negocio", "incidencias_trabajo", "buenas_acciones",
                  "exportacion", "encargos_exportacion", "contrabando", "rutas_contrabando", "taller_armas", "pedidos_armas", "discoteca", "discoteca_opciones",
                  # más para los vehículos (issue 58, 1.8.0): tuneo, saltos, paracaídas, escuelas y buceo
                  "tuneo", "claxones", "saltos", "rampas", "paracaidas", "paracaidas_saltos", "dianas", "escuelas", "retos", "buceo", "pecios",
                  # trabajar detrás del mostrador y los locales tuyos (issue 55, 1.8.0)
                  "dependiente", "clientes_tienda", "mostradores", "locales_propios", "tomar_locales", "concesionario_propio", "compradores_coches",
                  # el gas pimienta y el suceso de noche en que alguien te sigue (1.8.1, defensa.py)
                  "defensa",
                  # los grupos de la lista de lugares (categorias_lugar.py, issues 188 y 189)
                  "categorias_lugar")
# El tiempo libre (1.8.0, ocio.json): billar, dardos, bolos, golf, tenis, pulsos, póquer, caballos, caza y carreras deportivas.
# Cómo suena el mundo (acustica.json, acustica.py): los ajustes, los grupos de la mezcla, el eco de cada sitio y las suelas
SECCIONES_ACUSTICA = ("ajustes_acustica", "grupos_sonido", "ecos_lugares", "suelas_sonido", "ajuste_ambientes_interior", "ambientes_interior", "tren_calle")
# El agua limpia (limpieza.json, limpieza.py, issue 67): los números y las frases, las zonas de agua y la basura que se recoge
SECCIONES_LIMPIEZA = ("limpieza", "aguas_limpieza", "basuras")
# Los vehículos en la calle (vehiculos_calle.json, vehiculos_calle.py, 1.8.1): los números y las frases de los atropellos, los
# coches parados, los bomberos, la manguera y la grúa; las clases de masa de los vehículos y las lesiones
SECCIONES_VEHICULOS_CALLE = ("vehiculos_calle", "masas_vehiculo", "lesiones")
# La vida en las iglesias (iglesias.json, iglesias.py, 1.8.1): los números y las frases, las iglesias con su sacerdote, los
# sermones, lo que se puede confesar, las penitencias y la congregación que sirve de tapadera
SECCIONES_IGLESIAS = ("vida_iglesia", "iglesias", "sermones", "pecados", "penitencias", "congregaciones")
# El estadio, la universidad y la biblioteca (estadio_universidad.json, estadio.py, universidad.py y biblioteca.py, 1.8.1): los
# números y las frases de cada uno, las ligas del Atlético Bravo, las carreras y los libros
SECCIONES_ESTADIO = ("vida_estadio", "grada_estadio", "tambor_grada", "partido_parado", "ligas", "vida_universidad", "carreras_universidad", "vida_biblioteca", "libros_biblioteca")
# Los trabajos de los que el mundo ya habla (trabajos_mundo.json, trabajos_mundo.py, issue 68): los números y las frases, las
# minas, las cooperativas del campo, sus faenas, lo que se siembra en la parcela y las líneas del ferry
SECCIONES_TRABAJOS_MUNDO = ("trabajos_mundo", "minas", "campos", "faenas_campo", "cultivos", "lineas_ferry",
                            "agronomia", "sanidad_cultivos", "huerto", "hortalizas", "frutales", "agroindustria", "recetas_obrador",
                            "registro_productos", "certificacion_campo", "agua_campo",
                            "despensa_campo", "cesta_granja")
# Los museos y el cementerio (museos.json, museos.py, 1.8.1): los números y las frases, los museos con sus salas y sus piezas, los grupos de
# visitantes, las exposiciones, lo que el museo compra, los recuerdos del padre y los cementerios
SECCIONES_MUSEOS = ("vida_museos", "cementerio", "museos", "salas_museo", "piezas_museo", "grupos_museo", "exposiciones_museo", "hallazgos_museo",
                    "recuerdos_padre", "cementerios", "criptas", "sitios_cripta", "salas_cripta", "trampas_cripta", "criptas_museo", "materiales_cripta", "colecciones_cripta")
# El juicio y la cárcel (justicia.json, justicia.py, 1.8.1): los números y las frases, los cargos, los abogados, los jueces, los
# juzgados, los presos de Monteferro, sus bandas, los planes de fuga y las familias que van de visita
SECCIONES_JUSTICIA = ("justicia", "cargos_justicia", "abogados", "jueces", "juzgados", "presos", "bandas_carcel", "planes_fuga", "familias_carcel")
# El oficio de mecánico y tu taller (talleres.json, talleres.py, issue 72): los números y las frases, los talleres del mapa, las
# averías y los trabajos, las herramientas, las piezas, los clientes, las máquinas y las tareas de entre coches
SECCIONES_TALLERES = ("talleres", "talleres_mapa", "averias_taller", "herramientas_taller", "piezas_taller", "clientes_taller", "maquinas_taller", "tareas_taller",
                      "talleres_en_linea",
                      # y desde la 1.8.4 (issue 89, mecanico_mas.py): medio turno, noche, horas extra, trabajos sueltos, a domicilio, chapuzas y tu caja
                      "mecanico_mas", "llamadas_mecanico", "chapuzas_mecanico", "caja_mecanico")
# Información táctica y mercado negro (tactica.json, tactica.py, 1.8.1): los números y las frases, lo que se ve dentro de los coches
# aparcados, las mercancías y los contactos de los encargos de suministro y lo que se paga en cada barrio
SECCIONES_TACTICA = ("tactica", "a_la_vista", "mercancias", "contactos_suministro", "mercado_barrios")
# Tu banda como organización (banda_propia.json, banda_propia.py, issue 73): los números y las frases, los rangos y las sedes
SECCIONES_BANDA_PROPIA = ("banda_propia", "rangos_banda", "sedes_banda")
# La vida del protagonista (vida_protagonista.json, vida_protagonista.py, issue 60): los números y las frases, los cortes, las
# barbas, los tatuajes y sus zonas, los estudios, la tele, la consola, los sucesos, la red social, las citas y los trabajos a dos
SECCIONES_VIDA_PROT = ("vida_protagonista", "peinados", "barbas", "cuidados", "tatuajes", "zonas_tatuaje", "estudios_imagen", "canales_tele", "programas_tele",
                       "preguntas_concurso", "juegos_consola", "sucesos_vida", "publicaciones_red", "perfiles_citas", "trabajos_juntos",
                       "mascotas", "mascotas_perdidas", "perro_adiestrado", "razas_perro")
# Las mejoras del foro de la 1.8.2 (mejoras_foro.json): ceder un negocio (ceder.py), los guardias que reaccionan al robo
# (robo_guardias.py) y la separación y el divorcio, con los regímenes del matrimonio y los abogados (divorcio.py)
SECCIONES_MEJORAS = ("ceder_negocio", "robo_guardias", "separacion", "regimenes_matrimonio", "abogados_divorcio", "contrato_boda")      # y el contrato prematrimonial (1.8.6)
# Las mejoras del foro de la 1.8.3 (foro_183.json): sacar a los tuyos detenidos (detenidos.py), el astillero y sus mejoras
# (astillero.py), el teatro y los conciertos con sus salas y su cartelera (espectaculos.py) y la funeraria (funeraria.py);
# desde la 1.8.4, también las épocas: lo que llevas al cruzar a otra época, lo que dice la gente y los coleccionistas (epocas.py)
SECCIONES_FORO_183 = ("detenidos_banda", "astillero", "mejoras_barco", "espectaculos", "salas_espectaculo", "funciones", "funeraria", "epocas")
# Cansarse al correr, caerse de la moto, las puertas de los pasajeros y los eléctricos (aliento_motos.json): aliento.py, motos.py,
# pasajeros.py y vehiculos_electricos.py
SECCIONES_ALIENTO_MOTOS = ("aliento", "caidas_moto", "puertas_pasajeros", "asientos_linea", "vehiculos_electricos")
# La calle, la policía y el cielo (calle_cielo.json, 1.8.9): los avisos de policía que se quedan a medias, el helicóptero que dispara, los
# aparatos que cruzan el cielo, los nombres de los peatones y cruzarte con quien conoces
SECCIONES_CALLE_CIELO = ("aviso_pendientes", "helicoptero_ataque", "cielo_ambiente", "aparatos_cielo", "nombres_gente", "gente_conocida", "ambiente_barrios",
                         "persecucion_agua", "asaltos_locales", "mascaras", "mascaras_tipos", "captura_bandas", "aviso_112", "cara_tapada", "fuego_vecino", "temblores")
# La comisaría por dentro (comisaria.json, 1.8.11): llevar a los detenidos hasta la celda (calabozo.py), con cómo es cada uno y sus
# antecedentes, y los turnos en el mostrador con sus casos (turno_comisaria.py)
SECCIONES_COMISARIA = ("comisaria_calabozo", "comisaria_turno", "comisaria_caracteres", "comisaria_antecedentes", "comisaria_casos")
# El mar (mar_abierto.json): lo que se dice de lo que pescas, alta mar y las tripulaciones piratas
SECCIONES_MAR_ABIERTO = ("pesca_capturas", "mar_abierto", "piratas", "piratas_golpes", "piratas_tripulaciones", "piratas_rangos", "piratas_presas")
# Las ayudas de accesibilidad de la 1.8.3 (accesibilidad.json, accesibilidad.py): los números y las frases de la velocidad del
# juego, el tiempo de más y los minijuegos de reflejos, y los perfiles de ayudas del asistente del primer arranque
SECCIONES_ACCESIBILIDAD = ("accesibilidad", "perfiles_ayudas", "orientacion", "exploracion", "bordes", "volante", "copiloto", "amenazas", "mira", "voz_avisos")
# Lo que contaron los jugadores tras la 1.8.2, tercera tanda (foro_183c.json, foro_183c.py, 1.8.3): la pareja en su coche, las órdenes
# a quien va contigo, tus aliados y la policía, el laboratorio que arde sin ti, el bombero, la camilla, la boda religiosa y tus dos bandas
SECCIONES_FORO_183C = ("foro_183c",)
# La agenda del móvil, los marcadores, las ayudas al volante y en el combate y la ventana para baja visión (agenda_ayudas.json, 1.8.3):
# agenda.py, marcadores.py, ayudas_juego.py y baja_vision.py
SECCIONES_AGENDA_AYUDAS = ("agenda", "ideas_ahora", "marcadores_personales", "ayudas_juego", "temas_pantalla")
# Los hijos (familia.json, familia.py, 1.8.3): los números, las frases y los nombres de ejemplo, las etapas por las que
# crece un hijo y los momentos que se viven con él
SECCIONES_FAMILIA = ("familia", "etapas_familia", "momentos_familia")
# Los juegos de mesa, el karaoke, los torneos y el modo de guardar (ocio_mesa.json, 1.8.3): ocio_mesa.py, mesa_ajedrez.py,
# karaoke.py, torneos.py y guardar_escaso.py
SECCIONES_OCIO_MESA = ("ocio_mesa", "juegos_mesa", "rivales_mesa", "caracteres_mesa", "karaoke", "canciones_karaoke", "ajustes_torneos", "torneos", "guardar_partida",
                      "bingo")       # el bingo de los casinos (bingo.py)
# El crimen tiene memoria (crimen_memoria.json, 1.8.3): los testigos que corren, los rivales y sus apodos, las pruebas y los
# sucesos, los rumores de la calle, las conspiraciones de las bandas, la semana de los receptadores, la vigilancia de fondo
# y los grupos de la ciudad (crimen_memoria.py y sus módulos)
SECCIONES_CRIMEN_MEMORIA = ("testigos_corren", "rivales", "apodos_rival", "clases_rival", "pruebas_crimen", "sucesos_crimen", "rumores_calle",
                            "conspiraciones", "receptador_semana", "patrones_receptador", "vigilancia_fondo", "grupos_ciudad_ajustes", "grupos_ciudad")
# El mundo cuenta lo que pasa, y el tiempo y el calendario (mundo_cuenta.json, 1.8.3): el narrador de los sucesos y la calma,
# el periódico de cada mañana y sus titulares, contra quién se airea, la tertulia de la radio y lo que dices al llamar, la
# crónica, sus hitos y los títulos de una vida, el clima, los tiempos, las estaciones de la ciudad y las fiestas con fecha
# (mundo_cuenta.py, narrador.py, periodico.py, cronica.py, clima.py y fiestas.py)
SECCIONES_MUNDO_CUENTA = ("narrador_sucesos", "narradores", "periodico_diario", "titulares_diario", "blancos_prensa", "tertulia_radio",
                          "llamadas_tertulia", "cronica", "hitos_cronica", "titulos_vida", "clima", "tiempos", "estaciones_ciudad", "fiestas_calendario",
                          "nochevieja", "guiones_nochevieja")
# El poder en la ciudad (poder.json, 1.8.3): los secretos y favores de los poderosos (sus números y frases, las personas
# con sus secretos y relevos, los caracteres y los favores) y la política municipal (sus números y frases, los programas
# de los candidatos y las ordenanzas del pleno) (poder.py y politica.py)
SECCIONES_PODER = ("poder", "personas_poder", "caracteres_poder", "favores_poder", "politica", "programas_poder", "ordenanzas_poder")
# La calle entre jugadores en un servidor (servidor_social.json, 1.8.3): las notas y los ecos, la lonja de encargos, el
# boletín económico del mercado negro y los sucesos de temporada (social_red.py; los arbitra servidor/social.py)
SECCIONES_SERVIDOR_SOCIAL = ("notas_servidor", "notas_frases", "notas_causas", "lonja_servidor", "lonja_articulos", "encargos_servidor", "encargos_tipos", "mercado_servidor",
                             "mercado_productos", "temporada_servidor", "temporada_sucesos")
# Golpes, oficios y encargos (golpes_oficios.json, 1.8.3): el reconocimiento antes del golpe, sus puntos, planes y objetivos;
# los disfraces y uniformes; los duelos a navaja y sus rivales; las grabaciones por capas y los casos del detective; los
# sitios abandonados y sus materiales; el fraude al seguro; los recados de los vecinos; los rituales del oficio; las
# asignaturas sueltas; las carreras ilegales y sus pilotos (golpes_oficios.py y sus módulos); y el furgón blindado robado (furgon_blindado.py)
SECCIONES_GOLPES_OFICIOS = ("reconocimiento_golpe", "puntos_golpe", "planes_golpe", "objetivos_golpe", "disfraces_uniformes", "uniformes", "duelos_navaja",
                            "rivales_navaja", "investigacion_grabaciones", "grabaciones_capas", "casos_detective", "sitios_recuperar", "sitios_abandonados",
                            "materiales_sitio", "fraude_seguro", "agencia_recados", "encargos_recados", "rituales_turno", "rituales_oficio",
                            "asignaturas_cortas", "asignaturas_sueltas", "carreras_ilegales", "pilotos_ilegales", "ajuste_furgon_blindado")
# Mudarte a casa de tu pareja (mudanza.json, 1.8.3, issue 83): los números y las frases, las viviendas de las parejas y las
# normas de su casa (mudanza.py)
SECCIONES_MUDANZA = ("mudanza", "viviendas_pareja", "normas_casa")
# Tu familia en peligro (familia_peligro.json, 1.8.3, issue 83): los números, las frases, los motivos, los sitios de entrega y
# los escondites, y los avisos de la escalada (familia_peligro.py)
SECCIONES_FAMILIA_PELIGRO = ("familia_peligro", "avisos_familia")
# Las salidas en familia y la vida de los hijos adultos (familia_vida.json, 1.8.4, issue 96; familia_vida.py)
SECCIONES_FAMILIA_VIDA = ("familia_vida", "planes_hijos", "sucesos_salida", "crianza_hijos", "ocupaciones_hijo", "parejas_hijo", "problemas_hijo",
                          "consejos_hijo", "contactos_hijo")
# La vida social del foro (social_foro.json, 1.8.3): que te lleve alguien que conoces, el coche de tu pareja, los sueños de
# la gente (y su catálogo), dormir en la calle (y los sitios) y tus contactos de la cárcel (social_foro.py y sus módulos)
SECCIONES_SOCIAL_FORO = ("llevar_conocido", "coche_pareja", "suenos_gente", "suenos", "dormir_calle", "sitios_dormir", "contactos_carcel", "agresion_social", "recuperar_regalo")
# Tu banda y tu placa, lo del foro (foro_banda.json, 1.8.3): el precio de la protección, prestar vehículos, tareas a varios,
# el antiguo dueño de los locales, la reserva de la policía, los avisos que suben y la duración del día (foro_banda.py)
SECCIONES_FORO_BANDA = ("proteccion_barrios", "niveles_proteccion", "prestamo_vehiculos", "clases_prestamo", "localidades_prestamo", "tareas_grupo",
                        "antiguo_dueno", "caracteres_dueno", "reserva_policia", "encargos_especiales", "avisos_progreso", "duracion_dia",
                        "robo_vehiculos", "barrios_robo", "aparcamientos_vigilados", "policia_bandas", "proteccion_vecinos", "banda_encargos", "encargos_banda")      # 1.8.4: te roban el vehículo y, de agente, las bandas (robo_vehiculos.py, policia_bandas.py)
# La joyería, el oro y las piedras preciosas (joyeria.json, 1.8.4, foro): los números y las frases, los materiales que salen
# de la mina y las piezas que se compran, se encargan y se hacen en el taller (joyeria.py)
SECCIONES_JOYERIA = ("joyeria", "materiales_joyeria", "piezas_joyeria")
# El modo constructor (constructor.json, 1.8.4, issue 91): los números y las frases, las parcelas, las oficinas, los almacenes y
# las obras, los edificios, las estancias, las fases de la obra, los materiales, las constructoras, las averías, los vehículos
# de carga y los planos hechos (constructor.py). Sus lugares se ponen en los mapas al jugar: fuera de la huella del servidor
SECCIONES_CONSTRUCTOR = ("constructor", "parcelas_constructor", "lugares_constructor", "edificios_constructor", "estancias_constructor", "fases_obra",
                         "materiales_constructor", "constructoras", "averias_constructor", "vehiculos_carga", "planos_constructor",
                         "ajuste_casas_encargo", "casas_encargo")      # y las casas por encargo, llave en mano (casa_encargo.py, issue 203)
# Ser alcalde o alcaldesa (alcaldia.json, 1.8.4, issue 87): los números y las frases, las localidades, los grupos de vecinos,
# las promesas, el presupuesto, las ordenanzas, las obras, las crisis, los asuntos, la corrupción, los delitos, las preguntas
# de la prensa y los sitios de los mítines (alcaldia.py)
SECCIONES_ALCALDIA = ("alcaldia", "localidades_alcaldia", "grupos_alcaldia", "promesas_alcaldia", "partidas_alcaldia", "ordenanzas_alcaldia", "obras_alcaldia",
                      "crisis_alcaldia", "asuntos_alcaldia", "corrupcion_alcaldia", "delitos_alcaldia", "preguntas_alcaldia", "escenarios_alcaldia")
# La policía en los golpes (policia_golpes.json, 1.8.4, issue 90): el cerco, el negociador, los medios para detenerte, cuándo
# disparan a matar y el castigo (policia_golpes.py)
SECCIONES_POLICIA_GOLPES = ("policia_golpes", "suplantacion", "alarma_golpes", "mal_aparcado")    # y el disfraz de policía y la placa de un agente muerto (suplantacion.py, 1.8.4, foro)
# El arte de crear caos (caos.json, 1.8.4, issue 92): los números y las frases de golpear y destrozar vehículos y atacar a
# la gente de la calle, con sus consecuencias (caos.py)
SECCIONES_CAOS = ("caos",)
# El ordenador portátil (portatil.json, 1.8.4): los números, las frases y el reparto de las aplicaciones, los modelos y las
# tiendas que los venden (portatil.py)
SECCIONES_PORTATIL = ("portatil", "modelos_portatil", "tiendas_portatil")
# La vida de cada día (vida_cotidiana.json, 1.8.4, foro): cómo se entera tu pareja (pareja_se_entera.py), el café contra el
# sueño (cafeina.py) y vender una casa tuya (venta_casa.py); desde la 1.8.5 (foro 976), las ventanillas (ventanillas.py) y desarmar (desarme.py)
SECCIONES_VIDA_COTIDIANA = ("pareja_se_entera", "cafeina", "venta_casa", "ventanillas", "desarme", "noqueo", "votar", "bano", "muelle_gente",
                            "persona_esquiva", "perfiles_esquiva", "escenas_esquiva",       # la persona que no se deja conquistar (esquiva.py, foro 999 a 1001)
                            "aspecto_gente", "detalle_gente")                                 # cómo es la gente (aspecto_gente.py y detalle_gente.py)
# Lo que salió del foro (mensajes 1012 y 1013) y del estudio de otros juegos accesibles (evolucion.json, 1.8.5): las joyas
# que llevas puestas, el armero de tu banda, el taller de armas por modelos, los ascensos que no caben y los intereses del banco
SECCIONES_EVOLUCION = ("joyas_puestas", "arsenal_banda", "taller_modelos", "modelos_taller", "mejoras_taller", "ascensos_banda", "intereses_banco", "plazos_fijos", "riesgo_banco", "semaforos", "bolsas_compra",
                       "avisos_juego", "retos_semana", "apagones",      # y los avisos, los retos y los apagones (avisos_juego.py y apagones.py)
                       "sedes_mapa", "seguridad_privada", "niveles_seguridad",      # las sedes, la seguridad
                       "habilidades_mas", "talentos", "mascotas_mas", "desgaste", "mercado_vivo", "negocios_vida", "especialidades_negocio", "casa_hijos", "juegos_gato", "trucos_gato",      # la vida
                       "mundo_abierto", "aperturas", "novatos", "banda_heridos",
                       "ninera", "instituto", "aficiones_material", "ropa_hijos", "prendas_hijos", "clientela", "afluencia", "tratos_hampa", "afluencia_negocios", "eventos_negocio", "llamar_encargado", "mercado_precios", "eventos_mercado", "distritos_mercado",
                       "negocios_mas", "tipos_negocio_mas", "tragaperras", "maquinas_tragaperras",
                       "banda_negocios", "banda_viva", "banda_tareas", "banda_romance", "banda_chofer", "salud_vida", "enfermedades", "farmacia_clinica", "movil_vivo", "fiestas_mas", "carnes", "oficios_jugados", "oficios_jugados_aj", "deportes", "metas_vida", "metas_aj", "alquileres", "familia_protagonista", "familia_prota_aj", "reglas", "robo_casas", "bajos_fondos", "ring_calle", "luchas_ring", "heridas", "combate_mas", "vehiculos_mas", "negocios_vivos", "pesca_mas", "acuicultura", "especies_acuicultura", "conservera", "recetas_conservera", "bosque", "especies_bosque", "silvicultura", "productos_silvicultura", "recetas_silvicultura", "litoral", "productos_litoral", "recetas_litoral", "maquinaria_campo", "maquinas_campo", "ciudad_mas", "vida_mas", "mundo_vida", "sonido_mas", "historia_mas", "adultos_ciudad", "cruces", "perfiles_casa",
                       "calle_ausencia", "rodeos",      # lo que se va mientras no estás; rodear y cruzar (rodeos.py)
                       "ganaderia", "especies_ganaderia", "enfermedades_ganado", "ganado_aprovecha", "apicultura", "riesgos_campo", "campo_vida", "campo_conflictos", "campo_crimen", "sabotajes_campo", "delitos_campo", "servicios_rurales", "ajuste_servicios_rurales", "emergencias_campo", "ajuste_emergencias_campo",      # la ganadería, la vida rural y lo malo del campo
                       "prestigio_vivo", "cronicas_causas", "enfermedades_cronicas",      # el prestigio que pasa de 100 y se olvida; las crónicas y sus causas
                       "coaliciones_bandas", "asociacion_bandas",      # las coaliciones de bandas contra ti y la asociación de bandas
                       "coche_funebre", "sepulturero", "tareas_cementerio", "carpinteria", "maderas_ataud", "pasos_carpinteria", "piezas_carpinteria",
                       "funeraria_propia",      # el trabajo en la funeraria (issue 168)      # los negocios nuevos y las tragaperras (issue 135)         # la niñera, la guardería y la ropa de los hijos (issue 114)         # el mundo que se abre (mundo_abierto.py) y las ayudas para novatos (novatos.py) de la banda en el mapa (sedes_banda.py)
                       "localidades_mods",      # lo que se dice al descubrir una localidad de un mod (localidades_mods.py)
                       "moneda",      # cómo se dice el dinero, en cada localidad o época (formato.py, issue 186)
                       "venta_lugares")      # lo que les hace falta a los lugares de compra para venderse (venta_lugares.py, issue 178)
# El trato con tus inquilinos (inquilinos.json, 1.8.4, foro): los números y las frases, las formas de ser, los perfiles y
# los sucesos al llamar a la puerta de una casa tuya alquilada (inquilinos_trato.py)
SECCIONES_INQUILINOS = ("inquilinos_trato", "personalidades_inquilino", "perfiles_inquilino", "sucesos_inquilino")
# Las carreteras entre localidades, los tráileres y su contrabando, el parque de rampas y lo que se encuentra a pie junto a la carretera
# (carreteras.json, issues 156 y 166)
SECCIONES_CARRETERA = ("ajuste_carretera", "ajuste_carretera_vida", "ajuste_trailer", "tramos_carretera", "carreteras", "sucesos_carretera", "cargas_trailer",
                       "ajuste_parque_rampas", "rampas_parque", "ajuste_carretera_pie", "hallazgos_carretera", "ajuste_contrabando_trailer", "alijos", "retenes")
# Los sueños al dormir, las sustancias que quitan la voluntad y el tiempo real (suenos_noche.json; suenos_noche.py, voluntad.py y tiempo_real.py)
SECCIONES_SUENOS_NOCHE = ("ajuste_suenos_noche", "suenos_noche", "ruidos_despertar", "giros_sueno", "ajuste_voluntad", "ajuste_tiempo_real")
# Marli, la curandera de Fuentefría (marli.json; marli.py, marli_menus.py y marli_historia.py): los números y las frases, sus
# protecciones, lo que le interesa, lo que enseña, lo que dice de tu vida y de tus sueños, los rumores y las escenas de su historia
SECCIONES_MARLI = ("ajuste_marli", "marli_protecciones", "marli_ingredientes", "marli_recetas", "marli_lecturas", "marli_suenos", "marli_rumores", "marli_escenas")
# La vida honrada con más recorrido (vida_honrada.json; plantilla_oficina.py, licitaciones.py, charla_pasajeros.py, puesto_mercado.py y turnos_base.py): la gente
# que manda la Oficina de Empleo y sus rasgos, los concursos y las empresas rivales, lo que se oye trabajando y sus datos, y el puesto del mercado
SECCIONES_VIDA_HONRADA = ("ajuste_plantilla_oficina", "rasgos_empleado", "ajuste_licitaciones", "licitaciones", "empresas_rivales",
                          "ajuste_charla_pasajeros", "charlas_pasajeros", "pistas_pasajeros", "ajuste_puesto_mercado",
                          "ajuste_turnos_hosteleria", "carta_turnos", "clientes_turnos")
# La vida cívica (vida_civica.json; emergencias.py, juicios_orales.py e informante.py): los rescates graves y los avisos de los
# vecinos, los juicios orales con sus papeles y sus casos, y los corruptos a los que se investiga para el periódico
SECCIONES_VIDA_CIVICA = ("ajuste_emergencias", "emergencias", "avisos_vecinos", "ajuste_juicios_orales", "roles_juicio", "juicios_orales",
                         "ajuste_informante", "corruptos_prensa", "ajuste_periodismo", "temas_prensa", "fuentes_prensa", "enfoques_prensa", "medios_prensa")
# Los estilos de juego (estilos.json; estilos.py y estilos_menus.py): los números y las frases, y cada estilo de cada camino
# (tu banda, la vida honrada y la policía) con sus textos y sus efectos
SECCIONES_ESTILOS = ("ajuste_estilos", "estilos")
# La gestión de stock de tus negocios (almacenes.json; almacenes_locales.py, gestion_locales.py, lotes_almacenes.py y
# produccion_legal.py): los números de los almacenes, las políticas y los repartos, y las plantas que producen
SECCIONES_ALMACENES = ("ajuste_almacenes", "produccion_legal")
# Las cocinas de tus negocios de comida y los encargos de comida (cocina_negocios.json; cocina_negocios.py y encargos_comida.py)
SECCIONES_COCINA = ("ajuste_cocina_negocios", "ingredientes_cocina", "platos_cocina", "proveedores_cocina", "ajuste_encargos_comida", "clientes_encargo")
# Ampliar y llevar tus negocios (negocios_ampliar.json; ampliar_negocios.py, cabina_pintura.py, cuenta_negocio.py, pagar_de.py,
# ataudes_distancia.py, encargos_taller.py y gasolinera_propia.py)
SECCIONES_AMPLIAR = ("ajuste_ampliaciones", "ampliaciones_negocio", "ajuste_cabina", "pasos_cabina", "encargos_cabina", "ajuste_cuenta_negocio", "ajuste_pagos",
                     "ajuste_ataudes_distancia", "ajuste_encargos_taller", "ajuste_gasolinera_propia")
# Las relaciones que se tuercen o se estrechan (relaciones.json; adicciones_pareja.py, pareja_complice.py, conocidos_mas.py y
# padrinos.py): las adicciones, el lado malo con tu pareja, más formas de tratar a tus conocidos y los padrinos de tus ceremonias
SECCIONES_RELACIONES = ("ajuste_adicciones", "adicciones", "ajuste_complices", "caracteres_complice", "planes_complice", "ajuste_conocidos_mas",
                        "regalos_conocidos", "apuros_conocidos", "favores_conocidos", "ajuste_amistades", "planes_amigos", "ajuste_padrinos", "ceremonias",
                        "ajuste_pareja_altibajos", "climas_pareja", "temperamentos_pareja", "sucesos_pareja", "ajuste_pareja_banda", "oficios_riesgo_pareja")
# El día con tu pareja y las armas en casa (pareja_dia.json): los mensajes según lo vivido, las charlas de pareja en la banda
# (pareja_dia.py) y lo que pasa si entras armado (armas_en_casa.py)
SECCIONES_PAREJA_DIA = ("ajuste_pareja_dia", "mensajes_pareja_dia", "temas_charla_pareja", "charlas_pareja", "respuestas_charla_pareja",
                        "ajuste_armas_casa", "reacciones_arma_hijos")
# El móvil y sus avisos (avisos_movil.json): los movimientos de tu dinero (dinero_movimientos.py), los niveles de los avisos
# (avisar.py) lo que espera respuesta (por_contestar.py) y los perfiles de juego (perfil_juego.py)
SECCIONES_AVISOS_MOVIL = ("ajuste_movimientos", "conceptos_dinero", "ajuste_avisos_movil", "clases_aviso", "ajuste_por_contestar", "perfiles_juego")
# La vida con los tuyos (vida_comun.json, 1.8.9): lo tuyo mientras estás en la cárcel (prision_fuera.py), cómo acaba una cita
# (fin_cita.py) y la vida en casa, con sus escenas, los antojos y los cuidados del embarazo (vida_en_casa.py)
SECCIONES_VIDA_COMUN = ("prision_fuera", "fin_cita", "vida_en_casa", "escenas_casa", "antojos_embarazo", "cuidados_embarazo")
# El tiempo que pasa con los tuyos y contigo (cursos_vacaciones.json): las vacaciones del trabajo (vacaciones.py), el colegio y el
# instituto por cursos, con sus preguntas (cursos.py), y los viajes en familia (viaje_familia.py)
SECCIONES_CURSOS_VACACIONES = ("vacaciones_trabajo", "cursos_escolares", "cursos_escuela", "preguntas_curso", "viaje_familia", "destinos_familia",
                               "transportes_viaje", "planes_viaje", "sucesos_viaje")
# Más de la familia (familia_mas.json): la niñera fija y quien busca trabajo (ninera_fija.py), los nietos, el tiempo que te los dejan y
# los ratos con ellos (nietos.py), los abuelos que cuidan (abuelos_cuidan.py), con qué te quedas al heredar (herencia_eleccion.py) y los
# textos de la historia para quien tiene a su padre vivo (padre_vivo.py)
SECCIONES_FAMILIA_MAS = ("ninera_fija", "nineras_fijas", "nietos", "tiempos_nietos", "ratos_nietos", "abuelos_cuidan", "herencia_eleccion", "textos_padre_vivo")
# Entrar en una banda que ya existe (banda_ajena.json, banda_ajena.py): los números y las frases, los rangos, los encargos, los
# caracteres y los apuros de tus compañeros, lo que se prepara antes del golpe al jefe y cómo es cada banda
SECCIONES_BANDA_AJENA = ("banda_ajena", "banda_ajena_rangos", "banda_ajena_encargos", "banda_ajena_caracteres", "banda_ajena_apuros",
                         "banda_ajena_preparativos", "banda_ajena_perfiles")
# Un grupo pequeño para dar golpes y recuperar un negocio perdido (grupo_golpes.json; grupo_golpes.py, grupo_traslados.py y
# locales_perdidos.py): los números y las frases, los traslados, y las formas de recuperarlo
SECCIONES_GRUPO = ("grupo_golpes", "traslados_grupo", "locales_perdidos")
# La naturaleza (naturaleza.json, naturaleza.py, issue 203): los números y las frases, los entornos (el campo, la ribera, la
# espesura, las dunas...) y los animales que se dejan ver
SECCIONES_NATURALEZA = ("ajuste_naturaleza", "entornos_naturaleza", "animales_naturaleza")
# Lo que va sobre las reglas del mundo (reglas_mundo.json): los números, los sucesos que duran varios días (sucesos_fases.py) y
# las acciones de los sitios (acciones_lugar.py)
SECCIONES_REGLAS_MUNDO = ("ajuste_reglas_mundo", "sucesos_fases", "acciones_lugar")
# Lo que se juega en línea de lo que hay sin conexión (contenido_en_linea.json, issues 154 y 155): los sistemas con su clase,
# su oleada y su capacidad (contenido.py los lee para el móvil y la información del servidor), y lo que nunca se juega en línea
SECCIONES_CONTENIDO_EN_LINEA = ("contenido_en_linea", "nunca_en_linea")
# Las clasificaciones y el Salón de la Fama (clasificaciones.json, issue 165): las tablas con lo que mide cada una y su
# desempate, los salones de las plazas y los números y frases (clasificaciones.py)
SECCIONES_CLASIFICACIONES = ("tablas_clasificacion", "salones_fama", "ajuste_clasificaciones")
# La mente y la vida que sigue (mente_vida.json, 1.8.3): las voces interiores y los pensamientos, el estrés y cómo afrontarlo,
# el diario, los gustos y los cumpleaños, la ropa que se mancha y el olor, envejecer y el testamento, y los fans (mente.py y vida_sigue.py)
SECCIONES_MENTE_VIDA = ("mente", "voces_interiores", "pensamientos", "estres", "afrontar_estres", "diario", "gustos", "temas_gustos",
                        "ropa_olor", "manchas", "envejecer", "fans")
# Los trucos (trucos.json, trucos.py, 1.8.2): los números y las frases, las categorías, la lista de trucos y sus armas. Un mod
# puede quitar un truco ("disponible": false) o cambiar sus cantidades y textos, pero no añadir código
SECCIONES_TRUCOS = ("ajustes_trucos", "categorias_trucos", "trucos", "armas_trucos")
SECCIONES_OCIO = ("ocio", "juegos_ocio", "rivales_ocio", "zonas_dardos", "palos_golf", "hoyos_golf", "mesas_poquer", "caballos", "presas_caza",
                  "licencias_ocio", "pruebas_deportivas", "caza_encargos", "encargos_caza", "rastreo_caza", "caza_mayor", "caza_furtiva")      # y lo de la caza que va aparte
# Contenido para adultos de la noche con alguien: cada archivo y sus secciones. Los mods las suman o las sustituyen por id.
ARCHIVOS_PRIVADOS = (("escenas_privadas.json", ("escenas_privadas", "acuerdos_privados", "momentos_privados")),
                     ("relatos_privados.json", ("relatos_privados",)),
                     # las noches con alguien (issue 53, noches.py): tipos de noche, tienda íntima, fantasías, ambientes y ajustes
                     ("noches.json", ("tipos_noche", "articulos_intimos", "fantasias", "ambientes_noche", "ajustes_noches")),
                     # los arquetipos de las sustancias y cómo se pasa cada efecto (issue 51, adultos.py)
                     ("sustancias.json", ("arquetipos_sustancias", "ajustes_sustancias")))
SECCIONES_PRIVADAS = tuple(clave for _, claves in ARCHIVOS_PRIVADOS for clave in claves)
# Las tiendas y la casa (tiendas_casa.json): la cesta de la ropa, el calzado que se gasta, cocinar por pasos, limpiar la casa, los sitios
# que no te dejan entrar con mala pinta y la comida por la ventanilla del coche
# Los oficios que se trabajan de oído (oficios_oido.json; oido_datos.py, oficios_oido.py y empresa_oficio.py): los números y las frases, cada
# oficio, lo que trae cada turno y las empresas que se pueden abrir
SECCIONES_OFICIOS_OIDO = ("ajuste_oficios_oido", "ajuste_empresa_oficio", "oficios_oido", "averias_electricas", "casos_cerrajero", "pacientes_veterinario",
                          "males_animales", "llamadas_emergencia", "tramos_radio", "empresas_oficio")
SECCIONES_TIENDAS_CASA = ("cesta_ropa", "calzado_gasto", "cocina_pasos", "casa_limpia", "tareas_casa", "patio_casa", "venta_patio", "establo_casa", "establo_obra", "puerta_sucio", "ventanilla_comida")
# Conducir el tren y el tranvía (ferrocarril.json): números y frases, los modelos, las líneas con sus paradas y horarios, y los sucesos
SECCIONES_FERROCARRIL = ("ferrocarril", "trenes", "lineas_tren", "sucesos_tren", "ajuste_sucesos_tren")


CLAVES_SIN_CONEXION = ("mapas", "lugares", "misiones", "armas", "vehiculos")


def apuntar_capacidades(d, mod, caps):
    """Un mod (o una historia de serie) que dice qué capacidades necesita (info.capacidades, o «capacidades» en un archivo de
    misiones): lo suyo se aparta como lo de «solo sin conexión», y además se apunta que se juega en un servidor que tenga
    esas capacidades encendidas (contenido.permite_ids)."""
    caps = [str(c) for c in caps if isinstance(c, str)] if isinstance(caps, list) else []
    if not caps:
        return
    req = d.setdefault("requiere_capacidades", {})
    for clave in CLAVES_SIN_CONEXION:
        for x in mod.get(clave, []) if isinstance(mod.get(clave), list) else []:
            if isinstance(x, dict) and x.get("id"):
                req[str(x["id"])] = caps
    for m in mod.get("mapas", []) if isinstance(mod.get("mapas"), list) else []:
        for l in m.get("lugares", []) if isinstance(m, dict) else []:
            if isinstance(l, dict) and l.get("id"):
                req[str(l["id"])] = caps


def apuntar_sin_conexion(d, mod):
    """Un mod marcado «solo sin conexión» (info.sin_conexion, como Rocaviva): sus localidades, lugares, misiones, armas y
    vehículos se apuntan aparte para que no entren en la huella del mundo ni en lo que se manda a un servidor, y para que en
    una partida en línea no se pueda ir a sus localidades ni empezar sus misiones."""
    fuera = d.setdefault("solo_sin_conexion", {})
    for clave in CLAVES_SIN_CONEXION:
        lista = fuera.setdefault(clave, [])
        for x in mod.get(clave, []) if isinstance(mod.get(clave), list) else []:
            if isinstance(x, dict) and x.get("id") and str(x["id"]) not in lista:
                lista.append(str(x["id"]))
    for m in mod.get("mapas", []) if isinstance(mod.get("mapas"), list) else []:
        for l in m.get("lugares", []) if isinstance(m, dict) else []:
            if isinstance(l, dict) and l.get("id") and str(l["id"]) not in fuera["lugares"]:
                fuera["lugares"].append(str(l["id"]))


# Las manzanas que no son edificios (campo «bloques» de una localidad). Los nombres que puede escribir alguien a mano, en
# español o en inglés, se entienden como el tipo de suelo del juego (1.8.3: un mod escrito a mano con «césped» o con las
# manzanas en una lista no cambiaba de suelo, y nadie se lo decía).
TIPOS_BLOQUE = ("pared", "plaza", "hierba", "arena", "muelle")
SINONIMOS_BLOQUE = {"cesped": "hierba", "césped": "hierba", "parque": "hierba", "campo": "hierba", "jardin": "hierba", "jardín": "hierba",
                    "grass": "hierba", "park": "hierba", "playa": "arena", "sand": "arena", "beach": "arena", "plazoleta": "plaza",
                    "square": "plaza", "embarcadero": "muelle", "pier": "muelle", "dock": "muelle", "edificio": "pared",
                    "edificios": "pared", "building": "pared", "wall": "pared"}


def normalizar_bloques(v, errores=None, donde=""):
    """Las manzanas de una localidad, en la forma que lee el juego: {"i,j": tipo}, con i la avenida desde el oeste y j la
    calle desde el sur, empezando en cero. Acepta también lo que se escribe a mano: una lista de {"i", "j", "tipo"} (como
    las enseña el editor) o de [i, j, tipo], claves con punto y coma o espacios, y los tipos por su nombre. Lo que no se
    entiende se apunta en errores, en vez de perderse sin decir nada."""
    import re
    pares = []
    if isinstance(v, dict):
        pares = list(v.items())
    elif isinstance(v, list):
        for x in v:
            if isinstance(x, dict):
                pares.append(((x.get("i"), x.get("j")), x.get("tipo", x.get("suelo", "plaza"))))
            elif isinstance(x, (list, tuple)) and len(x) >= 3:
                pares.append(((x[0], x[1]), x[2]))
            elif errores is not None:
                errores.append(tr('{donde}: no se entiende la manzana {x}.').format(donde=donde, x=x))
    elif v not in (None, "", {}) and errores is not None:
        errores.append(tr('{donde}: las manzanas que no son edificios tienen que ir como "avenida,calle": "tipo".').format(donde=donde))
    out = {}
    for clave, tipo in pares:
        try:
            if isinstance(clave, (list, tuple)):
                i, j = int(clave[0]), int(clave[1])
            else:
                i, j = (int(n) for n in re.findall(r"-?\d+", str(clave))[:2])
        except (TypeError, ValueError):
            if errores is not None:
                errores.append(tr('{donde}: la manzana «{clave}» no se entiende: se escribe con la avenida y la calle, por ejemplo "2,3".').format(donde=donde, clave=clave))
            continue
        t = str(tipo or "").strip().lower()
        t = SINONIMOS_BLOQUE.get(t, t)
        if t not in TIPOS_BLOQUE:
            if errores is not None:
                errores.append(tr('{donde}: la manzana {i},{j} tiene un suelo que el juego no conoce, «{tipo}». Vale plaza, hierba, arena, muelle o pared.').format(
                    donde=donde, i=i, j=j, tipo=tipo))
            continue
        out[f"{i},{j}"] = t
    return out


def revisar_bloques(c, errores, donde):
    """Avisa de las manzanas que caen fuera de la localidad: se quedarían en nada sin que nadie lo supiera."""
    nx, ny = len(c.get("avenidas") or []), len(c.get("calles") or [])
    for clave in list((c.get("bloques") or {}).keys()):
        i, j = (int(n) for n in clave.split(","))
        if not (0 <= i < nx - 1 and 0 <= j < ny - 1):
            errores.append(tr('{donde}: la manzana {i},{j} no existe en la localidad: hay {a} de oeste a este (de 0 a {a1}) y {b} de sur a norte (de 0 a {b1}).').format(
                donde=donde, i=i, j=j, a=max(0, nx - 1), a1=max(0, nx - 2), b=max(0, ny - 1), b1=max(0, ny - 2)))


def mezclar_mapa(base, nuevo):
    """Un mod que cambia una localidad que ya existe sin traerla entera (sin avenidas ni calles): lo que trae sustituye a lo
    de la localidad, y sus manzanas se suman a las que ya había. Así un mod puede poner césped en dos manzanas de Puerto
    Bravo sin copiar el mapa entero. Si la trae entera, la sustituye, como siempre."""
    out = dict(base)
    for k, v in nuevo.items():
        if k == "bloques":
            out["bloques"] = dict(base.get("bloques") or {}, **v)
        elif k == "lugares":
            lista = list(base.get("lugares") or [])
            for l in v:
                pos = next((n for n, x in enumerate(lista) if isinstance(x, dict) and x.get("id") == l.get("id")), None)
                if pos is None:
                    lista.append(l)
                else:
                    lista[pos] = l
            out["lugares"] = lista
        else:
            out[k] = v
    return out


def solo_sin_conexion(datos, clave):
    """Los identificadores de esa clase (mapas, lugares, misiones, armas o vehiculos) que solo valen sin conexión."""
    return set((datos.get("solo_sin_conexion") or {}).get(clave) or ())


def _secciones(d, archivo, claves):
    """Pone en los datos las secciones de un archivo de data/datos. Si falta el archivo o una sección, quedan vacías."""
    try:
        leido = _leer_json(os.path.join(rutas.DATOS, archivo))
    except (OSError, ValueError):
        leido = {}
    for clave in claves:
        v = leido.get(clave, [])
        d[clave] = [x for x in v if isinstance(x, dict)] if isinstance(v, list) else []


def cargar_datos(con_mods=True, traducir=True):
    """Lee datos/*.json y fusiona encima cualquier JSON de la carpeta mods. Con traducir, los textos quedan en el idioma
    del juego (los datos se escriben en español); el editor y lo que se manda al servidor los quieren tal cual."""
    from . import VERSION, mundo_abierto      # la ficha de los mods (1.8.5); mundo_abierto acaba importando este módulo
    d = {}
    d["ciudad"] = _leer_json(os.path.join(rutas.DATOS, "ciudad.json"))
    arm = _leer_json(os.path.join(rutas.DATOS, "armas.json"))
    veh = _leer_json(os.path.join(rutas.DATOS, "vehiculos.json"))
    mis = _leer_json(os.path.join(rutas.DATOS, "misiones.json"))
    d["armas"] = arm["armas"]
    d["objetos"] = arm["objetos"]
    d["comidas"] = arm["comidas"]
    d["vehiculos"] = veh["vehiculos"]
    d["carreras"] = veh["carreras"]
    d["misiones"] = mis["misiones"]
    d["capitulos"] = mis["capitulos"]
    d["errores_mods"] = []
    d["mapas_de_mod"] = {}                                     # {localidad nueva: el mod que la trae}
    d["solo_sin_conexion"] = {}                                  # lo de los mods que solo se juegan sin conexión: no va al servidor ni a la huella
    d["requiere_capacidades"] = {}                               # y lo que de eso se juega en un servidor con esas capacidades
    d["ciudad"].setdefault("id", "puerto_bravo")
    d["mapas"] = [d["ciudad"]]
    d["peces"] = arm.get("peces", [])
    try:
        d["personajes"] = _leer_json(os.path.join(rutas.DATOS, "personajes.json")).get("personajes", [])
    except (OSError, ValueError):
        d["personajes"] = []
    try:
        d["adultos"] = _leer_json(os.path.join(rutas.DATOS, "adultos.json"))
    except (OSError, ValueError):
        d["adultos"] = {"personas": [], "actividades": [], "regalos": [], "sustancias": []}
    for archivo, claves in ARCHIVOS_PRIVADOS:                  # escenas privadas y relatos de cada persona (escenas_privadas.py)
        try:
            privado = _leer_json(os.path.join(rutas.DATOS, archivo))
        except (OSError, ValueError):
            privado = {}                                       # unos datos antiguos, sin el archivo: la noche se cuenta como siempre
        for clave in claves:
            v = privado.get(clave, [])
            d[clave] = [x for x in v if isinstance(x, dict)] if isinstance(v, list) else []
    try:
        vida = _leer_json(os.path.join(rutas.DATOS, "vida.json"))
    except (OSError, ValueError):
        vida = {}
    for clave in SECCIONES_VIDA:                               # ropa, complementos, protecciones, jornadas, combates, combustible, muebles, mejoras y tarifas
        d[clave] = list(vida.get(clave, []))
    _secciones(d, "ferrocarril.json", SECCIONES_FERROCARRIL)      # unos datos antiguos, sin ese archivo: vale lo de serie
    _secciones(d, "ocio.json", SECCIONES_OCIO)      # unos datos antiguos, sin el archivo: el tiempo libre vale lo de serie
    _secciones(d, "acustica.json", SECCIONES_ACUSTICA)      # unos datos antiguos, sin el archivo: el sonido del mundo vale lo de serie
    _secciones(d, "limpieza.json", SECCIONES_LIMPIEZA)      # unos datos antiguos, sin el archivo: el agua limpia vale lo de serie
    _secciones(d, "vehiculos_calle.json", SECCIONES_VEHICULOS_CALLE)      # unos datos antiguos, sin el archivo: los atropellos y la grúa valen lo de serie
    _secciones(d, "iglesias.json", SECCIONES_IGLESIAS)      # unos datos antiguos, sin el archivo: las iglesias valen lo de serie
    _secciones(d, "estadio_universidad.json", SECCIONES_ESTADIO)      # unos datos antiguos, sin el archivo: el estadio, la universidad y la biblioteca, vacíos
    _secciones(d, "trabajos_mundo.json", SECCIONES_TRABAJOS_MUNDO)      # unos datos antiguos, sin el archivo: la mina, el campo y el ferry valen lo de serie
    _secciones(d, "museos.json", SECCIONES_MUSEOS)      # unos datos antiguos, sin el archivo: los museos valen lo de serie
    _secciones(d, "justicia.json", SECCIONES_JUSTICIA)      # unos datos antiguos, sin el archivo: el juicio y la cárcel valen lo de serie
    _secciones(d, "talleres.json", SECCIONES_TALLERES)      # unos datos antiguos, sin el archivo: el oficio de mecánico vale lo de serie
    _secciones(d, "tactica.json", SECCIONES_TACTICA)      # unos datos antiguos, sin el archivo: el mercado negro vale lo de serie
    _secciones(d, "banda_propia.json", SECCIONES_BANDA_PROPIA)      # unos datos antiguos, sin el archivo: la banda vale lo de serie
    try:
        vpr = _leer_json(os.path.join(rutas.DATOS, "vida_protagonista.json"))
    except (OSError, ValueError):
        vpr = {}                                               # unos datos antiguos, sin el archivo: la vida del protagonista vale lo de serie
    _secciones(d, "trucos.json", SECCIONES_TRUCOS)      # unos datos antiguos, sin el archivo: no hay trucos
    # las armas de los trucos (la mina, el lanzallamas, el extintor) son de la partida sin conexión, como las de Rocaviva:
    # el servidor no las conoce y no entran en la huella del mundo
    apuntar_sin_conexion(d, {"armas": d["armas_trucos"]})
    for clave in SECCIONES_VIDA_PROT:
        v = vpr.get(clave, [])
        d[clave] = [x for x in v if isinstance(x, dict)] if isinstance(v, list) else []
    _secciones(d, "foro_183.json", SECCIONES_FORO_183)      # unos datos antiguos, sin el archivo: valen lo de serie, sin funciones
    _secciones(d, "agenda_ayudas.json", SECCIONES_AGENDA_AYUDAS)      # unos datos antiguos, sin el archivo: la agenda y las ayudas valen lo de serie
    _secciones(d, "servidor_social.json", SECCIONES_SERVIDOR_SOCIAL)      # unos datos antiguos, sin el archivo: la calle entre jugadores vale lo de serie
    _secciones(d, "aliento_motos.json", SECCIONES_ALIENTO_MOTOS)      # unos datos antiguos, sin el archivo: el aliento, las caídas y las puertas valen lo de serie
    _secciones(d, "calle_cielo.json", SECCIONES_CALLE_CIELO)      # unos datos antiguos, sin el archivo: la calle y el cielo valen lo de serie
    _secciones(d, "mar_abierto.json", SECCIONES_MAR_ABIERTO)      # unos datos antiguos, sin el archivo: el mar vale lo de serie
    _secciones(d, "mente_vida.json", SECCIONES_MENTE_VIDA)      # unos datos antiguos, sin el archivo: la mente y la vida que sigue valen lo de serie
    _secciones(d, "accesibilidad.json", SECCIONES_ACCESIBILIDAD)      # unos datos antiguos, sin el archivo: las ayudas valen lo de serie
    _secciones(d, "foro_183c.json", SECCIONES_FORO_183C)      # unos datos antiguos, sin el archivo: valen lo de serie
    _secciones(d, "familia.json", SECCIONES_FAMILIA)      # unos datos antiguos, sin el archivo: los hijos valen lo de serie
    _secciones(d, "crimen_memoria.json", SECCIONES_CRIMEN_MEMORIA)      # unos datos antiguos, sin el archivo: el crimen con memoria vale lo de serie
    _secciones(d, "mundo_cuenta.json", SECCIONES_MUNDO_CUENTA)      # unos datos antiguos, sin el archivo: el tiempo, el periódico y las fiestas valen lo de serie
    _secciones(d, "poder.json", SECCIONES_PODER)      # unos datos antiguos, sin el archivo: los secretos y la política valen lo de serie
    _secciones(d, "golpes_oficios.json", SECCIONES_GOLPES_OFICIOS)      # unos datos antiguos, sin el archivo: los golpes, oficios y encargos valen lo de serie
    _secciones(d, "mudanza.json", SECCIONES_MUDANZA)      # unos datos antiguos, sin el archivo: mudarte a casa de tu pareja vale lo de serie
    _secciones(d, "familia_peligro.json", SECCIONES_FAMILIA_PELIGRO)      # unos datos antiguos, sin el archivo: tu familia en peligro vale lo de serie
    _secciones(d, "familia_mas.json", SECCIONES_FAMILIA_MAS)      # unos datos antiguos, sin el archivo: lo de serie
    _secciones(d, "familia_vida.json", SECCIONES_FAMILIA_VIDA)      # unos datos antiguos, sin el archivo: las salidas y los hijos adultos valen lo de serie
    _secciones(d, "social_foro.json", SECCIONES_SOCIAL_FORO)      # unos datos antiguos, sin el archivo: la vida social del foro vale lo de serie
    _secciones(d, "grupo_golpes.json", SECCIONES_GRUPO)      # unos datos antiguos, sin el archivo: el grupo y recuperar un negocio valen lo de serie
    _secciones(d, "foro_banda.json", SECCIONES_FORO_BANDA)      # unos datos antiguos, sin el archivo: tu banda y tu placa valen lo de serie
    _secciones(d, "joyeria.json", SECCIONES_JOYERIA)      # unos datos antiguos, sin el archivo: la joyería vale lo de serie
    _secciones(d, "constructor.json", SECCIONES_CONSTRUCTOR)      # unos datos antiguos, sin el archivo: el modo constructor vale lo de serie
    _secciones(d, "alcaldia.json", SECCIONES_ALCALDIA)      # unos datos antiguos, sin el archivo: la alcaldía vale lo de serie
    _secciones(d, "policia_golpes.json", SECCIONES_POLICIA_GOLPES)      # unos datos antiguos, sin el archivo: la policía en los golpes vale lo de serie
    _secciones(d, "caos.json", SECCIONES_CAOS)      # unos datos antiguos, sin el archivo: el caos vale lo de serie
    _secciones(d, "portatil.json", SECCIONES_PORTATIL)      # unos datos antiguos, sin el archivo: el portátil vale lo de serie
    _secciones(d, "vida_cotidiana.json", SECCIONES_VIDA_COTIDIANA)      # unos datos antiguos, sin el archivo: la pareja, el café y la venta de casas valen lo de serie
    _secciones(d, "evolucion.json", SECCIONES_EVOLUCION)      # unos datos antiguos, sin el archivo: todo esto vale lo de serie
    _secciones(d, "inquilinos.json", SECCIONES_INQUILINOS)      # unos datos antiguos, sin el archivo: el trato con los inquilinos vale lo de serie
    _secciones(d, "contenido_en_linea.json", SECCIONES_CONTENIDO_EN_LINEA)      # unos datos antiguos, sin el archivo: nada más se juega en línea
    _secciones(d, "tiendas_casa.json", SECCIONES_TIENDAS_CASA)      # unos datos antiguos, sin el archivo: vale lo de serie
    _secciones(d, "clasificaciones.json", SECCIONES_CLASIFICACIONES)      # unos datos antiguos, sin el archivo: no hay tablas ni salones
    _secciones(d, "carreteras.json", SECCIONES_CARRETERA)      # unos datos antiguos, sin el archivo: las carreteras valen lo de serie
    _secciones(d, "suenos_noche.json", SECCIONES_SUENOS_NOCHE)      # unos datos antiguos, sin el archivo: sin sueños, y la voluntad y el tiempo real de serie
    _secciones(d, "marli.json", SECCIONES_MARLI)      # unos datos antiguos, sin el archivo: Marli con lo de serie y sin protecciones
    _secciones(d, "oficios_oido.json", SECCIONES_OFICIOS_OIDO)      # unos datos antiguos, sin el archivo: no hay oficios de oído
    _secciones(d, "vida_honrada.json", SECCIONES_VIDA_HONRADA)      # unos datos antiguos, sin el archivo: los números de serie, sin rasgos ni concursos
    _secciones(d, "vida_civica.json", SECCIONES_VIDA_CIVICA)      # unos datos antiguos, sin el archivo: sin rescates graves, juicios orales ni informante
    _secciones(d, "comisaria.json", SECCIONES_COMISARIA)      # unos datos antiguos, sin el archivo: el calabozo con lo de serie y sin turnos dentro
    _secciones(d, "estilos.json", SECCIONES_ESTILOS)      # unos datos antiguos, sin el archivo: sin estilos que elegir
    _secciones(d, "cursos_vacaciones.json", SECCIONES_CURSOS_VACACIONES)      # unos datos antiguos, sin el archivo: sin preguntas ni destinos
    _secciones(d, "avisos_movil.json", SECCIONES_AVISOS_MOVIL)      # unos datos antiguos, sin el archivo: los números y las frases de serie
    _secciones(d, "banda_ajena.json", SECCIONES_BANDA_AJENA)      # unos datos antiguos, sin el archivo: todo vale lo de serie
    _secciones(d, "naturaleza.json", SECCIONES_NATURALEZA)      # unos datos antiguos, sin el archivo: sin entornos ni animales que ver
    _secciones(d, "reglas_mundo.json", SECCIONES_REGLAS_MUNDO)      # unos datos antiguos, sin el archivo: ni sucesos por fases ni acciones de los sitios
    _secciones(d, "almacenes.json", SECCIONES_ALMACENES)      # unos datos antiguos, sin el archivo: los números de serie y ninguna planta produce
    _secciones(d, "cocina_negocios.json", SECCIONES_COCINA)      # unos datos antiguos, sin el archivo: ningún plato lleva ingredientes
    _secciones(d, "negocios_ampliar.json", SECCIONES_AMPLIAR)      # unos datos antiguos, sin el archivo: los números de serie, sin ampliaciones ni pasos de cabina
    _secciones(d, "relaciones.json", SECCIONES_RELACIONES)      # unos datos antiguos, sin el archivo: nadie tiene adicciones ni hay ceremonias que celebrar
    _secciones(d, "pareja_dia.json", SECCIONES_PAREJA_DIA)      # unos datos antiguos, sin el archivo: los números de serie, sin mensajes ni charlas
    try:
        vco = _leer_json(os.path.join(rutas.DATOS, "vida_comun.json"))
    except (OSError, ValueError):
        vco = {}                                               # unos datos antiguos, sin el archivo: los números y las frases de serie
    for clave in SECCIONES_VIDA_COMUN:
        d[clave] = [x for x in vco.get(clave, []) if isinstance(x, dict)]
    # Las joyerías solo se juegan sin conexión (en un servidor no hay joyería): fuera de la huella del mundo, que no cambia
    # para los jugadores de la 1.8.3, y de lo que se manda al servidor (1.8.4)
    _fuera = d["solo_sin_conexion"].setdefault("lugares", [])
    _fuera += [str(l["id"]) for l in d["ciudad"].get("lugares", []) if isinstance(l, dict) and l.get("tipo") == "joyeria" and l.get("id") and str(l["id"]) not in _fuera]
    _secciones(d, "ocio_mesa.json", SECCIONES_OCIO_MESA)      # unos datos antiguos, sin el archivo: los juegos de mesa y lo demás valen lo de serie
    _secciones(d, "mejoras_foro.json", SECCIONES_MEJORAS)      # unos datos antiguos, sin el archivo: ceder, los guardias y el divorcio valen lo de serie
    from . import gente
    try:
        gen = _leer_json(os.path.join(rutas.DATOS, "gente.json"))
    except (OSError, ValueError):
        gen = {}                                               # unos datos antiguos, sin ese archivo: vale lo de serie
    for clave in gente.SECCIONES:                              # gente de la calle, caracteres, bandas, tipos de enemigo, policía y cajas
        d[clave] = [x for x in gen.get(clave, []) if isinstance(x, dict)] if isinstance(gen.get(clave, []), list) else []
    carpeta_mapas = os.path.join(rutas.DATOS, "mapas")
    if os.path.isdir(carpeta_mapas):
        for nombre in sorted(os.listdir(carpeta_mapas)):
            if _es_dato(nombre):
                try:
                    d["mapas"].append(_leer_json(os.path.join(carpeta_mapas, nombre)))
                except (OSError, ValueError) as e:
                    d["errores_mods"].append(f"{nombre}: {e}")
    for c in d["mapas"]:                                         # y las localidades enteras así marcadas (alta mar), con todos sus lugares
        if isinstance(c, dict) and c.get("solo_sin_conexion"):
            apuntar_sin_conexion(d, {"mapas": [c]})
    # Los lugares marcados «solo_sin_conexion» (los negocios nuevos de la 1.8.6, issue 135): fuera de la huella del mundo,
    # que no cambia para los servidores de la 1.8.5, y de lo que se manda al servidor
    _fuera += [str(l["id"]) for c in d["mapas"] if isinstance(c, dict) for l in c.get("lugares", [])
               if isinstance(l, dict) and l.get("solo_sin_conexion") and l.get("id") and str(l["id"]) not in _fuera]
    _fuera_v = d["solo_sin_conexion"].setdefault("vehiculos", [])     # y los vehículos así marcados, como el tráiler (issue 156)
    _fuera_v += [str(v["id"]) for v in d["vehiculos"] if isinstance(v, dict) and v.get("solo_sin_conexion") and v.get("id") and str(v["id"]) not in _fuera_v]
    for extra in sorted(f for f in os.listdir(rutas.DATOS) if f.startswith("misiones_") and _es_dato(f)):
        ruta_extra = os.path.join(rutas.DATOS, extra)
        if os.path.exists(ruta_extra):
            ex = _leer_json(ruta_extra)
            d["misiones"] += ex.get("misiones", [])
            d["capitulos"].update(ex.get("capitulos", {}))
            if ex.get("solo_sin_conexion"):                      # una historia que no se juega en un servidor (La urna, 1.8.3):
                apuntar_sin_conexion(d, ex)                      # fuera de la huella y de lo que se manda al servidor
                apuntar_capacidades(d, ex, ex.get("capacidades"))     # salvo en uno que tenga sus capacidades (contenido en línea)
    pendientes = []                                              # lugares de los mods, que se colocan cuando ya están todas las localidades
    for c in d["mapas"]:
        if isinstance(c, dict) and "bloques" in c:
            c["bloques"] = normalizar_bloques(c["bloques"], d["errores_mods"], c.get("id", "?"))
    cargados = []                                                # la ficha de cada mod cargado: va en las partidas guardadas (ficha_mod.py)
    if con_mods and os.path.isdir(rutas.MODS):
        from . import cifrado
        secciones_mod = ("armas", "objetos", "vehiculos", "carreras", "misiones", "comidas", "personajes") + SECCIONES_VIDA + gente.SECCIONES[1:] + SECCIONES_PRIVADAS + SECCIONES_FERROCARRIL + SECCIONES_OCIO + SECCIONES_ACUSTICA + SECCIONES_LIMPIEZA + SECCIONES_IGLESIAS + SECCIONES_ESTADIO + SECCIONES_TRABAJOS_MUNDO + SECCIONES_MUSEOS + SECCIONES_JUSTICIA + SECCIONES_TALLERES + SECCIONES_TACTICA + SECCIONES_BANDA_PROPIA + SECCIONES_VEHICULOS_CALLE + SECCIONES_VIDA_PROT + SECCIONES_MEJORAS + SECCIONES_TRUCOS + SECCIONES_FORO_183 + SECCIONES_ALIENTO_MOTOS + SECCIONES_SERVIDOR_SOCIAL + SECCIONES_MENTE_VIDA + SECCIONES_ACCESIBILIDAD + SECCIONES_FORO_183C + SECCIONES_AGENDA_AYUDAS + SECCIONES_FAMILIA + SECCIONES_OCIO_MESA + SECCIONES_CRIMEN_MEMORIA + SECCIONES_MUNDO_CUENTA + SECCIONES_PODER + SECCIONES_GOLPES_OFICIOS + SECCIONES_MUDANZA + SECCIONES_FAMILIA_PELIGRO + SECCIONES_FAMILIA_VIDA + SECCIONES_SOCIAL_FORO + SECCIONES_FORO_BANDA + SECCIONES_JOYERIA + SECCIONES_CONSTRUCTOR + SECCIONES_ALCALDIA +SECCIONES_PORTATIL + SECCIONES_CAOS + SECCIONES_POLICIA_GOLPES + SECCIONES_VIDA_COTIDIANA + SECCIONES_INQUILINOS + SECCIONES_EVOLUCION + SECCIONES_CARRETERA + SECCIONES_CONTENIDO_EN_LINEA
        secciones_mod += SECCIONES_TIENDAS_CASA + SECCIONES_BANDA_AJENA + SECCIONES_OFICIOS_OIDO + SECCIONES_COMISARIA + SECCIONES_COCINA + SECCIONES_AMPLIAR + SECCIONES_CURSOS_VACACIONES + SECCIONES_FAMILIA_MAS + SECCIONES_PAREJA_DIA + SECCIONES_GRUPO
        secciones_mod += SECCIONES_CLASIFICACIONES
        secciones_mod += SECCIONES_SUENOS_NOCHE + SECCIONES_MARLI + SECCIONES_VIDA_HONRADA + SECCIONES_VIDA_CIVICA + SECCIONES_ESTILOS + SECCIONES_ALMACENES + SECCIONES_RELACIONES + SECCIONES_NATURALEZA + SECCIONES_REGLAS_MUNDO + SECCIONES_AVISOS_MOVIL + SECCIONES_VIDA_COMUN
        secciones_mod += SECCIONES_CLASIFICACIONES + SECCIONES_CALLE_CIELO + SECCIONES_MAR_ABIERTO
        secciones_mod += SECCIONES_SUENOS_NOCHE + SECCIONES_MARLI + SECCIONES_VIDA_HONRADA + SECCIONES_VIDA_CIVICA + SECCIONES_ESTILOS + SECCIONES_ALMACENES + SECCIONES_RELACIONES + SECCIONES_NATURALEZA
        nombres = sorted(os.listdir(rutas.MODS))
        choques = choques_mods.Choques()                         # de dónde viene cada entrada, para avisar de lo que se pisa (issues 180 y 182)
        choques.juego(d)
        leidos = []
        for nombre in nombres:
            if not nombre.lower().endswith((".json", rutas.EXT_MOD)):
                continue
            ruta_mod = os.path.join(rutas.MODS, nombre)
            base_nombre, ext = os.path.splitext(nombre)
            gemelo = base_nombre + (rutas.EXT_MOD if ext.lower() == ".json" else ".json")
            if gemelo in nombres:
                # El mismo mod dos veces, escrito a mano (.json) y guardado con el editor (.pbm): antes se cargaban los dos y
                # ganaba siempre el .pbm, aunque lo último que tocaste fuera el .json. Vale el más reciente, y se dice.
                try:
                    mas_nuevo = os.path.getmtime(ruta_mod) >= os.path.getmtime(os.path.join(rutas.MODS, gemelo))
                except OSError:
                    mas_nuevo = True
                if not mas_nuevo:
                    d["errores_mods"].append(tr('{nombre} y {gemelo} son el mismo mod: se usa {gemelo}, que es el más reciente. Borra o aparta el otro.').format(nombre=nombre, gemelo=gemelo))
                    continue
            if cifrado.COMPILADO and not cifrado.esta_cifrado(ruta_mod):
                # en el juego que se reparte solo valen los mods guardados con el editor
                d["errores_mods"].append(tr('{nombre} está escrito a mano y no se ha cargado. Ábrelo con el editor de mods y guárdalo: el editor lo deja protegido y listo para usar').format(nombre=(nombre)))
                continue
            try:
                mod = _leer_json(ruta_mod)
            except (OSError, ValueError) as e:
                d["errores_mods"].append(f"{nombre}: {e}")
                continue
            leidos.append((nombre, mod))
        ids = {ficha_mod.ident(mod, nombre) for nombre, mod in leidos}      # «requiere» e «incompatible» valen con el id de la ficha
        for nombre, mod in leidos:
            problema = problema_de_forma(mod, nombre, secciones_mod) or mundo_abierto.problema_mod(
                mod, nombre, nombres, VERSION, ids)       # la forma (issue 122, B8g) y su ficha: requiere, incompatible, juego_min (1.8.5)
            if problema:
                d["errores_mods"].append(problema)
                continue
            for mi in mod.get("misiones", []):                  # el reparto de sus misiones (issue 175): se avisa y se juega igual
                d["errores_mods"] += [f"{nombre}: {e}" for e in reparto.problemas(mi, d)[0]]
            d["errores_mods"] += campos_mods.sin_uso(nombre, mod)   # lo que el mod trae y el juego no lee (issue 176)
            d["errores_mods"] += [e for e in (ficha_mod.problema_id(mod, nombre),) if e]
            choques.empezar(nombre, mod, ficha_mod.ident(mod, nombre))
            cargados.append(ficha_mod.ficha(mod, nombre))
            if isinstance(mod.get("info"), dict) and (mod["info"].get("sin_conexion") or mod["info"].get("capacidades")):
                apuntar_sin_conexion(d, mod)
                apuntar_capacidades(d, mod, mod["info"].get("capacidades"))
            for nuevo in mod.get("gente", []) if isinstance(mod.get("gente", []), list) else []:      # las listas de la gente se suman, o se sustituyen si el mod lo pide
                ambito.poner_gente(d["gente"], nuevo, gente.fusionar_gente)      # con «mapas», «epocas» o «perfil», aparte (ambito.py)
            for clave in secciones_mod:                          # cada entrada sustituye a la de su id y su ámbito, o se añade (ambito.py)
                for nuevo in mod.get(clave, []):
                    ambito.poner(d[clave], nuevo, clave, choques)
            for clave in ("personas", "actividades", "regalos", "sustancias"):
                for nuevo in mod.get(clave, []):
                    lista = d["adultos"].setdefault(clave, [])
                    choques.anotar(clave, nuevo.get("id"))
                    pos = next((k for k, x in enumerate(lista) if x.get("id") == nuevo.get("id")), None)
                    if pos is None:
                        lista.append(nuevo)
                    else:
                        lista[pos] = nuevo
            for nuevo in mod.get("peces", []):
                if not isinstance(nuevo, dict):
                    continue
                pos = next((k for k, x in enumerate(d["peces"]) if isinstance(x, dict) and x.get("nombre") == nuevo.get("nombre")), None)
                if pos is None:
                    d["peces"].append(nuevo)
                else:
                    d["peces"][pos] = nuevo              # mismo nombre: sustituye al pez de serie, como el resto de secciones
            for nuevo in mod.get("mapas", []):
                if not isinstance(nuevo, dict):
                    continue
                nuevo.setdefault("lugares", [])
                if "bloques" in nuevo:
                    nuevo["bloques"] = normalizar_bloques(nuevo["bloques"], d["errores_mods"], tr('{nombre}, localidad {mapa}').format(nombre=nombre, mapa=nuevo.get("id", "?")))
                pos = next((k for k, x in enumerate(d["mapas"]) if x.get("id") == nuevo.get("id")), None)
                for l in nuevo["lugares"] if isinstance(nuevo["lugares"], list) else []:
                    choques.lugar(nuevo.get("id"), l.get("id") if isinstance(l, dict) else None)
                if pos is None:
                    d["mapas"].append(nuevo)
                    d["mapas_de_mod"][str(nuevo.get("id"))] = nombre      # para las conexiones «solo con las del mismo mod» (conexiones_localidades.py)
                elif "avenidas" not in nuevo and "islas" not in nuevo:
                    d["mapas"][pos] = mezclar_mapa(d["mapas"][pos], nuevo)      # solo trae cambios: se mezclan
                else:
                    d["mapas"][pos] = nuevo
            for nuevo in mod.get("lugares", []):
                pendientes.append((nombre, nuevo))               # al final: su localidad puede venir en un mod que se lee después
            for k in mod.get("capitulos", {}):
                choques.anotar("capitulos", k)
            d["capitulos"].update(mod.get("capitulos", {}))
        for nombre, nuevo in pendientes:
            destino = next((x for x in d["mapas"] if x.get("id") == nuevo.get("mapa")), None)
            if destino is None:
                if nuevo.get("mapa") not in (None, "", "puerto_bravo"):
                    d["errores_mods"].append(tr('{nombre}: el lugar {lugar} es de la localidad {mapa}, que no está en ningún mod activo. Se ha puesto en Puerto Bravo.').format(
                        nombre=nombre, lugar=nuevo.get("nombre", nuevo.get("id")), mapa=nuevo.get("mapa")))
                # Puerto Bravo, tal como esté ahora: si un mod la ha cambiado, la suya (antes iba a la de serie, que ya no se usa)
                destino = next((x for x in d["mapas"] if x.get("id") == "puerto_bravo"), d["ciudad"])
            lista = destino.setdefault("lugares", [])
            choques.lugar(destino.get("id"), nuevo["id"], nombre)
            pos = next((k for k, x in enumerate(lista) if x["id"] == nuevo["id"]), None)
            if pos is None:
                lista.append(nuevo)
            else:
                lista[pos] = nuevo
        d["errores_mods"] += choques.frases(d["mapas"])
    for c in d["mapas"]:
        if isinstance(c, dict) and c.get("tipo") != "mar" and c.get("bloques"):
            revisar_bloques(c, d["errores_mods"], tr('Localidad {mapa}').format(mapa=c.get("nombre") or c.get("id", "?")))
    venta_lugares.revisar(d)                                   # los lugares de compra sin precio o sin lo que dan: no se venden, y se avisa (issue 178)
    d["errores_mods"] += tipos_lugar.revisar(d)                  # un menú que no existe, un tipo que nadie conoce (issue 174)
    d["errores_mods"] += categorias_lugar.revisar(d)             # un grupo de la lista de lugares que no existe (issues 188 y 189)
    d["errores_mods"] += salida_agua.revisar(d)                  # un embarcadero que lleva al muelle de otra localidad
    if traducir:
        from . import i18n
        i18n.traducir_datos(d)
    ambito.preparar(d, propio=traducir)                          # lo que vale donde estás, de las entradas con ámbito (issue 173)
    configurar_modulos(d)
    global _ULTIMOS_DEL_JUEGO
    if traducir:
        _ULTIMOS_DEL_JUEGO = d
        ficha_mod.apuntar(cargados)
    return d


_ULTIMOS_DEL_JUEGO = None      # los últimos datos cargados en el idioma del juego: con ellos juega la partida


def problema_de_forma(mod, nombre, secciones):
    """Por qué un mod no tiene la forma que el juego sabe mezclar, dicho en una frase; o "" si está bien. Se mira antes de
    mezclar nada: un mod a medias se salta entero y queda en errores_mods (issue 122, B8g)."""
    if not isinstance(mod, dict):
        return tr("{nombre} no se ha cargado: no tiene forma de mod, porque no empieza por un objeto entre llaves con sus secciones.").format(nombre=nombre)
    for clave in tuple(secciones) + ("gente", "personas", "actividades", "regalos", "sustancias", "peces", "lugares", "mapas"):
        if clave not in mod:
            continue
        if not isinstance(mod[clave], list):
            return tr("{nombre} no se ha cargado: la sección {seccion} tendría que ser una lista, entre corchetes.").format(nombre=nombre, seccion=clave)
        if clave != "mapas" and any(not isinstance(x, dict) for x in mod[clave]):
            return tr("{nombre} no se ha cargado: en la sección {seccion} hay algo que no es una ficha entre llaves.").format(nombre=nombre, seccion=clave)
    if any(not x.get("id") for x in mod.get("lugares", [])):
        return tr("{nombre} no se ha cargado: en la sección lugares hay un lugar sin id.").format(nombre=nombre)
    if "capitulos" in mod and not isinstance(mod["capitulos"], dict):
        return tr("{nombre} no se ha cargado: la sección capitulos tendría que ser un objeto, entre llaves.").format(nombre=nombre)
    return ""


def restaurar_configuracion():
    """Vuelve a poner los ajustes de cada parte del juego con los datos en el idioma del juego. Hace falta después de
    cargar los datos tal cual, en español (el mundo que se le manda a un servidor): esa carga configura los módulos con
    las frases sin traducir, y la radio de la policía, el fútbol y todo lo que sale de los datos se oiría en español."""
    if _ULTIMOS_DEL_JUEGO is not None:
        configurar_modulos(_ULTIMOS_DEL_JUEGO)


def configurar_modulos(d):
    """Pone al día con estos datos los ajustes y las tablas de cada parte del juego."""
    from . import calle, combustible, gente, golpes, guerra, misvehiculos, realismo, sistemas, vuelo
    combustible.configurar(d)
    sistemas.configurar(d)
    realismo.configurar(d)
    gente.configurar(d)
    misvehiculos.configurar(d)
    from . import bolsa, encuentros, imperio, mochila
    mochila.configurar(d)
    imperio.configurar(d)                                      # los negocios del crimen: pedidos, rutas, bandas y discoteca (1.8.0)
    bolsa.configurar(d)
    encuentros.configurar(d)
    calle.configurar(d)
    guerra.configurar(d)
    golpes.configurar(d)
    vuelo.configurar(d)
    from . import noches
    noches.configurar(d)
    from . import ferrocarril
    ferrocarril.configurar(d)
    from . import acrobacias, escuelas, pecios, tuneo
    tuneo.configurar(d)
    acrobacias.configurar(d)
    escuelas.configurar(d)
    pecios.configurar(d)
    from . import limpieza                                     # noqa: F401  (apunta sus ajustes al cargarse)
    from . import vehiculos_calle                              # noqa: F401  (apunta sus ajustes al cargarse)
    from . import iglesias                                     # noqa: F401  (apunta sus ajustes al cargarse)
    from . import biblioteca, estadio, universidad             # noqa: F401  (apuntan sus ajustes al cargarse)
    from . import trabajos_mundo, huerto, agroindustria, despensa_campo        # noqa: F401  (apuntan sus ajustes al cargarse)
    from . import museos                                       # noqa: F401  (apunta sus ajustes al cargarse)
    from . import justicia                                     # noqa: F401  (apunta sus ajustes al cargarse)
    from . import talleres                                     # noqa: F401  (apunta sus ajustes al cargarse)
    from . import taller_red                                   # noqa: F401  (los mecánicos entre jugadores: apunta sus ajustes al cargarse)
    from . import tactica                                      # noqa: F401  (apunta sus ajustes al cargarse)
    from . import banda_propia                                 # noqa: F401  (apunta sus ajustes al cargarse)
    from . import vida_protagonista                            # noqa: F401  (apunta sus ajustes al cargarse)
    from . import ceder, contrato_boda, divorcio, robo_guardias               # noqa: F401  (las mejoras del foro de la 1.8.2: apuntan sus ajustes al cargarse)
    from . import trucos                                       # noqa: F401  (apunta sus ajustes al cargarse)
    from . import astillero, detenidos, espectaculos, funeraria      # noqa: F401  (las mejoras del foro de la 1.8.3: apuntan sus ajustes al cargarse)
    from . import epocas                                       # noqa: F401  (las épocas, 1.8.4: apunta sus ajustes al cargarse)
    from . import aliento, motos, pasajeros                    # noqa: F401  (cansarse al correr, caerse de la moto y las puertas: apuntan sus ajustes al cargarse)
    from . import accesibilidad                                # la velocidad del juego, el tiempo de más y los reflejos (1.8.3): apunta sus ajustes al cargarse
    from . import amenazas, orientacion, volante               # noqa: F401  (la orientación, el volante y el combate de oído de la 1.8.3: apuntan sus ajustes al cargarse)
    from . import agenda, ayudas_juego, baja_vision, marcadores      # noqa: F401  (la agenda, los marcadores y las ayudas de la 1.8.3: apuntan sus ajustes al cargarse)
    from . import familia                                      # noqa: F401  (los hijos: apunta sus ajustes al cargarse)
    from . import ocio_mesa, karaoke, torneos, guardar_escaso  # noqa: F401  (juegos de mesa, karaoke, torneos y modo de guardar, 1.8.3: apuntan sus ajustes al cargarse)
    from . import testigos, rivales, pruebas_crimen, rumores, conspiraciones, mercado_semana, vigilancia, grupos_ciudad      # noqa: F401  (el crimen tiene memoria, 1.8.3: apuntan sus ajustes al cargarse)
    from . import agente, ajustes, alquiler, atracos, bolsa, capo, compra, contratos, convivencia, dependiente, desguace, domicilio, encuentros, escolta, honrado, locales, mochila, necesidades, ocio, pactos, persecucion, reacciones, recompensas, reconquista, vestuario      # noqa: F401  (cada uno apunta sus ajustes al cargarse)
    from . import defensa                                      # noqa: F401  (el gas pimienta: apunta sus ajustes al cargarse)
    from . import ventanillas, desarme                         # noqa: F401  (las ventanillas y desarmar, 1.8.5, foro 976: apuntan sus ajustes al cargarse)
    from . import noqueo                                       # noqa: F401  (noquear, reducir y el 112: apunta sus ajustes al cargarse)
    from . import votar, bano                                  # noqa: F401  (votar y la mesa, ir al baño: 1.8.5, issue 114)
    from . import muelle_gente                                 # noqa: F401  (lo que publican los tuyos en El Muelle: 1.8.5, foro 979)
    from . import esquiva                                      # noqa: F401  (la persona que no se deja conquistar: 1.8.5, foro 999 a 1001)
    from . import aspecto_gente                                # noqa: F401  (cómo es la gente: issue 213, 1.8.8)
    from . import banco_intereses, joyas_puestas, arsenal_banda, ascensos, apagones, sedes_banda      # noqa: F401  (foro 1012 y 1013, 1.8.5: apuntan sus ajustes al cargarse)
    from . import taller_modelos, avisos_juego
    formato.configurar(d)                                      # la moneda de donde estás (issue 186)
    venta_lugares.configurar(d)                                # qué les hace falta a los lugares de compra para venderse (issue 178)
    taller_modelos.configurar(d)                               # los modelos y las mejoras del taller de armas (1.8.5, foro 1012)
    avisos_juego.configurar(d)                                 # los retos de la semana (1.8.5)
    from . import seguridad_privada
    seguridad_privada.configurar(d)                            # los escalones de la seguridad contratada (1.8.5)
    from . import habilidades_mas, negocios_vida, mascotas_mas, desgaste, mercado_vivo, mercado_precios, afluencia, tratos_hampa, coaliciones, asociacion_bandas, banda_ajena_datos, grupo_datos, locales_perdidos      # noqa: F401
    grupo_datos.configurar(d)                                  # los traslados del grupo
    banda_ajena_datos.configurar(d)                            # los rangos, los encargos y lo demás de la banda en la que entras
    habilidades_mas.configurar(d)                              # los talentos (1.8.5)
    negocios_vida.configurar(d)                                # las especialidades de los negocios (1.8.5)
    from . import vida_honrada, plantilla_oficina, licitaciones, charla_pasajeros, puesto_mercado, turnos_base      # noqa: F401  (apuntan sus ajustes al cargarse)
    turnos_base.configurar(d)                                  # la carta y la clientela de los turnos de cocinero y de camarero
    from . import empresa_oficio, oido_datos                   # noqa: F401  (empresa_oficio apunta sus ajustes al cargarse)
    oido_datos.configurar(d)                                   # los oficios que se trabajan de oído y lo que trae cada turno
    vida_honrada.configurar(d)                                 # los rasgos, los concursos, las empresas, las charlas y los datos
    from . import localidades_mods, mundo_abierto, novatos, calle_ausencia, rodeos       # noqa: F401  (localidades_mods y calle_ausencia apuntan sus ajustes al cargarse)
    mundo_abierto.configurar(d)                                # lo que abre cada localidad (1.8.5)
    from . import casa_hijos, gato_casa
    gato_casa.configurar(d)                                    # los juegos y los trucos del gato
    from . import banda_heridos, ninera, ropa_hijos, carretera, carretera_a_pie, parque_rampas, suenos_noche, voluntad, tiempo_real, coche_funebre, sepulturero, carpinteria_ataudes, funeraria_propia, marli, vida_civica, estilos, produccion_legal, adicciones_pareja, pareja_complice, conocidos_mas, padrinos, naturaleza, dinero_movimientos, avisar, perfil_juego, por_contestar, casa_encargo, sucesos_entorno, pareja_altibajos, pareja_banda, encargos_caza, rastreo_caza, caza_mayor, caza_furtiva, vida_en_casa      # noqa: F401  (apuntan sus ajustes al cargarse; vida_civica, los de emergencias, juicios_orales e informante)
    from . import clientela, negocios_mas, tragaperras, banda_negocios, banda_viva, banda_tareas, banda_romance, banda_chofer, salud, movil_vivo, fiestas_mas, carnes, oficios_jugados, deportes, metas, alquileres, familia_prota, reglas, robo_casas, bajos_fondos, heridas, combate_mas, vehiculos_mas, negocios_vivos, pesca_mas, acuicultura, conservera, bosque, silvicultura, litoral, maquinaria_campo, criptas, ring_calle, ciudad_mas, vida_mas, mundo_vida, ganaderia, ganado_aprovecha, apicultura, riesgos_campo, campo_vida, campo_conflictos, campo_crimen, servicios_rurales, emergencias_campo, farmacia_clinica, sonido_mas, historia_mas      # noqa: F401  (adultos_ciudad y cruces llegan con oficios_jugados)  (1.8.6: issues 134, 135, 139, 140 y 141)
    from . import cursos, mar_abierto, pesca_capturas, piratas_datos, vacaciones, viaje_familia      # noqa: F401  (los cursos, los viajes y el mar: lo mismo)
    cursos.configurar(d)                                       # los cursos y las preguntas de los exámenes
    viaje_familia.configurar(d)                                # los destinos, los planes y los imprevistos de los viajes en familia
    salud.configurar(d)                                        # las enfermedades (1.8.6, issue 141)
    from . import prestigio_vivo, enfermedades_cronicas, grada, tambor_grada, partido_parado        # noqa: F401  (prestigio_vivo y los de la grada apuntan sus ajustes al cargarse)
    enfermedades_cronicas.configurar(d)                        # las enfermedades crónicas y lo que pesa cada causa
    oficios_jugados.configurar(d)                              # los oficios que se juegan (1.8.6, issue 141)
    metas.configurar(d)                                        # las metas de vida (1.8.6, issue 141)
    familia_prota.configurar(d)                                # la familia del protagonista (1.8.6, issue 141)
    from . import acciones_lugar, sucesos_fases
    sucesos_fases.configurar(d)                                # los sucesos que duran varios días
    acciones_lugar.configurar(d)                               # las acciones de los sitios escritas en los datos
    reglas.configurar(d)                                       # las reglas del mundo (1.8.6, issues 146 a 148)
    produccion_legal.configurar(d)                             # las plantas que producen para tus tiendas (produccion_legal.py)
    dinero_movimientos.configurar(d)                           # de qué parte del juego viene cada movimiento de dinero
    perfil_juego.configurar(d)                                 # solo acción, vida completa o a mi gusto
    avisar.configurar(d)                                       # qué avisos son urgentes y cuáles esperan respuesta
    naturaleza.configurar(d)                                   # los entornos y los animales de la naturaleza (issue 203)
    encargos_caza.configurar(d)                                # los encargos del coto (encargos_caza.py)
    sucesos_entorno.configurar(d)                              # los entornos de los sucesos callejeros: la ciudad, el campo, el mar
    casa_encargo.configurar(d)                                 # las casas por encargo, llave en mano (issue 203)
    robo_casas.configurar(d)                                   # las casas que se roban (1.8.6, issue 143)
    negocios_mas.configurar(d)                                 # los negocios nuevos (1.8.6, issue 135)
    tragaperras.configurar(d)                                  # las tragaperras de cada sitio (1.8.6, issue 135)
    sepulturero.configurar(d)                                  # las tareas del cementerio (issue 168)
    carpinteria_ataudes.configurar(d)                          # las maderas, los pasos y las piezas del taller de ataúdes (issue 168)
    ropa_hijos.configurar(d)                                   # la ropa de los hijos (1.8.5, issue 114)
    from . import golpes_oficios                               # noqa: F401  (golpes, oficios y encargos, 1.8.3: sus módulos apuntan sus ajustes al cargarse)
    from . import joyeria                                      # noqa: F401  (la joyería, 1.8.4: apunta sus ajustes al cargarse)
    from . import constructor                                  # noqa: F401  (el modo constructor, 1.8.4, issue 91: apunta sus ajustes al cargarse)
    from . import alcaldia                                     # noqa: F401  (ser alcalde o alcaldesa, 1.8.4, issue 87: apunta sus ajustes al cargarse)
    from . import policia_golpes                               # noqa: F401  (la policía en los golpes, 1.8.4, issue 90: apunta sus ajustes al cargarse)
    from . import suplantacion                                 # noqa: F401  (el disfraz de policía y la placa robada, 1.8.4, foro: apunta sus ajustes al cargarse)
    from . import caos                                         # noqa: F401  (el caos, 1.8.4, issue 92: apunta sus ajustes al cargarse)
    from . import inquilinos_trato                             # noqa: F401  (el trato con tus inquilinos, 1.8.4, foro: apunta sus ajustes al cargarse)
    from . import portatil                                     # noqa: F401  (el ordenador portátil, 1.8.4: apunta sus ajustes al cargarse)
    from . import social_red                                   # noqa: F401  (la calle entre jugadores en un servidor, 1.8.3: apunta sus ajustes al cargarse)
    from . import familia_peligro                              # noqa: F401  (tu familia en peligro, issue 83: apunta sus ajustes al cargarse)
    from . import llevar_conocido, coche_pareja, suenos, dormir_calle, contactos_carcel, agresion_social      # noqa: F401  (la vida social del foro, 1.8.3: apuntan sus ajustes al cargarse)
    from . import foro_banda, proteccion_barrios, prestamo_vehiculos, tareas_grupo, antiguo_dueno, reserva_policia, duracion_dia, policia_equipo, academia_policia, policia_dureza      # noqa: F401  (tu banda y tu placa, 1.8.3: apuntan sus ajustes al cargarse)
    from . import ampliar_negocios, ataudes_distancia, cabina_pintura, cocina_negocios, cuenta_negocio, encargos_comida, encargos_taller, gasolinera_propia, pagar_de      # noqa: F401  (tus negocios: apuntan sus ajustes al cargarse)
    from . import contrabando_pesado                           # noqa: F401  (el contrabando en los tráileres: apunta sus ajustes al cargarse)
    from . import agronomia, sanidad_cultivos, registro_productos, certificacion_campo, agua_campo     # noqa: F401  (el campo: apuntan sus ajustes al cargarse)
    from . import ambiente_barrios, ambiente_interiores, transporte, asaltos, aviso_112, aviso_pendientes, captura, cara_tapada, cielo_ambiente, fuego_vecino, gente_conocida, helicoptero_ataque, huida_agua, mascaras, nombres_gente, temblores      # noqa: F401  (la calle y el cielo: apuntan sus ajustes al cargarse)
    from . import calabozo, turno_comisaria                    # la comisaría por dentro: apuntan sus ajustes al cargarse
    ajustes.configurar_todos(d)
    calabozo.configurar(d)                                     # cómo es cada detenido y sus antecedentes
    turno_comisaria.configurar(d)                              # los casos del mostrador
    mascaras.configurar(d)                                     # con qué taparse la cara
    from . import acustica                                       # cómo suena el mundo: grupos, ecos, suelas, lluvia y locales
    acustica.configurar(d)
    ambiente_interiores.configurar(d)                          # el ambiente de dentro de cada clase de sitio
    limpieza.configurar(d)                                     # las zonas de agua y la basura que se recoge (issue 67)
    vehiculos_calle.configurar(d)                              # las clases de masa de los vehículos y las lesiones de los atropellos
    iglesias.configurar(d)                                     # las iglesias, los sermones, los pecados, las penitencias y la congregación
    divorcio.configurar(d)                                     # los regímenes del matrimonio y los abogados del divorcio (1.8.2)
    estadio.configurar(d)                                      # las ligas del Atlético Bravo
    universidad.configurar(d)                                  # las carreras de la universidad
    biblioteca.configurar(d)                                   # los libros de la biblioteca
    trabajos_mundo.configurar(d)                               # la mina, el campo y el ferry (issue 68)
    huerto.configurar(d)                                       # las hortalizas y los frutales de la granja
    agroindustria.configurar(d)                                # las recetas del obrador
    piratas_datos.configurar(d)                                # las tripulaciones, los rangos y los barcos que se abordan
    litoral.configurar(d)                                      # el marisco, las algas y lo que se elabora con ellas
    cocina_negocios.configurar(d)                              # los ingredientes, los platos y los proveedores de tus cocinas
    despensa_campo.configurar(d)                               # qué producto de la granja entra en la cesta de casa
    ganaderia.configurar(d)                                    # las especies de ganado de la granja y sus enfermedades
    silvicultura.configurar(d)                                 # los aprovechamientos del bosque y sus recetas
    campo_crimen.configurar(d)                                 # los encargos de sabotaje del campo
    maquinaria_campo.configurar(d)                             # el tractor y la cosechadora de la granja
    servicios_rurales.configurar(d)                            # las labores del voluntariado del pueblo
    emergencias_campo.configurar(d)                            # las emergencias del campo
    museos.configurar(d)                                       # los museos, sus salas y piezas, los grupos, las exposiciones y los recuerdos del padre
    justicia.configurar(d)                                     # los cargos, los abogados, los jueces, los juzgados, los presos y la fuga
    talleres.configurar(d)                                     # los talleres, las averías, las herramientas, las piezas y los clientes (issue 72)
    tactica.configurar(d)                                      # lo que se ve en los coches, las mercancías, los contactos y los barrios (1.8.1)
    banda_propia.configurar(d)                                 # los rangos y las sedes de tu banda (issue 73)
    vida_protagonista.configurar(d)                            # cortes, tatuajes, estudios, la tele, la consola, la red, las citas y los trabajos a dos (issue 60)
    trucos.configurar(d)                                       # la lista de trucos, sus categorías y sus armas (1.8.2)
    astillero.configurar(d)                                    # las mejoras del astillero para tu barco (1.8.3)
    espectaculos.configurar(d)                                 # las salas y la cartelera del teatro y los conciertos (1.8.3)
    accesibilidad.configurar(d)                                # los perfiles de ayudas del asistente del primer arranque (1.8.3)
    agenda.configurar(d)                                       # las ideas para ahora de la agenda del móvil (1.8.3)
    baja_vision.configurar(d)
    from . import mascotas
    mascotas.configurar(d)                                     # las mascotas que se pueden perder (1.8.3, issue 82)
    from . import perros
    perros.configurar(d)                                       # las razas de perro y su adiestramiento (1.8.4, foro)
    from . import mudanza
    mudanza.configurar(d)                                      # mudarte a casa de tu pareja: números, frases, viviendas y normas (1.8.3, issue 83)
    from . import familia_peligro
    familia_peligro.configurar(d)                              # los avisos de la escalada cuando tu familia está en peligro (1.8.3, issue 83)
    from . import familia_vida, nietos, ninera_fija, padre_vivo
    for modulo in (ninera_fija, nietos, padre_vivo):
        modulo.configurar(d)                                   # quien busca trabajo de niñera, los nietos y los textos del padre vivo
    familia_vida.configurar(d)                                 # las salidas en familia y la vida de los hijos adultos (1.8.4, issue 96)
    suenos.configurar(d)                                       # los sueños de la gente (1.8.3, social_foro.json)
    dormir_calle.configurar(d)                                 # los sitios donde se duerme en la calle (1.8.3, social_foro.json)
    contactos_carcel.configurar(d)                             # lo que cuenta cada preso de su vida fuera (1.8.3, justicia.json)
    social_red.configurar(d)                                   # las frases de las notas, los artículos de la lonja, el mercado y los sucesos (1.8.3)
    joyeria.configurar(d)                                      # los materiales de la mina y las piezas de la joyería (1.8.4)
    constructor.configurar(d)                                  # las parcelas, las oficinas, los edificios, las estancias, la obra y los planos (1.8.4, issue 91)
    from . import alcaldia
    alcaldia.configurar(d)                                     # las localidades, promesas, obras, crisis y demás de la alcaldía (1.8.4, issue 87)
    golpes_oficios.configurar(d)                               # puntos, planes, uniformes, rivales, grabaciones, casos, sitios, recados, rituales, asignaturas y pilotos (1.8.3)
    from . import mente, vida_sigue
    mente.configurar(d)                                        # las voces interiores, los pensamientos y las formas de afrontar el estrés (1.8.3)
    vida_sigue.configurar(d)                                   # los temas de los gustos y las manchas de la ropa (1.8.3)                                  # los colores de la ventana para baja visión (1.8.3)
    familia.configurar(d)                                      # las etapas de los hijos y los momentos con ellos (1.8.3)
    ocio_mesa.configurar(d)                                    # cuánto se equivoca cada nivel de los rivales de los juegos de mesa (1.8.3)
    from . import crimen_memoria
    crimen_memoria.configurar(d)                               # los sucesos, los apodos de los rivales, los patrones de los receptadores y los grupos (1.8.3)
    from . import mundo_cuenta
    mundo_cuenta.configurar(d)                                 # narradores, tiempos, estaciones, fiestas, titulares, blancos, llamadas, hitos y títulos (1.8.3)
    from . import poder, politica
    poder.configurar(d)                                        # las personas con poder, sus secretos y relevos, los caracteres y los favores (1.8.3)
    politica.configurar(d)                                     # los programas de los candidatos y las ordenanzas del pleno (1.8.3)
    from . import foro_banda
    foro_banda.configurar(d)                                   # niveles de protección, vehículos y destinos, caracteres de los dueños y encargos especiales (1.8.3)
    return d


# El sonido de cada tipo de lugar, si el lugar no dice el suyo (también los tipos que declaran los mods: tipos_lugar.py)
SONIDOS_TIPO = {
    "casa": "lugar_casa", "bar": "lugar_bar", "tienda": "lugar_tienda", "farmacia": "lugar_hospital",
    "comisaria": "lugar_comisaria", "hospital": "lugar_hospital", "armeria": "lugar_armeria",
    "periodico": "lugar_periodico", "pizzeria": "lugar_comida", "comida": "lugar_comida",
    "taxi": "lugar_taxi", "casino": "lugar_casino", "taller": "lugar_taller",
    "desguace": "lugar_taller", "negocio": "lugar_bar", "carrera": "lugar_taxi",
    "banco": "lugar_banco", "gimnasio": "lugar_gimnasio", "ropa": "lugar_tienda", "cine": "lugar_cine",
    "hotel": "lugar_casa", "concesionario": "lugar_taller", "nautica": "lugar_embarcadero",
    "estacion": "lugar_estacion", "embarcadero": "lugar_embarcadero", "muelle": "lugar_boya",
    "salida": "lugar_salida", "loteria": "lugar_tienda", "empenos": "lugar_banco", "pescaderia": "lugar_comida",
    "taberna": "lugar_bar", "pesca": "lugar_boya", "helipuerto": "lugar_helipuerto",
    "protectora": "lugar_protectora", "feria": "lugar_casino", "tesoro": "lugar_boya", "club": "lugar_club", "proveedor": "lugar_proveedor",
    "empleo": "lugar_empleo", "academia": "lugar_academia", "ong": "lugar_ong",
    "tranvia": "lugar_tranvia", "tren": "lugar_tren", "aeropuerto": "lugar_aeropuerto",
    "exportacion": "lugar_taller", "taller_armas": "lugar_taller",
}


class Lugar:
    cambiado = None            # función(id de barrio): ¿ha dejado el barrio de ser de la banda de siempre? La pone la partida

    def __init__(self, d, mundo):
        self.d = d
        self.id = d["id"]
        self._nombre = d["nombre"]
        self.tipo = d["tipo"]
        self._desc = d.get("desc", "")
        self.mapa = mundo.id
        self.barrio_id = None
        self._situar(d, mundo)
        if d.get("nombre_conquistado") or d.get("desc_conquistado"):
            try:
                self.barrio_id = mundo.barrio(self.x, self.y)["id"]
            except (AttributeError, KeyError, IndexError, TypeError):
                pass

    def _de_otros(self):
        return self.barrio_id is not None and Lugar.cambiado is not None and bool(Lugar.cambiado(self.barrio_id))

    @property
    def nombre(self):
        """El nombre del lugar. Si nombra a la banda del barrio y el barrio ya es de otro, el que digan los datos para entonces."""
        return self.d["nombre_conquistado"] if self.d.get("nombre_conquistado") and self._de_otros() else self._nombre

    @nombre.setter
    def nombre(self, v):
        self._nombre = v

    @property
    def desc(self):
        return self.d["desc_conquistado"] if self.d.get("desc_conquistado") and self._de_otros() else self._desc

    @desc.setter
    def desc(self, v):
        self._desc = v

    def _situar(self, d, mundo):
        bi, bj = d.get("bloque", (0, 0))
        if "bloque" not in d:
            self.x, self.y = float(d["xy"][0]), float(d["xy"][1])
        elif "xy" in d:
            self.x = bi * B + ACERA + d["xy"][0]
            self.y = bj * B + ACERA + d["xy"][1]
        else:
            pos = d.get("pos", 36)
            lado = d.get("lado", "S")
            if lado == "S":
                self.x, self.y = bi * B + ACERA + pos, bj * B + 7.5
            elif lado == "N":
                self.x, self.y = bi * B + ACERA + pos, (bj + 1) * B - 7.5
            elif lado == "O":
                self.x, self.y = bi * B + 7.5, bj * B + ACERA + pos
            else:
                self.x, self.y = (bi + 1) * B - 7.5, bj * B + ACERA + pos
        self.sonido = d.get("sonido") or SONIDOS_TIPO.get(self.tipo, "lugar_generico")

    def get(self, k, defecto=None):
        return self.d.get(k, defecto)


def _hueco(lugares, bloque, lado, pos):
    """Una posición de fachada libre en esa manzana: si la pedida está ocupada, se prueba con otras."""
    ocupadas = [int(l.get("pos", 36)) for l in lugares if tuple(l.get("bloque", (-1, -1))) == tuple(bloque) and l.get("lado", "S") == lado and "xy" not in l]
    for p in (pos, 62, 18, 76, 48, 30, 8):
        if all(abs(p - o) >= 13 for o in ocupadas):
            return p
    return pos


def completar_transporte(c):
    """Añade a una localidad el transporte público que le corresponde, si el mapa no trae el suyo:

    - en las ciudades, paradas de tranvía repartidas por todos los barrios, para moverse dentro de la ciudad;
    - en las localidades a las que se llega por carretera, una estación de tren, para ir a otras localidades;
    - en las ciudades, un aeropuerto en las afueras, para los trayectos largos;
    - en los pueblos a los que se llega por carretera, un aeródromo: una pista corta a la que llegan avionetas.

    Un mod puede poner sus propias paradas, su estación o su aeropuerto con esos tipos de lugar: entonces no se añade nada
    de ese tipo. Y puede quitarlo todo con "transporte": false en el mapa.
    """
    if c.get("tipo") == "mar" or c.get("transporte") is False or "avenidas" not in c:
        return
    lugares = c.setdefault("lugares", [])
    tipos = {l.get("tipo") for l in lugares}
    mid = c.get("id", "puerto_bravo")
    nx, ny = len(c["avenidas"]) - 1, len(c["calles"]) - 1            # manzanas a lo ancho y a lo alto
    ciudad = c.get("tipo", "ciudad") == "ciudad"
    por_tierra = "salida" in tipos
    if ciudad and "tranvia" not in tipos:
        n = 0
        for b in c.get("barrios", []):
            i0, i1, j0, j1 = b["i"][0], min(b["i"][1], nx - 1), b["j"][0], min(b["j"][1], ny - 1)
            esquinas = [((i0, j0), "S")] + ([((i1, j1), "N")] if (i1, j1) != (i0, j0) else [])
            for (bi, bj), lado in esquinas:
                n += 1
                calle = c["calles"][bj if lado == "S" else bj + 1]
                lugares.append({"id": f"{mid}_tranvia_{n}", "nombre": tr('Parada de tranvía de {calle}, en {nombre}').format(calle=(calle), nombre=(b['nombre'])), "tipo": "tranvia", "bloque": [bi, bj], "lado": lado,
                                "pos": _hueco(lugares, (bi, bj), lado, 62),
                                "desc": tr('Una marquesina con un banco y el cartel de la línea. El tranvía recorre {nombre} parando en todos los barrios.').format(nombre=(c['nombre']))})
        # el orden de la línea: dando la vuelta a la ciudad. Queda escrito en cada parada, para poder cambiarlo a mano
        nuevas = [l for l in lugares if l.get("tipo") == "tranvia"]
        pos = {l["id"]: (l["bloque"][0] * B + ACERA + l["pos"], l["bloque"][1] * B + (7.5 if l["lado"] == "S" else B - 7.5)) for l in nuevas}
        cx = sum(x for x, _ in pos.values()) / len(pos)
        cy = sum(y for _, y in pos.values()) / len(pos)
        for k, l in enumerate(sorted(nuevas, key=lambda l: (math.atan2(pos[l["id"]][1] - cy, pos[l["id"]][0] - cx), l["id"])), 1):
            l["orden"] = k
    if por_tierra and "tren" not in tipos:
        bus = next((l for l in lugares if l.get("tipo") == "estacion" and "bloque" in l), None)
        bloque = tuple(bus["bloque"]) if bus else (0, 0)
        lado = {"S": "N", "N": "S", "E": "O", "O": "E"}.get(bus.get("lado", "S"), "N") if bus else "S"
        lugares.append({"id": f"{mid}_tren", "nombre": tr('Estación de tren de {nombre}').format(nombre=(c['nombre'])), "tipo": "tren", "bloque": list(bloque), "lado": lado,
                        "pos": _hueco(lugares, bloque, lado, 45),
                        "desc": tr("Un andén, una taquilla y el panel de salidas. De aquí salen los trenes a las demás localidades a las que se llega por tierra.")})
    if ciudad and "aeropuerto" not in tipos:
        esquinas = [(0, 0), (nx - 1, 0), (0, ny - 1), (nx - 1, ny - 1)]
        bloque = min(esquinas, key=lambda e: sum(1 for l in lugares if tuple(l.get("bloque", (-1, -1))) == e))      # la esquina más despejada de las afueras
        lado = "S" if bloque[1] == 0 else "N"
        lugares.append({"id": f"{mid}_aeropuerto", "nombre": tr('Aeropuerto de {nombre}').format(nombre=(c['nombre'])), "tipo": "aeropuerto", "bloque": list(bloque), "lado": lado,
                        "pos": _hueco(lugares, bloque, lado, 45), "precio": 180,
                        "desc": tr("En las afueras: una terminal pequeña, una pista y un hangar. Salen aviones de pasajeros a las otras ciudades, y se alquilan avionetas y helicópteros.")})
    if not ciudad and por_tierra and "aeropuerto" not in tipos:
        esquinas = [(0, 0), (nx - 1, 0), (0, ny - 1), (nx - 1, ny - 1)]
        bloque = min(esquinas, key=lambda e: sum(1 for l in lugares if tuple(l.get("bloque", (-1, -1))) == e))
        lado = "S" if bloque[1] == 0 else "N"
        lugares.append({"id": f"{mid}_aerodromo", "nombre": tr('Aeródromo de {nombre}').format(nombre=(c['nombre'])), "tipo": "aeropuerto", "aerodromo": True, "bloque": list(bloque), "lado": lado,
                        "pos": _hueco(lugares, bloque, lado, 45), "precio": 120,
                        "desc": tr("A las afueras: una pista corta de tierra, una manga de viento y una caseta. Llegan y salen avionetas de línea, y se alquilan avionetas.")})


def crear_mapas(datos):
    """Construye todos los mapas del juego: {id: Mundo}."""
    mapas = {}
    for c in datos["mapas"]:
        try:
            m = Mar(c) if c.get("tipo") == "mar" else Mundo(c)
            m.de_mod = datos.get("mapas_de_mod", {}).get(m.id)
            mapas[m.id] = m
        except (KeyError, ValueError, TypeError, IndexError) as e:
            datos["errores_mods"].append(tr('mapa {get}: {e}').format(get=(c.get('id', '?')), e=(e)))
    tipos_lugar.aplicar(mapas, datos)                          # los tipos de lugar que declaran los mods (issue 174)
    cajas = {c.get("id"): c.get("busqueda", 2) for c in datos.get("cajas_locales", []) if isinstance(c, dict)}
    for aviso in policia_mapa.avisos(mapas.values(), cajas):      # una localidad sin policía con un banco (issue 177)
        registro.aviso("mods", aviso)
    return mapas


def ambiente_general(c):
    """El fondo propio de una localidad, que suena debajo del de sus barrios (ambiente_barrios.py): (sonido o None, volumen de
    0 a 1 respecto al de los barrios). En los datos el volumen va por ciento; si falta o no vale, el 40."""
    nombre = c.get("ambiente_general")
    v = c.get("ambiente_general_volumen", 40)
    v = v if isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v <= 100 else 40
    return (nombre.strip() or None) if isinstance(nombre, str) else None, v / 100.0


class Mundo:
    ocultos = frozenset()        # los lugares que no están ahora: llevan a una localidad oculta o a una con la que no se conecta (localidades_mods.py)
    de_mod = None                # el mod que trae esta localidad; None, las del juego

    segundos_luz = 14.0                    # lo que dura cada luz de los semáforos; lo pone al día semaforos.py según la opción

    def __init__(self, c):
        if "ciudad" in c and "avenidas" not in c:
            c = c["ciudad"]
        self.id = c.get("id", "puerto_bravo")
        self.reglas = conexiones_localidades.Reglas(c)      # hasta cuándo está oculta y con qué localidades conecta
        self.tipo = c.get("tipo", "ciudad")
        self.trafico = int(c.get("trafico", 7))
        self.peatones = int(c.get("peatones", 7))
        self.perfil_policia = policia_mapa.perfil(c.get("policia", True))      # true, false o un perfil (policia_mapa.py)
        self.policia = self.perfil_policia["activa"]
        try:
            self.epoca = int(c.get("epoca") or 0) or None
        except (TypeError, ValueError):
            self.epoca = None
        # self.epoca: el año de una localidad de otro tiempo (New Calder, 1929): no se llega volando, solo por sus salidas
        self.perfil = str(c.get("perfil") or "").strip() or None      # el perfil de los datos con ámbito que usa esta localidad (ambito.py)
        self.salida_agua = str(c.get("salida_agua") or "").strip() or None      # el lugar del mar junto al que caes al tirarte al agua (salida_agua.py)
        self.guia_llegada = str(c.get("guia_llegada") or "")      # lo que el diario cuenta al llegar a otra época: qué se puede hacer allí (epocas.py, 1.8.4)
        self.sucesos = [] if c.get("sin_sucesos") else c.get("sucesos") if isinstance(c.get("sucesos"), list) else None    # los sucesos callejeros que admite; None, todos
        self.peces_solo_locales = bool(c.get("peces_solo_locales"))      # pesca: solo peces con esta localidad en «mapas» (extras.py)
        self.nombre_objeto = c.get("nombre_objeto", tr("Cinta de casete"))
        self.ambiente_general, self.ambiente_general_volumen = ambiente_general(c)
        self.nombre = c["nombre"]
        self.avenidas = c["avenidas"]
        self.calles = c["calles"]
        self.NX = len(self.avenidas)
        self.NY = len(self.calles)
        self.ancho = (self.NX - 1) * B
        self.alto = (self.NY - 1) * B
        self.barrios = c["barrios"]
        for b in self.barrios:                     # una isla sin coches puede venir sin la lista
            b.setdefault("vehiculos", [])
        self.bloques = {}
        for k, v in normalizar_bloques(c.get("bloques", {})).items():
            i, j = k.split(",")
            self.bloques[(int(i), int(j))] = v
        self._barrio_de = {}
        for b in self.barrios:
            for i in range(b["i"][0], b["i"][1] + 1):
                for j in range(b["j"][0], b["j"][1] + 1):
                    self._barrio_de[(i, j)] = b
        completar_transporte(c)
        self._vias_datos = c.get("vias")
        self.lugares = {}
        for d in c["lugares"]:
            try:
                l = Lugar(d, self)
                self._separar(l)
                self.lugares[l.id] = l
            except (KeyError, ValueError, TypeError):
                pass
        self.lugares_todos = dict(self.lugares)
        self._tender_vias()
        self._tender_tren(c)
        self.casetes = [self.punto_libre(x, y) for x, y in c.get("casetes", [])]
        self.aparcados = self._generar_aparcados() if c.get("aparcados", True) else []

    def _separar(self, l):
        """Dos lugares no pueden estar en el mismo punto: Intro solo abriría uno de los dos (pasaba con lugares que un
        mod añadía a una fachada ya ocupada). El que llega después se corre a un hueco libre de esa fachada."""
        d = l.d
        if "bloque" not in d or "xy" in d or all(math.hypot(o.x - l.x, o.y - l.y) >= 3.0 for o in self.lugares.values()):
            return
        for pos in (62, 18, 76, 48, 30, 8, 36):
            l._situar(dict(d, pos=pos), self)
            if all(math.hypot(o.x - l.x, o.y - l.y) >= 13.0 for o in self.lugares.values()):
                return
        l._situar(d, self)

    # ------------------------------------------------------------------ vías del tranvía
    def linea_tranvia(self):
        """Las paradas de tranvía, en el orden en que las recorre la línea: dando la vuelta a la ciudad."""
        paradas = [l for l in self.lugares_todos.values() if l.tipo == "tranvia"]
        if not paradas:
            return []
        if all(isinstance(l.get("orden"), (int, float)) for l in paradas):
            return sorted(paradas, key=lambda l: (l.get("orden"), l.id))        # el orden que diga cada parada
        cx = sum(l.x for l in paradas) / len(paradas)
        cy = sum(l.y for l in paradas) / len(paradas)
        return sorted(paradas, key=lambda l: (math.atan2(l.y - cy, l.x - cx), l.id))

    def _tender_vias(self):
        """Tiende las vías: un circuito que pasa por el cruce más cercano a cada parada, siguiendo calles y avenidas.

        Las vías van por el centro de la calzada. `vias` guarda cada tramo de calle que las lleva, para saber si un punto
        está sobre ellas; `via_ruta` es el circuito, punto a punto, y `via_marcas` a cuántos metros del principio para en
        cada parada.
        """
        self.vias = set()             # ("H", calle, avenida): tramo de esa calle desde esa avenida a la siguiente; ("V", avenida, calle)
        self.via_ruta, self.via_cum, self.via_marcas, self._via_de_parada = [], [], [], {}
        self.via_nodos = []           # los cruces del circuito, uno a uno
        self.via_largo = 0.0
        linea = self.linea_tranvia()
        if len(linea) < 2:
            return
        escritas = []
        for n in self._vias_datos or []:                         # el recorrido escrito en el mapa: los cruces por los que pasa
            try:
                i, j = (n["a"], n["b"]) if isinstance(n, dict) else (n[0], n[1])
                escritas.append((max(0, min(self.NX - 1, int(i))), max(0, min(self.NY - 1, int(j)))))
            except (KeyError, IndexError, TypeError, ValueError):
                continue
        # Si el mapa no trae el recorrido, se tiende por el cruce más cercano a cada parada, en el orden de la línea.
        nodos = escritas if len(escritas) >= 2 else [(max(0, min(self.NX - 1, int(round(l.x / B)))), max(0, min(self.NY - 1, int(round(l.y / B))))) for l in linea]
        ruta = [nodos[0]]
        for k in range(1, len(nodos) + 1):
            (ia, ja), (ib, jb) = ruta[-1], nodos[k % len(nodos)]
            paso = 1 if ib > ia else -1
            for i in range(ia + paso, ib + paso, paso) if ib != ia else []:      # primero por la calle
                ruta.append((i, ja))
            paso = 1 if jb > ja else -1
            for j in range(ja + paso, jb + paso, paso) if jb != ja else []:      # luego por la avenida
                ruta.append((ib, j))
        if ruta[-1] == ruta[0] and len(ruta) > 1:
            ruta.pop()                                           # el circuito se cierra solo: el último punto es el primero
        # cada parada para en el punto del circuito que le queda más cerca
        indice = {l.id: min(range(len(ruta)), key=lambda n: math.hypot(ruta[n][0] * B - l.x, ruta[n][1] * B - l.y)) for l in linea}
        self.via_nodos = list(ruta)
        for n in range(len(ruta)):
            (ia, ja), (ib, jb) = ruta[n], ruta[(n + 1) % len(ruta)]
            if ja == jb and ia != ib:
                self.vias.add(("H", ja, min(ia, ib)))
            elif ia == ib and ja != jb:
                self.vias.add(("V", ia, min(ja, jb)))
        self.via_ruta = [(i * B, j * B) for i, j in ruta]
        cum = [0.0]
        for n in range(len(self.via_ruta)):
            a, b = self.via_ruta[n], self.via_ruta[(n + 1) % len(self.via_ruta)]
            cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        self.via_cum = cum
        self.via_largo = cum[-1]
        for l in linea:
            self._via_de_parada[l.id] = cum[min(indice.get(l.id, 0), len(self.via_ruta) - 1)]
        self.via_marcas = sorted(set(self._via_de_parada.values()))

    # ------------------------------------------------------------------ vía del tren
    def _tender_tren(self, c):
        """La vía del tren cruza la localidad de lado a lado, en línea recta, por la calle o la avenida de la estación.

        El mapa puede decir por dónde va con `tren_eje` ("H", por una calle, de oeste a este; "V", por una avenida, de sur
        a norte) y `tren_n` (el número de esa calle o avenida, empezando en cero). Si no lo dice, va por la que pasa por
        delante de la estación. Sin estación de tren no hay vía.
        """
        self.tren_eje, self.tren_n, self.tren_largo, self.tren_parada = None, 0, 0.0, 0.0
        est = next((l for l in self.lugares_todos.values() if l.tipo == "tren"), None)
        if est is None:
            return
        eje, n = c.get("tren_eje"), c.get("tren_n")
        if eje not in ("H", "V") or not isinstance(n, int) or isinstance(n, bool) or not (0 <= n < (self.NY if eje == "H" else self.NX)):
            j, i = self._idx(est.y, self.NY), self._idx(est.x, self.NX)
            eje, n = ("H", j) if abs(est.y - j * B) <= abs(est.x - i * B) else ("V", i)      # la que pasa por delante de la estación
        self.tren_eje, self.tren_n = eje, n
        self.tren_largo = float(self.ancho if eje == "H" else self.alto)
        self.tren_parada = max(0.0, min(self.tren_largo, est.x if eje == "H" else est.y))

    def tren_punto(self, s):
        """El punto de la vía del tren que está a s metros de su principio (el oeste o el sur). Vale fuera del mapa: el tren viene de lejos."""
        return (s, self.tren_n * B) if self.tren_eje == "H" else (self.tren_n * B, s)

    def en_via_tren(self, x, y):
        """¿Está el punto sobre la vía del tren? Como la del tranvía, va por el centro de la calzada."""
        if self.tren_eje == "H":
            return abs(y - self.tren_n * B) <= 1.6 and -1.0 <= x <= self.ancho + 1.0
        if self.tren_eje == "V":
            return abs(x - self.tren_n * B) <= 1.6 and -1.0 <= y <= self.alto + 1.0
        return False

    def tren_donde(self):
        """Por dónde va la vía del tren, dicho con palabras."""
        if self.tren_eje is None:
            return ""
        return tr('{v}, de oeste a este').format(v=(self.calles[self.tren_n])) if self.tren_eje == "H" else tr('{v}, de sur a norte').format(v=(self.avenidas[self.tren_n]))

    def sobre_vias(self, x, y):
        """Qué vías pisa ese punto: "via" (tranvía), "via_tren" o None."""
        if self.en_via(x, y):
            return "via"
        return "via_tren" if self.en_via_tren(x, y) else None

    def esquinas_de_las_vias(self):
        """El circuito resumido en los cruces donde gira: es lo que se guarda en el mapa y lo que se edita."""
        n = len(self.via_nodos)
        if n < 3:
            return [list(x) for x in self.via_nodos]
        out = []
        for k in range(n):
            a, b, c = self.via_nodos[k - 1], self.via_nodos[k], self.via_nodos[(k + 1) % n]
            if (b[0] - a[0], b[1] - a[1]) != (c[0] - b[0], c[1] - b[1]):       # cambia de dirección, o da la vuelta
                out.append([b[0], b[1]])
        return out

    def via_marca(self, parada):
        """A cuántos metros del principio del circuito para el tranvía en esa parada. None si no es de la línea."""
        return self._via_de_parada.get(getattr(parada, "id", parada))

    def via_punto(self, s):
        """El punto del circuito que está a s metros de su principio."""
        if not self.via_ruta:
            return (0.0, 0.0)
        s %= self.via_largo
        n = len(self.via_ruta)
        for k in range(n):
            if s <= self.via_cum[k + 1]:
                a, b = self.via_ruta[k], self.via_ruta[(k + 1) % n]
                tramo = self.via_cum[k + 1] - self.via_cum[k]
                f = (s - self.via_cum[k]) / tramo if tramo > 0 else 0.0
                return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
        return self.via_ruta[0]

    def en_via(self, x, y):
        """¿Está el punto sobre las vías del tranvía? Van por el centro de la calzada, un metro y medio a cada lado del eje."""
        if not self.vias:
            return False
        j = int(round(y / B))
        if abs(y - j * B) <= 1.6 and (("H", j, int(math.floor((x - 1.6) / B))) in self.vias or ("H", j, int(math.floor((x + 1.6) / B))) in self.vias):
            return True                                          # en un cruce cuentan los dos tramos que llegan a él
        i = int(round(x / B))
        return abs(x - i * B) <= 1.6 and (("V", i, int(math.floor((y - 1.6) / B))) in self.vias or ("V", i, int(math.floor((y + 1.6) / B))) in self.vias)

    def fuera_de_la_via(self, x, y):
        """El punto de la acera más cercano a un punto de la vía: adonde va a parar quien es apartado de ella."""
        j, i = int(round(y / B)), int(round(x / B))
        if abs(y - j * B) <= abs(x - i * B):
            return (x, j * B + (ACERA - 1.0) * (1 if y >= j * B else -1))
        return (i * B + (ACERA - 1.0) * (1 if x >= i * B else -1), y)

    def filtrar(self, adultos):
        """Oculta o muestra los lugares marcados como contenido para adultos, y los que no están ahora (`ocultos`)."""
        self.lugares = {k: l for k, l in self.lugares_todos.items() if k not in self.ocultos and (adultos or not l.get("adultos"))}

    # --------------------------------------------------------------- geometría
    def _idx(self, v, n):
        return max(0, min(n - 1, int(round(v / B))))

    def bloque(self, x, y):
        return (max(0, min(self.NX - 2, int(x // B))), max(0, min(self.NY - 2, int(y // B))))

    def superficie(self, x, y):
        if x < -ACERA or y < -ACERA or x > self.ancho + ACERA or y > self.alto + ACERA:
            return "fuera"
        dx = abs(x - self._idx(x, self.NX) * B)
        dy = abs(y - self._idx(y, self.NY) * B)
        if dx <= CALZADA or dy <= CALZADA:
            return "calzada"
        if dx <= ACERA or dy <= ACERA:
            return "acera"
        return self.bloques.get(self.bloque(x, y), "pared")

    def transitable(self, x, y):
        return self.superficie(x, y) not in ("pared", "fuera")

    def punto_libre(self, x, y):
        """Devuelve el punto transitable más cercano a (x, y)."""
        if self.transitable(x, y):
            return (float(x), float(y))
        (px, py), _ = self.ancla(x, y)
        return (px + 7.5 if px + 7.5 <= self.ancho + 8 else px - 7.5, py + 7.5 if py + 7.5 <= self.alto + 8 else py - 7.5)

    def cruce(self, x, y, margen=ACERA):
        i = self._idx(x, self.NX)
        j = self._idx(y, self.NY)
        if abs(x - i * B) <= margen and abs(y - j * B) <= margen:
            return (i, j)
        return None

    def via_cercana(self, x, y):
        """('H', j, dist) o ('V', i, dist): la vía cuyo eje está más cerca."""
        i = self._idx(x, self.NX)
        j = self._idx(y, self.NY)
        dv = abs(x - i * B)
        dh = abs(y - j * B)
        if dh <= dv:
            return ("H", j, dh)
        return ("V", i, dv)

    def nombre_via(self, tipo, idx):
        return self.calles[idx] if tipo == "H" else self.avenidas[idx]

    def nombre_tramo(self, p, q):
        if abs(p[1] - q[1]) < abs(p[0] - q[0]):
            return self.calles[self._idx((p[1] + q[1]) / 2, self.NY)]
        return self.avenidas[self._idx((p[0] + q[0]) / 2, self.NX)]

    def barrio(self, x, y):
        return self._barrio_de.get(self.bloque(x, y), self.barrios[0])

    def describir(self, x, y):
        c = self.cruce(x, y)
        if c:
            return tr('Cruce de {v} con {v2}').format(v=(self.calles[c[1]]), v2=(self.avenidas[c[0]]))
        i = self._idx(x, self.NX)
        j = self._idx(y, self.NY)
        dx = abs(x - i * B)
        dy = abs(y - j * B)
        bi, bj = self.bloque(x, y)
        if dy <= ACERA and dy <= dx:
            lado = "" if dy <= CALZADA else (tr(", acera norte") if y > j * B else tr(", acera sur"))
            return tr('{v}{lado}, entre {v2} y {v3}').format(v=(self.calles[j]), lado=(lado), v2=(self.avenidas[bi]), v3=(self.avenidas[bi + 1]))
        if dx <= ACERA:
            lado = "" if dx <= CALZADA else (tr(", acera este") if x > i * B else tr(", acera oeste"))
            return tr('{v}{lado}, entre {v2} y {v3}').format(v=(self.avenidas[i]), lado=(lado), v2=(self.calles[bj]), v3=(self.calles[bj + 1]))
        tipo = self.bloques.get((bi, bj), "pared")
        que = {"hierba": tr("Zona verde"), "arena": tr("Playa"), "plaza": tr("Plaza"), "muelle": tr("Muelle")}.get(tipo, tr("Interior de manzana"))
        t, idx, _ = self.via_cercana(x, y)
        return tr('{que}, junto a {nombre_via}').format(que=(que), nombre_via=(self.nombre_via(t, idx)))

    # -------------------------------------------------------------------- rutas
    def ancla(self, x, y):
        """Punto más cercano sobre el eje de una vía y los cruces de sus extremos."""
        x = max(0.0, min(self.ancho, x))
        y = max(0.0, min(self.alto, y))
        t, idx, _ = self.via_cercana(x, y)
        if t == "H":
            i0 = min(int(x // B), self.NX - 2)
            return (x, idx * B), [(i0, idx), (i0 + 1, idx)]
        j0 = min(int(y // B), self.NY - 2)
        return (idx * B, y), [(idx, j0), (idx, j0 + 1)]

    def ruta(self, x0, y0, x1, y1):
        """Lista de puntos que llevan por las calles de (x0, y0) a (x1, y1)."""
        a, ea = self.ancla(x0, y0)
        b, eb = self.ancla(x1, y1)
        fin = [b, (x1, y1)] if math.hypot(b[0] - x1, b[1] - y1) > 1.0 else [b]
        ini = [a] if math.hypot(a[0] - x0, a[1] - y0) > 12.0 else []
        if set(ea) == set(eb) or math.hypot(a[0] - b[0], a[1] - b[1]) < 1.0:
            return self._limpiar(ini + fin, x0, y0)
        dist = {}
        prev = {}
        cola = []
        for n in ea:
            d = math.hypot(n[0] * B - a[0], n[1] * B - a[1])
            if d < dist.get(n, 1e18):
                dist[n] = d
                prev[n] = None
                heapq.heappush(cola, (d, n))
        metas = {n: math.hypot(n[0] * B - b[0], n[1] * B - b[1]) for n in eb}
        mejor = (1e18, None)
        hechos = set()
        while cola:
            d, n = heapq.heappop(cola)
            if n in hechos:
                continue
            hechos.add(n)
            if n in metas and d + metas[n] < mejor[0]:
                mejor = (d + metas[n], n)
            if d > mejor[0]:
                break
            for dx, dy in DIRS:
                m = (n[0] + dx, n[1] + dy)
                if 0 <= m[0] < self.NX and 0 <= m[1] < self.NY:
                    nd = d + B
                    if nd < dist.get(m, 1e18):
                        dist[m] = nd
                        prev[m] = n
                        heapq.heappush(cola, (nd, m))
        nodos = []
        n = mejor[1]
        while n is not None:
            nodos.append((n[0] * B, n[1] * B))
            n = prev[n]
        nodos.reverse()
        return self._limpiar(ini + nodos + fin, x0, y0)

    @staticmethod
    def _limpiar(pts, x0, y0):
        out = []
        ant = (x0, y0)
        for p in pts:
            if math.hypot(p[0] - ant[0], p[1] - ant[1]) > 2.0 or p is pts[-1]:
                out.append((float(p[0]), float(p[1])))
                ant = p
        # quita puntos intermedios alineados para que «sigue recto» sea un solo tramo
        k = 1
        while k < len(out) - 1:
            a, b, c = out[k - 1], out[k], out[k + 1]
            if (abs(a[0] - b[0]) < 0.5 and abs(b[0] - c[0]) < 0.5 and (b[1] - a[1]) * (c[1] - b[1]) > 0) or \
               (abs(a[1] - b[1]) < 0.5 and abs(b[1] - c[1]) < 0.5 and (b[0] - a[0]) * (c[0] - b[0]) > 0):
                del out[k]
            else:
                k += 1
        return out

    def dir_valida(self, i, j, d):
        ni, nj = i + DIRS[d][0], j + DIRS[d][1]
        return 0 <= ni < self.NX and 0 <= nj < self.NY

    def carril(self, tipo, idx, d, lat=0.0):
        """Coordenada perpendicular del centro del carril para el sentido d."""
        if tipo == "V":
            return idx * B + (CARRIL + lat) * (1 if d == 0 else -1)
        return idx * B + (CARRIL + lat) * (-1 if d == 1 else 1)

    def verde_vertical(self, i, j, t):
        """True si el semáforo del cruce deja pasar el tráfico norte-sur."""
        return (int((t + getattr(self, "desfase_luces", 0.0)) // self.segundos_luz) + i + j) % 2 == 0

    def falta_luz(self, t):
        """Los segundos que les faltan a los semáforos para cambiar: todos van con el mismo reloj."""
        return self.segundos_luz - ((t + getattr(self, "desfase_luces", 0.0)) % self.segundos_luz)

    # --------------------------------------------------------------- aparcados
    def _generar_aparcados(self):
        rng = random.Random(1234)
        plazas = []
        n = 0
        for j in range(self.NY):
            for i in range(self.NX - 1):
                for _ in range(rng.choice([0, 1, 1, 2])):
                    d = rng.choice([1, 3])
                    x = i * B + rng.uniform(18, 72)
                    y = j * B + (-APARCA if d == 1 else APARCA)
                    plazas.append({"id": n, "x": x, "y": y, "dir": d, "azar": rng.random()})
                    n += 1
        for i in range(self.NX):
            for j in range(self.NY - 1):
                for _ in range(rng.choice([0, 1, 1, 2])):
                    d = rng.choice([0, 2])
                    y = j * B + rng.uniform(18, 72)
                    x = i * B + (APARCA if d == 0 else -APARCA)
                    plazas.append({"id": n, "x": x, "y": y, "dir": d, "azar": rng.random()})
                    n += 1
        return plazas

    def plaza_junto_a(self, lugar):
        """Posición y sentido para dejar un vehículo en la calzada frente a un lugar."""
        return self.plaza_en(lugar.x, lugar.y)

    def plaza_en(self, x, y):
        """Hueco de aparcamiento junto al bordillo más cercano al punto (x, y)."""
        class _P:
            pass
        lugar = _P()
        lugar.x, lugar.y = x, y
        (ax, ay), _ = self.ancla(lugar.x, lugar.y)
        t, idx, _ = self.via_cercana(ax, ay)
        if t == "H":
            d = 3 if lugar.y > ay else 1
            return ax, ay + (APARCA if d == 3 else -APARCA), d
        d = 0 if lugar.x > ax else 2
        return ax + (APARCA if d == 0 else -APARCA), ay, d


class Mar(Mundo):
    """Mapa de mar abierto: todo es agua navegable salvo las islas."""

    def __init__(self, c):
        self.id = c["id"]
        self.reglas = conexiones_localidades.SIN_REGLAS      # un mar no es una localidad: ni se oculta ni elige conexiones
        self.tipo = "mar"
        self.trafico = int(c.get("trafico", 4))
        self.peatones = 0
        self.perfil_policia = policia_mapa.perfil(False)
        self.policia = False
        self.nombre_objeto = c.get("nombre_objeto", tr("Botella con mensaje"))
        self.ambiente_general, self.ambiente_general_volumen = ambiente_general(c)
        self.nombre = c["nombre"]
        self.avenidas = ["mar"]
        self.calles = ["mar"]
        self.NX = self.NY = 1
        self.ancho = float(c["ancho"])
        self.alto = float(c["alto"])
        self.islas = c.get("islas", [])
        # alta mar (mar_abierto.py): qué mar de la costa tiene dentro, en qué punto y cuánto mide; por ahí se pasa de uno a otro
        self.costero = c.get("mar_costero") or None
        self.costa_xy = tuple(float(v) for v in c.get("mar_costero_xy") or (0, 0))
        medidas = [float(v) for v in c.get("mar_costero_medidas") or (0, 0)]
        self.costa_caja = self.costa_xy + (self.costa_xy[0] + medidas[0], self.costa_xy[1] + medidas[1])
        self.peces_solo_locales = bool(c.get("peces_solo_locales"))      # pesca: solo peces con este mar en «mapas» (extras.py)
        self.barrios = [{"id": self.id, "nombre": self.nombre, "ambiente": "amb_mar", "vehiculos": c.get("barcos", ["lancha"]),
                         "descripcion": c.get("descripcion", tr("Mar abierto."))}]
        self.bloques = {}
        self.lugares = {}
        for d in c["lugares"]:
            l = Lugar(d, self)
            self.lugares[l.id] = l
        self.lugares_todos = dict(self.lugares)
        self.casetes = [(float(x), float(y)) for x, y in c.get("casetes", [])]
        self.aparcados = []

    def superficie(self, x, y):
        if x < 0 or y < 0 or x > self.ancho or y > self.alto:
            return "fuera"
        if self.costero and self.en_costa(x, y):
            return "fuera"
        for i in self.islas:
            if math.hypot(x - i["x"], y - i["y"]) <= i["r"]:
                return "arena"
        return "agua"

    def en_costa(self, x, y):
        """En alta mar, ¿cae ese punto dentro del mar de la costa, que es otro mapa?"""
        x0, y0, x1, y1 = self.costa_caja
        return x0 < x < x1 and y0 < y < y1

    def transitable(self, x, y):
        return self.superficie(x, y) == "agua"

    def punto_libre(self, x, y):
        x = max(5.0, min(self.ancho - 5, x))
        y = max(5.0, min(self.alto - 5, y))
        if self.costero and self.en_costa(x, y):                 # fuera del mar de la costa, por el lado más cercano
            x0, y0, x1, _ = self.costa_caja
            x, y = min(((x, y0 - 5), (x0 - 5, y), (x1 + 5, y)), key=lambda q: math.hypot(q[0] - x, q[1] - y))
        for i in self.islas:
            d = math.hypot(x - i["x"], y - i["y"])
            if d <= i["r"] + 3:
                f = (i["r"] + 6) / max(d, 0.1)
                x, y = i["x"] + (x - i["x"]) * f, i["y"] + (y - i["y"]) * f
        return (x, y)

    def cruce(self, x, y, margen=ACERA):
        return None

    def via_cercana(self, x, y):
        return ("H", 0, 1e9)

    def barrio(self, x, y):
        return self.barrios[0]

    def bloque(self, x, y):
        return (0, 0)

    def describir(self, x, y):
        if not self.lugares:
            return self.nombre
        l = min(self.lugares.values(), key=lambda l: math.hypot(l.x - x, l.y - y))
        d = math.hypot(l.x - x, l.y - y)
        if d < 25:
            return tr('{nombre}, junto a {nombre2}').format(nombre=(self.nombre), nombre2=(l.nombre))
        return tr('{nombre}, a {metros} al {cardinal} de {nombre2}').format(nombre=(self.nombre), metros=(metros(d)), cardinal=(cardinal(rumbo_a(x - l.x, y - l.y))), nombre2=(l.nombre))

    def ancla(self, x, y):
        return (x, y), []

    def ruta(self, x0, y0, x1, y1):
        return [(float(x1), float(y1))]

    def nombre_tramo(self, p, q):
        return self.nombre

    def plaza_en(self, x, y):
        return x, y, 0

    def plaza_junto_a(self, lugar):
        dx, dy = self.ancho / 2 - lugar.x, self.alto / 2 - lugar.y
        d = math.hypot(dx, dy) or 1.0
        x, y = self.punto_libre(lugar.x + dx / d * 12, lugar.y + dy / d * 12)
        return x, y, dir_de_rumbo(rumbo_a(dx, dy))


from .i18n import polaco as _pl  # noqa: E402  una sola copia para todo el juego (issue 121, B8e3)


def _metry_pl(d):
    if d == 1:
        return "1 metr"
    if d % 10 in (2, 3, 4) and d % 100 not in (12, 13, 14):
        return f"{d} metry"
    return f"{d} metrów"
