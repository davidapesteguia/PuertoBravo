"""Las secciones del editor repartidas en grupos, para la vista en árbol, y la búsqueda de una sección por su nombre.

GRUPOS dice qué va en cada sitio: [(título del grupo, [(título del subgrupo, "claves separadas por espacios")])]. Una clave puede
acabar o empezar en asterisco («banda_ajena*»), y una escrita entera manda sobre las que lo llevan. Una sección nueva que no esté
en ningún sitio sale en el subgrupo de la que tiene antes en la lista de secciones, que es la de su tema: así no se pierde
ninguna. El orden dentro de un subgrupo es el de la lista.
"""
import fnmatch
import unicodedata

from juego.i18n import tr

GRUPOS = [
    (tr("Mapas, lugares y viajes"), [
        (tr("Localidades y lugares"), "mapas lugares tipos_lugar categorias_lugar entornos_naturaleza mundo_abierto aperturas localidades_mods epocas moneda"),
        (tr("Carreteras, trenes, barcos y aviones"), "ajuste_carretera* carreteras tramos_carretera sucesos_carretera hallazgos_carretera ferrocarril trenes lineas_tren sucesos_tren "
                                                     "tren_calle ajuste_sucesos_tren lineas_ferry vuelo torre aeronaves mapa_aire cruces mundo_vida"),
        (tr("Horarios, música y tarifas de los sitios"), "horarios_locales ambiente tarifas acciones_lugar"),
        (tr("Viajes con la familia"), "viaje_familia destinos_familia transportes_viaje planes_viaje sucesos_viaje"),
        (tr("Naturaleza y agua limpia"), "ajuste_naturaleza animales_naturaleza limpieza aguas_limpieza basuras"),
        (tr("Sitios abandonados y criptas"), "sitios_* materiales_sitio criptas* *_cripta"),
        (tr("Cementerio y funeraria"), "cementerio* funeraria* coche_funebre sepulturero tareas_cementerio"),
        (tr("Iglesias"), "vida_iglesia iglesias sermones pecados penitencias congregaciones"),
        (tr("Museos, estadio, universidad y biblioteca"), "vida_museos museos *_museo recuerdos_padre vida_estadio grada_estadio ligas vida_universidad carreras_universidad asignaturas_* "
                                                          "tambor_grada partido_parado "
            "vida_biblioteca libros_biblioteca"),
        (tr("Modo constructor y casas por encargo"), "constructor *_constructor fases_obra constructoras vehiculos_carga *casas_encargo"),
    ]),
    (tr("Misiones e historia"), [
        (tr("Misiones, capítulos y personajes"), "misiones capitulos personajes escolta_misiones contratos historia_mas estilos ajuste_estilos perfiles_juego"),
        (tr("Marli"), "*marli*"),
        (tr("Reglas del mundo y sucesos por fases"), "reglas sucesos_fases ajuste_reglas_mundo"),
        (tr("El protagonista y su vida"), "vida_protagonista vida_honrada trabajos_juntos metas_* envejecer habilidades_mas talentos mente voces_interiores pensamientos estres afrontar_estres diario "
                                          "gustos temas_gustos familia_prota*"),
        (tr("La crónica, los retos y los logros"), "cronica hitos_cronica titulos_vida avisos_juego retos_semana *clasificacion* salones_fama prestigio_vivo fans"),
    ]),
    (tr("La gente y las frases"), [
        (tr("La gente de la calle"), "detalle_gente "
            "gente caracteres aspecto_gente nombres_gente gente_conocida calle calle_ausencia reacciones buenas_acciones caos agresion_social"),
        (tr("Amistades y conocidos"), "ajuste_conocidos_mas *_conocidos ajuste_amistades planes_amigos ajuste_padrinos ceremonias llevar_conocido encuentros contactos_carcel recuperar_regalo muelle_gente "
                                      "objetos_valor"),
        (tr("Parejas y citas"), "mensajes_pareja_dia "
            "pareja_se_entera planes_pareja convivencia coche_pareja recogida_pareja *_pareja ajuste_pareja_* mudanza normas_casa perfiles_citas vestuario fin_cita vida_en_casa escenas_casa "
                                "*_embarazo *_esquiva persona_esquiva"),
        (tr("Bodas y divorcios"), "separacion regimenes_matrimonio abogados_divorcio contrato_boda"),
        (tr("Hijos y familia"), "familia etapas_familia momentos_familia familia_peligro avisos_familia familia_vida planes_hijos sucesos_salida crianza_hijos *_hijo ninera instituto casa_hijos "
                                "ninera_fija nineras_fijas nietos *_nietos abuelos_cuidan herencia_eleccion textos_padre_vivo reacciones_arma_hijos "
            "aficiones_material *ropa_hijos prendas_hijos"),
        (tr("Sueños"), "*suenos_noche ruidos_despertar giros_sueno suenos suenos_gente"),
        (tr("Gente con poder y política"), "poder *_poder politica alcaldia *_alcaldia votar"),
        (tr("Animales de compañía"), "mascotas* *_gato perro_adiestrado razas_perro"),
    ]),
    (tr("Vehículos"), [
        (tr("Los vehículos y la calle"), "semaforos rodeos "
            "vehiculos vehiculos_* masas_vehiculo lesiones caidas_moto puertas_pasajeros ventanillas combustible volante copiloto realismo"),
        (tr("Carreras, saltos y retos"), "carreras carreras_ilegales pilotos_ilegales pruebas_deportivas saltos rampas paracaidas paracaidas_saltos dianas escuelas retos *parque*"),
        (tr("Taller y mejoras"), "ajuste_cabina pasos_cabina encargos_cabina "
            "talleres* *_taller mecanico_mas *_mecanico mejoras tuneo claxones desguace"),
        (tr("Barcos y buceo"), "astillero mejoras_barco buceo pecios"),
        (tr("Tráileres y su carga"), "ajuste_trailer cargas_trailer"),
        (tr("Comprar, prestar y que te lo roben"), "concesionario_propio compradores_coches *prestamo* robo_vehiculos barrios_robo aparcamientos_vigilados antiguo_dueno caracteres_dueno"),
    ]),
    (tr("Armas, combate y heridas"), [
        (tr("Armas y protecciones"), "armas protecciones proteccion_piezas defensa desgaste taller_armas pedidos_armas taller_modelos modelos_taller mejoras_taller"),
        (tr("Combate"), "amenazas mira combate_mas tipos_enemigo desarme noqueo duelos_navaja rivales_navaja ring_calle luchas_ring combates aliento"),
        (tr("Salud y heridas"), "heridas salud_vida farmacia_clinica enfermedades* cronicas_causas"),
    ]),
    (tr("Bandas y crimen"), [
        (tr("Tu banda"), "banda_propia rangos_banda sedes_* *_banda banda_* capo"),
        (tr("Las demás bandas"), "bandas pactos reconquista guerra_barrios coaliciones_bandas asociacion_bandas conspiraciones captura_bandas rivales apodos_rival clases_rival"),
        (tr("Entrar en una banda"), "banda_ajena*"),
        (tr("Protección de los barrios"), "proteccion_barrios niveles_proteccion proteccion_vecinos"),
        (tr("Atracos y golpes"), "grupo_golpes traslados_grupo cara_tapada "
            "atracos alarma_golpes policia_golpes cajas_locales robo_guardias asaltos_locales robo_casas perfiles_casa golpes *_golpe ajuste_furgon_blindado mascaras* suplantacion disfraces_uniformes "
                                 "uniformes"),
        (tr("Contrabando, encargos y mercado negro"), "*contrabando* alijos retenes exportacion encargos_exportacion mercancias *_suministro mercado_barrios *receptador* tactica a_la_vista fraude_seguro tratos_hampa "
                                                      "bajos_fondos tomar_locales locales_propios"),
        (tr("Testigos, pruebas y rumores"), "testigos_corren pruebas_crimen sucesos_crimen rumores_calle vigilancia_fondo grupos_ciudad* investigacion_grabaciones grabaciones_capas casos_detective"),
    ]),
    (tr("Policía y justicia"), [
        (tr("La policía que te persigue"), "policia_niveles persecuciones policia_persecucion persecucion_agua policia_dureza helicoptero_ataque cazarrecompensas buscados mal_aparcado"),
        (tr("Ser policía"), "comisaria_* "
            "policia_oficio policia_equipo policia_academia policia_bandas avisos_policia aviso_pendientes avisos_progreso reserva_policia encargos_especiales"),
        (tr("Juicios y cárcel"), "justicia cargos_justicia abogados jueces juzgados presos *_carcel planes_fuga prision_fuera"),
        (tr("La vida cívica"), "aviso_112 "
            "ajuste_emergencias emergencias avisos_vecinos *juicio* ajuste_informante corruptos_prensa"),
    ]),
    (tr("Trabajos y oficios"), [
        (tr("Jornadas, empleos y estudios"), "vacaciones_trabajo cursos_escolares cursos_escuela preguntas_curso "
            "jornadas empleos_fijos titulos incidencias_trabajo carnes oficios_jugados* rituales_* tareas_grupo"),
        (tr("Trabajos con su propio juego"), "*oficios_oido averias_electricas casos_cerrajero pacientes_veterinario males_animales llamadas_emergencia tramos_radio ajuste_empresa_oficio empresas_oficio "
            "ajuste_turnos_hosteleria *_turnos dependiente clientes_tienda *_pasajeros *carpinteria* maderas_ataud agencia_recados encargos_recados trabajos_mundo minas"),
        (tr("Periodismo"), "ajuste_periodismo *_prensa"),
        (tr("Licitaciones y Oficina de Empleo"), "*licitaciones empresas_rivales ajuste_plantilla_oficina rasgos_empleado"),
    ]),
    (tr("Negocios, casas y dinero"), [
        (tr("Tus negocios"), "ajuste_ampliaciones ajuste_ataudes_distancia ajuste_gasolinera_propia locales_perdidos "
            "negocios_* *_negocio *_negocio_mas clientela afluencia* llamar_encargado ceder_negocio seguridad_privada niveles_seguridad mejoras_negocio apagones ajuste_puesto_mercado ciudad_mas discoteca* "
                             "tipos_negocio_mas"),
        (tr("Almacenes y producción"), "ajuste_cocina_negocios ingredientes_cocina platos_cocina proveedores_cocina ajuste_encargos_comida clientes_encargo "
            "ajuste_almacenes produccion_legal"),
        (tr("Comprar y vender casas y negocios"), "venta_casa venta_lugares mercado_vivo mercado_precios eventos_mercado distritos_mercado"),
        (tr("Alquileres e inquilinos"), "alquiler alquileres *inquilino*"),
        (tr("Tu casa"), "muebles *_casa casa_limpia venta_patio establo_obra"),
        (tr("Banco, bolsa y movimientos"), "riesgo_banco ajuste_pagos "
            "intereses_banco plazos_fijos bolsa bolsa_empresas ajuste_movimientos conceptos_dinero"),
        (tr("Joyería"), "joyeria *_joyeria joyas_puestas"),
    ]),
    (tr("Tiendas, comida y ropa"), [
        (tr("Comida y cocina"), "comidas cartas productos recetas cocina cocina_pasos *domicilio ventanilla_comida cafeina"),
        (tr("Tiendas y mostradores"), "bolsas_compra "
            "objetos pasillos tipos_tienda mostradores mochila"),
        (tr("Ropa, calzado y limpieza"), "prendas complementos calzado calzado_gasto ropa_olor cesta_ropa manchas puerta_sucio"),
        (tr("Peluquería, tatuajes e imagen"), "peinados barbas cuidados tatuajes zonas_tatuaje estudios_imagen"),
        (tr("Necesidades del cuerpo"), "necesidades bano dormir_calle vida_mas"),
    ]),
    (tr("El campo, la caza y el mar"), [
        (tr("Cultivos y huerto"), "campos faenas_campo cultivos agronomia sanidad_cultivos huerto hortalizas frutales agroindustria recetas_obrador registro_productos certificacion_campo agua_campo despensa_campo "
                                  "cesta_granja"),
        (tr("Ganado y colmenas"), "ganaderia *_ganaderia enfermedades_ganado ganado_aprovecha apicultura"),
        (tr("Vida, maquinaria y peligros del campo"), "riesgos_campo campo_* *_campo *servicios_rurales"),
        (tr("Bosque"), "bosque especies_bosque *silvicultura"),
        (tr("Pesca y mar"), "pesca_capturas mar_abierto piratas piratas_* "
            "peces pesca_mas acuicultura especies_acuicultura conservera recetas_conservera litoral *_litoral"),
        (tr("Caza"), "caza_* presas_caza encargos_caza rastreo_caza licencias_ocio"),
    ]),
    (tr("Ocio, deportes y espectáculos"), [
        (tr("Tiempo libre, juegos y apuestas"), "ocio *_ocio zonas_dardos *_golf mesas_poquer caballos ocio_mesa *_mesa bingo tragaperras maquinas_tragaperras deportes *torneos"),
        (tr("Teatro, conciertos y karaoke"), "espectaculos salas_espectaculo funciones karaoke canciones_karaoke"),
        (tr("Tele, consola y red"), "canales_tele programas_tele preguntas_concurso juegos_consola sucesos_vida publicaciones_red"),
    ]),
    (tr("El tiempo, las fiestas y los sucesos"), [
        (tr("El reloj, el clima y las fiestas"), "duracion_dia ajuste_tiempo_real clima tiempos estaciones_ciudad fiestas_* *nochevieja"),
        (tr("Sucesos de la calle"), "fuego_vecino temblores "
            "sucesos ajuste_sucesos_* entornos_suceso"),
        (tr("Periódico, radio y narradores"), "narrador* periodico_diario titulares_diario blancos_prensa tertulia_radio llamadas_tertulia"),
    ]),
    (tr("Móvil, sonido y accesibilidad"), [
        (tr("El móvil, la agenda y el portátil"), "agenda ideas_ahora movil_vivo ajuste_avisos_movil clases_aviso ajuste_por_contestar portatil *_portatil"),
        (tr("Ayudas y orientación"), "accesibilidad perfiles_ayudas ayudas_juego orientacion exploracion bordes marcadores_personales temas_pantalla voz_avisos novatos foro_183c guardar_partida"),
        (tr("Sonido y ambiente"), "ambientes_interior ajuste_ambientes_interior ajustes_acustica grupos_sonido ecos_lugares suelas_sonido sonido_mas ambiente_barrios cielo_ambiente aparatos_cielo"),
        (tr("Trucos"), "ajustes_trucos categorias_trucos trucos armas_trucos"),
    ]),
    (tr("Contenido para adultos"), [
        (tr("Personas, citas y noches"), "personas actividades regalos *_privadas *_privados tipos_noche articulos_intimos fantasias ambientes_noche ajustes_noches adultos_ciudad"),
        (tr("Sustancias y adicciones"), "sustancias *_sustancias ajuste_voluntad *adicciones"),
        (tr("El lado malo con tu pareja"), "ajuste_complices *_complice"),
    ]),
    (tr("Jugar en línea"), [
        (tr("En un servidor"), "asientos_linea "
            "*_servidor notas_* lonja_articulos encargos_tipos mercado_productos temporada_sucesos contenido_en_linea nunca_en_linea"),
    ]),
]


def _donde():
    """({clave entera: (grupo, subgrupo)}, [(patrón, (grupo, subgrupo))])."""
    enteras, patrones = {}, []
    for g, (_, subs) in enumerate(GRUPOS):
        for s, (_, claves) in enumerate(subs):
            for k in claves.split():
                if "*" in k:
                    patrones.append((k, (g, s)))
                else:
                    enteras[k] = (g, s)
    return enteras, patrones


def sitio(clave, antes=(0, 0)):
    """El grupo y el subgrupo de una sección. La que no está en ninguno, con la que va antes."""
    enteras, patrones = _donde()
    return enteras.get(clave) or next((s for p, s in patrones if fnmatch.fnmatchcase(clave, p)), antes)


def arbol(secciones):
    """[(grupo, [(subgrupo, [número de la sección en la lista])])], con todas las secciones y sin grupos vacíos."""
    enteras, patrones = _donde()
    dentro, antes = {}, (0, 0)
    for n, x in enumerate(secciones):
        antes = enteras.get(x[0]) or next((s for p, s in patrones if fnmatch.fnmatchcase(x[0], p)), antes)
        dentro.setdefault(antes, []).append(n)
    out = []
    for g, (titulo, subs) in enumerate(GRUPOS):
        hijos = [(nombre, dentro[(g, s)]) for s, (nombre, _) in enumerate(subs) if (g, s) in dentro]
        if hijos:
            out.append((titulo, hijos))
    return out


def _plano(t):
    """Sin tildes ni mayúsculas, para buscar."""
    return "".join(c for c in unicodedata.normalize("NFKD", str(t).lower()) if not unicodedata.combining(c))


def buscar(secciones, texto):
    """Los números de las secciones que tienen todas esas palabras en su nombre, en su grupo o en su identificador. Primero,
    las que las tienen en el nombre."""
    palabras = _plano(texto).split()
    if not palabras:
        return list(range(len(secciones)))
    caminos = {n: f"{g} {s}" for g, subs in arbol(secciones) for s, ns in subs for n in ns}
    en_nombre = [n for n, x in enumerate(secciones) if all(p in _plano(x[1]) for p in palabras)]
    resto = [n for n, x in enumerate(secciones) if n not in set(en_nombre) and all(p in _plano(f"{x[1]} {caminos[n]} {x[0]}") for p in palabras)]
    return en_nombre + resto
