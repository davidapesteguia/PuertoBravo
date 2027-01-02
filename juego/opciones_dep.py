"""Opciones que dependen de otra (1.8.3, foro).

Muchas opciones solo tienen efecto si otra está activada o con cierto valor: la respiración al cansarte no suena con
«Aguante al correr: sin cansancio», la guía del policía no hace nada sin el oficio de policía... En Opciones, cuando la
opción madre las deja sin efecto, no se ven; al cambiar la madre aparecen o se ocultan al momento, y el menú lo dice.
Su valor guardado no se toca. Con «Mostrar también las opciones que ahora no tienen efecto» se ven todas, con la marca
«ahora sin efecto».

Cómo se usa (menus_juego.opciones): cada constructor de opción (si_no, lista, lista_p, lista_c, numero, vol) acepta
`depende=`:
    si_no("policia_guia", ..., depende="oficio_policia")                      # con la madre activada
    si_no("contaminadores", ..., depende=("sucesos", "limpieza_agua"))         # con todas activadas
    lista_p("respiracion_volumen", ..., depende=Depende("aguante_correr", cuando=lambda c: c["aguante_correr"] != "sin"))
Una opción hecha a mano se marca con marcar(Opcion(...), clave, nombre, depende=...). Las madres se nombran por su clave
de configuración; si la madre depende a su vez de otra, la hija se oculta también con ella. La ayuda F1 de cada madre dice
sola qué opciones dependen de ella, y la de cada hija, de cuál depende.

Además: el buscador de opciones (buscar) y las opciones de juego que viajan con la partida guardada (foto, al_cargar).
"""
import unicodedata

from .i18n import tr
from .menus import Menu, Opcion, EntradaTexto, _dice_menu


class Depende:
    """De qué opciones madre (claves de configuración) depende una opción y cuándo tiene efecto.
    Sin `cuando`, tiene efecto si todas las madres están activadas; con `cuando(cfg)`, si devuelve verdadero.
    Con cadena (lo de serie), si una madre no tiene efecto, la hija tampoco; para una condición con «o» entre madres
    («con el contenido para adultos o con la vida sentimental apta para todos») va cadena=False."""

    def __init__(self, *madres, cuando=None, cadena=True):
        self.madres = tuple(madres)
        self.cuando = cuando
        self.cadena = cadena

    def cumple(self, cfg):
        try:
            if self.cuando is not None:
                return bool(self.cuando(cfg))
            return all(bool(cfg[k]) for k in self.madres)
        except Exception:
            return True                         # ante la duda, la opción se ve


def como_depende(d):
    if d is None or isinstance(d, Depende):
        return d
    if isinstance(d, str):
        return Depende(d)
    return Depende(*tuple(d))


_APP = [None]


def usar_app(app):
    """La aplicación en marcha (app.py), para las opciones que abren un menú propio: opciones() no la recibe."""
    _APP[0] = app


def la_app():
    return _APP[0]


def marcar(o, clave=None, nombre=None, depende=None):
    """Apunta en una opción su clave, su nombre (sin el valor) y de qué depende."""
    o.clave = clave
    o.nombre = nombre
    o.depende = como_depende(depende)
    return o


def llana(texto):
    """Sin tildes y en minúsculas, para buscar."""
    t = unicodedata.normalize("NFD", str(texto or "").lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def _lista_y(nombres):
    nombres = list(nombres)
    if len(nombres) <= 1:
        return "".join(nombres)
    return tr("{a} y {b}").format(a=", ".join(nombres[:-1]), b=nombres[-1])


def _es_volver(o):
    try:
        return bool(getattr(o, "es_volver", False)) or o.texto == tr("Volver")
    except Exception:
        return False


class Registro:
    """Todas las opciones del menú de Opciones, por secciones, con sus dependencias."""

    def __init__(self, cfg):
        self.cfg = cfg
        self.secciones = []                 # [(título, [opciones])]
        self.raiz = []
        self.por_clave = {}
        self.titulo_de = {}                 # id(opción) -> título de su sección

    def seccion(self, titulo, ops):
        self.secciones.append((titulo, ops))

    def todas(self):
        """[(opción, título de su sección o None)] sin las de volver."""
        vistas = []
        for o in self.raiz:
            if not _es_volver(o):
                vistas.append((o, None))
        for titulo, ops in self.secciones:
            for o in ops:
                if not _es_volver(o):
                    vistas.append((o, titulo))
        return vistas

    def efectiva(self, o, _n=0):
        """¿Tiene efecto ahora esta opción? Sí si no depende de nada, o si se cumple su condición y sus madres la tienen."""
        d = getattr(o, "depende", None)
        if d is None:
            return True
        if not d.cumple(self.cfg):
            return False
        if _n > 8 or not d.cadena:
            return True
        for k in d.madres:
            m = self.por_clave.get(k)
            if m is not None and m is not o and not self.efectiva(m, _n + 1):
                return False
        return True

    def visible(self, o):
        try:
            if self.cfg["opciones_todas"]:
                return True
        except KeyError:
            pass
        return self.efectiva(o)

    def _nombre(self, o):
        return getattr(o, "nombre", None) or o.texto

    def preparar(self, raiz):
        """Con todas las secciones ya hechas: índice por clave, la marca «ahora sin efecto» y la ayuda F1 de madres e hijas."""
        self.raiz = list(raiz)
        for o, titulo in self.todas():
            self.titulo_de[id(o)] = titulo
            k = getattr(o, "clave", None)
            if k and k not in self.por_clave:
                self.por_clave[k] = o
        hijas = {}
        for o, titulo in self.todas():
            d = getattr(o, "depende", None)
            if d is None:
                continue
            original = o._texto

            def texto(o=o, original=original):
                t = original() if callable(original) else original
                return t if self.efectiva(o) else t + tr(" (ahora sin efecto)")
            o._texto = texto
            madres = [self.por_clave[k] for k in d.madres if k in self.por_clave]
            for m in madres:
                hijas.setdefault(id(m), (m, []))[1].append(o)
            if madres:
                nombres = [tr("«{n}»").format(n=self._nombre(m)) + (tr(", en {s}").format(s=self.titulo_de[id(m)])
                                                                     if self.titulo_de.get(id(m)) and self.titulo_de.get(id(m)) != titulo else "")
                           for m in madres]
                frase = (tr("Depende de {madres}: mientras por cómo tienes esa opción esta no tenga efecto, no sale en el menú, salvo que actives "
                            "«Mostrar también las opciones que ahora no tienen efecto».") if len(nombres) == 1
                         else tr("Depende de {madres}: mientras por cómo tienes esas opciones esta no tenga efecto, no sale en el menú, salvo que actives "
                                 "«Mostrar también las opciones que ahora no tienen efecto»."))
                o.ayuda = ((o.ayuda or "") + " " + frase.format(madres=_lista_y(nombres))).strip()
        for m, lista in hijas.values():
            tm = self.titulo_de.get(id(m))
            nombres = [tr("«{n}»").format(n=self._nombre(h)) + (tr(", en {s}").format(s=self.titulo_de[id(h)])
                                                                if self.titulo_de.get(id(h)) and self.titulo_de.get(id(h)) != tm else "")
                       for h in lista]
            m.ayuda = ((m.ayuda or "") + " " + (tr("De esta opción depende {hijas}: según cómo la pongas, aparece o se oculta en el menú.") if len(lista) == 1
                                                 else tr("De esta opción dependen {hijas}: según cómo la pongas, aparecen o se ocultan en el menú.")).format(hijas=_lista_y(nombres))).strip()


class MenuSeccion(Menu):
    """Una sección de Opciones que enseña solo las opciones que tienen efecto, y dice cuándo aparecen o se ocultan."""

    def __init__(self, app, titulo, todas, registro, **kw):
        self._todas = list(todas)
        self._registro = registro
        super().__init__(app, titulo, self._visibles, **kw)

    def _visibles(self):
        return [o for o in self._todas if self._registro.visible(o)]

    def recalcular(self):
        """Si al cambiar una opción aparecen o se ocultan otras, rehace la lista sin perder la opción en la que estás y
        devuelve lo que hay que decir (y suena). Si no cambia nada, devuelve «»."""
        nuevas = self._visibles()
        if [id(o) for o in nuevas] == [id(o) for o in self.opciones]:
            return ""
        actual = self.opciones[self.i] if self.opciones else None
        antes = len(self.opciones)
        self.refrescar(False)
        if actual is not None and actual in self.opciones:
            self.i = self.opciones.index(actual)
        n = len(self.opciones) - antes
        if n > 0:
            self.app.son("notificacion")
            return tr("Aparece 1 opción más en esta sección") if n == 1 else tr("Aparecen {n} opciones más en esta sección").format(n=n)
        if n < 0:
            self.app.son("menu_atras")
            return tr("Se oculta 1 opción que ya no tiene efecto") if n == -1 else tr("Se ocultan {n} opciones que ya no tienen efecto").format(n=-n)
        self.app.son("notificacion")
        return tr("Cambian las opciones que se ven en esta sección")

    def leer(self):
        aviso = self.recalcular()
        if not aviso:
            return super().leer()
        if self.opciones:
            pos = tr('. {v} de {len}').format(v=(self.i + 1), len=(len(self.opciones))) if self.app.cfg["menu_posicion"] else ""
            o = self.opciones[self.i]
            extra = f". {o.ayuda}" if self.app.cfg["detalle_voz"] == "mucho" and getattr(o, "ayuda", None) else ""
            _dice_menu(self.app, o.texto + pos + ". " + aviso + extra, entero=o.texto)

    def al_entrar(self):
        aviso = self.recalcular()                 # al volver de otro menú (el del contenido para adultos, por ejemplo)
        if aviso:
            self.antes = aviso
        super().al_entrar()


# ====================================================================== el buscador
def buscar(app, registro, texto):
    """Las opciones que tienen todas las palabras de `texto` en su nombre, en su valor o en su ayuda, sin contar tildes."""
    palabras = [w for w in llana(texto).split() if w]
    if not palabras:
        return []
    hallados = []
    for o, titulo in registro.todas():
        try:
            pajar = llana(" ".join((o.texto, getattr(o, "nombre", None) or "", o.ayuda or "", titulo or "")))
        except Exception:
            continue
        if all(w in pajar for w in palabras):
            hallados.append((o, titulo))
    nombre = [h for h in hallados if all(w in llana(h[0].texto) for w in palabras)]          # primero, las que lo tienen en el nombre
    return nombre + [h for h in hallados if h not in nombre]


def menu_buscar(app, registro):
    """Opciones, Buscar una opción: se escribe una palabra y salen las opciones de cualquier sección que la tienen."""
    def hecho(texto):
        texto = (texto or "").strip()
        if not texto:
            app.decir(tr("No has escrito nada."), True)
            return
        hallados = buscar(app, registro, texto)
        if not hallados:
            app.son("error")
            app.decir(tr("Ninguna opción tiene {texto} en el nombre ni en la explicación. Prueba con otra palabra, o con menos letras.").format(texto=texto), True)
            return
        ops = []
        for o, titulo in hallados:
            def txt(o=o, titulo=titulo):
                return o.texto + (tr(". En {s}").format(s=titulo) if titulo else tr(". En Opciones"))
            ops.append(Opcion(txt, accion=o.accion, ajuste=o.ajuste, ayuda=o.ayuda, callado=getattr(o, "callado", False)))
        ops.append(Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve a las opciones. También sirve Escape.")))
        m = Menu(app, tr("Opciones con {texto}: {n}").format(texto=texto, n=len(hallados)), ops, al_cerrar=app.cfg.guardar,
                 intro=tr("Cada opción se cambia aquí mismo con las flechas izquierda y derecha, o con Intro, y F1 la explica. Al final de cada una se dice en qué sección está"))
        app.abrir(m)
    app.abrir(EntradaTexto(app, tr("Buscar una opción. Escribe una palabra de su nombre o de lo que hace"), hecho, maximo=40,
                           ayuda=tr("Vale una palabra o un trozo: por ejemplo hambre, policía, radio o respiración. Da igual escribirlo con tildes o sin ellas, "
                                    "y en mayúsculas o en minúsculas. Con varias palabras, salen las opciones que las tienen todas. Busca en todas las secciones, "
                                    "también las opciones que ahora no tienen efecto.")))


# ====================================================================== las opciones de juego de cada partida
# Las que cambian las reglas del juego: viajan con la partida al guardarla y, al cargarla, se avisa si las de ahora son
# otras o se ponen las suyas (Opciones, Partidas guardadas). Las de sonido, voz, orientación y teclas son de cada jugador.
FOTO = ("dificultad", "localidades_ocultas", "conexiones_mods", "velocidad_juego", "tiempo_extra", "reflejos_solos", "punteria", "invulnerable", "sin_policia", "fuego_amigo", "escolta_misiones", "ayuda_persecucion", "guardias_robo",
        "mod_enemigos", "mod_policia", "mod_dinero", "vida_realista", "ritmo_necesidades", "ir_al_bano", "elecciones_votar", "muelle_gente", "persona_esquiva",
        "joyas_puestas", "arsenal_banda", "arsenal_recarga", "avisos_taller_banda", "golpes_en_linea", "taller_armas_modelos", "ascensos_espera", "intereses_banco", "aviso_intereses", "plazos_fijos", "riesgo_banco", "retos_semana", "negocios_mundo", "apagones", "sedes_mapa", "asaltos_sede", "banda_tope", "sedes_barrio", "coaliciones_bandas", "llamada_excepcional", "asociacion_bandas", "asociacion_fondo", "grupo_golpes", "grupo_tamano", "grupo_crecer", "grupo_reparto", "grupo_lealtad", "grupo_traslados", "grupo_sin_barrios", "locales_bandas", "recuperar_locales", "fiestas_mas", "carnes", "oficios_jugados",
        "trabajos_turbios", "cara_nueva", "condena_por_otro", "recursos_juicio", "sociedad_carcel", "infiltrados", "sotano_mercancia", "infiltrado_comisaria", "abogado_banda", "tratos_casino", "golpes_policia", "heridas_zonas", "hemorragia", "proteccion_modo", "proteccion_reparar", "proteccion_peso", "proteccion_vista", "enemigos_casco", "silenciador_gasta", "municion_especial", "armas_a_la_vista", "rebotes", "supresion", "viento_francotirador", "polvora_ropa", "aturdidoras", "rehenes", "cambio_manual", "negocios_vivos",
        "pesca_real", "pesca_detalle", "mar_abierto", "mar_abierto_guia", "piratas", "acuicultura", "ciudad_gente", "mercadillo", "contaminacion", "compras_internet", "cruces", "ciudad_adultos", "origen", "relaciones", "casos_investigacion", "historias_generadas", "enciclopedia_sonidos", "subtitulos_sonidos", "silbar", "grabadora", "perdida_oido", "viajes", "granja", "salidas", "sociedad", "catastrofes", "sueno_calidad", "credito", "seguros", "directo", "cronicas", "tu_casa", "aficiones", "peso_carga", "firme", "suciedad_coche", "localizador_corte", "registro_maletero", "fondear", "remates", "deportes", "metas_vida", "alquileres", "familia_prota", "reglas_mundo", "sucesos_fases", "sucesos_fases_efecto", "acciones_lugar", "robo_casas", "enfermedades", "llamadas_desconocidos", "movil_bateria", "banda_negocios", "banda_viva", "llamadas_banda", "banda_tareas_mas", "banda_romance", "banda_chofer", "seguridad_privada",
        "banda_ajena", "banda_ajena_ritmo", "banda_encargos", "encargos_riesgo", "encargos_celos", "proteccion_ayuda", "proteccion_prensa",
        "ritmo_experiencia", "mascotas_mas", "desgaste_armas", "banda_heridos", "banda_recupera", "ninera", "ropa_hijos", "averias_locales", "mercado_vivo", "bolsa_ritmo", "mercado_precios", "negocios_vida", "negocios_mas", "tragaperras", "clientela_negocios", "clientela_escala", "eventos_negocios", "paciencia_clientes", "reparto_negocios", "llamadas_plantilla", "clientela_repone", "cocina_negocios", "cocina_avisos", "encargos_comida", "gestion_stock", "mensajeria_propia", "limpieza_automatica", "taller_piezas_solas", "produccion_legal", "llamar_encargados", "mundo_se_abre", "mientras_no_estabas",
        "aguante_correr", "motor_al_subir", "combustible", "carga_en_casa", "averias", "normas_trafico", "semaforos_duracion", "compra_espacio", "motos_calle", "electricos_calle", "caidas_moto", "choques", "astillero",
        "viajes_trayecto", "vuelo_real", "vuelo_asistido", "vuelo_combustible",
        "coche_funebre", "sepulturero", "sepulturero_noche", "carpinteria_ataudes", "funeraria_negocio", "funeraria_turbia",
        "aparcar_acera", "multas_aparcar", "viaje_gps", "rodear_a_pie", "rodear_parados", "cruzar_aviso", "gps_tras_desvio", "carretera_conducir", "carretera_largo", "carretera_trafico", "carretera_vida", "carretera_esperas", "carretera_tiempo", "carretera_frente", "tren_sucesos", "tren_sucesos_graves", "trailers", "trailer_peso", "basculas", "contrabando_trailer", "retenes", "contrabando_avion", "trastiendas", "banda_confianza", "carretera_bajarse", "carretera_bajarse_multa", "carretera_ventanillas", "piloto_todos", "parque_rampas", "palmares_valor", "palmares_policia", "clasificaciones",
        "sucesos", "defensa_propia", "noquear", "noqueo_duracion", "reducir_agresores", "calle_ausencia", "charla_peatones", "gente_actua", "soltar_municion", "recoger_al_pasar", "soltar_armas",
        "atropellos_realistas", "coches_obstaculo", "bomberos_acuden", "ambulancias", "patrullas_calle", "multas", "controles_pinchos",
        "perros_policia", "unidades_especiales", "radio_policia", "policia_jurisdiccion", "helicoptero_policia", "ventaja_mision", "oficio_policia", "policia_tope", "policia_calabozo", "policia_fugas", "policia_turno_dentro", "policia_decisiones", "policia_suspension_dias", "policia_caducan", "policia_rigor", "policia_refuerzos", "policia_traslado", "policia_taquilla", "policia_companero", "policia_rango", "policia_camara", "policia_denuncias", "policia_bandas", "policia_sobornos", "policia_represalias", "robo_vehiculos", "robo_vehiculos_recuperar", "policia_golpes", "golpes_alarma", "golpes_botin", "redadas_agencia", "disfraz_policia", "placa_policia", "placa_busqueda","golpes_condenas", "golpes_negociador","epoca_equipo", "epoca_reacciones", "epoca_coleccion", "epoca_guia", "epoca_baul_casa", "caza_pistas", "guerra_calle",
        "reconquista", "detenidos_banda", "funerales_banda", "limpieza_agua", "contaminadores",
        "precio_proteccion", "proteccion_consecuencias", "proteccion_revueltas", "prestar_vehiculos", "prestamo_riesgo", "prestamo_fugas",
        "tareas_en_grupo", "tareas_grupo_orden", "tareas_grupo_confirmar", "antiguo_dueno", "antiguo_dueno_denuncias",
        "agente_especial", "encargos_especiales", "reserva_cubre", "avisos_suben", "duracion_dia", "duracion_dia_minutos", "reloj_sistema", "viajes_reales",
        "suenos_noche", "suenos_modo", "suenos_mundo", "suenos_pesadillas", "suenos_sin_logica", "suenos_cortes", "suenos_ruidos", "suenos_huella", "suenos_diario",
        "suenos_eroticos", "suenos_humedos", "drogas_voluntad", "marli", "marli_protecciones", "marli_llamadas", "marli_rumores", "marli_coqueteo", "historias_delicadas", "marli_reloj",
        "plantilla_oficina", "licitaciones", "charla_pasajeros", "charla_antecedentes", "puesto_mercado",
        "rescates_graves", "rescates_reconocen", "juicios_orales", "juicios_revision", "informante_prensa", "informante_calle", "periodismo", "furgon_blindado", "estilos_juego", "estilos_intensidad",
        "adicciones_pareja", "pareja_complice", "conocidos_mas", "padrinos", "pareja_altibajos", "pareja_infiel", "pareja_banda", "pareja_oficio", "carcel_fuera", "fin_cita", "vida_en_casa", "pareja_dia", "pareja_charla", "armas_casa", "cocinar_comer", "cocinar_pareja", "embarazo_mimos", "pareja_invita",
        "conservera", "bosque", "maquinaria_campo", "criptas", "ring_calle", "silvicultura", "litoral", "acuicultura_cuidados",
        "criptas_salas", "criptas_trampas", "criptas_restaurar", "criptas_equipo", "criptas_permiso", "criptas_compania",
        "atropello_escena", "policia_ordenes", "policia_conductor_marcha", "policia_companero_ayuda", "policia_arma_servicio", "policia_pruebas", "policia_patrulla_operacion",      # 1.8.8: la escena del atropello (PR 226) y de agente (foro)
        "perfil_esconde", "policia_aviso_plazo", "helicoptero_dispara", "fuego_extiende", "temblores", "temblores_danos", "policia_moto", "llaves_puerta", "cielo_ambiente", "nombres_peatones", "conocidos_calle",      # 1.8.9: la calle, la policía y el cielo (issue 304 y foro)
        "caza_calidad", "encargos_caza", "rastreo_caza", "caza_mayor", "caza_embestidas", "caza_trofeos", "caza_guisos", "caza_furtiva",
        "naturaleza", "naturaleza_sonidos", "naturaleza_avistamientos", "casas_encargo", "sucesos_entorno", "sucesos_campo", "sucesos_mar",
        "prestigio_tope", "prestigio_olvido", "cronicas_origen",
        "consecuencias", "impuestos_facturas", "antecedentes", "justicia_carcel", "horarios", "cuerpo_cambia", "aspecto_personal",
        "varios_protagonistas", "pareja_familiar", "noche_casa_pareja", "vida_en_persona", "citas_interactivas", "separacion_divorcio", "contrato_boda", "juicio_divorcio", "mudanza_pareja", "mudanza_normas", "mudanza_gastos", "red_social_movil",
        "trabajos_mundo", "vida_talleres", "taller_formas", "taller_domicilio", "taller_chapuzas", "taller_orden", "taller_desgaste", "taller_pista", "encargado_vende_restaurados", "mercado_negro", "ceder_negocios", "coches_a_la_vista", "espectaculos", "vida_estadio", "estadio_lados", "estadio_aficion", "estadio_vuvuzela", "estadio_broncas", "estadio_tambor", "estadio_lesiones", "estadio_lluvia", "agronomia", "sanidad_cultivos", "ayuda_cultivos", "huerto", "frutales", "agroindustria", "despensa_campo",
        "vida_universidad", "vida_biblioteca", "vida_museos", "vida_iglesias",
        "bomberos_manguera", "tener_hijos", "boda_iglesia_casados", "hijos_noches", "salidas_hijos", "hijos_adultos", "lecciones_clase", "combates_gimnasio",
        "citas_vuelven", "mascotas_perdidas", "perro_defensa", "perro_adiestramiento", "animales_traslado", "perros_max", "perros_guardan", "perro_rastreo", "vecino_animales", "confesion_misa",
        "llevar_conocidos", "llevar_confianza", "llevar_charla", "llevar_espera", "agresion_conocidos", "prestar_coche", "prestar_coche_plazo", "prestar_coche_enfado", "prestar_coche_pide",
        "prestar_coche_cuales", "prestar_coche_reclamar", "regalo_recuperar",
        "suenos_gente", "suenos_orgullo", "suenos_nuevos", "suenos_plazo", "dormir_calle", "dormir_calle_riesgo", "dormir_calle_donde", "contactos_carcel", "contactos_carcel_favores",
        "golpe_reconocimiento", "disfraces", "duelos_navaja", "oficio_detective", "sitios_abandonados", "fraude_seguro", "recados_vecinos",
        "rituales_oficio", "asignaturas_sueltas", "carreras_ilegales", "carreras_riesgo", "joyeria", "joyeria_seguridad", "joyeria_investigacion",
        "constructor", "constructor_inspecciones", "constructor_tiempo", "constructor_precios", "constructor_descarga",
        "voces_interiores", "estres", "diario_personal", "gustos_cumples", "ropa_olor", "ropa_sangre", "ropa_arreglos", "puerta_sucio", "limpiar_casa", "limpieza_convive", "patio_casa", "patio_cria", "patio_gallo", "venta_patio", "establo_casa", "establo_ciudad", "anuncio_radio",
        "persecucion_agua", "asaltos_locales", "mascaras", "mascaras_gente", "mascaras_agente", "captura_bandas", "captura_trato", "animales_sueltos", "devolver_perdido", "cocina_pasos", "cuenta_negocios", "ampliar_negocios", "pagar_negocios", "pagar_medianoche", "gasolinera_coste", "taller_perdidos", "taller_niveles", "cabina_pintura", "genero_piezas", "ataudes_distancia", "turnos_hosteleria", "oficios_oido", "oido_dificultad", "oido_reloj", "oido_palabras", "oido_consecuencias", "oido_empresa", "turnos_dificultad", "turnos_reloj", "ventanilla_comida", "peinarse", "envejecer", "muerte_permanente", "muerte_permanente_relevo", "fans_prensa",
        "testigos", "rivales", "pruebas_crimen", "rumores_calle", "conspiraciones", "familia_peligro", "secuestro_hijos", "precios_receptador", "localizador_receptadores", "vigilancia_fondo", "grupos_ciudad",
        "secretos_favores", "politica_municipal", "alcaldia", "alcaldia_campana", "alcaldia_crisis", "alcaldia_asuntos", "alcaldia_corrupcion", "alcaldia_sin_elecciones", "aparatos_reparto", "portatil_bateria", "portatil_perdida",
        "mesa_brisca", "mesa_tute", "mesa_mus", "mesa_parchis", "mesa_ajedrez", "mesa_truco", "mesa_chinchon", "mesa_escoba", "mesa_guerra", "bingo", "tragaperras_historia", "casino_caballos", "mesa_dificultad", "mesa_apuestas", "mus_senas", "karaoke", "torneos", "modo_guardar", "exploracion",
        "narrador_sucesos", "narrador_buenos_dias", "calma_peligro", "periodico_manana", "tertulia_radio", "cronica_ciudad", "tiempo_variado", "temporales",
        "niebla_radar", "estaciones_ciudad", "fiestas_calendario", "nochevieja_plaza", "mision_al_entrar", "protector_bordes", "avisos_amenaza",
        "caos_peatones", "caos_vehiculos", "caos_reacciones", "caos_consecuencias",
        "pareja_se_entera", "cafeina", "venta_casas", "inquilinos_trato", "tope_ingresos", "embarazo_imprevisto", "celos_pareja", "planes_amigos",
        "permitir_trucos", "trucos_amigos", "aliados_policia", "busqueda_laboratorio", "atracos_noche", "desarmar", "familia_ritmo", "gato_comida", "gato_trucos", "gato_aranazo", "mascotas_escapan", "casa_hijos", "casa_hijos_enfado", "familia_tiempo", "familia_cuidados",
        "epoca_presente", "ventanillas", "golpes_vehiculo", "taxi_llaves", "grua_llaves", "alquiler_oficio_dias", "aficiones_material", "instituto", "permiso_salir", "vacaciones_trabajo", "cursos_escolares", "examenes_hijos", "cursos_propios", "viajes_familia",
        "ganaderia", "retirada_veterinaria", "ganado_aprovechar", "apicultura", "riesgos_campo", "campo_vida", "casa_rural", "campo_conflictos", "campo_crimen", "servicios_rurales", "emergencias_campo", "farmacia_clinica",
        "hijos_max", "momentos_hijos", "ninera_fija", "nietos", "nietos_cuidar", "abuelos_cuidan", "herencia_elegir",
        "perfil_juego", "perfil_previo")


def foto(cfg):
    """Las opciones de juego de ahora, para guardarlas con la partida."""
    from .config import POR_DEFECTO
    return {k: cfg[k] for k in FOTO if k in POR_DEFECTO}


def _valida(k, v):
    from .config import POR_DEFECTO, OPCIONES
    if k not in POR_DEFECTO or not isinstance(v, type(POR_DEFECTO[k])):
        return False
    return k not in OPCIONES or v in OPCIONES[k]


def diferencias(cfg, guardadas):
    """Las claves cuyo valor en la partida guardada es otro que el de ahora."""
    if not isinstance(guardadas, dict):
        return []
    return [k for k in FOTO if k in guardadas and _valida(k, guardadas[k]) and guardadas[k] != cfg[k]]


def _registro(app):
    from . import menus_juego
    return menus_juego.opciones(app, abrir=False).registro


def describir(app, guardadas, claves, puestas=False):
    """«Vida realista: sí; ahora, no», con los nombres de Opciones; con puestas, «Vida realista: sí, en lugar de no»."""
    reg = _registro(app)
    cfg = app.cfg
    partes = []
    for k in claves:
        o = reg.por_clave.get(k)
        if o is None:
            continue
        ahora = cfg.v[k]
        try:
            texto_ahora = o.texto
            cfg.v[k] = guardadas[k]
            texto_antes = o.texto
        finally:
            cfg.v[k] = ahora
        nombre = getattr(o, "nombre", None) or ""
        valor_ahora = texto_ahora[len(nombre) + 2:] if nombre and texto_ahora.startswith(nombre + ": ") else texto_ahora
        marca = tr(" (ahora sin efecto)")
        plantilla = tr("{antes}, en lugar de {ahora}") if puestas else tr("{antes}; ahora, {ahora}")
        partes.append(plantilla.format(antes=texto_antes.replace(marca, ""), ahora=valor_ahora.replace(marca, "")))
    return ". ".join(partes)


def poner(app, guardadas):
    """Pone las opciones de juego de la partida. Devuelve las que ha cambiado."""
    claves = diferencias(app.cfg, guardadas)
    for k in claves:
        app.cfg.v[k] = guardadas[k]              # tal cual, sin volver a aplicar su perfil: el resto de lo guardado ya viene como estaba
    if claves:
        app.cfg.guardar()
    return claves


def al_cargar(p, d):
    """Tras cargar una partida de una ranura: según la opción, avisa de que sus opciones de juego eran otras o las pone.
    Una partida de antes de la 1.8.3 no trae ninguna: no se dice nada."""
    guardadas = d.get("opciones_juego") if isinstance(d, dict) else None
    p.opciones_guardadas = dict(guardadas) if isinstance(guardadas, dict) else None
    app = p.app
    if app.cfg["opciones_propias"]:              # ya se han puesto las suyas al empezarla (opciones_propias.py)
        return
    if not p.opciones_guardadas:
        return
    modo = app.cfg["opciones_partida"]
    claves = diferencias(app.cfg, p.opciones_guardadas)
    if not claves or modo == "no":
        return
    texto = describir(app, p.opciones_guardadas, claves, puestas=(modo == "recuperar"))
    if modo == "recuperar":
        poner(app, p.opciones_guardadas)
        app.son("notificacion")
        p.decir(tr("Se ponen las opciones de juego que tenía esta partida al guardarla: {texto}.").format(texto=texto))
        return
    app.son("notificacion")
    p.decir((tr("Esta partida se guardó con una opción de juego distinta de la de ahora: {texto}.") if len(claves) == 1
             else tr("Esta partida se guardó con {n} opciones de juego distintas de las de ahora: {texto}.")).format(n=len(claves), texto=texto)
            + " " + tr("Para jugarla como entonces, en Opciones, Partidas guardadas, elige Usar las opciones de juego de esta partida."))


def pendientes(app):
    """Las opciones de juego de la partida que juegas que son otras que las de ahora."""
    p = getattr(app, "partida", None)
    return diferencias(app.cfg, getattr(p, "opciones_guardadas", None)) if p is not None else []


def usar_las_de_la_partida(app):
    p = getattr(app, "partida", None)
    guardadas = getattr(p, "opciones_guardadas", None) if p is not None else None
    claves = diferencias(app.cfg, guardadas)
    if not claves:
        app.son("error")
        app.decir(tr("Las opciones de juego ya son las de esta partida, o no hay ninguna partida cargada de una ranura con sus opciones guardadas."), True)
        return
    texto = describir(app, guardadas, claves, puestas=True)
    poner(app, guardadas)
    app.son("guardado")
    app.decir(tr("Hecho: {texto}.").format(texto=texto), True)
