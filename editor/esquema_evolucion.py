"""Esquema del editor para lo que salió del foro (mensajes 1012 y 1013) en la 1.8.5: data/datos/evolucion.json, con las
joyas que llevas puestas (juego/joyas_puestas.py), el armero de tu banda (arsenal_banda.py), el taller de armas por
modelos (taller_modelos.py: números, modelos y mejoras), los que esperan un ascenso (ascensos.py) y los intereses del
banco (banco_intereses.py)."""
from juego.i18n import tr
from juego import (apagones, casa_hijos, arsenal_banda, salud, movil_vivo, fiestas_mas, carnes, oficios_jugados, deportes, metas, alquileres, familia_prota, reglas as reglas_mundo, vigia, robo_casas, bajos_fondos, heridas, combate_mas, vehiculos_mas, negocios_vivos, pesca_mas, ciudad_mas, vida_mas, mundo_vida, sonido_mas, historia_mas, adultos_ciudad, cruces, banda_chofer, banda_negocios, banda_romance, banda_tareas, banda_viva, clientela, negocios_mas, tragaperras, ascensos, avisos_juego, banco_intereses, banda_heridos, desgaste, habilidades_mas, joyas_puestas, mascotas_mas, mercado_vivo,
                   mundo_abierto, negocios_vida, ninera, instituto, novatos, ropa_hijos, sedes_banda, seguridad_privada, taller_modelos, calle_ausencia, rodeos, llamar_encargado, mercado_precios, afluencia, tratos_hampa,
                   coaliciones, asociacion_bandas, plazos_fijos, riesgo_banco, semaforos, bolsas_compra)


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_PCT = tr("Por ciento, de 0 a 100.")
_FRASES = tr("Una por línea; se dice una al azar.")

# (etiqueta, ayuda, mínimo, máximo) de cada número; lo que no esté aquí se ofrece con su clave
_NUMEROS = {
    "joyas_puestas": {
        "estilo_elegante": (tr("Elegancia por ir de estilo elegante"), "", 0, 100), "estilo_fiesta": (tr("Por ir de fiesta"), "", 0, 100),
        "estilo_calle": (tr("Por ir de calle"), "", 0, 100), "estilo_deporte": (tr("Por ir de deporte"), "", 0, 100), "estilo_otro": (tr("Por otra ropa"), "", 0, 100),
        "conjunto": (tr("Por ir conjuntado"), "", 0, 100), "joyas_max": (tr("Lo más que dan las joyas"), "", 0, 100),
        "valor_tope": (tr("Euros en joyas con los que se llega a ese máximo"), "", 1, 10000000), "cert": (tr("Por cada joya con certificado"), "", 0, 50),
        "cert_max": (tr("Y como mucho por los certificados"), "", 0, 100), "max_piezas": (tr("Joyas a la vez sin recargar"), "", 1, 20),
        "sobrecarga": (tr("Lo que resta cada una de más"), "", 0, 100), "sucio": (tr("Lo que resta ir sin duchar"), "", 0, 100),
        "cita_div": (tr("Cada cuántos puntos de elegancia, uno más de afinidad en una cita"), "", 1, 100),
        "cita_frase": (tr("Elegancia para que se fije en una cita"), "", 0, 100), "vendedor_pct": (tr("Lo que sube vender coches con elegancia 100"), _PCT, 0, 100),
        "prestigio_umbral": (tr("Elegancia para ganar prestigio en sitios elegantes"), "", 0, 100), "prestigio": (tr("Prestigio que se gana, una vez al día"), "", 0, 10),
        "riesgo_pct": (tr("Probabilidad de tirón cada hora, con joyas del valor de abajo"), _PCT, 0, 100),
        "riesgo_valor": (tr("Euros en joyas a partir de los que hay riesgo"), "", 0, 10000000), "riesgo_desde": (tr("Hora desde la que hay riesgo"), "", 0, 23),
        "riesgo_hasta": (tr("Hora hasta la que hay riesgo"), "", 0, 23), "recupera_pct": (tr("Probabilidad de que la policía recupere una joya con certificado"), _PCT, 0, 100),
        "recupera_dias": (tr("Días que tarda en saberse"), "", 0, 60), "recuerda_pct": (tr("Probabilidad de que te recuerde lo que le regalaste en una cita"), _PCT, 0, 100),
        "recuerda_afinidad": (tr("Afinidad que suma al recordarlo"), "", 0, 20)},
    "arsenal_banda": {
        "balas_por_arma": (tr("Balas que te llevas al coger un arma del armero"), "", 0, 1000), "espera_min": (tr("Segundos como poco entre dos ataques"), "", 0, 10),
        "espera_mult": (tr("Cuántas veces el ritmo del arma tarda uno de los tuyos"), "", 1, 10), "dano_pct": (tr("Daño de los tuyos con un arma, por ciento del tuyo"), "", 1, 300),
        "cuerpo_cerca": (tr("Metros a los que va a por alguien con un arma de cuerpo a cuerpo"), "", 0, 50), "aviso_cada": (tr("Minutos entre dos avisos de sin balas"), "", 0, 600),
        "historial": (tr("Movimientos del armero que se recuerdan"), "", 1, 200),
        "cargadores_lleva": (tr("Cargadores de más que se lleva cada uno al darle un arma, y al recargar del armero"), tr("Además del cargador lleno."), 0, 50),
        "recarga_seg": (tr("Segundos que tarda uno de los tuyos en recargar"), "", 0, 30),
        "comprar_pct": (tr("Lo que cuesta encargar algo para el armero, por ciento del precio de la armería"), "", 1, 1000),
        "prot_para_pct": (tr("Lo que para una prenda de protección de cada golpe a uno de los tuyos"), _PCT, 0, 100)},
    "taller_modelos": {
        "horas_noche": (tr("Horas de banco cada noche, sin mejoras"), "", 1, 100), "calidad_pct": (tr("Lo que sube el precio cada punto de calidad"), _PCT, 0, 100),
        "fiel_pct": (tr("Lo que sube el precio cada pedido cumplido a la misma banda"), _PCT, 0, 100), "fiel_max": (tr("Y como mucho"), _PCT, 0, 100),
        "fuerza_por_arma": (tr("Fuerza que gana una banda por cada arma que le vendes"), tr("En la reconquista, de 0 a 100."), 0, 10),
        "historial": (tr("Ventas que se recuerdan"), "", 1, 200), "calor_turno": (tr("Lo que se habla más del taller cada noche con el turno de noche"), "", 0, 10)},
    "ascensos_banda": {
        "grados_max": (tr("Grados dentro de cada rango"), "", 0, 10), "grado_sueldo_pct": (tr("Lo que sube la paga cada grado"), _PCT, 0, 200),
        "grado_lealtad": (tr("Lealtad al darle un grado"), "", 0, 100), "paga_extra": (tr("Euros de la paga extra"), "", 0, 100000), "paga_lealtad": (tr("Lealtad de la paga extra"), "", 0, 100),
        "encargo_lealtad": (tr("Lealtad de un encargo de confianza"), "", 0, 100), "encargo_meritos": (tr("Méritos de un encargo de confianza"), "", 0, 100),
        "encargo_dias": (tr("Días entre dos encargos de confianza"), "", 0, 365), "promesa_lealtad": (tr("Lealtad al cumplir la promesa"), "", 0, 100),
        "promesa_rota": (tr("Lealtad que pierde si la rompes"), "", 0, 100), "promesa_dias": (tr("Días que tienes para cumplirla con hueco"), "", 0, 60),
        "queja_dias": (tr("Cada cuántos días se queja"), "", 1, 60), "queja_resta": (tr("Lealtad que pierde al quejarse"), "", 0, 100),
        "irse_dias": (tr("Días de espera tras los que se puede ir"), "", 1, 365), "irse_lealtad": (tr("Lealtad por debajo de la que se puede ir"), "", 0, 100),
        "irse_pct": (tr("Probabilidad de irse cada día"), _PCT, 0, 100), "aviso_dias": (tr("Días entre dos avisos de quién espera"), "", 1, 60)},
    "intereses_banco": {
        "tramo_1": (tr("Euros del primer tramo"), "", 0, 100000000), "tasa_1": (tr("Interés del primer tramo, por ciento al día"), "", 0, 10),
        "tramo_2": (tr("Euros hasta donde llega el segundo tramo"), "", 0, 1000000000), "tasa_2": (tr("Interés del segundo tramo"), "", 0, 10),
        "tasa_3": (tr("Interés de lo que pasa del segundo tramo"), "", 0, 10), "tope_dia": (tr("Tope de intereses al día, en euros"), "", 0, 1000000),
        "prestigio": (tr("Prestigio para el interés de más"), "", 0, 100), "prestigio_pct": (tr("Lo que sube el interés con ese prestigio"), _PCT, 0, 500),
        "antes": (tr("Interés de «generosos», por ciento al día"), "", 0, 10), "antes_prestigio": (tr("Y con mucho prestigio"), "", 0, 10)},
    "plazos_fijos": {
        "minimo": (tr("Euros mínimos de un plazo fijo"), "", 1, 100000000), "maximo_total": (tr("Euros como mucho entre todos tus plazos"), "", 1, 1000000000),
        "maximo_plazos": (tr("Plazos fijos a la vez"), "", 1, 50), "anos_min": (tr("Plazo más corto, en años del juego"), "", 1, 50),
        "anos_max": (tr("Plazo más largo, en años del juego"), "", 1, 50),
        "tasa_base": (tr("Interés mínimo del plazo más corto, por ciento al año del juego"), "", 0, 100),
        "tasa_por_ano": (tr("Lo que sube el interés mínimo por cada año de más"), "", 0, 100),
        "ajuste_mensual": (tr("Interés de menos si se cobra cada mes"), tr("Puntos que se restan al interés."), 0, 100),
        "ajuste_trimestral": (tr("Interés de menos si se cobra cada trimestre"), tr("Puntos que se restan al interés."), 0, 100),
        "prima_base": (tr("Lo que da de más que la cuenta el plazo más corto, por ciento"), tr("Ya quitada la retención. El plazo da esto o el interés mínimo, lo que sea más."), 0, 1000),
        "prima_por_ano": (tr("Y por cada año de más"), _PCT, 0, 1000),
        "prima_mensual": (tr("De menos si se cobra cada mes"), _PCT, 0, 1000), "prima_trimestral": (tr("De menos si se cobra cada trimestre"), _PCT, 0, 1000),
        "penalizacion_meses": (tr("Meses de intereses que cuesta romperlo antes de tiempo"), tr("Un mes del juego es la doceava parte del año."), 0, 120),
        "retencion_pct": (tr("Retención de los intereses para Hacienda"), _PCT, 0, 100),
        "generosos_pct": (tr("Interés con «generosos», por ciento del de serie"), "", 1, 1000),
        "generosos_penalizacion_pct": (tr("Penalización con «generosos», por ciento de la de serie"), "", 0, 100)},
    "bolsas_compra": {
        "poco_pct": (tr("Lo que cabe con «poca», por ciento de lo normal"), tr("Lo normal está en la cocina: cosas de comida que el jugador puede llevar encima."), 1, 1000),
        "mucho_pct": (tr("Con «mucha», por ciento"), "", 1, 1000), "muchisimo_pct": (tr("Con «muchísima», por ciento"), "", 1, 5000),
        "bolsa_cabe": (tr("Cosas de más que caben en cada bolsa de tela"), tr("Con 0, no se venden."), 0, 200), "bolsas_max": (tr("Bolsas que se pueden llevar"), tr("Con 0, no se venden."), 0, 50),
        "bolsa_precio": (tr("Precio de una bolsa, en euros"), "", 0, 100000), "mochila_grande_mas": (tr("Cosas de más que caben con la mochila grande"), "", 0, 200)},
    "semaforos": {"corta": (tr("Segundos de cada luz con «poco»"), tr("Menos de cuatro cuentan como cuatro."), 4, 120), "normal": (tr("Con «lo normal»"), "", 4, 120),
                  "larga": (tr("Con «mucho»"), "", 4, 120)},
    "riesgo_banco": {
        "raro_dia": (tr("Probabilidad de que empiecen los rumores cada día, con muy rara vez"), _PCT, 0, 100), "a_veces_dia": (tr("Y con de vez en cuando"), _PCT, 0, 100),
        "rumores_min": (tr("Días de rumores, como poco"), "", 1, 365), "rumores_max": (tr("Y como mucho"), "", 1, 365),
        "susto_pct": (tr("Probabilidad de que se quede en un susto"), _PCT, 0, 100),
        "quiebra_pct": (tr("Probabilidad de que quiebre"), tr("Por ciento. Con lo que quede hasta 100, congela los plazos."), 0, 100),
        "retencion_min": (tr("Días que congela los plazos, como poco"), "", 1, 365), "retencion_max": (tr("Y como mucho"), "", 1, 365),
        "fondo_min": (tr("Días que tarda el fondo de garantía en pagar, como poco"), "", 1, 365), "fondo_max": (tr("Y como mucho"), "", 1, 365),
        "garantia": (tr("Euros que cubre enteros el fondo de garantía"), tr("Entre todos tus plazos fijos."), 0, 1000000000),
        "quita_min": (tr("Lo que se pierde de lo que pase de la garantía, como poco"), _PCT, 0, 100), "quita_max": (tr("Y como mucho"), _PCT, 0, 100),
        "descanso": (tr("Días sin que pueda volver a pasar"), "", 0, 3650)},
}
_NUMEROS["avisos_juego"] = {
    "pausa_voz": (tr("Segundos que espera la voz tras el sonido de un aviso importante"), "", 0, 5), "parte_min": (tr("Avisos de medianoche a partir de los que se agrupan"), "", 1, 50),
    "parte_guardar": (tr("Avisos que se guardan del parte"), "", 1, 200), "ideas": (tr("Ideas en Qué puedo hacer ahora"), "", 1, 10),
    "retos": (tr("Retos cada semana"), tr("Cero, ninguno."), 0, 10), "reto_dias": (tr("Días que dura una semana de retos"), "", 1, 60)}
_NUMEROS["apagones"] = {
    "temporal_pct": (tr("Probabilidad de apagón un día de temporal o gota fría"), _PCT, 0, 100), "azar_pct": (tr("Y un día cualquiera"), _PCT, 0, 100),
    "horas_min": (tr("Horas que dura, como poco"), "", 1, 24), "horas_max": (tr("Y como mucho"), "", 1, 24),
    "negocio_pct": (tr("Lo que dan tus negocios del barrio ese día, por ciento"), _PCT, 0, 100), "menos_busqueda": (tr("Estrellas de búsqueda de menos en un atraco allí"), "", 0, 5),
    "sensibilidad": (tr("Cuánto notan tus negocios la gente de la calle, por ciento"), _PCT, 0, 200),
    "factor_min": (tr("Lo menos que dan por la gente, por ciento"), "", 1, 100), "factor_max": (tr("Lo más"), "", 100, 500)}
_NUMEROS["ascensos_banda"]["mando_lealtad"] = (tr("Lealtad al darle el mando de una sede"), "", 0, 100)
_NUMEROS["sedes_mapa"] = {
    "resistencia": (tr("Aguante de la puerta de una sede nueva"), "", 0, 1000), "resistencia_max": (tr("Aguante máximo"), "", 1, 1000),
    "refuerzo": (tr("Aguante que suma cada refuerzo"), "", 1, 500), "refuerzo_precio": (tr("Euros de cada refuerzo"), "", 0, 1000000),
    "vigilante": (tr("Defensa de cada vigilante"), "", 0, 100), "fiesta_precio": (tr("Euros de la fiesta por cada miembro"), "", 0, 100000),
    "fiesta_lealtad": (tr("Lealtad que da una fiesta"), "", 0, 100), "fiesta_dias": (tr("Días entre dos fiestas"), "", 0, 365),
    "fiesta_policia_pct": (tr("Probabilidad de que la fiesta traiga a la policía"), _PCT, 0, 100), "fiesta_multa": (tr("Multa por la fiesta"), "", 0, 1000000),
    "cumple_precio": (tr("Euros de celebrar un cumpleaños"), "", 0, 100000), "cumple_lealtad": (tr("Lealtad por celebrarlo"), "", 0, 100),
    "cumple_olvido": (tr("Lealtad que se pierde si se te pasa"), "", 0, 100), "anio_dias": (tr("Días de un año, para los cumpleaños"), "", 1, 3650),
    "asalto_raros": (tr("Probabilidad de asalto cada día, con raros"), _PCT, 0, 100), "asalto_normales": (tr("Con normales"), _PCT, 0, 100),
    "asalto_frecuentes": (tr("Con frecuentes"), _PCT, 0, 100), "asalto_fuerza": (tr("Fuerza de un asalto"), tr("Contra el aguante de la puerta y los vigilantes, más algo de azar."), 0, 1000),
    "asalto_caja_pct": (tr("Lo que se llevan de la caja si cae"), _PCT, 0, 100), "asalto_armas_pct": (tr("Lo que se llevan del armero si cae"), _PCT, 0, 100),
    "asalto_resistencia": (tr("Aguante que pierde la puerta si cae"), "", 0, 1000), "asalto_cerca": (tr("Metros a los que, si estás, la defiendes tú"), "", 0, 2000),
    "asalto_enemigos": (tr("Atacantes cuando la defiendes tú, como poco"), "", 1, 20), "libro": (tr("Movimientos de la caja que se recuerdan"), "", 1, 500),
    "plazas_local": (tr("Plazas de un negocio o un edificio tuyo hecho sede"), "", 0, 100),
    "entrenan": (tr("Miembros que entrenan cada día en una sede de entrenamiento"), "", 0, 100), "entreno_meritos": (tr("Méritos que gana cada uno"), "", 0, 100),
    "recluta_mas_pct": (tr("Gente de más que pide entrar por cada sede que capta"), _PCT, 0, 1000),
    "escondite_estrellas": (tr("Búsqueda hasta la que una sede escondite te esconde"), "", 0, 5), "registro_pct": (tr("Probabilidad de registro de la policía cada día"), _PCT, 0, 100),
    "registro_por_arma": (tr("Y de más por cada arma del armero"), "", 0, 10), "registro_max_armas": (tr("Y como mucho por las armas"), _PCT, 0, 100),
    "registro_droga": (tr("Y de más si la caja recibe lo de la venta"), _PCT, 0, 100), "registro_armas_pct": (tr("Armas que se lleva la policía"), _PCT, 0, 100),
    "registro_multa": (tr("Multa del registro"), "", 0, 1000000),
    "traslado_precio": (tr("Euros de trasladar una sede a otro de tus barrios"), tr("Elegir el barrio al comprarla es gratis."), 0, 10000000),
    "traslado_dias": (tr("Días entre dos traslados de la misma sede"), "", 0, 365),
    "traslado_resistencia_pct": (tr("Aguante de la puerta que se conserva al trasladarla"), _PCT, 0, 100)}
_NUMEROS["coaliciones_bandas"] = {
    "minimo_barrios": (tr("Barrios tuyos a partir de los que puede haber coaliciones"), tr("Con menos, cada banda va sola o con una aliada, como siempre."), 1, 500),
    "barrios_tramo": (tr("Cada cuántos barrios tuyos"), tr("Junto con el siguiente: cuántas bandas van juntas por cada tantos barrios tuyos."), 1, 500),
    "bandas_tramo": (tr("Cuántas bandas van juntas por cada tramo de barrios"), tr("De serie, tres por cada diez barrios. Siempre al menos dos."), 1, 50),
    "prob_base": (tr("Probabilidad de que un asalto sea una coalición, con el mínimo de barrios"), _PCT, 0, 100),
    "prob_por_barrio": (tr("Y de más por cada barrio tuyo por encima del mínimo"), _PCT, 0, 100), "prob_max": (tr("Y como mucho"), _PCT, 0, 100),
    "raras_pct": (tr("Con coaliciones raras, por ciento de esa probabilidad"), "", 1, 100), "frecuentes_pct": (tr("Con frecuentes, por ciento"), "", 100, 1000),
    "gran_bandas": (tr("Bandas a partir de las que es un asalto a gran escala"), "", 2, 50),
    "oleadas_gran": (tr("Oleadas de más en un asalto a gran escala"), "", 0, 5),
    "llamada_extra": (tr("De los tuyos que acuden de más al llamarlos en un asalto a gran escala"), "", 0, 50),
    "sede_minimo_barrios": (tr("Barrios tuyos a partir de los que una coalición asalta una sede"), "", 1, 500),
    "sede_prob": (tr("Probabilidad de que el asalto a una sede sea de una coalición"), _PCT, 0, 100),
    "sede_fuerza_pct": (tr("Fuerza de más de un asalto a una sede por cada banda de más"), _PCT, 0, 500),
    "sede_enemigos": (tr("Atacantes de más por cada banda de más, si la defiendes tú"), "", 0, 20)}
_NUMEROS["asociacion_bandas"] = {
    "inscripcion": (tr("Euros de la inscripción"), tr("Se paga una vez, con la primera cuota."), 0, 10000000),
    "cuota_mensual": (tr("Cuota mensual"), "", 0, 10000000), "cuota_anual": (tr("Cuota anual"), tr("Mejor que salga más barata por día que la mensual."), 0, 100000000),
    "dias_mes": (tr("Días que cubre la cuota mensual"), "", 1, 365), "dias_anio": (tr("Días que cubre la cuota anual"), "", 1, 3650),
    "gracia_dias": (tr("Días sin pagar antes de que te echen"), "", 0, 60), "minimo_barrios": (tr("Barrios que hacen falta para inscribirse"), "", 0, 500),
    "fama_inscripcion": (tr("Fama en la calle que da inscribirse"), "", 0, 100), "respeto_inscripcion": (tr("Respeto que gana tu banda con cada banda al inscribirse"), "", 0, 100),
    "veto_dias": (tr("Días que no te dejan volver tras echarte"), "", 0, 365),
    "congreso_cada": (tr("Cada cuántos días hay congreso"), "", 1, 60), "congreso_hora": (tr("Hora a la que empieza"), "", 0, 23),
    "congreso_horas": (tr("Horas que está abierto para entrar"), "", 1, 24), "congreso_dura": (tr("Horas que pasan en el congreso"), "", 0, 12),
    "faltas_subida": (tr("Congresos seguidos sin ir tras los que te suben la cuota"), "", 1, 50), "subida_pct": (tr("Lo que te la suben, por ciento"), _PCT, 0, 500),
    "cuota_max_pct": (tr("Lo más que puede llegar a pagar, por ciento de la cuota"), "", 100, 1000),
    "acuerdo_base": (tr("Puntos de partida de una propuesta"), tr("Las posibilidades, de 0 a 100, antes de sumar y restar lo demás."), -100, 100),
    "acuerdo_respeto": (tr("Puntos por cada punto de respeto de las bandas"), tr("El respeto va de -100 a 100: con la tregua, el de esa banda; con lo demás, la media."), 0, 5),
    "acuerdo_por_barrio": (tr("Puntos de menos por cada barrio tuyo"), tr("Cuantos más barrios dominas, más miedo te tienen y menos ceden."), 0, 20),
    "acuerdo_fondo": (tr("Puntos de más con el fondo para la policía al día"), "", 0, 100),
    "acuerdo_min": (tr("Posibilidades como poco"), _PCT, 0, 100), "acuerdo_max": (tr("Posibilidades como mucho"), _PCT, 0, 100),
    "tregua_dias": (tr("Días que dura una tregua"), "", 1, 365), "no_agresion_dias": (tr("Días que dura un pacto de no agresión"), "", 1, 365),
    "no_agresion_dificil": (tr("Puntos de menos de un pacto de no agresión"), "", 0, 100), "reparto_dias": (tr("Días que dura un reparto de zonas"), "", 1, 365),
    "reparto_dificil": (tr("Puntos de menos de un reparto de zonas"), "", 0, 100),
    "reparto_proteccion_pct": (tr("Lo que pagan de más tus barrios con un reparto, por ciento"), _PCT, 0, 500),
    "romper_respeto": (tr("Respeto que pierdes con cada banda al romper un acuerdo o si te echan"), "", 0, 100),
    "romper_multa": (tr("Multa por romper un acuerdo"), "", 0, 10000000), "romper_fama": (tr("Fama que pierdes al romperlo"), "", 0, 100),
    "fondo_dias_mil": (tr("Días que cubren cada mil euros del fondo"), "", 1, 365),
    "fondo_retraso": (tr("Segundos de más que tarda la primera patrulla con el fondo al día"), "", 0, 120),
    "fondo_registro_pct": (tr("Registros de tus sedes con el fondo al día, por ciento de los de siempre"), _PCT, 0, 100),
    "escandalo_pct": (tr("Probabilidad cada día de que el fondo salga a la luz"), _PCT, 0, 100),
    "escandalo_busqueda": (tr("Búsqueda de la policía si sale a la luz"), "", 0, 5), "escandalo_multa": (tr("Multa si sale a la luz"), "", 0, 10000000),
    "escandalo_prestigio": (tr("Prestigio que pierdes si sale a la luz"), "", 0, 100)}
_NUMEROS["seguridad_privada"] = {
    "ampliar_paso": (tr("Cajas de más en cada ampliación de un almacén"), "", 1, 1000), "ampliar_precio": (tr("Euros de la primera ampliación"), tr("La segunda, el doble; la tercera, el triple."), 0, 10000000),
    "ampliar_max": (tr("Ampliaciones como mucho"), "", 0, 20)}
_NUMEROS["habilidades_mas"] = {"lento": (tr("Experiencia con ritmo lento, en veces"), "", 0, 5), "normal": (tr("Con ritmo normal"), "", 0, 5), "rapido": (tr("Con ritmo rápido"), "", 0, 5),
                               "primer_talento": (tr("Nivel del primer talento"), "", 1, 10), "segundo_talento": (tr("Nivel del segundo talento"), "", 1, 10),
                               "xp_curso": (tr("Experiencia que da un curso de la academia"), tr("Para el nivel n hacen falta 60 por n por n: 4860 para el 9 y 6000 para el 10."), 1, 100000)}
_NUMEROS["casa_hijos"] = {
    "edad_min": (tr("Edad desde la que se le puede dar una casa"), tr("Con la opción en normal. Si nadie envejece, basta con que sea mayor de edad."), 0, 100),
    "regalo_carino": (tr("Cariño que gana al darle la casa"), "", 0, 100), "regalo_animo": (tr("Ánimo que te da"), "", 0, 100),
    "pareja_afinidad": (tr("Afinidad con tu pareja al dársela juntos"), "", 0, 100),
    "mudanza_dias": (tr("Días que hay que esperar para darle otra"), "", 0, 365),
    "visita_desde": (tr("Hora desde la que se le visita"), "", 0, 23), "visita_hasta": (tr("Hora hasta la que se le visita"), "", 1, 24),
    "visita_minutos": (tr("Minutos que dura la visita"), "", 0, 600), "visita_carino": (tr("Cariño por la primera visita del día"), "", 0, 100),
    "visita_animo": (tr("Ánimo por la visita"), "", 0, 100), "visita_pareja_afinidad": (tr("Afinidad con tu pareja si viene"), "", 0, 100),
    "echa_dias": (tr("Cada cuántos días sin visitarle te escribe"), tr("0 para que no escriba."), 0, 365),
    "enfado_carino": (tr("Cariño por debajo del que no te abre"), tr("De 0 a 100. 0 para que abra siempre."), 0, 100),
    "paces_carino": (tr("Cariño que gana cada vez que habláis por el telefonillo"), tr("Una vez al día."), 0, 100),
    "enfado_dias": (tr("Días enfadado hasta que se va y te devuelve la casa"), tr("0 para que no se vaya nunca."), 0, 365),
    "enfado_aviso": (tr("Cuántos días antes de irse avisa"), "", 0, 365),
}
_NUMEROS["mascotas_mas"] = {
    "enferma_pct": (tr("Probabilidad de que el perro enferme cada día"), _PCT, 0, 100), "enferma_vacunado_pct": (tr("Y si está vacunado"), _PCT, 0, 100),
    "vacuna_dias": (tr("Días que dura la vacuna"), "", 1, 365), "vacuna_precio": (tr("Precio de la vacuna"), "", 0, 100000), "veterinario_precio": (tr("Precio del veterinario si está enfermo"), "", 0, 100000),
    "vigila_metros": (tr("Metros a los que vigila tu coche"), "", 1, 100), "gato_precio": (tr("Donativo por el gato"), "", 0, 100000),
    "gato_hambre_dia": (tr("Hambre que coge el gato cada día"), "", 0, 100), "gato_animo": (tr("Ánimo al recibirte"), "", 0, 50),
    "gato_vinculo_caricia": (tr("Cariño por una caricia"), "", 0, 100), "gato_vinculo_comida": (tr("Cariño por darle de comer"), "", 0, 100),
    "traslado_precio": (tr("Precio de llevar un animal a otra casa"), "", 0, 100000), "vecino_precio": (tr("Lo que cobra al día el vecino que cuida de tus animales"), "", 0, 100000),
    "vecino_vinculo": (tr("Cariño que gana el gato cada día que lo cuida el vecino"), "", 0, 100),
    "guarda_base": (tr("Probabilidad base de que un perro impida que entren"), _PCT, 0, 100),
    "guarda_por_proteccion": (tr("Probabilidad de más por cada punto de protección de su raza"), _PCT, 0, 100),
    "guarda_por_adiestra": (tr("Probabilidad de más por cada punto de adiestramiento"), _PCT, 0, 10),
    "guarda_por_perro": (tr("Probabilidad de más por cada otro perro que guarda el mismo sitio"), _PCT, 0, 100),
    "guarda_max": (tr("Probabilidad como mucho de impedirlo"), _PCT, 0, 100), "guarda_fiero": (tr("Veces más con perros fieros"), "", 0, 5),
    "guarda_ladra": (tr("Veces con perros que solo ladran"), "", 0, 5), "muerde_fuerza": (tr("Fuerza desde la que muerde al intruso"), tr("De 1 a 10."), 1, 10),
    "hiere_pct": (tr("Probabilidad de herir al intruso si muerde"), _PCT, 0, 100), "mata_fuerza": (tr("Fuerza desde la que puede matar al intruso"), tr("De 1 a 10."), 1, 10),
    "mata_pct": (tr("Probabilidad de matarlo, un guardián fuerte y adiestrado"), _PCT, 0, 100), "mata_fiero_pct": (tr("Y con perros fieros"), _PCT, 0, 100),
    "herida_min": (tr("Salud que pierde el perro en una pelea, como poco"), "", 0, 100), "herida_max": (tr("Y como mucho"), "", 0, 100),
    "salud_guarda": (tr("Salud por debajo de la que no guarda"), "", 0, 100), "guardian_hambre_dia": (tr("Hambre que coge cada día un perro que guarda, sin vecino"), "", 0, 100),
    "hambre_max": (tr("Hambre desde la que no guarda"), "", 1, 100), "guardian_confianza": (tr("Lealtad de un perro recién adoptado para guardar"), "", 0, 100),
    "barrio_por_proteccion": (tr("Defensa de un barrio por cada punto de protección del perro que lo guarda"), "", 0, 20),
    "sede_por_proteccion": (tr("Defensa de una sede por cada punto de protección del perro que la guarda"), "", 0, 50),
    "rastreo_metros": (tr("Metros que rastrea un perro de olfato 5 sin adiestrar"), "", 1, 5000), "rastreo_fino": (tr("Veces más lejos con más alcance"), "", 1, 5),
    "rastreo_herido_salud": (tr("Salud por debajo de la que uno de los tuyos cuenta como herido"), "", 0, 100),
    "rastreo_perdido_metros": (tr("Metros desde los que uno de los tuyos se ha quedado atrás"), "", 1, 1000)}
_NUMEROS["mascotas_mas"].update({
    "gato_raciones_regalo": (tr("Raciones que te dan al adoptar un gato"), "", 0, 100),
    "gato_ganas_base": (tr("Las ganas que tiene el gato de hacerte caso, de base"), _PCT, 0, 100),
    "gato_ganas_carino": (tr("Lo que suma cada punto de cariño a sus ganas"), "", 0, 5), "gato_ganas_hambre": (tr("Lo que le quita cada punto de hambre"), "", 0, 5),
    "gato_juegos_dia": (tr("Juegos al día que cuentan"), "", 0, 50), "gato_vinculo_juego": (tr("Cariño por jugar con él"), "", 0, 100),
    "gato_animo_juego": (tr("Ánimo por jugar con él"), "", 0, 50), "gato_juego_minutos": (tr("Minutos que dura un juego"), "", 0, 600),
    "gato_lecciones_dia": (tr("Lecciones de trucos al día"), "", 0, 50), "gato_vinculo_leccion": (tr("Cariño por una lección"), "", 0, 100),
    "gato_leccion_minutos": (tr("Minutos que dura una lección"), "", 0, 600), "gato_animo_truco": (tr("Ánimo la primera vez del día que hace un truco"), "", 0, 50),
    "aranazo_vinculo": (tr("Cariño por debajo del que puede arañarte"), tr("Sin comer del todo también puede. 0 para que solo sea por hambre."), 0, 100),
    "aranazo_pct": (tr("Probabilidad de que no se deje tocar si está muy descuidado"), _PCT, 0, 100),
    "aranazo_salud": (tr("Salud que quita un arañazo"), tr("Nunca tumba al jugador."), 0, 50),
    "escapa_dias": (tr("Días de avisos con el cariño a cero antes de escaparse"), tr("Con la opción encendida."), 1, 365),
    "escapa_dias_paciente": (tr("Y con la opción con más paciencia"), "", 1, 365),
    "escapa_visitas": (tr("Visitas a la protectora para hacer las paces"), tr("Una al día."), 1, 30), "escapa_visita_minutos": (tr("Minutos que dura cada visita"), "", 0, 600),
    "escapa_vuelve": (tr("Cariño o confianza con los que vuelve"), "", 1, 100),
    "escapa_perro_baja": (tr("Confianza que pierde cada día un perro sin comer"), tr("Solo con la opción encendida. 0 para que tu perro no se escape nunca."), 0, 100),
    "escapa_rompe_desde": (tr("Desde qué día de avisos rompe cosas"), "", 1, 365), "escapa_rompe_euros": (tr("Lo que cuesta reponer lo que rompe"), tr("En euros, de lo que lleves encima."), 0, 100000),
    "escapa_rompe_animo": (tr("Ánimo que quita cada cosa rota"), "", 0, 50),
})
_NUMEROS["desgaste"] = {
    "por_disparo_suave": (tr("Suciedad por disparo, en suave"), "", 0, 100), "por_disparo_realista": (tr("En realista"), "", 0, 100), "aviso": (tr("Limpieza por debajo de la que se avisa"), "", 0, 100),
    "punteria_sucia": (tr("Puntería de menos con el arma sucia del todo"), tr("En tanto por uno."), 0, 1), "limpiar_precio": (tr("Precio de limpiar cada arma en una armería"), "", 0, 10000),
    "motor_km": (tr("Kilómetros entre dos revisiones del motor"), "", 1, 100000), "motor_pct": (tr("Probabilidad de ruido raro en cada tramo"), _PCT, 0, 100),
    "motor_vel": (tr("Velocidad con el motor roto, en tanto por uno"), "", 0, 1), "averia_local_pct": (tr("Probabilidad de avería en cada casa o negocio al día"), _PCT, 0, 100),
    "averia_local_ingreso": (tr("Lo que da un negocio con avería, por ciento"), _PCT, 0, 100), "averia_local_precio": (tr("Precio de arreglarla"), "", 0, 1000000),
    "averia_local_animo": (tr("Ánimo que se pierde cada día con avería en casa"), "", 0, 50)}
_NUMEROS["banda_heridos"] = {
    "blanco_pct": (tr("Probabilidad de que un enemigo apunte a uno de los tuyos"), _PCT, 0, 100),
    "mas_cerca_pct": (tr("Y de más si está más cerca del enemigo que tú"), _PCT, 0, 100),
    "dano_pct": (tr("Daño que reciben, por ciento del arma"), _PCT, 0, 100), "noqueado_seg": (tr("Segundos en el suelo, noqueado"), "", 1, 600),
    "levanta_pct": (tr("Salud con la que se levantan, por ciento"), _PCT, 1, 100), "herido_pct": (tr("Salud por debajo de la que se dice que está herido, por ciento"), _PCT, 0, 100),
    "recupera_hora_pct": (tr("Salud que recuperan los tuyos cada hora, por ciento"), _PCT, 0, 100),
    "dormir_hora_pct": (tr("Salud que recuperan los tuyos cada hora que duermes, por ciento"), _PCT, 0, 100)}
_NUMEROS["ninera"] = {
    "ninera_precio": (tr("Precio de la niñera por día"), "", 0, 100000), "guarderia_precio": (tr("Precio de la guardería por día"), "", 0, 100000),
    "desde": (tr("Hora desde la que hace falta alguien"), "", 0, 23), "hasta": (tr("Hora de la tarde en que se mira si alguien se ha ocupado"), "", 1, 23),
    "aviso_hora": (tr("Hora del aviso de la mañana"), "", 0, 23), "llevar_desde": (tr("Guardería: se le lleva desde las"), "", 0, 23),
    "llevar_hasta": (tr("Hasta las"), "", 0, 23), "recoger_desde": (tr("Guardería: se le recoge desde las"), "", 0, 23), "recoger_hasta": (tr("Hasta las"), "", 0, 23),
    "minutos_llevar": (tr("Minutos que se tarda en llevarle o recogerle"), "", 0, 600), "pareja_trabaja_pct": (tr("Días que trabaja tu pareja"), _PCT, 0, 100),
    "momentos_cubren": (tr("Momentos con tu hijo que cuentan como estar pendiente"), tr("Cero: nunca cuenta."), 0, 20),
    "llora_carino": (tr("Cariño que se pierde el primer día sin nadie"), "", 0, 100), "racha2_cuidado": (tr("Cuidado que se pierde el segundo día"), "", 0, 100),
    "racha2_carino": (tr("Cariño que se pierde el segundo día"), "", 0, 100), "racha2_afinidad": (tr("Afinidad de tu pareja que se pierde el segundo día"), "", 0, 100),
    "racha3_cuidado": (tr("Cuidado que se pierde desde el tercer día"), "", 0, 100), "racha3_carino": (tr("Cariño que se pierde desde el tercer día"), "", 0, 100),
    "racha3_alarma": (tr("Alarma de los servicios sociales desde el tercer día, con normal"), "", 0, 100),
    "olvido_carino": (tr("Cariño que se pierde si nadie le recoge de la guardería"), "", 0, 100), "suave_pct": (tr("Lo que pesa con suave, por ciento"), _PCT, 0, 100)}
_NUMEROS["instituto"] = {
    "manana_desde": (tr("Hora del aviso de la mañana: tiene instituto"), "", 0, 23), "entrada": (tr("Hora de entrada: si nadie le ha despertado, decide si va"), "", 0, 23),
    "recoger_desde": (tr("Se le puede ir a recoger desde las"), "", 0, 23), "salida": (tr("Hora de salida del instituto"), "", 1, 23),
    "despertar_minutos": (tr("Minutos que se tarda en despertarle y mandarle a clase"), "", 0, 600),
    "despertar_cuidado": (tr("Cuidado que gana si le despiertas"), "", 0, 100), "despertar_carino": (tr("Cariño que gana si le despiertas"), "", 0, 100),
    "va_cuidado": (tr("Cuidado que gana si va solo a clase"), "", 0, 100),
    "va_solo_pct": (tr("Veces que va solo a clase, con estudios y valores normales"), _PCT, 0, 100),
    "novillos_cuidado": (tr("Cuidado que pierde si hace novillos"), "", 0, 100), "novillos_carino": (tr("Cariño que pierde si hace novillos"), "", 0, 100),
    "estudios_va": (tr("Estudios que gana cada día de clase"), "", 0, 100), "estudios_novillos": (tr("Estudios que pierde cada día de novillos"), "", 0, 100),
    "valores_novillos": (tr("Valores que pierde cada día de novillos"), "", 0, 100),
    "recoger_minutos": (tr("Minutos que se tarda en ir a recogerle"), "", 0, 600), "recoger_carino": (tr("Cariño que gana si vas a recogerle"), "", 0, 100),
    "notas_dia": (tr("Día de las notas"), tr("0 es lunes y 4, viernes."), 0, 6), "notas_buenas": (tr("Nota desde la que son buenas"), "", 0, 10),
    "notas_aprobado": (tr("Nota desde la que aprueba"), "", 0, 10), "notas_carino": (tr("Cariño que gana con buenas notas"), "", 0, 100),
    "notas_animo": (tr("Ánimo que ganas con buenas notas, o pierdes con malas"), "", 0, 100), "notas_azar": (tr("Lo que las notas cambian al azar, arriba o abajo"), "", 0, 10),
    "permiso_desde": (tr("Te pide salir desde las"), "", 0, 23), "permiso_hasta": (tr("Hasta las"), "", 1, 24),
    "permiso_pct": (tr("Días entre semana que pide salir"), _PCT, 0, 100), "permiso_finde_pct": (tr("Días del fin de semana que pide salir"), _PCT, 0, 100),
    "vuelta_min": (tr("Hora a la que dice que vuelve, como pronto"), "", 0, 23), "vuelta_max": (tr("Y como tarde"), "", 0, 23),
    "si_carino": (tr("Cariño que gana si le das permiso"), "", 0, 100), "si_confianza": (tr("Confianza que gana si le das permiso"), "", 0, 100),
    "pronto_carino": (tr("Cariño que gana si le das permiso para menos rato"), "", 0, 100), "recoge_carino": (tr("Cariño que gana si le das permiso y vas a recogerle"), "", 0, 100),
    "no_carino": (tr("Cariño que pierde si se lo niegas"), "", 0, 100), "no_confianza": (tr("Confianza que pierde si se lo niegas"), "", 0, 100),
    "tarde_pct": (tr("Veces que vuelve tarde"), _PCT, 0, 100), "tarde_cuidado": (tr("Cuidado que pierde si vuelve tarde"), "", 0, 100),
    "tarde_carino": (tr("Cariño que pierde si vuelve tarde"), "", 0, 100), "rebelde_pct": (tr("Veces que se va igualmente si se lo niegas"), _PCT, 0, 100),
    "escapa_cuidado": (tr("Cuidado que pierde si se escapa"), "", 0, 100), "escapa_carino": (tr("Cariño que pierde si se escapa"), "", 0, 100),
    "escapa_confianza": (tr("Confianza que pierde si se escapa"), "", 0, 100), "escapa_valores": (tr("Valores que pierde si se escapa"), "", 0, 100),
    "olvido_carino": (tr("Cariño que pierde si quedas en recogerle y no vas"), "", 0, 100), "vuelta_cuidado": (tr("Cuidado que gana si vuelve a su hora"), "", 0, 100),
    "rebeldes_veces": (tr("Con rebeldes: cuántas veces más piden, llegan tarde y se rebelan"), "", 0, 10),
    "tranquilos_veces": (tr("Con tranquilos: cuántas veces"), "", 0, 10)}
_NUMEROS["clientela"] = {
    "abre": (tr("Hora a la que abren tus negocios"), "", 0, 23), "cierra": (tr("Hora a la que cierran"), "", 1, 24),
    "cierra_ampliado": (tr("Hora a la que cierran con horario ampliado"), "", 1, 24),
    "clientes_dia": (tr("Clientes de un día normal en un negocio de barrio"), "", 0, 1000), "compra_pct": (tr("Clientes que se llevan algo del género"), _PCT, 0, 100),
    "finde_pct": (tr("Clientes de más el fin de semana"), _PCT, 0, 300), "lluvia_pct": (tr("Clientes de más o de menos con lluvia"), _PCT, -100, 300),
    "precios_bajos_pct": (tr("Clientes de más con precios bajos"), _PCT, 0, 300), "precios_altos_pct": (tr("Clientes de más o de menos con precios altos"), _PCT, -100, 300),
    "ampliado_pct": (tr("Clientes de más con horario ampliado"), _PCT, 0, 300),
    "suelo_pct": (tr("Lo que da un día sin nada que vender, por ciento de un día con todo"), _PCT, 0, 100),
    "queja_pct": (tr("Clientes que se quejan si no queda lo suyo"), _PCT, 0, 100), "elogio_pct": (tr("Clientes que salen encantados"), _PCT, 0, 100),
    "sonido_cada": (tr("Segundos entre un sonido de clientela y otro, si estás dentro"), "", 1, 600),
    "reparto_min": (tr("Minutos que tarda el repartidor, como poco"), "", 1, 2880), "reparto_max": (tr("Y como mucho"), "", 1, 2880),
    "urgente_min": (tr("Minutos que tarda el pedido urgente, como poco"), "", 1, 600), "urgente_max": (tr("Y como mucho"), "", 1, 600),
    "urgente_pct": (tr("Lo que se encarece el pedido urgente"), _PCT, 0, 300),
    "reparto_propio_pct": (tr("Probabilidad de que el género que encargas lo lleve tu mensajería, si tienes una en la localidad"), _PCT, 0, 100),
    "reparto_propio_porte_pct": (tr("Lo que cobra tu mensajería por llevarlo, por ciento del pedido"), tr("Vuelve a ti a medianoche, con lo que dan tus negocios."), 0, 100),
    "llamada_pct": (tr("Probabilidad de una llamada de tu plantilla cada hora, en cada negocio"), _PCT, 0, 100),
    "llamadas_dia": (tr("Llamadas de tu plantilla al día, como mucho"), "", 0, 50), "plazo_horas": (tr("Horas que tienes para decidir"), "", 1, 72),
    "llamada_desde": (tr("Hora desde la que llaman, salvo lo urgente"), "", 0, 23), "llamada_hasta": (tr("Hora hasta la que llaman"), "", 1, 24),
    "banda_paga": (tr("Lo que piden los de la banda por irse"), "", 0, 1000000), "banda_exito_pct": (tr("Veces que tu banda los echa"), _PCT, 0, 100),
    "policia_exito_pct": (tr("Veces que la policía los echa"), _PCT, 0, 100), "policia_sospecha": (tr("Sospecha si el local esconde algo y llamas a la policía"), "", 0, 100),
    "inspector_multa": (tr("Multa del inspector"), "", 0, 1000000), "inspector_soborno": (tr("Lo que se le ofrece al inspector"), "", 0, 1000000),
    "inspector_pillado_pct": (tr("Veces que el soborno sale mal"), _PCT, 0, 100), "averia_precio": (tr("Precio de arreglar una avería"), "", 0, 1000000),
    "averia_resta": (tr("Lo que da de menos un negocio con avería"), _PCT, 0, 100), "incendio_resta": (tr("Lo que da de menos el día de un incendio"), _PCT, 0, 100),
    "bomberos_precio": (tr("Daños de un incendio"), "", 0, 1000000), "rival_resta": (tr("Lo que te quita un rival que abre cerca"), _PCT, 0, 100),
    "rival_dias": (tr("Días que dura"), "", 0, 365), "rival_publicidad": (tr("Precio de la publicidad para no perder clientes"), "", 0, 1000000),
    "record_bono": (tr("Euros de más de un día récord"), "", 0, 1000000), "pedido_bono": (tr("Euros de más de un pedido grande"), "", 0, 1000000),
    "famoso_prestigio": (tr("Prestigio por un cliente famoso"), "", 0, 100), "ladron_prestigio": (tr("Prestigio por dejar ir al ladrón, o que pierdes por el susto"), "", 0, 100),
    "susto_fama": (tr("Fama en la calle por darle un susto"), "", 0, 100),
    "taller_piezas_mecanico": (tr("Piezas que gasta cada mecánico tuyo al día"), "", 0, 50)}
_NUMEROS["tratos_hampa"] = {
    "topo_precio": (tr("Lo que cuesta comprar a alguien de la comisaría"), "", 0, 10000000), "topo_sueldo": (tr("Lo que se le paga cada día"), "", 0, 100000),
    "topo_retraso": (tr("Segundos que tarda de más la primera patrulla cuando avisa"), "", 0, 120),
    "topo_aviso_pct": (tr("Probabilidad de que avise antes de una redada"), _PCT, 0, 100),
    "topo_espera_dias": (tr("Días hasta poder comprar a otro tras perderlo"), "", 0, 365),
    "sospecha_persecucion": (tr("Sospecha que suma avisar de una persecución"), "", 0, 100), "sospecha_redada": (tr("Sospecha que suma avisar de una redada"), "", 0, 100),
    "sospecha_pregunta": (tr("Sospecha que suma preguntarle por un infiltrado"), "", 0, 100), "sospecha_golpe": (tr("Sospecha que suma pasarte el plano del almacén"), "", 0, 100),
    "sospecha_baja": (tr("Sospecha que baja cada día"), "", 0, 100), "sospecha_turno": (tr("Sospecha con la que lo cambian de turno"), "", 1, 100),
    "turno_dias": (tr("Días que no puede ayudarte al cambiarlo de turno"), "", 1, 60),
    "sospecha_investiga": (tr("Sospecha con la que asuntos internos lo investiga"), "", 1, 100), "investiga_dias": (tr("Días que dura la investigación"), "", 1, 60),
    "descubierto_pct": (tr("Probabilidad cada día de investigación de que lo descubran"), _PCT, 0, 100),
    "delata_busqueda": (tr("Búsqueda de la policía cuando te delata"), "", 0, 5), "delata_puntos": (tr("Lo que pesa en tu causa lo que cuenta"), "", 0, 20),
    "retirar_precio": (tr("Lo que cuesta retirarlo mientras lo investigan"), "", 0, 10000000),
    "desconfiada_pct": (tr("Sospecha con una policía desconfiada, por ciento"), "", 1, 1000), "confiada_pct": (tr("Sospecha con una policía confiada, por ciento"), "", 1, 1000),
    "abogado_precio": (tr("Minuta del abogado de la banda la primera vez"), "", 0, 10000000), "abogado_subida": (tr("Lo que sube su minuta cada vez"), "", 0, 10000000),
    "abogado_plazo": (tr("Días para pagarle la minuta"), "", 1, 365), "abogado_horas": (tr("Horas en comisaría cuando viene"), "", 0, 24),
    "abogado_multa_pct": (tr("Lo que rebaja la multa en comisaría, por ciento"), _PCT, 0, 100),
    "abogado_libre_pct": (tr("Probabilidad de que te saque sin fianza ante el juez de guardia"), _PCT, 0, 100),
    "abogado_fianza_pct": (tr("Si no, lo que rebaja la fianza, por ciento"), _PCT, 0, 100),
    "abogado_rebaja": (tr("Lo que rebaja la pena en el juicio, por ciento"), _PCT, 0, 100), "abogado_absolucion": (tr("Lo que suma a la absolución, por ciento"), _PCT, 0, 100),
    "exigente_precio_pct": (tr("Su minuta con el abogado exigente, por ciento"), "", 1, 1000), "exigente_plazo": (tr("Días para pagar con el abogado exigente"), "", 1, 365),
    "lavar_comision": (tr("Comisión del dueño del casino por lavar, por ciento"), _PCT, 0, 100),
    "lavar_minimo": (tr("Lo menos que lava de una vez"), "", 0, 10000000), "prestamo_interes": (tr("Interés de su préstamo, por ciento"), "", 0, 1000),
    "prestamo_plazo": (tr("Días para devolver el préstamo"), "", 1, 365),
    "favor_min": (tr("Días hasta que te cobra el favor, como poco"), "", 0, 365), "favor_max": (tr("Y como mucho"), "", 0, 365),
    "favor_plazo": (tr("Días para responder a lo que te pide"), "", 1, 60), "favor_horas": (tr("Horas que lleva el trabajo"), "", 0, 24),
    "favor_busqueda": (tr("Búsqueda de la policía que puede traer el trabajo"), "", 0, 5),
    "favor_busqueda_pct": (tr("Probabilidad de que el trabajo traiga a la policía"), _PCT, 0, 100),
    "favor_animo": (tr("Ánimo que pierdes con el trabajo"), "", 0, 100), "favor_fama": (tr("Fama en la calle que ganas con el trabajo"), "", 0, 10),
    "entregar_lealtad": (tr("Lealtad que pierden los tuyos si entregas a uno"), "", 0, 100),
    "traicion_pct": (tr("Probabilidad de que te venda aunque cumplas"), _PCT, 0, 100),
    "traicionero_pct": (tr("Y con el dueño traicionero"), _PCT, 0, 100), "traicion_busqueda": (tr("Búsqueda de la policía cuando te vende"), "", 0, 5),
    "traicion_puntos": (tr("Lo que pesa en tu causa su chivatazo"), "", 0, 20),
    "venganza_salud": (tr("Salud que te quitan sus hombres si te niegas"), "", 0, 100), "venganza_euros": (tr("Deuda que te suma si te niegas"), "", 0, 10000000),
    "cobro_salud": (tr("Salud que te quitan al cobrar una deuda vencida"), "", 0, 100), "veto_dias": (tr("Días que no te recibe tras negarte"), "", 0, 365),
    "golpe_espera": (tr("Días entre un asalto al almacén de pruebas y el siguiente"), "", 0, 365), "golpe_horas": (tr("Horas que lleva un golpe"), "", 0, 24),
    "golpe_sigilo_pct": (tr("Probabilidad de que salga bien de noche y sin ruido"), _PCT, 0, 100),
    "golpe_fuerza_pct": (tr("Probabilidad de que salga bien por la fuerza"), _PCT, 0, 100),
    "golpe_por_miembro": (tr("Lo que suma cada uno de tu banda, por ciento"), "", 0, 100), "golpe_miembros_max": (tr("Los de tu banda que cuentan, como mucho"), "", 1, 50),
    "golpe_topo_pct": (tr("Lo que suma el plano de tu infiltrado, por ciento"), "", 0, 100),
    "golpe_fuerza_busqueda": (tr("Búsqueda de la policía tras entrar por la fuerza"), "", 0, 5),
    "golpe_fallo_busqueda": (tr("Búsqueda de la policía si sale mal"), "", 0, 5), "golpe_puntos": (tr("Lo que pesa en tu causa un golpe que sale mal"), "", 0, 20),
    "furgon_pct": (tr("Probabilidad de que salga bien la emboscada al furgón"), _PCT, 0, 100),
    "furgon_busqueda": (tr("Búsqueda de la policía tras la emboscada al furgón"), "", 0, 5)}
_NUMEROS["afluencia"] = {
    "nivel2_pct": (tr("Gente que entra con el nivel 2, por ciento del nivel 1"), "", 1, 2000), "nivel3_pct": (tr("Con el nivel 3"), "", 1, 2000),
    "nivel4_pct": (tr("Con el nivel 4 o más"), "", 1, 2000),
    "personas_base": (tr("Personas que atienden sin empleados ni encargado"), tr("Quien está detrás del mostrador."), 0, 20),
    "encargado_personas": (tr("Personas que suma el encargado"), "", 0, 20),
    "queja_espera_pct": (tr("De los que se van sin que los atiendan, los que se quejan"), _PCT, 0, 100),
    "nota_pct": (tr("Gente de más o de menos por cada estrella por encima o por debajo de tres, por ciento"), "", 0, 100),
    "afluencia_max": (tr("Lo más que cuenta la gente de un día frente a uno corriente, en veces"), "", 1, 20),
    "ampliado_horas": (tr("Horas de más que abre con horario ampliado"), "", 0, 12),
    "sonido_ritmo_max": (tr("Lo más rápido que suenan los clientes si estás dentro, en veces"), "", 1, 20),
    "evento_exito_pct": (tr("Gente atendida en un evento para que salga bien, por ciento de la que vino"), _PCT, 0, 100)}
_NUMEROS["llamar_encargado"] = {
    "madrugada_desde": (tr("Hora desde la que llamar es de madrugada y tu encargado se queja"), "", 0, 23),
    "madrugada_hasta": (tr("Hora hasta la que es de madrugada"), "", 0, 23),
    "llamadas_dia": (tr("Llamadas al día a un mismo encargado sin que se queje"), "", 0, 50),
    "llamadas_tope": (tr("Llamadas al día a partir de las que ya no coge el teléfono"), "", 1, 100),
    "queja_lealtad": (tr("Lealtad que pierde uno de tu banda cuando se queja"), "", 0, 100),
    "queja_rencor": (tr("Rencor que gana el antiguo dueño cuando se queja"), "", 0, 100),
    "cuarto_pct": (tr("La cantidad rápida pequeña, por ciento de lo que cabe en una sección"), _PCT, 1, 100),
    "mitad_pct": (tr("La cantidad rápida mediana, por ciento de lo que cabe en una sección"), _PCT, 1, 100)}
_NUMEROS["mercado_precios"] = {
    "cambio_max_pct": (tr("Lo más que cambia un precio de un día para otro, por ciento"), "", 0.1, 50),
    "min_pct": (tr("Lo más bajo que llega un precio, por ciento del de los datos"), "", 1, 100),
    "max_pct": (tr("Lo más alto que llega un precio, por ciento del de los datos"), "", 100, 1000),
    "vuelta_pct": (tr("Cuánto vuelven cada día la demanda, la oferta y el vaivén a lo normal"), _PCT, 0, 100),
    "demanda_max_pct": (tr("Lo más que sube un precio por la demanda"), _PCT, 0, 90), "oferta_max_pct": (tr("Lo más que baja por la oferta"), _PCT, 0, 90),
    "dias_max": (tr("Días que se ponen al día de golpe como mucho"), "", 1, 365),
    "vol_casa": (tr("Vaivén diario de las casas, por ciento"), "", 0, 20), "vol_negocio": (tr("Vaivén diario de los negocios, por ciento"), "", 0, 20),
    "vol_arma": (tr("Vaivén diario de las armas, por ciento"), "", 0, 20), "vol_vehiculo": (tr("Vaivén diario de los vehículos, por ciento"), "", 0, 20),
    "moda_pct": (tr("Lo que suben las casas y los negocios del barrio de moda, por ciento"), "", -50, 50),
    "decae_pct": (tr("Lo que cambian en el barrio que decae, por ciento (negativo: bajan)"), "", -50, 50),
    "genero_pct": (tr("Parte de las ventas de un negocio que es género, por ciento"), _PCT, 0, 90),
    "margen_pct": (tr("Horquilla de lo que da un negocio, por ciento arriba y abajo"), _PCT, 0, 100),
    "usado_arma_min": (tr("Reventa de un arma en mal estado, por ciento de su precio"), _PCT, 0, 100),
    "usado_arma_max": (tr("Reventa de un arma en buen estado, por ciento de su precio"), _PCT, 0, 100),
    "usado_vehiculo_min": (tr("Reventa de un vehículo en mal estado, por ciento de su precio"), _PCT, 0, 100),
    "usado_vehiculo_max": (tr("Reventa de un vehículo en buen estado, por ciento de su precio"), _PCT, 0, 100),
    "ventana_minutos": (tr("Minutos del juego que vale un precio sin conexión"), "", 1, 1440),
    "vende_presion": (tr("Lo que baja el precio de las armas por cada una que vendes, por ciento"), "", 0, 20),
    "comparar_max": (tr("Cosas que se comparan a la vez"), "", 2, 3), "espera_red": (tr("Segundos entre dos preguntas al servidor"), "", 1, 120)}
_NUMEROS["banda_negocios"] = {
    "dia_desde": (tr("Hora a la que empieza el turno de día"), "", 0, 23), "noche_desde": (tr("Hora a la que empieza el turno de noche"), "", 0, 23),
    "dia_pct": (tr("Lo que deja un turno de día, por ciento de lo que da el negocio en un día"), _PCT, 0, 500),
    "noche_pct": (tr("Lo que deja un turno de noche"), _PCT, 0, 500), "noche_fuerte_pct": (tr("Y en bares, discotecas, el casino y el salón recreativo"), _PCT, 0, 500),
    "noche_precio_pct": (tr("Lo que se cobra de más de noche"), _PCT, 0, 300),
    "noche_clientes_pct": (tr("Clientes de noche, por ciento de los de día"), _PCT, 0, 500), "noche_fuerte_clientes_pct": (tr("Y donde la noche es lo fuerte"), _PCT, 0, 500),
    "paga_extra": (tr("Lo que cobra de más por turno, aparte de la paga de la banda"), "", 0, 100000),
    "practica_max": (tr("Turnos de práctica que cuentan, como mucho"), "", 0, 1000), "habilidad_peso": (tr("Lo que pesa lo que sabe hacer"), _PCT, 0, 100),
    "lealtad_turno_pct": (tr("Probabilidad de ganar un punto de lealtad en cada turno"), _PCT, 0, 100),
    "sisa_lealtad": (tr("Lealtad por debajo de la cual puede sisar"), "", 0, 100), "sisa_prob": (tr("Probabilidad de que sise en un turno"), _PCT, 0, 100),
    "sisa_max_pct": (tr("Lo que se lleva como mucho, por ciento del turno"), _PCT, 0, 100), "pillar_prob": (tr("Probabilidad de que le pillen"), _PCT, 0, 100),
    "riesgo_pct": (tr("Probabilidad de que pase algo en un turno de noche"), _PCT, 0, 100), "atraco_lealtad": (tr("Lealtad que gana si para un atraco"), "", 0, 100),
    "herido_dias": (tr("Días de baja si sale herido"), "", 0, 60), "banda_dano": (tr("Días que el negocio da menos si una banda lo destroza"), "", 0, 60),
    "voz_cada": (tr("Segundos entre una frase y otra de quien atiende, si estás dentro"), "", 1, 600)}
_NUMEROS["banda_viva"] = {
    "charla_lealtad": (tr("Lealtad por una charla al día"), "", 0, 100), "deriva": (tr("Lo que se mueve cada día cómo se llevan dos de los tuyos"), "", 0, 100),
    "amigos": (tr("Desde aquí son amigos"), "", -100, 100), "pelea_bajo": (tr("Desde aquí pueden pelearse"), "", -100, 100),
    "pelea_pct": (tr("Probabilidad de pelea"), _PCT, 0, 100), "pareja_alto": (tr("Desde aquí pueden acabar juntos"), "", -100, 100),
    "pareja_pct": (tr("Probabilidad de que acaben juntos, de boda o de un hijo"), _PCT, 0, 100), "boda_dias": (tr("Días libres por una boda"), "", 0, 60),
    "boda_regalo": (tr("Regalo de boda"), "", 0, 100000), "boda_lealtad": (tr("Lealtad por ir a la boda, o que se pierde si no vas"), "", 0, 100),
    "hijo_dias": (tr("Días libres por un hijo"), "", 0, 60), "parte_lealtad": (tr("Lealtad al ponerte de parte de uno en una pelea"), "", 0, 100),
    "paz_lealtad": (tr("Lealtad al poner paz"), "", 0, 100), "ignorar_lealtad": (tr("Lealtad que se pierde si no contestas"), "", 0, 100),
    "llamada_pct": (tr("Probabilidad de una llamada cada hora"), _PCT, 0, 100), "llamadas_dia": (tr("Llamadas al día, como mucho"), "", 0, 20),
    "plazo_horas": (tr("Horas para contestar"), "", 1, 168), "dinero_min": (tr("Lo que te piden, como poco"), "", 0, 100000), "dinero_max": (tr("Y como mucho"), "", 0, 100000),
    "ayuda_precio": (tr("Lo que cuesta ayudarle con un problema"), "", 0, 100000), "dar_lealtad": (tr("Lealtad si se lo das"), "", 0, 100),
    "negar_lealtad": (tr("Lealtad que pierde si le dices que no"), "", 0, 100), "consejo_lealtad": (tr("Lealtad por un consejo"), "", 0, 100),
    "matar_lealtad": (tr("Lealtad que pierde quien te ve matar a un inocente"), "", 0, 100), "botin_lealtad": (tr("Lealtad por un buen reparto, o que se pierde por uno malo"), "", 0, 100),
    "propia_lealtad": (tr("Lealtad por debajo de la cual puede irse a montar su banda"), "", 0, 100), "propia_pct": (tr("Probabilidad, por diez días"), _PCT, 0, 100),
    "cena_precio": (tr("Cena, por cabeza"), "", 0, 100000), "futbol_precio": (tr("Fútbol, por cabeza"), "", 0, 100000), "disco_precio": (tr("Discoteca, por cabeza"), "", 0, 100000),
    "momento_lealtad": (tr("Lealtad por un momento juntos"), "", 0, 100), "momento_relacion": (tr("Lo que se acercan entre ellos"), "", 0, 100),
    "momento_dias": (tr("Días entre un momento juntos y otro"), "", 0, 60), "vida_cada": (tr("Segundos entre una escena y otra en la sede"), "", 1, 600),
    "tiempo_horas": (tr("Horas de más al pedirle tiempo"), "", 1, 168), "tiempo_lealtad": (tr("Lealtad que pierde al pedirle tiempo"), "", 0, 100),
    "arregla_pct": (tr("Probabilidad cada día de que su problema se arregle solo y ya no necesite la ayuda"), _PCT, 0, 100)}
_NUMEROS["banda_tareas"] = {
    "robar_prob": (tr("Probabilidad de traer un coche"), _PCT, 0, 100), "robar_min": (tr("Lo que da un coche, como poco"), "", 0, 1000000), "robar_max": (tr("Y como mucho"), "", 0, 1000000),
    "robar_detencion": (tr("Probabilidad de que le detengan robando"), _PCT, 0, 100), "seguir_prob": (tr("Probabilidad de sacar algo siguiendo"), _PCT, 0, 100),
    "seguir_pillado": (tr("Probabilidad de que le pillen siguiendo"), _PCT, 0, 100), "seguir_baja": (tr("Días de baja si le pillan"), "", 0, 60),
    "seguir_aviso_dias": (tr("Días que te avisa de lo que trama una banda"), "", 0, 60), "cobrar_min": (tr("Deudas cobradas, como poco"), "", 0, 100000),
    "cobrar_max": (tr("Y como mucho"), "", 0, 100000), "cobrar_barrio": (tr("Lealtad del barrio que se pierde"), "", 0, 100),
    "cobrar_detencion": (tr("Probabilidad de que le detengan cobrando"), _PCT, 0, 100), "reclutar_pct": (tr("Gente de más que pide entrar por cada uno que recluta"), _PCT, 0, 500),
    "carteles_puntos": (tr("Lo que sube el candidato cada día"), "", 0, 100), "carteles_fama": (tr("Fama por las pintadas"), "", 0, 100),
    "carteles_multa_prob": (tr("Probabilidad de multa"), _PCT, 0, 100), "carteles_multa": (tr("Multa"), "", 0, 100000),
    "sacar_prob": (tr("Probabilidad de sacar a uno de la cárcel cada día"), _PCT, 0, 100), "venganza_prob": (tr("Probabilidad de que la venganza salga bien"), _PCT, 0, 100),
    "venganza_muere": (tr("Probabilidad de que no vuelva"), _PCT, 0, 100), "venganza_herido": (tr("Probabilidad de que vuelva herido"), _PCT, 0, 100),
    "venganza_fama": (tr("Fama por vengarse"), "", 0, 100), "venganza_botin": (tr("Botín de la venganza, como mucho"), "", 0, 1000000),
    "venganza_lealtad": (tr("Lealtad de toda la banda por la venganza"), "", 0, 100), "entrenar_precio": (tr("Precio del entrenamiento, cada día"), "", 0, 100000),
    "entrenar_sube": (tr("Lo que sube cada día"), "", 0, 20), "entrenar_tope": (tr("Hasta dónde se sube entrenando"), "", 0, 100),
    "trabajillos_min": (tr("Trabajillos, como poco"), "", 0, 100000), "trabajillos_max": (tr("Y como mucho"), "", 0, 100000),
    "herido_dias": (tr("Días de baja de un herido"), "", 0, 60), "merito": (tr("Méritos por cada día de tarea"), "", 0, 20)}
_NUMEROS["banda_romance"] = {
    "coqueteo_pct": (tr("Gente de tu banda a la que le gustas"), _PCT, 0, 100), "empieza_lealtad": (tr("Lealtad desde la que se lanza"), "", 0, 100),
    "empieza_pct": (tr("Probabilidad de que se lance cada día"), _PCT, 0, 100), "afinidad_inicial": (tr("Afinidad al empezar"), "", 0, 100),
    "lealtad_dia_pct": (tr("Probabilidad de ganar lealtad cada día"), _PCT, 0, 100), "celos_pct": (tr("Probabilidad de celos de otro cada día"), _PCT, 0, 100),
    "favoritismo_lealtad": (tr("Lealtad que pierden los demás si le asciendes"), "", 0, 100), "ruptura_lealtad": (tr("Lealtad que pierde si rompéis"), "", 0, 100),
    "se_va_lealtad": (tr("Por debajo de esta lealtad, tras romper, se va"), "", 0, 100)}
_NUMEROS["banda_chofer"] = {
    "despiste_cada": (tr("Segundos entre un intento de despistar a la policía y otro"), "", 1, 600), "despiste_pct": (tr("Probabilidad de despistarles"), _PCT, 0, 100),
    "susto_cada": (tr("Segundos entre un susto y otro"), "", 1, 600), "susto_pct": (tr("Probabilidad de susto con quien conduce mal"), _PCT, 0, 100),
    "practica_cada": (tr("Segundos al volante para mejorar un punto"), "", 1, 6000), "practica_tope": (tr("Hasta dónde mejora conduciendo"), "", 0, 100),
    "seguir_metros": (tr("Metros a los que busca el coche que seguir"), "", 10, 1000)}
_NUMEROS["salud_vida"] = {
    "consulta": (tr("Precio del médico de cabecera"), "", 0, 100000), "seguro_semana": (tr("Cuota del seguro médico, cada semana"), "", 0, 100000),
    "seguro_hospital_pct": (tr("Lo que te ahorras en el hospital con seguro"), _PCT, 0, 100), "seguro_dentista_pct": (tr("Lo que te ahorras en el dentista con seguro"), _PCT, 0, 100),
    "dentista": (tr("Precio del dentista"), "", 0, 100000), "suaves_pct": (tr("Lo que pesan con suaves, por ciento"), _PCT, 0, 100),
    "sintoma_cada": (tr("Segundos entre un síntoma y otro"), "", 1, 6000), "muletas_dias": (tr("Días con muletas tras escayolar una pierna"), "", 0, 60),
    "rehab_precio": (tr("Precio de una sesión de rehabilitación"), "", 0, 100000), "rehab_dias": (tr("Días de muletas que quita cada sesión"), "", 0, 30),
    "cicatriz_pct": (tr("Probabilidad de cicatriz al despertar en urgencias"), _PCT, 0, 100), "playa_minutos": (tr("Minutos en la arena en verano para quemarte"), "", 1, 1440),
    "hijo_pct": (tr("Probabilidad de que un hijo enferme cada día, en otoño e invierno"), _PCT, 0, 100),
    "pareja_pct": (tr("Probabilidad de que tu pareja enferme cada día de invierno"), _PCT, 0, 100), "cuidar_afinidad": (tr("Afinidad por cuidarla"), "", 0, 100),
    "contagio_pct": (tr("Probabilidad de contagiar a tu pareja cada día"), _PCT, 0, 100), "alergico_pct": (tr("Probabilidad de ser alérgico"), _PCT, 0, 100)}
_NUMEROS["movil_vivo"] = {
    "guardadas": (tr("Notificaciones que se guardan"), "", 1, 500), "desconocida_pct": (tr("Probabilidad de una llamada de un desconocido cada hora"), _PCT, 0, 100),
    "suena_segundos": (tr("Lo que suena antes de ser una llamada perdida, en segundos"), "", 10, 600),
    "estafa_pct": (tr("Llamadas que son estafas"), _PCT, 0, 100), "estafa_min": (tr("Lo que te quitan en una estafa, como poco"), "", 0, 1000000),
    "estafa_max": (tr("Y como mucho"), "", 0, 1000000), "gasto_hora": (tr("Batería que se gasta cada hora"), "", 0, 100),
    "gasto_llamada": (tr("Batería que se gasta en cada llamada"), "", 0, 100), "carga_hora": (tr("Batería que se carga cada hora"), "", 0, 100),
    "aviso_bajo": (tr("Aviso de batería baja, por ciento"), _PCT, 0, 100), "aviso_muy_bajo": (tr("Aviso de batería muy baja, por ciento"), _PCT, 0, 100)}
_NUMEROS["fiestas_mas"] = {
    "cena_animo": (tr("Ánimo por la cena de Nochebuena"), "", 0, 100), "cena_afinidad": (tr("Afinidad de tu pareja por la cena"), "", 0, 100),
    "cena_carino": (tr("Cariño de tus hijos por la cena"), "", 0, 100), "regalo_precio": (tr("Precio de cada regalo de Navidad"), "", 0, 100000),
    "regalo_afinidad": (tr("Afinidad por el regalo"), "", 0, 100), "regalo_carino": (tr("Cariño por el regalo"), "", 0, 100),
    "decimo": (tr("Precio de un décimo"), "", 0, 100000), "decimos_max": (tr("Décimos que se pueden tener"), "", 1, 100),
    "premio_gordo": (tr("Premio gordo"), "", 0, 100000000), "premio_segundo": (tr("Segundo premio"), "", 0, 100000000),
    "premio_pequeno": (tr("Premio pequeño"), "", 0, 1000000), "gordo_pct": (tr("Probabilidad del gordo, por décimo"), _PCT, 0, 100),
    "segundo_pct": (tr("Probabilidad del segundo"), _PCT, 0, 100), "pequeno_pct": (tr("Probabilidad del pequeño"), _PCT, 0, 100),
    "reintegro_pct": (tr("Probabilidad del reintegro"), _PCT, 0, 100), "venta_dias": (tr("Días antes en que se venden los décimos"), "", 0, 30),
    "enamorados_precio": (tr("Precio de la cena de enamorados"), "", 0, 100000), "enamorados_afinidad": (tr("Afinidad por la cena"), "", 0, 100),
    "olvido_afinidad": (tr("Afinidad que se pierde si lo olvidas"), "", 0, 100), "dia_hijos_animo": (tr("Ánimo por el regalo de tus hijos"), "", 0, 100),
    "flores_precio": (tr("Precio de las flores"), "", 0, 100000), "flores_animo": (tr("Ánimo por llevar flores"), "", 0, 100),
    "caramelos_precio": (tr("Precio de los caramelos"), "", 0, 100000), "caramelos_prestigio": (tr("Prestigio por darlos"), "", 0, 100),
    "broma_animo": (tr("Ánimo que se pierde con la broma"), "", 0, 100)}
_NUMEROS["carnes"] = {
    "precio_coche": (tr("Precio del carné de coche"), "", 0, 100000), "precio_moto": (tr("Precio del carné de moto"), "", 0, 100000),
    "precio_armas": (tr("Precio de la licencia de armas"), "", 0, 100000), "practico_base": (tr("Probabilidad de aprobar el práctico, de base"), _PCT, 0, 100),
    "practico_nivel": (tr("Y de más por cada nivel de conducción"), _PCT, 0, 100), "tiro_base": (tr("Probabilidad de pasar la prueba de tiro, de base"), _PCT, 0, 100),
    "tiro_nivel": (tr("Y de más por cada nivel de puntería"), _PCT, 0, 100), "aciertos": (tr("Preguntas acertadas para aprobar el teórico, de tres"), "", 0, 3),
    "horas_teorico": (tr("Horas del teórico"), "", 0, 24), "horas_practico": (tr("Horas del práctico"), "", 0, 24)}
_NUMEROS["oficios_jugados_aj"] = {
    "regular_pct": (tr("Lo que se cobra por un caso regular, por ciento de uno bien"), _PCT, 0, 100),
    "categoria_jornadas": (tr("Jornadas bien hechas para subir de nivel"), "", 1, 100), "categoria_pct": (tr("Lo que se cobra de más por cada nivel"), _PCT, 0, 300),
    "categorias": (tr("Niveles que hay"), "", 1, 20), "prestigio_bien": (tr("Prestigio por una jornada bien hecha"), "", 0, 10)}
_NUMEROS["deportes"] = {
    "jugadas": (tr("Jugadas tuyas en un partido"), "", 1, 20), "futbol_animo": (tr("Ánimo por un partido"), "", 0, 100), "futbol_horas": (tr("Horas de un partido"), "", 0, 12),
    "liga_inscripcion": (tr("Inscripción en la liga"), "", 0, 100000), "liga_equipos": (tr("Equipos de la liga"), "", 2, 20), "liga_premio": (tr("Premio al campeón"), "", 0, 1000000),
    "tabla_precio": (tr("Alquiler de la tabla de surf"), "", 0, 100000), "olas": (tr("Olas de una salida"), "", 1, 30), "surf_horas": (tr("Horas de surf"), "", 0, 12),
    "surf_animo": (tr("Ánimo por surfear"), "", 0, 100), "clase_caballo": (tr("Precio de una clase de equitación"), "", 0, 100000),
    "caballo_precio": (tr("Precio de un caballo"), "", 0, 10000000), "cuadra_dia": (tr("Cuadra y comida del caballo, cada día"), "", 0, 100000),
    "paseo_animo": (tr("Ánimo por montar"), "", 0, 100), "paseo_horas": (tr("Horas de un paseo a caballo"), "", 0, 12),
    "forma_caballo_baja": (tr("Forma que pierde el caballo cada día sin salir"), "", 0, 100), "xp_resistencia": (tr("Experiencia de resistencia por hacer deporte"), "", 0, 1000)}
_NUMEROS["metas_aj"] = {"activas_max": (tr("Metas tuyas a la vez"), "", 1, 20), "animo_meta": (tr("Ánimo al cumplir una"), "", 0, 100),
                        "prestigio_meta": (tr("Prestigio al cumplir una"), "", 0, 100), "resumenes": (tr("Resúmenes que se guardan"), "", 1, 100)}
_NUMEROS["alquileres"] = {"coche": (tr("Coche, el día"), "", 0, 100000), "bici": (tr("Bici, el día"), "", 0, 100000), "scooter": (tr("Scooter, el día"), "", 0, 100000),
                          "moto_agua": (tr("Moto de agua"), "", 0, 100000), "fianza": (tr("Fianza"), "", 0, 100000)}
_NUMEROS["familia_prota_aj"] = {"llamada_carino": (tr("Cariño por una llamada"), "", 0, 100), "visita_carino": (tr("Cariño por una visita"), "", 0, 100),
    "visita_animo": (tr("Ánimo por una visita"), "", 0, 100), "visita_horas": (tr("Horas de una visita"), "", 0, 12),
    "favor_pct": (tr("Probabilidad de que te pidan un favor cada día"), _PCT, 0, 100), "favor_min": (tr("Lo que piden, como poco"), "", 0, 1000000),
    "favor_max": (tr("Y como mucho"), "", 0, 1000000), "preocupa_carino": (tr("Cariño que se pierde cuando se preocupan"), "", 0, 100),
    "olvido_dias": (tr("Días sin saber de ti para que te lo recuerden"), "", 1, 365), "olvido_carino": (tr("Cariño que se pierde"), "", 0, 100)}
_NUMEROS["robo_casas"] = {
    "ruido_max": (tr("Ruido con el que se despiertan los vecinos"), "", 1, 1000), "ruido_calma": (tr("Ruido de registrar con calma"), "", 0, 100),
    "ruido_prisa": (tr("Ruido de registrar deprisa"), "", 0, 100), "ruido_ventana": (tr("Ruido de entrar por una ventana"), "", 0, 100),
    "ruido_ganzua": (tr("Ruido de entrar con ganzúa"), "", 0, 100), "ruido_terraza": (tr("Ruido de entrar por la terraza"), "", 0, 100),
    "ladrido": (tr("Ruido con el que ladra el perro, y lo que suma"), "", 0, 100), "alarma_ruido": (tr("Ruido de la alarma al saltar"), "", 0, 100),
    "vecinos_busqueda": (tr("Búsqueda si avisan los vecinos"), "", 0, 5), "pillado_busqueda": (tr("Búsqueda si te pillan"), "", 0, 5),
    "vuelven_pct": (tr("Probabilidad de que vuelvan los dueños"), _PCT, 0, 100), "vigilar_horas": (tr("Horas de vigilar"), "", 0, 12),
    "metros": (tr("Metros de la casa para vigilarla o entrar"), "", 1, 100), "botin_calma": (tr("Botín al registrar con calma, en veces"), "", 0, 10),
    "botin_prisa": (tr("Botín al registrar deprisa, en veces"), "", 0, 10), "perista_pct": (tr("Lo que te da el perista, por ciento"), _PCT, 0, 100),
    "fama": (tr("Fama en la calle por un robo"), "", 0, 10)}
_NUMEROS["bajos_fondos"] = {
    "cara_precio": (tr("Precio de una cara nueva"), "", 0, 1000000), "cara_salud": (tr("Salud que se pierde con la operación"), "", 0, 100),
    "cara_animo": (tr("Ánimo que se pierde con la operación"), "", 0, 100), "cara_dias": (tr("Días hasta poder repetir"), "", 1, 3650),
    "oferta_pct": (tr("Probabilidad de una oferta de cumplir condena por otro cada día"), _PCT, 0, 100),
    "oferta_dias_min": (tr("Días de esa condena, como poco"), "", 1, 3650), "oferta_dias_max": (tr("Y como mucho"), "", 1, 3650),
    "oferta_por_dia": (tr("Lo que pagan por cada día"), "", 0, 100000), "oferta_caduca": (tr("Días para decidirlo"), "", 1, 30),
    "oferta_fama": (tr("Fama en la calle por aceptarla"), "", 0, 10),
    "recurso_precio": (tr("Lo que cuesta recurrir"), "", 0, 1000000), "recurso_dias": (tr("Días hasta la respuesta"), "", 1, 365),
    "recurso_pct": (tr("Probabilidad de que te rebajen la condena"), _PCT, 0, 100), "recurso_rebaja": (tr("Cuánto la rebajan, por ciento"), _PCT, 0, 100),
    "soborno_precio": (tr("Lo que cuesta comprar a un funcionario"), "", 0, 1000000),
    "trapicheo_min": (tr("Lo que se gana trapicheando, como poco"), "", 0, 100000), "trapicheo_max": (tr("Y como mucho"), "", 0, 100000),
    "trapicheo_guardia": (tr("Ganancia con un funcionario comprado, en veces"), "", 0, 10),
    "pillado_pct": (tr("Probabilidad de que te pillen trapicheando"), _PCT, 0, 100), "pillado_guardia_pct": (tr("Y con un funcionario comprado"), _PCT, 0, 100),
    "pillado_conducta": (tr("Conducta que baja si te pillan"), "", 0, 100), "motin_pct": (tr("Probabilidad de un motín cada día"), _PCT, 0, 100),
    "motin_conducta": (tr("Conducta que baja si te unes"), "", 0, 100), "motin_salud": (tr("Salud que pierdes si te unes"), "", 0, 100),
    "motin_dias": (tr("Días de condena de más"), "", 0, 365), "motin_dias_pct": (tr("Probabilidad de que te los sumen"), _PCT, 0, 100),
    "ayudar_conducta": (tr("Conducta que sube si ayudas a los funcionarios"), "", 0, 100),
    "infiltrado_pct": (tr("Probabilidad de que te cuelen un infiltrado cada día"), _PCT, 0, 100), "infiltrado_banda": (tr("Gente en la banda para que pase"), "", 1, 100),
    "infiltrado_dias": (tr("Días hasta la redada si no lo encuentras"), "", 1, 365), "pista_pct": (tr("Probabilidad de una pista cada día"), _PCT, 0, 100),
    "investigar_precio": (tr("Lo que cuesta que alguien investigue"), "", 0, 1000000), "redada_busqueda": (tr("Búsqueda tras la redada"), "", 0, 5),
    "acierto_fama": (tr("Fama en la calle al dar con él"), "", 0, 10), "error_lealtad": (tr("Lealtad que pierde a quien señalas sin razón"), "", 0, 100),
    "sotano_horas": (tr("Sótano: horas del juego hasta poder volver a bajar"), "", 0, 720), "sotano_rondas": (tr("Sótano: cargas que caben en la furgoneta"), "", 1, 20),
    "sotano_unidades": (tr("Sótano: unidades de cada carga, más o menos"), "", 1, 100), "sotano_prisa": (tr("Sótano: lo que cargas de más deprisa, en veces"), "", 1, 5),
    "sotano_redada_pct": (tr("Sótano: probabilidad de una redada en cada carga con calma"), _PCT, 0, 100),
    "sotano_redada_prisa_pct": (tr("Sótano: y en cada carga deprisa"), _PCT, 0, 100),
    "sotano_parte_pct": (tr("Sótano: tu parte de lo que vale lo cargado, por ciento"), _PCT, 0, 100),
    "sotano_busqueda": (tr("Sótano: búsqueda tras una redada"), "", 0, 5), "sotano_max": (tr("Sótano: unidades de cada mercancía, como mucho"), "", 1, 1000),
    "precio_tabaco": (tr("Sótano: lo que vale un cartón de tabaco"), "", 0, 100000), "precio_telefonos": (tr("Sótano: lo que vale un teléfono"), "", 0, 100000),
    "precio_relojes": (tr("Sótano: lo que vale un reloj"), "", 0, 100000), "precio_tarjetas": (tr("Sótano: lo que vale una tarjeta clonada"), "", 0, 100000)}
_NUMEROS["heridas"] = {
    "zona_pct": (tr("Probabilidad de que se diga dónde te dan"), _PCT, 0, 100), "cabeza_pct": (tr("De ellas, en la cabeza"), _PCT, 0, 100),
    "brazo_pct": (tr("En un brazo"), _PCT, 0, 100), "pierna_pct": (tr("En una pierna"), _PCT, 0, 100), "cabeza_dano": (tr("Daño en la cabeza, en veces"), "", 1, 5),
    "brazo_punteria": (tr("Puntería que se pierde con un brazo herido"), "", 0, 1), "pierna_velocidad": (tr("Velocidad con una pierna herida, en veces"), "", 0.1, 1),
    "cura_horas": (tr("Horas para que se curen solas"), "", 1, 240), "sangra_pct": (tr("Probabilidad de que una herida sangre"), _PCT, 0, 100),
    "sangra_suave_pct": (tr("Y con hemorragias suaves"), _PCT, 0, 100), "sangra_ps": (tr("Salud que se pierde por segundo sangrando"), "", 0, 10),
    "sangra_segundos": (tr("Segundos hasta que se corta sola"), "", 1, 1000), "shock_salud": (tr("Salud por debajo de la que entras en shock"), "", 1, 100),
    "silenciador_usos": (tr("Disparos que aguanta un silenciador"), "", 1, 10000), "silenciador_aviso": (tr("Cuántos le quedan al avisar"), "", 1, 1000),
    "perforante_veh": (tr("Daño de la perforante a los vehículos, en veces"), "", 1, 5), "expansiva_dano": (tr("Daño de la expansiva a la gente, en veces"), "", 1, 5),
    "expansiva_alcance": (tr("Alcance con la expansiva, en veces"), "", 0.1, 1), "precio_especial": (tr("Precio de la munición especial"), "", 0, 100000),
    "balas_especial": (tr("Balas que trae"), "", 1, 1000), "alto_metros": (tr("Metros a los que la policía ve un arma larga"), "", 1, 100),
    "alto_pct": (tr("Probabilidad de que te den el alto"), _PCT, 0, 100), "rebote_pct": (tr("Probabilidad de que una bala rebote"), _PCT, 0, 100),
    "rebote_dano": (tr("Daño del rebote"), "", 0, 100), "supresion_segundos": (tr("Segundos que agacha la cabeza"), "", 0.1, 30),
    "supresion_punteria": (tr("Su puntería mientras, en veces"), "", 0, 1), "viento_metros": (tr("Metros desde los que cuenta el viento"), "", 1, 1000),
    "viento_fallo": (tr("Lo que resta el viento a la puntería"), "", 0, 1), "polvora_horas": (tr("Horas que la ropa huele a pólvora"), "", 0, 48)}
_NUMEROS["combate_mas"] = {
    "rehen_metros": (tr("Metros para agarrar a un rehén"), "", 0.5, 10), "rehen_segundos": (tr("Segundos hasta que se escapa"), "", 5, 3600),
    "rehen_velocidad": (tr("Tu velocidad con un rehén, en veces"), "", 0.1, 1), "rehen_policia": (tr("Puntería de la policía con un rehén, en veces"), "", 0, 1),
    "rehen_delito": (tr("Lo que cuenta como delito"), "", 0, 20), "remate_vida": (tr("Vida, por ciento, por debajo de la que se remata"), _PCT, 0, 100),
    "remate_metros": (tr("Metros del coche"), "", 0.5, 10), "remate_dano": (tr("Daño del remate, en veces"), "", 1, 5)}
_NUMEROS["vehiculos_mas"] = {
    "marchas": (tr("Marchas del cambio manual"), "", 3, 6), "marcha_base": (tr("Velocidad de la primera, en veces"), "", 0.05, 1),
    "ahogo_acel": (tr("Aceleración con una marcha demasiado larga, en veces"), "", 0.05, 1),
    "carga_por_hueco": (tr("Aceleración que se pierde por cada hueco de la mochila"), "", 0, 1), "carga_por_persona": (tr("Y por cada uno de los tuyos"), "", 0, 1),
    "carga_por_tonelada": (tr("Y por cada tonelada de materiales de obra"), "", 0, 1),
    "carga_min": (tr("Aceleración, como poco, en veces"), "", 0.05, 1), "firme_factor": (tr("Velocidad fuera del asfalto, en veces"), "", 0.1, 1),
    "aparcar_metros": (tr("Metros al destino del GPS para aparcar en su acera con Mayúsculas F"), "", 1, 1000), "aparcar_vel": (tr("Velocidad máxima para aparcar, en metros por segundo"), "", 0, 20),
    "aparcar_hueco": (tr("Metros entre plaza y plaza al buscar un hueco libre"), "", 1, 30),
    "aparcar_maniobra_vel": (tr("Velocidad de la maniobra de aparcar, en metros por segundo"), "", 0.5, 20),
    "aparcar_maniobra_min": (tr("Segundos de la maniobra, como poco"), "", 0.5, 30), "aparcar_maniobra_max": (tr("Y como mucho"), "", 1, 60),
    "aparcar_espera": (tr("Segundos que espera si hay algo en medio del hueco"), "", 1, 60),
    "aparcar_olvida_segundos": (tr("Segundos tras llegar en los que recuerda el destino del GPS para aparcar en su acera"), "", 1, 3600),
    "aparcar_olvida_metros": (tr("Metros a los que lo olvida al alejarte"), "", 1, 2000),
    "suciedad_km": (tr("Suciedad por kilómetro"), "", 0, 100), "suciedad_lluvia": (tr("De más con lluvia"), "", 0, 100), "suciedad_tierra": (tr("De más por caminos"), "", 0, 100),
    "suciedad_aviso": (tr("Suciedad con la que se avisa"), "", 1, 100), "lavar_precio": (tr("Precio del túnel de lavado"), "", 0, 10000),
    "lavar_minutos": (tr("Minutos de lavar a mano"), "", 1, 240), "localizador_pct": (tr("Probabilidad de que un coche robado lleve localizador"), _PCT, 0, 100),
    "corte_segundos": (tr("Segundos hasta que cortan el motor"), "", 1, 600), "buscar_minutos": (tr("Minutos de buscar el localizador"), "", 1, 120),
    "registro_pct": (tr("Probabilidad de que miren el maletero"), _PCT, 0, 100), "registro_busqueda": (tr("Delito si encuentran algo"), "", 0, 10),
    "marea_deriva": (tr("Metros por segundo que mueve la marea"), "", 0, 5)}
_NUMEROS["negocios_vivos"] = {
    "nota_inicial": (tr("Nota con la que empieza un negocio"), "", 1, 5), "nota_ventas": (tr("Lo que mueve la nota vender lo que piden"), "", 0, 5),
    "nota_queja": (tr("Lo que baja por cada queja"), "", 0, 5), "nota_elogio": (tr("Lo que sube por cada elogio"), "", 0, 5),
    "nota_sucio": (tr("Lo que baja cada día sucio"), "", 0, 5), "nota_factor": (tr("Clientes de más por cada estrella sobre tres, en veces"), "", 0, 1),
    "limpieza_dia": (tr("Limpieza que se pierde cada día"), "", 0, 100), "limpieza_dia_plantilla": (tr("Y con plantilla"), "", 0, 100),
    "limpiar_precio": (tr("Precio de limpiar a fondo"), "", 0, 100000), "limpiar_horas": (tr("Horas de limpiar"), "", 0, 24), "sucio": (tr("Limpieza por debajo de la que está sucio"), "", 0, 100),
    "inspeccion_pct": (tr("Probabilidad de una inspección cada día"), _PCT, 0, 100), "inspeccion_multa": (tr("Multa de la inspección"), "", 0, 100000),
    "inspeccion_nota": (tr("Nota que baja"), "", 0, 5), "critico_pct": (tr("Probabilidad de una crítica cada día"), _PCT, 0, 100),
    "critico_nota": (tr("Nota que mueve una crítica"), "", 0, 5), "critico_prestigio": (tr("Prestigio de una buena crítica"), "", 0, 10),
    "robo_pct": (tr("Probabilidad de que la plantilla robe cada día"), _PCT, 0, 100), "robo_min": (tr("Lo que roban, como poco"), "", 0, 100000),
    "robo_max": (tr("Y como mucho"), "", 0, 100000), "despide_pct": (tr("Probabilidad de que alguien se despida cada día"), _PCT, 0, 100),
    "espiar_precio": (tr("Precio de espiar a la competencia"), "", 0, 100000), "espiar_dias": (tr("Días de ventaja"), "", 1, 60),
    "espiar_factor": (tr("Clientes de más, en veces"), "", 0, 1), "quiebra_factor": (tr("Ventas frente a lo pedido por debajo de las que va mal"), "", 0, 1),
    "quiebra_dias": (tr("Días seguidos para el aviso de quiebra"), "", 1, 365), "traspaso_pct": (tr("Lo que te dan al traspasar, por ciento"), _PCT, 0, 100),
    "premio_nota": (tr("Nota para el premio al mejor local"), "", 1, 5), "premio_dinero": (tr("Dinero del premio"), "", 0, 1000000),
    "premio_prestigio": (tr("Prestigio del premio"), "", 0, 10)}
_NUMEROS["pesca_mas"] = {
    "marea_buenos": (tr("Peces buenos con la marea subiendo, en veces"), "", 0.1, 5), "bajamar_buenos": (tr("Y con la bajamar"), "", 0.1, 5),
    "valor_bueno": (tr("Valor desde el que un pez es bueno"), "", 0, 1000), "inspector_pct": (tr("Probabilidad de un inspector en la lonja"), _PCT, 0, 100),
    "veda_multa": (tr("Multa por vender lo vedado"), "", 0, 100000), "precio_min": (tr("Precio de la lonja, como poco, en veces"), "", 0.1, 5),
    "precio_max": (tr("Y como mucho"), "", 0.1, 5), "pujas": (tr("Pujas de una subasta, como mucho"), "", 1, 20), "puja_sube": (tr("Lo que sube cada puja, en veces"), "", 0, 1),
    "puja_cae_pct": (tr("Probabilidad de que nadie suba"), _PCT, 0, 100), "vivero_precio": (tr("Precio del vivero"), "", 0, 10000000),
    "vivero_lotes": (tr("Lotes de alevines que caben en el estanque de engorde con el vivero"),
                     tr("Con el vivero, cada lote del estanque es este número de veces el de los datos de la acuicultura, con los alevines y el "
                        "pienso en proporción. El vivero no da dinero solo."), 1, 20),
    "turistas_horas": (tr("Horas de una salida con turistas"), "", 1, 12),
    "turistas_paga": (tr("Lo que pagan"), "", 0, 100000), "turistas_fama": (tr("Prestigio de cada salida"), "", 0, 10)}
_NUMEROS["ciudad_mas"] = {
    "crucero_pct": (tr("Probabilidad de un crucero cada día"), _PCT, 0, 100), "feria_pct": (tr("Probabilidad de feria cada día"), _PCT, 0, 100),
    "gente_extra": (tr("Clientes de más esos días, en veces"), "", 0, 5), "moda_extra": (tr("Clientes de más en el barrio de moda, en veces"), "", 0, 5),
    "decae_resta": (tr("Clientes de menos en el que decae, en veces"), "", 0, 1), "mercadillo_dia": (tr("Día de la semana del mercadillo"), "", 0, 6),
    "chollo_pct": (tr("Probabilidad de un chollo"), _PCT, 0, 100), "mercadillo_robado_pct": (tr("Lo que dan por lo robado, por ciento"), _PCT, 0, 100),
    "mercadillo_pillado_pct": (tr("Probabilidad de que te pille un agente"), _PCT, 0, 100), "contaminacion_sube": (tr("Lo que se carga el aire cada día"), "", 0, 100),
    "contaminacion_lluvia": (tr("Lo que limpia la lluvia"), "", 0, 100), "contaminacion_mala": (tr("Aire malo desde"), "", 0, 100),
    "contaminacion_salud": (tr("Salud que quita correr con el aire malo, cada minuto"), "", 0, 100), "envio": (tr("Gastos de envío"), "", 0, 1000),
    "envio_horas": (tr("Horas que tarda un pedido"), "", 0, 72), "robado_pct": (tr("Probabilidad de que se lleven el paquete"), _PCT, 0, 100),
    "reclamar_pct": (tr("Lo que devuelven al reclamar, por ciento"), _PCT, 0, 100)}
_NUMEROS["vida_mas"] = {
    "sueno_casa": (tr("Calidad del sueño en casa, de 0 a 1"), "", 0, 1), "sueno_hotel": (tr("En un hotel"), "", 0, 1), "sueno_coche": (tr("En un coche"), "", 0, 1),
    "sueno_calle": (tr("En la calle"), "", 0, 1), "sueno_carcel": (tr("En la cárcel"), "", 0, 1), "sueno_animo": (tr("Ánimo que mueve dormir bien o mal"), "", 0, 50),
    "credito_max": (tr("Crédito más alto"), "", 0, 10000000), "credito_semanas": (tr("Semanas para devolverlo"), "", 1, 520),
    "credito_interes": (tr("Interés, por ciento"), _PCT, 0, 100), "mora_recargo": (tr("Recargo por cuota sin pagar, por ciento"), _PCT, 0, 100),
    "mora_cuotas": (tr("Cuotas sin pagar para la lista de morosos"), "", 1, 52), "embargo_pct": (tr("Lo que embargan del banco, por ciento"), _PCT, 0, 100),
    "seguro_coche": (tr("Cuota semanal del seguro de coche"), "", 0, 10000), "seguro_vida": (tr("Del de vida"), "", 0, 10000), "seguro_hogar": (tr("Del de hogar"), "", 0, 10000),
    "seguro_coche_paga": (tr("Lo que paga el seguro por un coche robado"), "", 0, 1000000), "directo_seguidores": (tr("Seguidores por cada cosa que pasa en directo"), "", 0, 1000),
    "directo_donacion": (tr("Donaciones por seguidor, en euros"), "", 0, 10), "directo_delito": (tr("Lo que cuenta un delito en directo"), "", 0, 10),
    "chequeo_precio": (tr("Precio del chequeo"), "", 0, 10000), "cronica_pct": (tr("Probabilidad de que el chequeo encuentre algo crónico al azar"), tr("Solo con la opción de las crónicas al azar, como antes."), 0, 100),
    "medicacion_precio": (tr("Precio de la medicación de una semana"), "", 0, 10000), "cronica_animo": (tr("Ánimo que se pierde cada día sin medicación"), "", 0, 50),
    "cronica_salud": (tr("Y salud"), "", 0, 100), "invitar_animo": (tr("Ánimo de invitar a alguien"), "", 0, 100), "fiesta_animo": (tr("Ánimo de una fiesta"), "", 0, 100),
    "fiesta_precio": (tr("Precio de una fiesta"), "", 0, 100000), "vecinos_pct": (tr("Probabilidad de que se quejen los vecinos de noche"), _PCT, 0, 100),
    "vecinos_multa": (tr("Multa por ruido"), "", 0, 100000), "terraza_animo": (tr("Ánimo de salir a la terraza"), "", 0, 100),
    "aficion_nivel": (tr("Nivel más alto de una afición"), "", 1, 100), "aficion_venta": (tr("Lo que se saca por nivel al vender"), "", 0, 100000)}
_NUMEROS["mundo_vida"] = {
    "viaje_dia": (tr("Precio de cada día de viaje"), "", 0, 100000), "viaje_animo": (tr("Ánimo de un viaje"), "", 0, 100),
    "robo_casa_pct": (tr("Probabilidad de que entren en tu casa mientras viajas"), _PCT, 0, 100), "robo_casa": (tr("Lo que se llevan, como mucho"), "", 0, 1000000),
    "granja_precio": (tr("Precio de la granja"), "", 0, 10000000), "granja_dia": (tr("Lo que da la granja cada día"), "", 0, 100000),
    "faena_extra": (tr("Lo que dan las faenas"), "", 0, 100000), "faena_horas": (tr("Horas de las faenas"), "", 0, 12),
    "salida_precio": (tr("Precio de una salida"), "", 0, 10000), "salida_horas": (tr("Horas de una salida"), "", 0, 24), "salida_animo": (tr("Ánimo de una salida"), "", 0, 100),
    "manifestacion_pct": (tr("Probabilidad de una manifestación cada día"), _PCT, 0, 100), "manifestacion_prestigio": (tr("Prestigio de unirte"), "", 0, 10),
    "carga_pct": (tr("Probabilidad de que la policía cargue"), _PCT, 0, 100), "carga_salud": (tr("Salud que quita una carga"), "", 0, 100),
    "sindicato_cuota": (tr("Cuota semanal del sindicato"), "", 0, 10000), "sangre_animo": (tr("Ánimo de donar sangre"), "", 0, 100),
    "sangre_salud": (tr("Salud que quita donar"), "", 0, 100), "sangre_prestigio": (tr("Prestigio de donar"), "", 0, 10),
    "huelga_pct": (tr("Probabilidad de huelga de transporte cada día"), _PCT, 0, 100), "catastrofe_pct": (tr("Probabilidad de una catástrofe cada día"), _PCT, 0, 100),
    "rescate_prestigio": (tr("Prestigio de ayudar en el rescate"), "", 0, 10), "reconstruccion_dias": (tr("Días de reconstrucción"), "", 1, 60),
    "reconstruccion_paga": (tr("Lo que pagan por una jornada de obra"), "", 0, 100000)}
_NUMEROS["sonido_mas"] = {
    "subtitulo_metros": (tr("Metros a los que se subtitula un sonido"), "", 1, 200), "subtitulo_cada": (tr("Segundos antes de repetir el mismo"), "", 0, 60),
    "grabadora_precio": (tr("Precio de la grabadora"), "", 0, 100000), "grabar_minutos": (tr("Minutos de una grabación"), "", 1, 120),
    "radio_paga": (tr("Lo que paga la radio por grabación nueva"), "", 0, 100000), "oido_metros": (tr("Metros a los que un tiro gasta el oído"), "", 1, 100),
    "oido_por_tiro": (tr("Lo que gasta un tiro"), "", 0, 100), "oido_por_explosion": (tr("Lo que gasta una explosión"), "", 0, 100),
    "oido_aviso": (tr("Desgaste con el que se empieza a notar"), "", 1, 10000), "oido_tope": (tr("Desgaste más alto"), "", 1, 10000),
    "oido_minimo": (tr("Volumen del mundo con el oído más gastado, en veces"), "", 0.1, 1)}
_NUMEROS["historia_mas"] = {
    "origen_dias": (tr("Días para elegir el origen"), "", 1, 365), "impuesto_herencia": (tr("Impuesto al pasar el testigo, por ciento"), _PCT, 0, 100),
    "caso_paga": (tr("Lo que paga un caso resuelto"), "", 0, 1000000), "caso_fama": (tr("Fama de un caso resuelto"), "", 0, 10),
    "caso_fallo_animo": (tr("Ánimo que se pierde al fallar"), "", 0, 100), "cadena_pasos_min": (tr("Pasos de una historia, como poco"), "", 1, 20),
    "cadena_pasos_max": (tr("Y como mucho"), "", 1, 20), "cadena_paga": (tr("Lo que paga una historia acabada"), "", 0, 1000000),
    "cadena_pct": (tr("Probabilidad de una historia nueva cada día"), _PCT, 0, 100)}
_NUMEROS["adultos_ciudad"] = {
    "despedida_precio": (tr("Precio de una despedida"), "", 0, 100000), "despedida_animo": (tr("Ánimo de una despedida"), "", 0, 100),
    "despedida_fama": (tr("Fama de una despedida"), "", 0, 10), "despedida_horas": (tr("Horas de una despedida"), "", 1, 24),
    "resaca_pct": (tr("Probabilidad de resaca"), _PCT, 0, 100), "resaca_animo": (tr("Ánimo que quita la resaca"), "", 0, 100),
    "foto_pct": (tr("Probabilidad de una foto comprometida"), _PCT, 0, 100), "foto_chantaje": (tr("Lo que piden por la foto"), "", 0, 1000000),
    "pelea_pct": (tr("Probabilidad de una pelea a la salida"), _PCT, 0, 100), "pelea_salud": (tr("Salud que quita la pelea"), "", 0, 100),
    "noches_extra": (tr("Lo que dan de más las noches para adultos, en veces"), "", 0, 5), "redada_pct": (tr("Probabilidad de redada cada noche"), _PCT, 0, 100),
    "redada_multa": (tr("Multa de la redada"), "", 0, 1000000), "noches_prestigio": (tr("Prestigio que se pierde cada día"), "", 0, 10)}
_NUMEROS["cruces"] = {
    "levante_precio": (tr("Precio de los vuelos con levante, en veces"), "", 1, 5), "herida_paga": (tr("Paga de un oficio herido o malo, en veces"), "", 0.1, 1),
    "antecedente_interes": (tr("Interés de más del crédito por cada antecedente, por ciento"), _PCT, 0, 100),
    "seguro_antecedentes": (tr("Cuota de los seguros con antecedentes, en veces"), "", 1, 5), "fama_alta": (tr("Fama con la que la gente de bien se aleja"), "", 0, 100),
    "fama_resta": (tr("Clientes que se pierden, en veces"), "", 0, 1), "prestigio_alto": (tr("Prestigio con el que viene más gente"), "", 0, 100),
    "prestigio_suma": (tr("Clientes de más, en veces"), "", 0, 1), "aire_enfermar": (tr("Probabilidad de enfermar con el aire malo, en veces"), "", 1, 5),
    "huelga_alquiler": (tr("Precio de alquilar con huelga, en veces"), "", 1, 5)}
_NUMEROS["negocios_mas"] = {
    "suceso_pct": (tr("Probabilidad de un suceso cada noche en cada negocio nuevo"), _PCT, 0, 100),
    "redada_multa_pct": (tr("Multa de una redada, por ciento de la de su producción"), _PCT, 0, 1000),
    "redada_sospecha": (tr("Sospecha de Hacienda y la policía tras una redada"), "", 0, 100),
    "venta_flota_pct": (tr("Lo que te dan al vender una unidad de la flota, por ciento de lo que costó"), _PCT, 0, 100),
    "grua_tasa_deposito": (tr("Tasa que paga el dueño de un coche que llevas con la grúa a tu depósito"), tr("En euros. Se cobra además del servicio."), 0, 100000),
    "grua_despiece_pct": (tr("Lo que dan en negro las piezas de un coche mal aparcado en tu chatarrería, por ciento de su valor"), _PCT, 0, 1000),
    "grua_despiece_min": (tr("Y como poco, en euros"), "", 0, 100000),
    "grua_denuncia_pct": (tr("Probabilidad de que su dueño denuncie el robo"), _PCT, 0, 100),
    "grua_denuncia_multa": (tr("Multa si lo denuncia"), tr("En euros."), 0, 1000000),
    "grua_sospecha": (tr("Sospecha de Hacienda y la policía si lo denuncia"), "", 0, 100),
    "anuncio_dias": (tr("Días que dura una campaña de publicidad en tu emisora"), "", 1, 365),
    "anuncio_precio": (tr("Lo que cuesta grabar la cuña"), tr("En euros. La emisora es tuya: casi regalado."), 0, 100000),
    "anuncio_ingreso_pct": (tr("Lo que da de más el negocio anunciado, por ciento"), _PCT, 0, 100),
    "anuncio_rep_dia": (tr("Lo que sube cada día su nombre entre la clientela"), tr("De 0 a 100."), 0, 100),
    "anuncio_max": (tr("Campañas a la vez en una emisora"), "", 1, 20)}
_NUMEROS["tragaperras"] = {
    "bote_inicial": (tr("Bote con el que empieza el Gran Bote"), "", 0, 10000000), "bote_pct": (tr("Parte de cada apuesta que va al bote"), _PCT, 0, 100),
    "giros_gratis": (tr("Giros gratis por tres estrellas"), "", 0, 100), "doblar_max": (tr("Veces que se puede doblar en la escalera"), "", 0, 20)}
_NUMEROS["ropa_hijos"] = {"carino_estrenar": (tr("Cariño al estrenar"), "", 0, 100), "animo_estrenar": (tr("Tu ánimo al estrenarle algo"), "", 0, 100),
                          "carino_conjunto": (tr("Cariño de más al ir conjuntado"), "", 0, 100),
                          "adolescente_no_gusta_pct": (tr("Probabilidad de que a un adolescente no le guste"), _PCT, 0, 100)}
_NUMEROS["mercado_vivo"] = {
    "paso_pct": (tr("Lo que baja el precio por cada unidad vendida estos días"), _PCT, 0, 100), "minimo_pct": (tr("Lo menos que se llega a pagar, por ciento"), _PCT, 1, 100),
    "olvido_pct": (tr("Lo que se olvida cada día"), _PCT, 0, 100), "accion_pct": (tr("Lo que mueve cada acción comprada o vendida, por ciento"), "", 0, 10),
    "accion_max_pct": (tr("Y como mucho de golpe"), _PCT, 0, 100), "tranquila": (tr("Bolsa tranquila, en veces"), "", 0, 10), "normal": (tr("Normal"), "", 0, 10), "loca": (tr("Loca"), "", 0, 10)}
_NUMEROS["negocios_vida"] = {
    "falta_pct": (tr("Probabilidad de que falte un empleado cada día"), _PCT, 0, 100), "falta_animo_bajo": (tr("Y de más con el ánimo bajo"), _PCT, 0, 100),
    "falta_resta": (tr("Lo que baja el negocio por cada uno que falta"), _PCT, 0, 100), "paga_precio": (tr("Paga extra por empleado"), "", 0, 100000),
    "paga_animo": (tr("Ánimo de la paga extra"), "", 0, 100), "animo_baja_dia": (tr("Ánimo que baja cada día"), "", 0, 100),
    "especialidad_nivel": (tr("Nivel del negocio para especializarlo"), "", 1, 10), "barrio_abandonado": (tr("Lo que dan los negocios en un barrio abandonado, por ciento"), "", 1, 200),
    "barrio_humilde": (tr("En uno humilde"), "", 1, 200), "barrio_prospero": (tr("En uno próspero"), "", 1, 300),
    "rival_pct": (tr("Probabilidad de que vuelva como rival quien echas"), _PCT, 0, 100), "rival_lealtad": (tr("Si su lealtad no pasa de"), "", 0, 100)}
_NUMEROS["mundo_abierto"] = {"fuera_dias_max": (tr("Días que cuentan mientras no estabas, como mucho"), "", 0, 30),
                             "fuera_pct": (tr("Lo que dan tus negocios esos días, por ciento"), _PCT, 0, 100), "fuera_horas_min": (tr("Horas sin jugar para que cuente"), "", 1, 1000)}
_NUMEROS["novatos"] = {"fragmentos": (tr("Trozos de la ayuda que se le pasan a la IA"), "", 1, 30), "respuestas_sin_ia": (tr("Líneas que se dicen sin IA"), "", 1, 10),
                       "minimo": (tr("Palabras de la pregunta que tienen que salir, como poco"), "", 1, 10)}
_LISTAS = {
    **{k: tr("Una por línea; se dice una al azar. Huecos: {n} su nombre, {casa}, {antes} la que deja, {pareja}, {dias}, {desde} y {hasta} las horas, {o}, {el} y {lo} según sea hijo o hija; [o|a] lo tuyo.") for k in casa_hijos.AJ._l},
    "problemas_casa": tr("Los problemas de un hijo adulto (Salidas en familia y vida de los hijos adultos) que se arreglan al darle una casa, uno por línea."),
    "notas_nombres": tr("El nombre de cada nota, uno por línea, como nota desde la que vale=nombre: 7=notable."),
    "nombre": tr("El nombre de la asociación de bandas, en la primera línea. Un nombre de ficción, como La Mesa del Rompeolas."),
    "lugares": tr("Los identificadores de los lugares donde se reúne la asociación de bandas, uno por línea: en su menú sale la trastienda. "
                  "Un mod que trae su propia entrada con otro identificador suma sus lugares a estos."),
    "aportes_fondo": tr("Lo que se puede poner de una vez en el fondo de la asociación para la policía, en euros, una cantidad por línea."),
    "duenos_casino": tr("Quién manda en cada casino, uno por línea, como lugar=Nombre|h o |m: casino=Octavio Belmonte|h. Donde no se dice, alguien de la calle."),
    "lavar_cantidades": tr("Lo que se puede lavar de una vez con el dueño del casino, en euros, una cantidad por línea."),
    "prestamo_cantidades": tr("Lo que te puede prestar el dueño del casino, en euros, una cantidad por línea."),
    "trabajos_favor": tr("Los trabajos que te pide el dueño del casino para devolverle un favor, uno por línea, como se dicen tras «Necesito que»."),
    "nombres_mercancia": tr("Cómo se dice cada mercancía del sótano, una por línea y en este orden: tabaco, teléfonos, relojes y tarjetas."),
    "repartidores": tr("Las empresas de reparto que traen el género a tus negocios, una por línea."),
    "ranuras": tr("Los sitios del cuerpo, uno por línea, como id=cómo se dice: mano_derecha=en la mano derecha."),
    "clases": tr("Dónde va cada clase de joya, una por línea, como clase=sitios: anillo=mano_derecha,mano_izquierda."),
    "tipos_elegantes": tr("Tipos de lugar donde se fijan en tu elegancia, uno por línea."),
    "tipos": tr("Tipos de arma que se pueden dar a los tuyos, uno por línea: fuego, cuerpo."),
    "grados": tr("Un grado por línea, como masculino|femenino: veterano|veterana."),
    "niveles": tr("Los nombres de los niveles, uno por línea, como nivel=nombre: 5=oficial."),
    "nombres_gato": tr("Nombres de gato, uno por línea."),
    "averias_local": tr("Las averías de una casa o un negocio, una por línea, con su artículo."),
    "vacias": tr("Las palabras que no cuentan al buscar en la ayuda, una por línea."),
    "temporales": tr("Los tiempos que traen apagones más a menudo, uno por línea: temporal, gota_fria."),
    "historias": tr("De dónde viene cada uno de tu banda, una por línea; a cada uno le toca una, siempre la misma."),
    "familias": tr("Su familia, una por línea."), "miedos": tr("Lo que le da miedo, una por línea."), "suenos": tr("Con qué sueña, una por línea."),
    "problemas": tr("Los problemas por los que te piden ayuda, uno por línea, en minúscula y con su punto."),
    "dudas": tr("Las dudas por las que te piden consejo, una por línea."),
    "arreglos": tr("Cómo se arregla solo cada problema, en el mismo orden que los problemas, uno por línea, en minúscula y con su punto."),
    "noticias": tr("Lo que te cuentan por teléfono, una por línea."),
    "jugadas": tr("Las jugadas de un partido, una por línea."), "rivales_liga": tr("Los equipos rivales de la liga, uno por línea."),
    "preguntas_conducir": tr("Las preguntas del examen teórico, una por línea, como pregunta|respuesta buena|mala|mala."),
    "frases_acecha": tr("Una por línea; se dice una al azar al salir. {nombre} es quien te esperaba junto a la puerta."),
    "frases_baja": tr("Una por línea. {nombre} es lo que sigues, {euros} su precio de ahora y {umbral} el que pusiste."),
    "frases_sube": tr("Una por línea. {nombre} es lo que sigues, {euros} su precio de ahora y {umbral} el que pusiste."),
    "frases_cambiado": tr("Una por línea. {euros} es el precio nuevo."),
    "frases_contesta": tr("Una por línea; se dice una al azar al coger el teléfono. {n} es quien contesta y {local}, el negocio."),
    "frases_madrugada": tr("Una por línea. {n} es quien contesta, {local} el negocio y {o} la o o la a de dormido o dormida, según sea hombre o mujer."),
}
_NUMEROS["rodeos"] = {
    "atasco_pie": (tr("Caminando solo, segundos parado antes de rodear"), "", 0.1, 10), "sin_avanzar": (tr("Segundos dando vueltas sin acercarse"), "", 1, 60),
    "malla": (tr("Metros entre los puntos por los que busca paso"), "", 0.5, 5), "celdas_max": (tr("Puntos que mira como mucho"), tr("Cuantos más, más lejos busca y más tarda."), 100, 20000),
    "intentos": (tr("Rodeos seguidos en el mismo sitio antes de pararse"), "", 1, 20), "intentos_segundos": (tr("Segundos en los que cuentan como seguidos"), "", 5, 600),
    "parado_segundos": (tr("En coche, segundos que lleva parado el de delante para adelantarlo"), "", 0, 60), "ver_metros": (tr("Metros a los que lo mira"), "", 8, 80),
    "pasar_metros": (tr("Metros que hacen falta después de él para volver al carril"), "", 5, 40), "frente_margen": (tr("Metros de más con el que viene de frente"), "", 0, 100),
    "cerca_segundos": (tr("Al cruzar a pie, segundos a los que cuenta el que viene por tu lado"), "", 1, 15), "lejos_margen": (tr("Segundos de más con el del otro carril"), "", 0, 10),
    "bordillo_max": (tr("Caminando solo, segundos mirando los dos carriles antes de conformarse con el de tu lado"), "", 1, 300),
    "aviso_metros": (tr("Metros antes de la calzada a los que avisa"), "", 0.5, 6), "aviso_cada": (tr("Segundos entre avisos"), "", 1, 60),
    "gps_pausa": (tr("Segundos que espera el GPS tras un desvío, con la pausa"), "", 1, 600)}
_NUMEROS["calle_ausencia"] = {"horas_min": (tr("Horas que tienen que pasar para que se vayan los que te atacaban"), "", 1, 24),
                              "acecho_min": (tr("Metros de la puerta a los que te espera quien te buscaba, como poco"), "", 1, 50),
                              "acecho_max": (tr("Y como mucho"), "", 1, 80),
                              "acecho_espera": (tr("Segundos que te da al salir antes de atacar"), "", 0, 30)}
_MODULOS = {"calle_ausencia": calle_ausencia, "rodeos": rodeos, "casa_hijos": casa_hijos, "joyas_puestas": joyas_puestas, "arsenal_banda": arsenal_banda, "taller_modelos": taller_modelos, "ascensos_banda": ascensos, "intereses_banco": banco_intereses, "plazos_fijos": plazos_fijos, "riesgo_banco": riesgo_banco, "semaforos": semaforos, "bolsas_compra": bolsas_compra,
            "avisos_juego": avisos_juego, "apagones": apagones, "sedes_mapa": sedes_banda, "seguridad_privada": seguridad_privada,
            "habilidades_mas": habilidades_mas, "mascotas_mas": mascotas_mas, "desgaste": desgaste, "mercado_vivo": mercado_vivo, "negocios_vida": negocios_vida, "mundo_abierto": mundo_abierto, "novatos": novatos, "banda_heridos": banda_heridos, "ninera": ninera, "instituto": instituto, "ropa_hijos": ropa_hijos, "clientela": clientela, "afluencia": afluencia, "tratos_hampa": tratos_hampa, "coaliciones_bandas": coaliciones, "asociacion_bandas": asociacion_bandas, "negocios_mas": negocios_mas, "tragaperras": tragaperras, "banda_negocios": banda_negocios,
            "llamar_encargado": llamar_encargado, "mercado_precios": mercado_precios, "banda_viva": banda_viva, "banda_tareas": banda_tareas, "banda_romance": banda_romance, "banda_chofer": banda_chofer, "salud_vida": salud, "movil_vivo": movil_vivo, "fiestas_mas": fiestas_mas, "carnes": carnes, "oficios_jugados_aj": oficios_jugados, "deportes": deportes, "metas_aj": metas, "alquileres": alquileres, "familia_prota_aj": familia_prota, "robo_casas": robo_casas, "bajos_fondos": bajos_fondos, "heridas": heridas, "combate_mas": combate_mas, "vehiculos_mas": vehiculos_mas, "negocios_vivos": negocios_vivos, "pesca_mas": pesca_mas, "ciudad_mas": ciudad_mas, "vida_mas": vida_mas, "mundo_vida": mundo_vida, "sonido_mas": sonido_mas, "historia_mas": historia_mas, "adultos_ciudad": adultos_ciudad, "cruces": cruces}
_TITULOS = {"rodeos": tr("Rodear, cruzar a pie y el GPS tras un desvío"), "calle_ausencia": tr("La calle mientras pasan horas sin ti: quién se va y quién te espera"),
            "joyas_puestas": tr("Las joyas que llevas puestas y tu elegancia"), "arsenal_banda": tr("El armero de tu banda"),
            "taller_modelos": tr("El taller de armas por modelos: números y frases"), "ascensos_banda": tr("Los que esperan un ascenso"),
            "intereses_banco": tr("Los intereses del banco"), "plazos_fijos": tr("Los plazos fijos del banco"), "riesgo_banco": tr("Los problemas del banco: probabilidades, garantía y noticias"), "semaforos": tr("Cuánto duran los semáforos"), "bolsas_compra": tr("La compra que llevas encima: la opción, las bolsas y la mochila grande"), "avisos_juego": tr("Los avisos, el parte de la noche y los retos: números y frases"),
            "apagones": tr("Los apagones y tus negocios con el mundo"), "sedes_mapa": tr("Las sedes de tu banda en el mapa"),
            "seguridad_privada": tr("La seguridad contratada y los almacenes: números y frases"),
            "habilidades_mas": tr("Los niveles con nombre y el ritmo de la experiencia"), "mascotas_mas": tr("Tus animales: el perro, el gato, dónde viven, los que guardan, el rastreo y el vecino"),
            "desgaste": tr("Armas que se ensucian y averías"), "mercado_vivo": tr("El mercado que nota lo que vendes"),
            "negocios_vida": tr("Tus negocios: plantilla, barrio y rivales"), "mundo_abierto": tr("El mundo que se abre y mientras no estabas"),
            "novatos": tr("Ayudas para quien empieza: preguntar antes de robar y pregúntale al juego"),
            "banda_heridos": tr("Los tuyos reciben en los tiroteos: noqueados y bajas"),
            "casa_hijos": tr("La casa que les das a tus hijos mayores: números y frases"),
            "ninera": tr("La niñera y la guardería"), "instituto": tr("El instituto de tus hijos adolescentes y el permiso para salir"), "ropa_hijos": tr("La ropa de tus hijos: números y frases"),
            "clientela": tr("La clientela de tus negocios, los repartidores y las llamadas de tu plantilla"),
            "afluencia": tr("Cuánta gente entra en tus negocios y sus eventos: números y frases"),
            "tratos_hampa": tr("Tratos sucios: el infiltrado en la comisaría, el abogado de la banda, el casino y los golpes a la policía"),
            "coaliciones_bandas": tr("Coaliciones de bandas contra ti y la llamada a gran escala"),
            "asociacion_bandas": tr("La asociación de bandas: cuota, congresos, acuerdos y el fondo para la policía"),
            "llamar_encargado": tr("Llamar a tus encargados desde el móvil: quejas, llamadas y cantidades"),
            "mercado_precios": tr("El mercado de casas, negocios, armas y vehículos: números y frases"),
            "negocios_mas": tr("Los negocios nuevos: números y frases"), "tragaperras": tr("Las tragaperras: números"),
            "banda_negocios": tr("Los tuyos llevan tus negocios: turnos, riesgos y sisas"),
            "banda_viva": tr("Una banda viva: charlas, relaciones, llamadas y momentos juntos"), "banda_tareas": tr("Más tareas para tu banda"),
            "banda_romance": tr("Romance en tu banda"), "banda_chofer": tr("Que conduzca uno de los tuyos"),
            "salud_vida": tr("La salud: médico, farmacia, seguro, muletas y cicatrices"),
            "movil_vivo": tr("El móvil: notificaciones, desconocidos, buzón y batería"),
            "fiestas_mas": tr("Lo que se vive en las fiestas: números y frases"), "carnes": tr("Carnés y licencias: precios, exámenes y preguntas"),
            "oficios_jugados_aj": tr("Los oficios que se juegan: números y frases"),
            "deportes": tr("Deportes que juegas tú: fútbol, surf y caballo"), "metas_aj": tr("Metas de vida y resumen: números y frases"),
            "alquileres": tr("Alquileres: precios y frases"), "familia_prota_aj": tr("Tu familia: números y frases"),
            "robo_casas": tr("Robar en casas: ruido, botín y frases"), "bajos_fondos": tr("Los bajos fondos: cara nueva, condenas por otro, recursos, cárcel e infiltrados"),
            "heridas": tr("Armas y heridas: dónde te dan, hemorragias, munición y más"), "combate_mas": tr("Rehenes y remates"), "vehiculos_mas": tr("Vehículos: marchas, carga, firme, suciedad, localizador, maletero y ancla"), "negocios_vivos": tr("Negocios vivos: reseñas, limpieza, críticos, plantilla, traspaso y premios"), "pesca_mas": tr("La pesca de verdad: mareas, vedas, subasta, vivero y turistas"), "ciudad_mas": tr("Más ciudad: cruceros, ferias, barrio de moda, mercadillo, aire e internet"), "vida_mas": tr("Más vida: sueño, crédito, seguros, directo, crónicas, casa y aficiones"), "mundo_vida": tr("Viajes, granja, salidas, sociedad y catástrofes"), "sonido_mas": tr("Más sonido: enciclopedia, subtítulos, grabadora y oído"), "historia_mas": tr("Historia y relaciones: origen, heredero, casos e historias"), "adultos_ciudad": tr("La ciudad para adultos: despedidas y noches"), "cruces": tr("Los sistemas se cruzan")}


def _campos(seccion):
    aj = _MODULOS[seccion].AJ
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, ayuda, minimo, maximo = _NUMEROS[seccion].get(k, (k, "", 0, 1000000))
        tipo = "entero" if float(serie).is_integer() else "decimal"
        campos.append(c(k, e, tipo, ayuda, minimo=minimo, maximo=maximo, defecto=int(serie) if tipo == "entero" else serie, grupo=tr("Números")))
    for k in aj._l:
        campos.append(c(k, k.replace("frases_", tr("Frases: ")).replace("_", " "), "textos", _LISTAS.get(k, _FRASES), grupo=tr("Listas y frases")))
    return campos


ESQUEMAS = {"ajuste_" + s: {"titulo": t, "resumen": (lambda d, t=t: t), "campos": _campos(s)} for s, t in _TITULOS.items()}
ESQUEMAS["material_aficion"] = {"titulo": tr("Lo que pide una afición"), "resumen": lambda d: tr("{aficion}: {objeto}").format(aficion=d.get("aficion", "?"), objeto=d.get("objeto", "?")), "campos": [
    c("id", tr("Identificador"), req=True),
    c("aficion", tr("La afición"), req=True, ayuda=tr("Su nombre tal como está en la lista de aficiones de Más vida: guitarra, fotografía, pintura...")),
    c("objeto", tr("El objeto que pide"), "ref", tr("Un objeto de tienda. Para que se pueda comprar, ponlo en lo que vende alguna tienda."), ref="objeto", req=True),
    c("gasta", tr("Se gasta uno en cada rato"), "si_no", tr("Sí para lo que se acaba, como las pinturas o las semillas; no para lo que dura, como la guitarra.")),
    c("sonido", tr("Sonido al practicar"), "ref", tr("Sin valor, sin sonido."), ref="sonido")]}
_FRASES_GATO = tr("Una por línea; se dice una al azar. {gato} es su nombre y {o} acaba en o si es macho y en a si es hembra.")
ESQUEMAS["juego_gato"] = {"titulo": tr("Juego con el gato"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
    c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre, como sale en el menú"), req=True, ayuda=tr("Con una cuerda, con una caja...")), c("desc", tr("Lo que dice F1"), "largo"),
    c("sonido", tr("Sonido"), "ref", tr("Sin valor, el del gato que juega."), ref="sonido"),
    c("frases", tr("Lo que pasa si juega"), "textos", _FRASES_GATO), c("frases_pasa", tr("Lo que pasa si no le apetece"), "textos", _FRASES_GATO)]}
ESQUEMAS["truco_gato"] = {"titulo": tr("Truco del gato"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
    c("id", tr("Identificador"), req=True, ayuda=tr("No lo cambies: con él se guarda lo que lleva aprendido.")), c("nombre", tr("Nombre del truco"), req=True), c("desc", tr("Lo que dice F1"), "largo"),
    c("leccion", tr("Lo que aprende en cada lección en la que colabora"), "entero", tr("Por ciento. Con 100, a la primera; con 20, en cinco."), minimo=1, maximo=100, defecto=34),
    c("sonido", tr("Sonido al hacerlo"), "ref", tr("Sin valor, un maullido."), ref="sonido"),
    c("frases_leccion", tr("Lo que pasa en una lección"), "textos", _FRASES_GATO), c("frases_hace", tr("Lo que pasa cuando lo hace"), "textos", _FRASES_GATO)]}
ESQUEMAS["enfermedad"] = {"titulo": tr("Enfermedad"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
    c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre, con su artículo"), req=True, ayuda=tr("Como se dice: el resfriado, la gripe.")),
    c("sintoma", tr("Lo que notas al empezar"), "largo"),
    c("estaciones", tr("Estaciones en las que llega sola"), "textos", tr("Una por línea: otono, invierno, primavera, verano. Vacío: no llega sola, la provoca algo.")),
    c("prob", tr("Probabilidad cada día en esas estaciones"), "decimal", _PCT, minimo=0, maximo=100, defecto=1.0),
    c("dias", tr("Días que dura sola"), "entero", minimo=1, maximo=60, defecto=3),
    c("remedio", tr("Lo que la cura antes, con su artículo"), "texto", tr("Se compra en la farmacia. Vacío: no tiene.")),
    c("receta", tr("Necesita receta del médico"), "si_no"), c("dentista", tr("La cura el dentista"), "si_no"), c("alergicos", tr("Solo a los alérgicos"), "si_no"),
    c("precio", tr("Precio del remedio"), "entero", minimo=0, maximo=100000, defecto=10),
    c("animo", tr("Ánimo que se pierde cada día"), "entero", minimo=-100, maximo=0, defecto=-4),
    c("punteria", tr("Puntería de más o de menos"), "decimal", minimo=-1, maximo=1, defecto=0),
    c("velocidad", tr("Velocidad, en veces"), "decimal", minimo=0.1, maximo=2, defecto=1),
    c("sonido", tr("Sonido del síntoma"), "texto", tr("Uno de los sonidos del juego: tos, dolor..."))]}
ESQUEMAS["opcion_oficio"] = {"titulo": tr("Respuesta de un caso"), "resumen": lambda d: d.get("t", "?"), "campos": [
    c("t", tr("Lo que haces"), req=True), c("nota", tr("Cómo sale"), "opcion", ops=[("bien", tr("bien")), ("regular", tr("regular")), ("mal", tr("mal"))], req=True),
    c("r", tr("Lo que pasa"), "largo", req=True),
    c("efectos", tr("Lo que trae"), "objeto", tr("Solo en los trabajos turbios: búsqueda, fama, antecedente..."), sub="efectos_oficio")]}
ESQUEMAS["efectos_oficio"] = {"titulo": tr("Lo que trae una respuesta"), "resumen": lambda d: ", ".join(f"{k} {v}" for k, v in d.items()) or tr("nada"), "campos": [
    c("busqueda", tr("Búsqueda de la policía que sube"), "entero", minimo=0, maximo=5, defecto=0),
    c("fama", tr("Fama en la calle"), "entero", minimo=-5, maximo=5, defecto=0),
    c("prestigio", tr("Prestigio"), "entero", minimo=-5, maximo=5, defecto=0),
    c("animo", tr("Ánimo"), "entero", minimo=-30, maximo=30, defecto=0),
    c("salud", tr("Salud que se pierde"), "entero", minimo=-100, maximo=0, defecto=0),
    c("antecedente", tr("Antecedente que queda"), "texto", tr("El delito, corto: hurto, estafa... Vacío: ninguno.")),
    c("gravedad", tr("Gravedad del antecedente"), "entero", minimo=1, maximo=3, defecto=1)]}
ESQUEMAS["caso_oficio"] = {"titulo": tr("Caso de un oficio"), "resumen": lambda d: d.get("texto", "?")[:60], "campos": [
    c("texto", tr("La situación y la pregunta"), "largo", req=True), c("sonido", tr("Sonido"), "texto", tr("Uno de los sonidos del juego, o vacío.")),
    c("opciones", tr("Respuestas"), "lista", tr("Tres: una bien, una regular y una mal. El juego las desordena."), sub="opcion_oficio", req=True)]}
ESQUEMAS["oficio_jugado"] = {"titulo": tr("Oficio que se juega"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
    c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre del oficio"), req=True), c("nombre_f", tr("Nombre en femenino")),
    c("lugares", tr("Lugares donde se trabaja"), "textos", tr("Identificadores de lugares, uno por línea.")),
    c("tipos", tr("O tipos de lugar"), "textos", tr("Uno por línea: comisaria, hospital...")),
    c("requisito_titulos", tr("Requisito: uno de estos títulos o grados"), "textos", tr("Uno por línea. Vacío: no hace falta."), grupo=tr("Requisitos")),
    c("requisito_habilidad", tr("Requisito: habilidad"), "opcion", ops=[("", tr("ninguna")), ("conduccion", tr("conducción")), ("punteria", tr("puntería")), ("resistencia", tr("resistencia"))], grupo=tr("Requisitos")),
    c("requisito_nivel", tr("De nivel"), "entero", minimo=1, maximo=10, defecto=1, grupo=tr("Requisitos")),
    c("requisito_oficio", tr("Requisito: jornadas bien hechas de otro oficio"), "texto", tr("Su identificador. Vacío: no hace falta."), grupo=tr("Requisitos")),
    c("requisito_jornadas", tr("Cuántas"), "entero", minimo=1, maximo=1000, defecto=1, grupo=tr("Requisitos")),
    c("turbio", tr("Es un trabajo turbio"), "si_no", tr("Sale con la opción Trabajos turbios, cobra en negro y da fama en la calle."), grupo=tr("Turbio")),
    c("adultos", tr("Solo con el contenido para adultos"), "si_no", tr("Los oficios de la noche: solo salen con el contenido para adultos activado."), grupo=tr("Turbio")),
    c("movil", tr("Se hace desde el móvil"), "si_no", tr("Sin sitio fijo: sale en el móvil, en Trabajos turbios."), grupo=tr("Turbio")),
    c("requiere_objeto", tr("Requisito: llevar este objeto"), "texto", tr("Su identificador: portatil, ganzua... Vacío: no hace falta."), grupo=tr("Requisitos")),
    c("objeto_txt", tr("Cómo se dice ese objeto"), "texto", tr("Con su artículo: un portátil."), grupo=tr("Requisitos")),
    c("hora_desde", tr("Solo desde esta hora"), "entero", tr("Igual que la de hasta: a cualquier hora."), minimo=0, maximo=23, defecto=0, grupo=tr("Requisitos")),
    c("hora_hasta", tr("Hasta esta hora"), "entero", minimo=0, maximo=23, defecto=0, grupo=tr("Requisitos")),
    c("paga", tr("Paga por caso bien hecho"), "entero", minimo=0, maximo=100000, defecto=30), c("horas", tr("Horas de la jornada"), "entero", minimo=1, maximo=24, defecto=6),
    c("casos_jornada", tr("Casos por jornada"), "entero", minimo=1, maximo=20, defecto=4), c("sonido", tr("Sonido al empezar"), "texto"),
    c("intro", tr("Lo que se dice al empezar"), "largo"),
    c("turno", tr("Turno jugado"), "opcion", tr("En la cocina: con la opción de los turnos por pasos, en vez de los casos llegan comandas y se cocina cada plato."), ops=[("", tr("No, casos")), ("cocina", tr("En la cocina"))], defecto=""),
    c("casos", tr("Casos"), "lista", tr("Se sacan al azar en cada jornada."), sub="caso_oficio", req=True)]}
ESQUEMAS["meta_vida"] = {"titulo": tr("Meta de vida"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
    c("id", tr("Identificador"), req=True), c("nombre", tr("Cómo se dice"), req=True),
    c("que", tr("Qué se mide"), "opcion", req=True, ops=[("dinero", tr("dinero")), ("casas", tr("casas tuyas")), ("negocios", tr("negocios")), ("pareja", tr("tener pareja")),
                                                       ("casado", tr("estar casado")), ("hijos", tr("hijos")), ("titulos", tr("títulos")), ("barrios", tr("barrios")),
                                                       ("banda", tr("gente en tu banda")), ("alcalde", tr("ser alcalde")), ("localidades", tr("localidades conocidas")),
                                                       ("final", tr("terminar la historia")), ("limpio", tr("días sin antecedentes")), ("liga", tr("ligas ganadas"))]),
    c("n", tr("Cuánto hace falta"), "entero", minimo=1, maximo=100000000, defecto=1)]}
ESQUEMAS["miembro_familia"] = {"titulo": tr("Miembro de la familia del protagonista"), "resumen": lambda d: tr("{n}, de {p}").format(n=d.get("nombre", "?"), p=d.get("personaje", "?")), "campos": [
    c("personaje", tr("De qué protagonista"), req=True, ayuda=tr("dani, alex, sam, cris o el de un mod.")), c("id", tr("Identificador"), req=True),
    c("nombre", tr("Nombre"), req=True), c("parentesco", tr("Parentesco, como se dice"), req=True, ayuda=tr("tu madre, tu hermano pequeño, tu prima...")),
    c("genero", tr("Género"), "opcion", ops=[("h", tr("hombre")), ("m", tr("mujer"))], req=True),
    c("lugar", tr("Dónde está de día"), "ref", tr("Allí se le visita."), ref="lugar"), c("desc", tr("Quién es"), "largo"),
    c("rol", tr("Qué es del protagonista"), "opcion", tr("Para saber qué es de quien sigue la historia cuando muere el protagonista. Vacío: se deduce del identificador (madre, padre, hermano, prima...)."),
      ops=[("", tr("según el identificador")), ("progenitor", tr("madre o padre")), ("hermano", tr("hermano o hermana")), ("abuelo", tr("abuelo o abuela")),
           ("tio", tr("tío o tía")), ("primo", tr("primo o prima")), ("sobrino", tr("sobrino o sobrina")), ("pariente", tr("otro pariente"))], defecto=""),
    c("edad", tr("Edad"), "entero", tr("Sus años. Un hermano o una hermana mayor de edad puede seguir la historia si el protagonista muere sin hijos mayores de edad."), minimo=0, maximo=120)]}
ESQUEMAS["condicion_regla"] = {"titulo": tr("Condición de una regla"), "resumen": lambda d: "{q} {o} {v}".format(q=d.get("que", "?"), o=d.get("op", "=="), v=d.get("valor", "")), "campos": [
    c("que", tr("Qué se mira"), "opcion", req=True, ops=sorted(reglas_mundo.CONDICIONES.items())),
    c("dato", tr("Cuál"), "texto", tr("Para una marca, una estadística, una opción o un dato del evento: su nombre.")),
    c("op", tr("Cómo se compara"), "opcion", ops=[("==", tr("igual a")), ("!=", tr("distinto de")), (">=", tr("mayor o igual que")), ("<=", tr("menor o igual que")),
                                                 (">", tr("mayor que")), ("<", tr("menor que"))], defecto="=="),
    c("valor", tr("Con qué"), "texto", tr("Un número, un texto o «true» o «false». Para una tirada, el por ciento."))]}
ESQUEMAS["efecto_regla"] = {"titulo": tr("Efecto de una regla"), "resumen": lambda d: "{q}: {v}".format(q=d.get("que", "?"), v=d.get("texto") or d.get("valor", "")), "campos": [
    c("que", tr("Qué pasa"), "opcion", req=True, ops=sorted(reglas_mundo.EFECTOS.items())),
    c("valor", tr("Cuánto o cuál"), "texto", tr("Un número para el dinero, el ánimo, la salud o la búsqueda; un sonido; un lugar para el GPS; una enfermedad.")),
    c("texto", tr("El texto"), "largo", tr("Lo que se dice o se avisa; el nombre de la marca o del evento propio.")),
    c("dato", tr("Nombre de la estadística o la marca"), "texto")]}
ESQUEMAS["regla"] = {"titulo": tr("Regla del mundo"), "resumen": lambda d: d.get("nombre") or d.get("id", "?"), "campos": [
    c("id", tr("Identificador"), req=True), c("nombre", tr("Para qué es"), "texto"),
    c("cuando", tr("Cuándo se mira"), "texto", tr("Un evento: dia, hora, amanece, anochece, llueve, entra_lugar, detenido, sube_busqueda... o uno propio que lance otra regla."), req=True),
    c("si", tr("Si se cumple todo esto"), "lista", tr("Las condiciones; todas a la vez."), sub="condicion_regla"),
    c("hacer", tr("Pasa esto"), "lista", tr("Los efectos, en orden."), sub="efecto_regla", req=True),
    c("probabilidad", tr("Probabilidad"), "decimal", _PCT, minimo=0, maximo=100, defecto=100),
    c("espera_dias", tr("Días de espera entre una vez y otra"), "entero", minimo=0, maximo=365, defecto=0),
    c("retraso_minutos", tr("Minutos de juego hasta que pasa"), "entero", minimo=0, maximo=100000, defecto=0),
    c("una_vez", tr("Solo una vez por partida"), "si_no")]}
ESQUEMAS["perfil_casa"] = {"titulo": tr("Quién vive en una casa que se roba"), "resumen": lambda d: d.get("quien", d.get("id", "?")), "campos": [
    c("id", tr("Identificador"), req=True), c("quien", tr("Quién vive, como se dice"), req=True, ayuda=tr("una familia con dos niños, un señor mayor que vive solo...")),
    c("ausente", tr("Horas en que está vacía"), "textos", tr("Dos números: desde y hasta, uno por línea. Por ejemplo 9 y 17.")),
    c("perro", tr("Probabilidad de perro"), "decimal", _PCT, minimo=0, maximo=100, defecto=20), c("alarma", tr("Probabilidad de alarma"), "decimal", _PCT, minimo=0, maximo=100, defecto=20),
    c("camara", tr("Probabilidad de cámara"), "decimal", _PCT, minimo=0, maximo=100, defecto=10), c("botin", tr("Lo que hay que llevarse, más o menos"), "entero", minimo=0, maximo=10000000, defecto=800)]}
ESQUEMAS["modelo_taller"] = {"titulo": tr("Modelo del taller de armas"), "resumen": lambda d: tr("{id}: {h} horas").format(id=d.get("id", "?"), h=d.get("horas", "?")), "campos": [
    c("id", tr("El arma"), "ref", tr("Un arma de la lista de armas."), ref="arma", req=True),
    c("categoria", tr("Categoría"), "texto", tr("Pistolas, revólveres, escopetas, subfusiles, rifles...")),
    c("material", tr("Lotes de material por arma"), "entero", minimo=1, maximo=100, defecto=2),
    c("horas", tr("Horas de banco por arma"), "entero", minimo=1, maximo=100, defecto=2)]}
ESQUEMAS["mejora_taller"] = {"titulo": tr("Mejora del taller de armas"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
    c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True), c("desc", tr("Descripción"), "largo"),
    c("precio", tr("Precio"), "entero", minimo=0, maximo=10000000, defecto=5000),
    c("horas", tr("Horas de banco de más cada noche"), "entero", minimo=0, maximo=100, defecto=2),
    c("calidad", tr("Calidad de más"), "entero", tr("Cada punto sube el precio de los pedidos lo que diga el taller."), minimo=0, maximo=20, defecto=0),
    c("calor", tr("Cuánto se habla más del taller"), "entero", tr("Cero, nada."), minimo=0, maximo=10, defecto=0)]}
ESQUEMAS["reto_semana"] = {"titulo": tr("Reto de la semana"), "resumen": lambda d: d.get("texto", d.get("id", "?")), "campos": [
    c("id", tr("Identificador"), req=True), c("texto", tr("Lo que pide"), req=True, ayuda=tr("Hueco: {n}, la cantidad. Por ejemplo: completa {n} misiones.")),
    c("stat", tr("La cifra que cuenta"), req=True, ayuda=tr("Una de las estadísticas de la partida: misiones, coches_vendidos, armas_vendidas, peces, vehiculos_robados, joyas_regaladas, atracos_locales, carreras_taxi...")),
    c("n", tr("Cuánto en la semana"), "entero", minimo=1, maximo=10000, defecto=3), c("euros", tr("Premio en euros"), "entero", minimo=0, maximo=10000000, defecto=1000)]}
ESQUEMAS["nivel_seguridad"] = {"titulo": tr("Escalón de la seguridad contratada"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
    c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre, con su artículo"), req=True, ayuda=tr("Como se dice: una alarma, un guardia de noche.")),
    c("precio", tr("Precio de instalarla"), "entero", minimo=0, maximo=10000000, defecto=1000), c("cuota", tr("Cuota cada medianoche"), "entero", minimo=0, maximo=100000, defecto=10),
    c("robo_pct", tr("Robos de menos en casa"), "entero", _PCT, minimo=0, maximo=100, defecto=40),
    c("extorsion_pct", tr("Extorsiones de menos en tus negocios"), "entero", _PCT, minimo=0, maximo=100, defecto=15)]}
ESQUEMAS["talento"] = {"titulo": tr("Talento"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
    c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True), c("desc", tr("Qué hace"), "largo"),
    c("habilidad", tr("Habilidad"), "opcion", ops=[("conduccion", tr("conducción")), ("punteria", tr("puntería")), ("resistencia", tr("resistencia")), ("pesca", tr("pesca"))], req=True),
    c("efecto", tr("Efecto"), "opcion", ops=[("velocidad", tr("velocidad al volante")), ("choques", tr("menos daño al chocar")), ("acierto", tr("acierto")),
                                             ("golpes", tr("menos daño recibido")), ("carrera", tr("correr a pie")), ("picada", tr("pican antes")), ("valor_pez", tr("valor de lo pescado"))], req=True),
    c("valor", tr("Cuánto, en tanto por uno"), "decimal", minimo=0, maximo=1, defecto=0.05)]}
ESQUEMAS["especialidad_negocio"] = {"titulo": tr("Especialidad de un negocio"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
    c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True), c("desc", tr("Qué hace"), "largo"),
    c("ingreso_pct", tr("Lo que da de más, por ciento"), "entero", minimo=-100, maximo=500, defecto=10), c("prestigio_min", tr("Prestigio que hace falta para eso"), "entero", minimo=0, maximo=100, defecto=0),
    c("sin_prestigio_pct", tr("Lo que da de más sin ese prestigio"), "entero", minimo=-100, maximo=500, defecto=0),
    c("lealtad_dia", tr("Lealtad que gana el barrio cada día"), "decimal", minimo=0, maximo=10, defecto=0),
    c("jaleo_pct", tr("Probabilidad de jaleo cada día"), "decimal", _PCT, minimo=0, maximo=100, defecto=0), c("multa", tr("Multa por el jaleo"), "entero", minimo=0, maximo=100000, defecto=0)]}
_SON_EVENTO = tr("Un sonido del juego, por su nombre. Vacío: ninguno.")
_HORA = tr("De 0 a 30: más de 24 es de madrugada, del día siguiente (25 es la una).")
ESQUEMAS["tipo_afluencia"] = {"titulo": tr("Clase de negocio y su gente"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
    c("id", tr("Identificador"), req=True, ayuda=tr("La de id general vale para lo que no encaje con ninguna.")), c("nombre", tr("Nombre"), req=True),
    c("encaja", tr("Con qué negocios encaja"), "textos", tr("Uno por línea: el identificador de un lugar, su marca especial, discoteca, su clase de local o su mostrador.")),
    c("clientes_dia", tr("Clientes de un día corriente con el nivel 1"), "decimal", minimo=0, maximo=100000, defecto=40),
    c("abre", tr("Hora a la que abre"), "entero", minimo=0, maximo=23, defecto=9), c("cierra", tr("Hora a la que cierra"), "entero", _HORA, minimo=1, maximo=30, defecto=21),
    c("pico_desde", tr("Horas fuertes: desde"), "entero", _HORA, minimo=0, maximo=30, defecto=12), c("pico_hasta", tr("Hasta"), "entero", _HORA, minimo=0, maximo=30, defecto=14),
    c("pico2_desde", tr("Otras horas fuertes: desde"), "entero", tr("Cero en las dos: ninguna."), minimo=0, maximo=30, defecto=0),
    c("pico2_hasta", tr("Hasta"), "entero", minimo=0, maximo=30, defecto=0),
    c("pico_pct", tr("Gente de más en las horas fuertes, por ciento"), "entero", minimo=0, maximo=1000, defecto=50),
    c("entre_semana_pct", tr("De lunes a jueves, por ciento de un día corriente"), "entero", minimo=0, maximo=1000, defecto=100),
    c("viernes_pct", tr("El viernes"), "entero", minimo=0, maximo=1000, defecto=100), c("sabado_pct", tr("El sábado"), "entero", minimo=0, maximo=1000, defecto=100),
    c("domingo_pct", tr("El domingo"), "entero", minimo=0, maximo=1000, defecto=100),
    c("por_persona", tr("Clientes que atiende cada persona de la plantilla en una hora"), "decimal", minimo=0.1, maximo=1000, defecto=10),
    c("compra_pct", tr("Clientes que compran algo"), "entero", _PCT, minimo=0, maximo=100, defecto=75),
    c("ventas_por_unidad", tr("Ventas que da cada unidad de género"), "decimal", minimo=1, maximo=1000, defecto=5),
    c("margen_pct", tr("Lo que deja cada cliente de más sobre un día corriente, por ciento"), "entero", tr("Lo demás se va en género, sueldos y gastos."), minimo=0, maximo=100, defecto=40),
    c("gasto_cliente", tr("Euros de limpieza, seguridad y mantenimiento por cada cliente de más"), "decimal", minimo=0, maximo=10000, defecto=0.5),
    c("fiesta_pct", tr("Gente de más mientras hay fiesta en la ciudad, por ciento"), "entero", minimo=0, maximo=1000, defecto=30),
    c("lluvia_pct", tr("Gente de más o de menos con lluvia, por ciento"), "entero", minimo=-100, maximo=1000, defecto=-20)]}
ESQUEMAS["evento_negocio"] = {"titulo": tr("Evento en un negocio"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
    c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre, con su artículo"), req=True, ayuda=tr("Como se dice: un concierto en directo.")),
    c("desc", tr("Qué es"), "largo"), c("tipos", tr("Clases de negocio que lo pueden organizar"), "textos", tr("Identificadores de las clases de negocio, uno por línea: club, bar, tienda...")),
    c("precio", tr("Lo que cuesta"), "entero", minimo=0, maximo=10000000, defecto=500), c("dias", tr("Días que se tarda en prepararlo"), "entero", minimo=1, maximo=60, defecto=1),
    c("demanda_pct", tr("Gente de más esa noche, por ciento"), "entero", minimo=0, maximo=2000, defecto=100),
    c("espera_dias", tr("Días hasta poder organizar otro en el mismo negocio"), "entero", minimo=0, maximo=365, defecto=7),
    c("nota", tr("Estrellas que sube la nota si sale bien"), "decimal", tr("Si sale mal, baja la mitad."), minimo=0, maximo=5, defecto=0.3),
    c("prestigio", tr("Prestigio si sale bien"), "decimal", minimo=0, maximo=100, defecto=0), c("sonido", tr("Sonido al empezar"), ayuda=_SON_EVENTO)]}
ESQUEMAS["prenda_hijo"] = {"titulo": tr("Prenda para los hijos"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
    c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre, con su artículo"), req=True, ayuda=tr("Como se dice: un anorak, unas botas de agua.")),
    c("etapas", tr("Edades a las que vale"), "textos", tr("Una por línea: bebe, nino, adolescente.")),
    c("tipo", tr("Qué es"), "opcion", ops=[("ropa", tr("ropa")), ("calzado", tr("calzado"))], req=True),
    c("estilo", tr("Estilo"), "texto", tr("Uno de los estilos de la ropa: calle, deporte, elegante, trabajo, fiesta, playa, abrigo o tactica. Ropa y calzado del mismo estilo van conjuntados.")),
    c("precio", tr("Precio"), "entero", minimo=0, maximo=100000, defecto=20)]}
_SON = tr("Un sonido del juego, por su nombre. Vacío: ninguno.")
ESQUEMAS["servicio_negocio_mas"] = {"titulo": tr("Servicio de un negocio nuevo"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
    c("id", tr("Identificador"), req=True), c("nombre", tr("Cómo se dice en el menú"), req=True), c("texto", tr("Lo que se dice al hacerlo")),
    c("precio", tr("Precio para un cliente"), "entero", tr("Si el negocio es tuyo, gratis."), minimo=0, maximo=1000000, defecto=0),
    c("solo_dueno", tr("Solo para el dueño"), "si_no", defecto=False), c("horas", tr("Horas que pasan"), "decimal", minimo=0, maximo=24, defecto=0),
    c("animo", tr("Ánimo que da"), "decimal", minimo=-100, maximo=100, defecto=0), c("hambre", tr("Hambre que quita"), "decimal", minimo=0, maximo=100, defecto=0),
    c("prestigio", tr("Prestigio que da"), "decimal", minimo=-100, maximo=100, defecto=0),
    c("quita_busqueda", tr("Quita la búsqueda de la policía"), "si_no", defecto=False), c("quita_antecedente", tr("Quita el antecedente más leve"), "si_no", defecto=False),
    c("soplo_pct", tr("Probabilidad de un soplo de bolsa"), "decimal", _PCT, minimo=0, maximo=100, defecto=0),
    c("crea", tr("Te da un vehículo de trabajo"), "texto", tr("El modelo: taxi, grua, heladero... Vacío: ninguno.")),
    c("lava", tr("Lava el vehículo que llevas"), "si_no", tr("O el tuyo que tengas al lado. Sin ninguno, no se cobra."), defecto=False),
    c("menu", tr("Abre el menú de otro sitio"), "opcion", ops=[("", tr("ninguno")), ("desguace", tr("el desguace"))], defecto=""),
    c("sonido", tr("Sonido"), "texto", _SON)]}
ESQUEMAS["programa_negocio_mas"] = {"titulo": tr("Forma de llevar un negocio nuevo"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
    c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True), c("desc", tr("Qué supone")),
    c("ingreso_pct", tr("Lo que da de más o de menos"), "decimal", _PCT, minimo=-100, maximo=500, defecto=0),
    c("prestigio_dia", tr("Prestigio de cada día"), "decimal", minimo=-10, maximo=10, defecto=0), c("fama_dia", tr("Fama en la calle de cada día"), "decimal", minimo=-10, maximo=10, defecto=0),
    c("riesgo_pct", tr("Probabilidad de multa cada noche"), "decimal", _PCT, minimo=0, maximo=100, defecto=0), c("multa", tr("Multa"), "entero", minimo=0, maximo=10000000, defecto=0)]}
ESQUEMAS["suceso_negocio_mas"] = {"titulo": tr("Suceso de un negocio nuevo"), "resumen": lambda d: d.get("texto", "?")[:60], "campos": [
    c("texto", tr("Lo que pasa"), req=True), c("ingreso", tr("Euros de más o de menos"), "entero", minimo=-10000000, maximo=10000000, defecto=0),
    c("prestigio", tr("Prestigio"), "decimal", minimo=-100, maximo=100, defecto=0)]}
_SENALES = [("fiesta", tr("Hay fiesta en la ciudad")), ("lluvia", tr("Llueve")), ("tormenta", tr("Hay temporal")),
            ("combustible", tr("El combustible está caro: cortes de carretera o huelga de transportes")), ("redada", tr("Mano dura: más patrullas por orden del ayuntamiento")),
            ("turistas", tr("Hay turistas: un crucero o el verano")), ("rebajas", tr("Día de rebajas en las armerías")), ("escasez", tr("No llega género"))]
ESQUEMAS["evento_mercado"] = {"titulo": tr("Suceso que mueve el mercado"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
    c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True, ayuda=tr("Lo que se dice en el mercado: Fiestas en la ciudad, Temporal.")),
    c("senal", tr("Cuándo pasa"), "opcion", tr("Lo que tiene que estar pasando en el mundo; en un servidor lo dice el servidor."), ops=_SENALES, req=True, defecto="fiesta"),
    c("casa", tr("Lo que cambian las casas, por ciento"), "entero", tr("Negativo: bajan."), minimo=-80, maximo=300, defecto=0),
    c("negocio", tr("Lo que cambian los negocios, por ciento"), "entero", tr("Negativo: bajan."), minimo=-80, maximo=300, defecto=0),
    c("arma", tr("Lo que cambian las armas, por ciento"), "entero", tr("Negativo: bajan."), minimo=-80, maximo=300, defecto=0),
    c("vehiculo", tr("Lo que cambian los vehículos, por ciento"), "entero", tr("Negativo: bajan."), minimo=-80, maximo=300, defecto=0),
    c("distritos", tr("Solo en estos distritos"), "textos", tr("Un identificador de barrio por línea (playa, sl_marina). Vacío: en todas partes."))]}
ESQUEMAS["distrito_mercado"] = {"titulo": tr("Lo que vale un distrito"), "resumen": lambda d: "{i}: {p}".format(i=d.get("id", "?"), p=d.get("pct", 100)), "campos": [
    c("id", tr("Identificador del barrio"), req=True, ayuda=tr("El del barrio en el mapa: centro, colina, sl_marina.")),
    c("pct", tr("Precios allí, por ciento de lo normal"), "entero", tr("100: lo normal. 135: un 35 por ciento más caro."), minimo=10, maximo=1000, defecto=100)]}
ESQUEMAS["venta_lugar"] = {"titulo": tr("Lo que le hace falta a un lugar de compra"), "resumen": lambda d: d.get("id", "?"), "campos": [
    c("id", tr("Tipo de lugar"), req=True, ayuda=tr("El tipo de los lugares que se compran: casa, negocio, taller_armas, exportacion o contrabando. "
                                                     "Un tipo que no esté en esta lista no se vende.")),
    c("precio", tr("Hace falta un precio mayor que cero"), "si_no", tr("Sin precio, o con cero o menos, el lugar no se vende: su menú dice que no está en venta y por qué, "
                                                                        "y al cargar el mod se avisa con la localidad y el lugar. Nunca se vende gratis."), defecto=True),
    c("ingresos", tr("Hace falta lo que da al día, mayor que cero"), "si_no", tr("Para los negocios: sin lo que dan cada medianoche, no se venden."), defecto=False),
    c("cero_no_se_vende", tr("Un precio cero escrito a propósito quiere decir que no se vende"), "si_no",
      tr("Sin aviso: es lo que se hace con la casa del principio, que ya es tuya. Sin precio escrito, en cambio, sí se avisa."), defecto=False)]}
ESQUEMAS["moneda"] = {"titulo": tr("La moneda"), "resumen": lambda d: "{n}, {p}".format(n=d.get("nombre", "?"), p=d.get("plural", "?")), "campos": [
    c("id", tr("Identificador"), req=True, defecto="moneda", ayuda=tr("Déjalo en moneda: la de un mod, con el mismo identificador y lo que diga en Dónde vale, "
                                                                       "sustituye a la del juego solo allí.")),
    c("nombre", tr("Cómo se dice una"), req=True, ayuda=tr("En singular y en minúscula: euro, doblón, dólar.")),
    c("plural", tr("Y varias"), ayuda=tr("En plural: euros, doblones, dólares. Vacío: lo mismo que una.")),
    c("simbolo", tr("Símbolo"), ayuda=tr("El que se pone en las cantidades escritas con símbolo: €, $. Vacío: ninguno; donde una frase traía el símbolo, se dice el nombre.")),
    c("decimales", tr("Decimales que se dicen"), "entero", tr("El dinero del juego va en unidades enteras: con 2, 15 se dice 15,00. 0: sin decimales, como el euro de serie."),
      minimo=0, maximo=3, defecto=0),
    c("separador_decimal", tr("Separador de los decimales"), ayuda=tr("Vacío: la coma.")),
    c("separador_miles", tr("Separador de los miles"), ayuda=tr("Un punto, un espacio... Vacío: ninguno, como siempre: 1500.")),
    c("formato", tr("Cómo se dice una cantidad"), ayuda=tr("Con {n}, la cifra; {nombre}, el nombre (una o varias, según la cifra), y {simbolo}, el símbolo: "
                                                             "{simbolo}{n} dice $15. Vacío: la cifra y el nombre, 15 doblones."))]}
ESQUEMAS["tipo_negocio_mas"] = {"titulo": tr("Clase de negocio nuevo"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
    c("id", tr("Identificador"), req=True, ayuda=tr("Lo que pone en «especial» el lugar del mapa que es de esta clase.")), c("nombre", tr("Nombre de la clase"), req=True),
    c("desc", tr("Qué es")), c("ilegal", tr("Del lado oscuro"), "si_no", defecto=False),
    c("blanqueo", tr("Veces que lava más como tapadera"), "decimal", minimo=0, maximo=20, defecto=1),
    c("verano", tr("Lo que da de más en verano"), "decimal", _PCT, minimo=0, maximo=500, defecto=0),
    c("anuncia", tr("Desde aquí anuncias tus otros negocios"), "si_no", tr("Como la emisora: campañas que suben lo que dan y su nombre. Los números, con los de los negocios nuevos."), defecto=False),
    c("flota_unidad", tr("Flota: cómo se llama una unidad"), "texto", tr("Un taxi, una grúa... Vacío: sin flota."), grupo=tr("Flota")),
    c("flota_unidades", tr("Flota: y varias"), "texto", grupo=tr("Flota")), c("flota_precio", tr("Flota: precio de cada una"), "entero", minimo=0, maximo=10000000, defecto=0, grupo=tr("Flota")),
    c("flota_rinde", tr("Flota: lo que suma cada una al día"), "entero", minimo=0, maximo=1000000, defecto=0, grupo=tr("Flota")),
    c("flota_max", tr("Flota: cuántas caben"), "entero", minimo=0, maximo=1000, defecto=0, grupo=tr("Flota")), c("flota_sonido", tr("Flota: sonido al comprar"), "texto", _SON, grupo=tr("Flota")),
    c("produccion_nombre", tr("Producción: qué se hace de noche"), "texto", tr("Vacío: nada ilegal."), grupo=tr("Producción")),
    c("produccion_por_noche", tr("Producción: euros en negro cada noche"), "entero", minimo=0, maximo=10000000, defecto=0, grupo=tr("Producción")),
    c("produccion_riesgo_pct", tr("Producción: probabilidad de redada cada noche"), "decimal", _PCT, minimo=0, maximo=100, defecto=0, grupo=tr("Producción")),
    c("produccion_multa", tr("Producción: multa de la redada"), "entero", minimo=0, maximo=10000000, defecto=0, grupo=tr("Producción")),
    c("produccion_sonido", tr("Producción: sonido"), "texto", _SON, grupo=tr("Producción")),
    c("produccion_coste_noche", tr("Producción: lo que cuesta cada noche"), "entero", tr("Sueldos, luz, alquiler: se resta de lo que da cada noche, y si cuesta más de lo que da, "
                                                                                       "se pierde dinero. 0: no cuesta nada, como los de serie."), minimo=0, maximo=10000000, defecto=0, grupo=tr("Producción")),
    c("produccion_material", tr("Producción: el material que gasta"), "texto", tr("Cómo se dice: papel y tinta, piezas. Se compra en el menú del negocio, al por mayor."), grupo=tr("Producción")),
    c("produccion_material_noche", tr("Producción: unidades de material cada noche"), "entero", tr("Sin ellas en el almacén, esa noche no se produce. 0: no gasta material."),
      minimo=0, maximo=100000, defecto=0, grupo=tr("Producción")),
    c("produccion_material_precio", tr("Producción: precio de cada unidad de material"), "entero", tr("Lo que cuesta al por mayor: lo que deja cada noche es lo que da menos el material y los gastos."),
      minimo=0, maximo=1000000, defecto=0, grupo=tr("Producción")),
    c("produccion_material_tope", tr("Producción: unidades que caben en el almacén"), "entero", tr("0: las de diez noches."), minimo=0, maximo=1000000, defecto=0, grupo=tr("Producción")),
    c("juegos", tr("Juegos del sitio"), "textos", tr("Uno por línea: tragaperras, ruleta, blackjack o poquer.")),
    c("servicios", tr("Servicios"), "lista", tr("Lo que se compra como cliente, o lo que hace el dueño."), sub="servicio_negocio_mas"),
    c("programas", tr("Formas de llevarlo"), "lista", tr("La primera es la de serie."), sub="programa_negocio_mas"),
    c("sucesos", tr("Sucesos"), "lista", tr("Uno de ellos, alguna noche."), sub="suceso_negocio_mas")]}
ESQUEMAS["simbolo_tragaperras"] = {"titulo": tr("Símbolo o casilla de una tragaperras"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
    c("id", tr("Identificador"), req=True), c("nombre", tr("Cómo se dice"), req=True),
    c("peso", tr("Lo a menudo que sale"), "decimal", tr("En relación con los demás."), minimo=0, maximo=1000, defecto=10),
    c("paga", tr("Veces la apuesta que paga"), "decimal", minimo=0, maximo=100000, defecto=0),
    c("dispersa", tr("Estrella: da giros gratis en cualquier sitio"), "si_no", defecto=False), c("bote", tr("Corona: tres se llevan el bote"), "si_no", defecto=False),
    c("avanza", tr("Hace avanzar la historia"), "si_no", tr("Solo en las máquinas con historia: cada uno que sale cuenta para el capítulo, y no paga."), defecto=False)]}
ESQUEMAS["capitulo_tragaperras"] = {"titulo": tr("Capítulo de una tragaperras con historia"), "resumen": lambda d: d.get("titulo", "?"), "campos": [
    c("titulo", tr("Título"), req=True), c("texto", tr("Lo que se narra al completarlo"), "largo", req=True),
    c("bonus", tr("Su premio"), "opcion", ops=[("cofres", tr("elegir uno con premio escondido")), ("giros", tr("giros gratis con multiplicador"))], defecto="cofres"),
    c("premios", tr("Premios escondidos, en veces la apuesta"), "textos", tr("Con elegir: uno por línea, uno por cada cosa que se elige.")),
    c("giros", tr("Giros gratis"), "entero", minimo=1, maximo=100, defecto=5), c("multiplica", tr("Lo que multiplican los giros gratis"), "entero", minimo=1, maximo=20, defecto=2)]}
ESQUEMAS["maquina_tragaperras"] = {"titulo": tr("Tragaperras"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
    c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True), c("desc", tr("Cómo se juega"), req=True),
    c("modo", tr("Forma de jugar"), "opcion", ops=[("clasica", tr("clásica")), ("retener", tr("retener rodillos")), ("lineas", tr("cinco rodillos por líneas")),
                                                   ("rueda", tr("rueda de la fortuna")), ("escalera", tr("escalera: doblar a alto o bajo")), ("bote", tr("con bote")),
                                                   ("historia", tr("con historia por capítulos"))], req=True),
    c("apuestas", tr("Apuestas"), "textos", tr("Una por línea, en euros.")), c("lineas", tr("Líneas que se pueden jugar"), "textos", tr("Solo en la de cinco rodillos. Una por línea: 1, 5, 10.")),
    c("dobles", tr("Veces la apuesta que paga una pareja"), "decimal", minimo=0, maximo=1000, defecto=2),
    c("sitios", tr("Dónde está"), "textos", tr("Uno por línea: una clase de sitio (bar, taberna, casino, recreativo, feria) o el identificador de un lugar.")),
    c("simbolos", tr("Símbolos o casillas"), "lista", sub="simbolo_tragaperras", req=True),
    c("pista", tr("Con historia: cómo se dicen los símbolos que la hacen avanzar"), ayuda=tr("En plural: «trozos de mapa», «pistas»...")),
    c("pasos", tr("Con historia: cuántos hacen falta para cada capítulo"), "entero", minimo=1, maximo=50, defecto=4),
    c("prologo", tr("Con historia: lo que se cuenta la primera vez"), "largo"),
    c("capitulos", tr("Con historia: los capítulos"), "lista", tr("En orden. Tras el último, el final y la historia vuelve a empezar."), sub="capitulo_tragaperras"),
    c("cofres", tr("Con historia: entre qué se elige"), "textos", tr("Uno por línea: «el cofre de la izquierda»...")),
    c("final", tr("Con historia: el final"), "largo"),
    c("premio_final", tr("Con historia: premio del final, en veces la apuesta"), "entero", minimo=0, maximo=100000, defecto=50)]}
ESQUEMAS["apertura"] = {"titulo": tr("Lo que abre una localidad"), "resumen": lambda d: d.get("mapa", "?"), "campos": [
    c("id", tr("Identificador"), req=True), c("mapa", tr("La localidad"), "ref", ref="mapa", req=True),
    c("requiere", tr("Lo que hace falta"), "opcion", ops=[("barco", tr("tener un barco")), ("misiones", tr("misiones completadas")), ("dinero", tr("dinero ahorrado"))], req=True),
    c("n", tr("Cuántas misiones o cuánto dinero"), "entero", minimo=0, maximo=100000000, defecto=1), c("texto", tr("Cómo se dice lo que falta"), ayuda=tr("Hueco: {n}."))]}
SECCIONES = [("joyas_puestas", _TITULOS["joyas_puestas"], "ajuste_joyas_puestas"),
             ("arsenal_banda", _TITULOS["arsenal_banda"], "ajuste_arsenal_banda"),
             ("taller_modelos", _TITULOS["taller_modelos"], "ajuste_taller_modelos"),
             ("modelos_taller", tr("El taller de armas: los modelos"), "modelo_taller"),
             ("mejoras_taller", tr("El taller de armas: las mejoras"), "mejora_taller"),
             ("ascensos_banda", _TITULOS["ascensos_banda"], "ajuste_ascensos_banda"),
             ("intereses_banco", _TITULOS["intereses_banco"], "ajuste_intereses_banco"),
             ("plazos_fijos", _TITULOS["plazos_fijos"], "ajuste_plazos_fijos"),
             ("riesgo_banco", _TITULOS["riesgo_banco"], "ajuste_riesgo_banco"),
             ("semaforos", _TITULOS["semaforos"], "ajuste_semaforos"),
             ("bolsas_compra", _TITULOS["bolsas_compra"], "ajuste_bolsas_compra"),
             ("avisos_juego", _TITULOS["avisos_juego"], "ajuste_avisos_juego"),
             ("retos_semana", tr("Los retos de la semana"), "reto_semana"),
             ("apagones", _TITULOS["apagones"], "ajuste_apagones"),
             ("sedes_mapa", _TITULOS["sedes_mapa"], "ajuste_sedes_mapa"),
             ("seguridad_privada", _TITULOS["seguridad_privada"], "ajuste_seguridad_privada"),
             ("niveles_seguridad", tr("La seguridad contratada: los escalones"), "nivel_seguridad"),
             ("habilidades_mas", _TITULOS["habilidades_mas"], "ajuste_habilidades_mas"), ("talentos", tr("Los talentos de las habilidades"), "talento"),
             ("mascotas_mas", _TITULOS["mascotas_mas"], "ajuste_mascotas_mas"), ("juegos_gato", tr("Los juegos con el gato"), "juego_gato"),
             ("trucos_gato", tr("Los trucos del gato"), "truco_gato"), ("desgaste", _TITULOS["desgaste"], "ajuste_desgaste"),
             ("mercado_vivo", _TITULOS["mercado_vivo"], "ajuste_mercado_vivo"), ("negocios_vida", _TITULOS["negocios_vida"], "ajuste_negocios_vida"),
             ("especialidades_negocio", tr("Las especialidades de los negocios"), "especialidad_negocio"),
             ("mundo_abierto", _TITULOS["mundo_abierto"], "ajuste_mundo_abierto"), ("aperturas", tr("Lo que abre cada localidad"), "apertura"),
             ("novatos", _TITULOS["novatos"], "ajuste_novatos"), ("banda_heridos", _TITULOS["banda_heridos"], "ajuste_banda_heridos"),
             ("ninera", _TITULOS["ninera"], "ajuste_ninera"), ("instituto", _TITULOS["instituto"], "ajuste_instituto"),
             ("casa_hijos", _TITULOS["casa_hijos"], "ajuste_casa_hijos"),
             ("aficiones_material", tr("Lo que pide cada afición"), "material_aficion"), ("ropa_hijos", _TITULOS["ropa_hijos"], "ajuste_ropa_hijos"),
             ("prendas_hijos", tr("La ropa de tus hijos: las prendas"), "prenda_hijo"),
             ("clientela", _TITULOS["clientela"], "ajuste_clientela"),
             ("afluencia", _TITULOS["afluencia"], "ajuste_afluencia"),
             ("tratos_hampa", _TITULOS["tratos_hampa"], "ajuste_tratos_hampa"),
             ("coaliciones_bandas", _TITULOS["coaliciones_bandas"], "ajuste_coaliciones_bandas"),
             ("asociacion_bandas", _TITULOS["asociacion_bandas"], "ajuste_asociacion_bandas"),
             ("afluencia_negocios", tr("Cuánta gente entra en tus negocios: cada clase"), "tipo_afluencia"),
             ("eventos_negocio", tr("Los eventos que se organizan en tus negocios"), "evento_negocio"),
             ("llamar_encargado", _TITULOS["llamar_encargado"], "ajuste_llamar_encargado"),
             ("mercado_precios", _TITULOS["mercado_precios"], "ajuste_mercado_precios"),
             ("eventos_mercado", tr("El mercado: los sucesos que mueven los precios"), "evento_mercado"),
             ("distritos_mercado", tr("El mercado: lo que vale cada distrito"), "distrito_mercado"),
             ("negocios_mas", _TITULOS["negocios_mas"], "ajuste_negocios_mas"), ("tipos_negocio_mas", tr("Los negocios nuevos: cada clase"), "tipo_negocio_mas"),
             ("moneda", tr("La moneda: cómo se dice el dinero en cada localidad o época"), "moneda"),
             ("venta_lugares", tr("Lo que les hace falta a las casas y los negocios para venderse"), "venta_lugar"),
             ("banda_negocios", _TITULOS["banda_negocios"], "ajuste_banda_negocios"),
             ("banda_viva", _TITULOS["banda_viva"], "ajuste_banda_viva"), ("banda_tareas", _TITULOS["banda_tareas"], "ajuste_banda_tareas"),
             ("banda_romance", _TITULOS["banda_romance"], "ajuste_banda_romance"), ("banda_chofer", _TITULOS["banda_chofer"], "ajuste_banda_chofer"),
             ("salud_vida", _TITULOS["salud_vida"], "ajuste_salud_vida"), ("movil_vivo", _TITULOS["movil_vivo"], "ajuste_movil_vivo"),
             ("fiestas_mas", _TITULOS["fiestas_mas"], "ajuste_fiestas_mas"), ("carnes", _TITULOS["carnes"], "ajuste_carnes"),
             ("oficios_jugados_aj", _TITULOS["oficios_jugados_aj"], "ajuste_oficios_jugados_aj"), ("oficios_jugados", tr("Los oficios que se juegan: cada oficio"), "oficio_jugado"),
             ("deportes", _TITULOS["deportes"], "ajuste_deportes"),
             ("metas_aj", _TITULOS["metas_aj"], "ajuste_metas_aj"), ("metas_vida", tr("Las metas de vida"), "meta_vida"), ("alquileres", _TITULOS["alquileres"], "ajuste_alquileres"),
             ("familia_prota_aj", _TITULOS["familia_prota_aj"], "ajuste_familia_prota_aj"), ("familia_protagonista", tr("Tu familia: cada miembro"), "miembro_familia"),
             ("reglas", tr("Reglas del mundo: cuándo, si, qué pasa"), "regla"),
             ("robo_casas", _TITULOS["robo_casas"], "ajuste_robo_casas"), ("bajos_fondos", _TITULOS["bajos_fondos"], "ajuste_bajos_fondos"), ("heridas", _TITULOS["heridas"], "ajuste_heridas"), ("combate_mas", _TITULOS["combate_mas"], "ajuste_combate_mas"), ("vehiculos_mas", _TITULOS["vehiculos_mas"], "ajuste_vehiculos_mas"), ("negocios_vivos", _TITULOS["negocios_vivos"], "ajuste_negocios_vivos"), ("pesca_mas", _TITULOS["pesca_mas"], "ajuste_pesca_mas"), ("ciudad_mas", _TITULOS["ciudad_mas"], "ajuste_ciudad_mas"), ("vida_mas", _TITULOS["vida_mas"], "ajuste_vida_mas"), ("mundo_vida", _TITULOS["mundo_vida"], "ajuste_mundo_vida"), ("sonido_mas", _TITULOS["sonido_mas"], "ajuste_sonido_mas"), ("historia_mas", _TITULOS["historia_mas"], "ajuste_historia_mas"), ("adultos_ciudad", _TITULOS["adultos_ciudad"], "ajuste_adultos_ciudad"), ("cruces", _TITULOS["cruces"], "ajuste_cruces"), ("perfiles_casa", tr("Robar en casas: quién vive en cada una"), "perfil_casa"), ("enfermedades", tr("Las enfermedades"), "enfermedad"),
             ("tragaperras", _TITULOS["tragaperras"], "ajuste_tragaperras"), ("maquinas_tragaperras", tr("Las tragaperras: cada máquina"), "maquina_tragaperras"),
             ("calle_ausencia", _TITULOS["calle_ausencia"], "ajuste_calle_ausencia"),
             ("rodeos", _TITULOS["rodeos"], "ajuste_rodeos")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "escenas_esquiva"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
