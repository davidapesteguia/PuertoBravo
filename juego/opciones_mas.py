"""Las opciones de las mecánicas que se suman a una sección ya existente de Opciones, sin tocar menus_opciones.py, que ya
no cabe más.

Cada módulo da las suyas con opciones(si_no, lista_p, D), como los del campo (opciones_campo.py), y se apunta en la lista
de su sección. Salen al final de ella, en el orden en que se leen aquí, salvo las de DETRAS_DE, que van junto a las que
tratan de lo mismo: con secciones de más de cien opciones, lo que va junto se oye junto."""
from . import venta_patio, oficios_oido, abuelos_cuidan, acciones_lugar, alarma_golpes, ampliar_negocios, armas_en_casa, aparcado, mal_aparcado, armas_categorias, asaltos, aspecto_vehiculos, ataudes_distancia, cabina_pintura, establo_casa, establo_obra, cuenta_negocio, encargos_taller, gasolinera_propia, genero_piezas, pagar_de, avisar, aviso_pendientes, avisos_voz, calabozo, bolsas_compra, captura, turno_comisaria, cara_tapada, carretera_entorno, casa_limpia, cesta_ropa, cielo_ambiente, coche_pareja, cocina_pasos, cocina_raciones, dinero_movimientos, distancias, encargos_red, familia_tope, ferrocarril_sucesos, fijar_filtro, fin_cita, gente_conocida, grupo_golpes, helicoptero_ataque, herencia_eleccion, huida_agua, localidades_mods, llevar_conocido, locales_perdidos, mascaras, movil_apartados, negocios_mas, nietos, ninera_fija, nombres_gente, pareja_dia, patio_casa, perfil_juego, policia_mapa, por_contestar, prision_fuera, puerta_sucio, recuperar_regalo, semaforos, sucesos_fases, turnos_hosteleria, vacaciones, vehiculo_puerta, viaje_gps, rodeos, ventanilla_comida, viaje_familia, vida_en_casa, cursos
from .i18n import tr


# Dónde va cada opción dentro de su sección: {opción: (las que salen seguidas detrás de ella)}. Con "" van las primeras.
# Una opción va siempre detrás de la que la enciende (opciones_dep.py).
DETRAS_DE = {
    "": ("perfil_juego", "perfil_esconde"),
    # Movimiento y conducción
    "combustible": ("carga_en_casa",),
    "normas_trafico": ("semaforos_duracion",),
    "motos_calle": ("electricos_calle",),
    "carretera_trafico": ("carretera_vida", "carretera_esperas", "carretera_tiempo", "carretera_frente"),
    # Orientación y avisos
    "direcciones": ("distancias",),
    # La calle: gente, policía y bandas
    "disfraz_policia": ("mascaras",),
    "helicoptero_policia": ("helicoptero_dispara", "persecucion_agua"),
    "golpes_negociador": ("golpes_alarma", "golpes_botin"),
    "avisos_suben": ("policia_aviso_plazo",),
    "policia_conductor_marcha": ("policia_moto",),
    # Vida, reputación y consecuencias
    "tope_ingresos": ("dinero_sin_decir",),
    "catastrofes": ("sucesos_fases", "sucesos_fases_efecto", "acciones_lugar"),
    "tu_casa": ("limpiar_casa", "limpieza_convive", "patio_casa", "patio_cria", "patio_gallo", "venta_patio", "establo_casa", "establo_ciudad"),
    "compras_internet": ("compra_espacio", "cocina_pasos", "ventanilla_comida"),
    "negocios_vivos": ("limpieza_automatica", "anuncio_radio"),
    "perro_rastreo": ("perro_defensa", "perro_adiestramiento"),
    "contactos_carcel_favores": ("carcel_fuera",),
    "citas_interactivas": ("pareja_invita", "fin_cita"),
    "oficios_jugados": ("turnos_hosteleria", "turnos_dificultad", "turnos_reloj"),
    "embarazo_imprevisto": ("embarazo_mimos", "vida_en_casa"),
    "prestar_coche_pide": ("prestar_coche_cuales", "prestar_coche_reclamar"),
    "suenos_nuevos": ("regalo_recuperar",),
    "ropa_arreglos": ("cesta_ropa", "puerta_sucio"),
}


def ordenar(ops):
    """Las opciones de una sección, con las de DETRAS_DE en su sitio. Si la de delante no está, se quedan donde estaban."""
    clave = {id(o): getattr(o, "clave", None) for o in ops}
    hay = {c for c in clave.values() if c}
    for delante, suyas in DETRAS_DE.items():
        mueve = [o for c in suyas for o in ops if clave[id(o)] == c]
        if not mueve or (delante and delante not in hay):
            continue
        resto = [o for o in ops if not any(o is x for x in mueve)]
        i = next((k + 1 for k, o in enumerate(resto) if delante and clave[id(o)] == delante), 0)
        ops = resto[:i] + mueve + resto[i:]
    return ops


def _por_seccion():
    """{título de la sección: módulos}. Los títulos son los mismos textos con que menus_opciones.py abre cada una."""
    return {
        tr("Voz"): (avisos_voz,),
        tr("Movimiento y conducción"): (semaforos, carretera_entorno, ferrocarril_sucesos, vehiculo_puerta, aparcado, mal_aparcado, viaje_gps, rodeos),
        tr("Orientación y avisos"): (distancias, aspecto_vehiculos),
        tr("Combate y dificultad"): (fijar_filtro, armas_categorias),
        tr("La calle: gente, policía y bandas"): (nombres_gente, gente_conocida, aviso_pendientes, calabozo, turno_comisaria, helicoptero_ataque, policia_mapa, cielo_ambiente, alarma_golpes, huida_agua, asaltos, mascaras, cara_tapada, captura),
        tr("Tu banda, tu armero y tu taller de armas"): (grupo_golpes, locales_perdidos),
        tr("Vida, reputación y consecuencias"): (perfil_juego, dinero_movimientos, sucesos_fases, acciones_lugar, cesta_ropa, puerta_sucio, casa_limpia, patio_casa, venta_patio, establo_casa, establo_obra, bolsas_compra, cocina_pasos, cocina_raciones, turnos_hosteleria, oficios_oido, ventanilla_comida, coche_pareja, llevar_conocido, recuperar_regalo, vida_en_casa, armas_en_casa, pareja_dia, fin_cita, prision_fuera, vacaciones, cursos, viaje_familia, negocios_mas,
                                                 cuenta_negocio, ampliar_negocios, pagar_de, gasolinera_propia, encargos_taller, cabina_pintura, genero_piezas, ataudes_distancia,
                                                  familia_tope, ninera_fija, nietos, abuelos_cuidan, herencia_eleccion),
        tr("El móvil y el portátil"): (avisar, por_contestar, movil_apartados),
        tr("Jugar en línea"): (encargos_red,),
        tr("Partidas guardadas"): (localidades_mods,),
    }


def extra(titulo, si_no, lista_p, D):
    """Las opciones que se suman a la sección de ese título."""
    ops = []
    for modulo in _por_seccion().get(titulo, ()):
        ops += modulo.opciones(si_no, lista_p, D)
    return ops
