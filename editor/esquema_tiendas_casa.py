"""Esquema del editor para las tiendas y la casa (tiendas_casa.json): la cesta de las tiendas de ropa (cesta_ropa.py), el
calzado que se gasta (ropa_usada.py), cocinar por pasos (cocina_pasos.py), limpiar la casa (casa_limpia.py), su patio (patio_casa.py), vender lo que da (venta_patio.py), su establo (establo_casa.py y establo_obra.py), los sitios que
no te dejan entrar con mala pinta (puerta_sucio.py) y la comida por la ventanilla del coche (ventanilla_comida.py)."""
from juego.i18n import tr
from juego import casa_limpia, cesta_ropa, cocina_pasos, establo_casa, establo_obra, patio_casa, puerta_sucio, ropa_usada, venta_patio, ventanilla_comida


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_PCT = tr("De 0 a 100.")
_SEG = tr("En segundos de verdad. El tiempo de más de Accesibilidad los estira.")
_UNA = tr("Con cero, no pasa.")
# por sección: {clave: (etiqueta, ayuda, mínimo, máximo)}
_NUM = {
    "calzado_gasto": {
        "por_km": (tr("Desgaste del calzado por kilómetro andado"), _PCT + " " + tr("Con la ropa en suave, la mitad."), 0, 100),
        "por_dia": (tr("Desgaste del calzado por día"), _PCT, 0, 100),
        "lluvia": (tr("Por cuánto se multiplica al andar con lluvia"), "", 0.1, 20),
        "inservible": (tr("Desde qué desgaste queda inservible"), tr("La ropa y el calzado, solo con Ropa sucia y olor en realista."), 1, 100),
        "roto_andar": (tr("Lo rápido que andas con el calzado inservible"), tr("1 es lo normal; 0,9, una décima parte más despacio."), 0.1, 1),
    },
    "cocina_pasos": {
        "cortes": (tr("Cuántas veces hay que cortar"), "", 1, 50),
        "segundos_cortar": (tr("Tiempo para cortar, con los pasos completos"), _SEG, 1, 120),
        "pizcas_max": (tr("Pizcas de sal que puede pedir una receta, como mucho"), "", 1, 20),
        "fuego_freir": (tr("El fuego que pide lo de sartén"), tr("1 bajo, 2 medio, 3 fuerte."), 1, 3),
        "fuego_hervir": (tr("El fuego que pide lo de olla"), tr("1 bajo, 2 medio, 3 fuerte."), 1, 3),
        "segundos_fuego": (tr("Tiempo para elegir el fuego"), _SEG, 1, 120),
        "segundos_sazonar": (tr("Tiempo para echar la sal"), _SEG, 1, 120),
        "punto_minimo": (tr("Lo que tarda en estar en su punto, como poco"), tr("En segundos de verdad."), 1, 120),
        "punto_maximo": (tr("Lo que tarda en estar en su punto, como mucho"), tr("En segundos de verdad."), 1, 120),
        "margen_punto": (tr("Margen para sacarlo perfecto tras el aviso"), _SEG, 0.2, 60),
        "se_quema": (tr("Cuánto tarda en quemarse tras el aviso"), _SEG, 0.2, 120),
    },
    "venta_patio": {
        "tienda_pct": (tr("Lo que paga una tienda"), tr("Por ciento de lo que cuesta comprarlo."), 0, 100),
        "mercado_pct": (tr("Lo que paga un mercado"), tr("Por ciento de lo que cuesta comprarlo."), 0, 100),
        "confianza_pct": (tr("Lo que pagan de más con toda la confianza"), _PCT, 0, 100),
        "tope_dia": (tr("Unidades que te compra cada sitio al día"), "", 1, 1000),
        "vender_horas": (tr("Horas que lleva vender"), "", 0, 24),
        "pollito_precio": (tr("Lo que pagan por un pollito"), tr("En euros."), 0, 1000000),
        "gallina_precio": (tr("Lo que pagan por una gallina"), tr("En euros. Nunca más de lo que cuesta comprarla."), 0, 1000000),
        "caja_max": (tr("Aves que caben en la caja"), "", 1, 1000),
        "confianza_venta": (tr("Confianza que da cada venta"), "", 0, 100),
        "confianza_encargo": (tr("Confianza que da un encargo entregado"), "", 0, 100),
        "confianza_falla": (tr("Confianza que quita un encargo fallado"), "", 0, 100),
        "charla_desde": (tr("Confianza desde la que te dan conversación"), "", 0, 100),
        "encargo_dias": (tr("Días para llevar un encargo"), "", 1, 365),
        "encargo_cada": (tr("Días entre un encargo y el siguiente"), "", 0, 365),
        "pollitos_min": (tr("Pollitos de un encargo, como poco"), "", 1, 1000),
        "pollitos_max": (tr("Pollitos de un encargo, como mucho"), "", 1, 1000),
        "pollitos_pago": (tr("Lo que pagan por cada pollito de un encargo"), tr("En euros."), 0, 1000000),
        "verdura_min": (tr("Fruta y verdura de un encargo, como poco"), tr("En unidades."), 1, 1000),
        "verdura_max": (tr("Fruta y verdura de un encargo, como mucho"), tr("En unidades."), 1, 1000),
        "verdura_pago": (tr("Lo que pagan por cada unidad de un encargo"), tr("En euros."), 0, 1000000),
        "encargo_extra": (tr("Lo que pagan además por cualquier encargo"), tr("En euros."), 0, 1000000),
    },
    "patio_casa": {
        "precio": (tr("Preparar el patio"), tr("En euros."), 0, 1000000),
        "bancales": (tr("Bancales que trae al prepararlo"), "", 1, 20),
        "bancales_max": (tr("Bancales que caben, como mucho"), "", 1, 20),
        "bancal_precio": (tr("Hacer un bancal más"), tr("En euros."), 0, 1000000),
        "cosecha_pct": (tr("Lo que da un bancal del patio, por ciento de uno de la granja"), _PCT, 0, 100),
        "sembrar_horas": (tr("Horas que lleva plantar"), "", 0, 24),
        "cuidar_horas": (tr("Horas que lleva regar y escardar"), "", 0, 24),
        "coger_horas": (tr("Horas que lleva coger un bancal"), "", 0, 24),
        "agua_dia": (tr("Agua que pierde la tierra cada día"), _PCT, 0.1, 100),
        "agua_verano": (tr("Agua que pierde en verano"), _PCT, 0.1, 100),
        "lluvia": (tr("Agua que suma un día de lluvia"), _PCT, 0, 100),
        "hierba_dia": (tr("Malas hierbas que crecen cada día"), _PCT, 0, 100),
        "dano_seca": (tr("Salud que pierde con la tierra seca"), _PCT, 0, 100),
        "dano_hierba": (tr("Salud que pierde con muchas hierbas"), _PCT, 0, 100),
        "dano_fuera": (tr("Salud que pierde fuera de su estación"), _PCT, 0, 100),
        "mejora": (tr("Salud que gana un día bueno"), _PCT, 0, 100),
        "pasada_dias": (tr("Días que aguanta sin coger"), "", 1, 60),
        "dano_pasada": (tr("Salud que pierde cada día pasado de fecha"), _PCT, 0, 100),
        "gallinero_precio": (tr("Montar el gallinero"), tr("En euros."), 0, 1000000),
        "gallina_precio": (tr("Comprar una gallina"), tr("En euros."), 0, 100000),
        "gallinas_max": (tr("Aves que caben en el gallinero recién montado"), tr("Cuentan las gallinas, los gallos y los pollitos."), 1, 100),
        "aves_max_1": (tr("Aves que caben al ampliarlo una vez"), "", 1, 100),
        "aves_max_2": (tr("Aves que caben al ampliarlo dos veces"), "", 1, 100),
        "ampliar_precio_1": (tr("La primera ampliación del gallinero"), tr("En euros."), 0, 1000000),
        "ampliar_precio_2": (tr("La segunda ampliación del gallinero"), tr("En euros."), 0, 1000000),
        "gallo_precio": (tr("Comprar un gallo"), tr("En euros."), 0, 100000),
        "clueca_pct": (tr("Probabilidad de que una gallina se ponga clueca cada día"), tr("Con un gallo, grano y sitio, en primavera y en verano. De 0 a 100."), 0, 100),
        "incubar_dias": (tr("Días que tarda en empollar"), "", 1, 60),
        "pollitos_min": (tr("Pollitos que nacen, como poco"), "", 1, 20),
        "pollitos_max": (tr("Pollitos que nacen, como mucho"), "", 1, 20),
        "crecer_dias": (tr("Días que tarda un pollito en crecer"), "", 1, 200),
        "gallo_pct": (tr("Probabilidad de que un pollito salga gallo"), _PCT, 0, 100),
        "canto_hora": (tr("A qué hora canta el gallo"), tr("De 0 a 23."), 0, 23),
        "canto_metros": (tr("A cuántos metros de la casa se oye el gallo"), "", 1, 2000),
        "queja_pct": (tr("Probabilidad de que se queje un vecino cada día"), _PCT, 0, 100),
        "queja_animo": (tr("Ánimo que quita la queja"), _UNA, 0, 100),
        "huevos_dia": (tr("Huevos que pone cada gallina al día"), "", 1, 10),
        "huevos_max": (tr("Huevos que caben en el nido"), "", 1, 1000),
        "huevos_unidad": (tr("Huevos de cada unidad de la despensa"), "", 1, 24),
        "saco_precio": (tr("Un saco de grano"), tr("En euros."), 0, 100000),
        "saco_raciones": (tr("Raciones que trae un saco"), "", 1, 1000),
        "flores_precio": (tr("Plantar flores"), tr("En euros."), 0, 100000),
        "descanso_horas": (tr("Horas que lleva sentarse un rato"), "", 0, 24),
        "animo_patio": (tr("Ánimo que da sentarse"), "", 0, 100),
        "animo_flores": (tr("Ánimo de más con flores"), "", 0, 100),
        "desmontar_pct": (tr("Lo que te dan al desmontarlo, por ciento de lo que costó"), _PCT, 0, 100),
    },
    "establo_obra": {
        "manos_precio": (tr("Los materiales, si lo haces tú"), tr("En euros."), 0, 1000000),
        "manos_jornadas": (tr("Jornadas que lleva hacerlo tú"), tr("Una al día."), 1, 100),
        "manos_horas": (tr("Horas de cada jornada"), "", 0, 24),
        "sencillo_precio": (tr("Cuadrilla, establo sencillo: lo que cobra"), tr("En euros."), 0, 1000000),
        "sencillo_dias": (tr("Cuadrilla, establo sencillo: días de obra"), "", 1, 365),
        "sencillo_descuido": (tr("Establo sencillo: lo que se resienten las vacas un mal día"), tr("Por ciento de lo normal."), 0, 100),
        "bueno_precio": (tr("Cuadrilla, establo bueno: lo que cobra"), tr("En euros."), 0, 1000000),
        "bueno_dias": (tr("Cuadrilla, establo bueno: días de obra"), "", 1, 365),
        "bueno_descuido": (tr("Establo bueno: lo que se resienten las vacas un mal día"), tr("Por ciento de lo normal."), 0, 100),
        "mejor_precio": (tr("Cuadrilla, establo el mejor: lo que cobra"), tr("En euros."), 0, 1000000),
        "mejor_dias": (tr("Cuadrilla, establo el mejor: días de obra"), "", 1, 365),
        "mejor_descuido": (tr("Establo el mejor: lo que se resienten las vacas un mal día"), tr("Por ciento de lo normal."), 0, 100),
        "dejar_pct": (tr("Lo que te dan al dejar la obra, por ciento de lo pagado"), _PCT, 0, 100),
        "bebedero_precio": (tr("Poner el bebedero"), tr("En euros."), 0, 1000000),
        "bebedero_mejora": (tr("Cuidado de más que ganan las vacas un día bueno, con bebedero"), _PCT, 0, 100),
        "ordenadora_precio": (tr("Poner la ordeñadora"), tr("En euros."), 0, 1000000),
        "ordenadora_horas": (tr("Horas que lleva ordeñar con ordeñadora"), "", 0, 24),
        "ordenadora_leche": (tr("Litros de más por vaca al día, con ordeñadora"), "", 0, 100),
        "ventanas_precio": (tr("Abrir las ventanas"), tr("En euros."), 0, 1000000),
        "ventanas_descuido": (tr("Cuidado que dejan de perder las vacas un mal día, con ventanas"), _PCT, 0, 100),
        "pasto_precio": (tr("Sembrar el pasto"), tr("En euros."), 0, 1000000),
        "pasto_bocas": (tr("Animales que comen del pasto cada día"), "", 0, 20),
    },
    "establo_casa": {
        "precio": (tr("Construir el establo"), tr("En euros."), 0, 1000000),
        "precio_cuadra": (tr("Arreglar la cuadra de una casa que ya la tiene"), tr("En euros."), 0, 1000000),
        "desmontar_pct": (tr("Lo que te dan al desmontarlo, por ciento de lo que costó"), _PCT, 0, 100),
        "vacas_max": (tr("Vacas que caben"), "", 0, 20),
        "vaca_precio": (tr("Comprar una vaca"), tr("En euros."), 0, 1000000),
        "vaca_pct": (tr("Lo que te dan por una vaca, por ciento de lo que cuesta"), _PCT, 0, 100),
        "caballos_max": (tr("Caballos que puedes tener con un establo"), "", 1, 20),
        "saco_precio": (tr("Un saco de paja y pienso"), tr("En euros."), 0, 100000),
        "saco_raciones": (tr("Raciones que trae un saco"), tr("Cada animal come una al día."), 1, 1000),
        "leche_dia": (tr("Litros de leche que da cada vaca al día"), tr("Bien cuidada."), 0, 100),
        "leche_max": (tr("Litros que se juntan por vaca sin ordeñar, como mucho"), "", 1, 1000),
        "descuido": (tr("Cuidado que pierden las vacas un día con hambre o sin ordeñar"), _PCT, 0, 100),
        "mejora": (tr("Cuidado que ganan las vacas un día bueno"), _PCT, 0, 100),
        "ordenar_horas": (tr("Horas que lleva ordeñar"), "", 0, 24),
        "cepillar_horas": (tr("Horas que lleva cepillar a un caballo"), "", 0, 24),
        "cepillar_forma": (tr("Forma que gana un caballo al cepillarlo"), _PCT, 0, 100),
        "cepillar_carino": (tr("Cariño que gana un caballo al cepillarlo"), _PCT, 0, 100),
        "hambre_forma": (tr("Forma que pierde un caballo un día sin comer"), _PCT, 0, 100),
    },
    "casa_limpia": {
        "suave": (tr("Por cuánto se multiplica la suciedad en suave"), "", 0.01, 10),
        "realista": (tr("Por cuánto se multiplica la suciedad en realista"), "", 0.01, 10),
        "limpio_hasta": (tr("Hasta qué suciedad está reluciente"), _PCT, 1, 100),
        "se_nota": (tr("Desde qué suciedad se nota"), _PCT, 1, 100),
        "sucia": (tr("Desde qué suciedad está hecha un desastre"), _PCT, 1, 100),
        "animo_sucia": (tr("Ánimo que quita entrar en una casa hecha un desastre"), tr("Una vez al día.") + " " + _UNA, 0, 100),
        "animo_limpia": (tr("Ánimo que da dejar la casa en orden"), tr("Una vez al día.") + " " + _UNA, 0, 100),
        "pareja_sucia": (tr("Afinidad que pierde quien vive contigo cada día con la casa hecha un desastre"), tr("Solo en realista.") + " " + _UNA, 0, 100),
        "pareja_limpia": (tr("Afinidad que gana quien vive contigo cuando dejas la casa en orden"), tr("Una vez al día.") + " " + _UNA, 0, 100),
        "servicio_minimo": (tr("Lo que cobra la empresa de limpieza por venir"), tr("En euros."), 0, 100000),
        "servicio_por_punto": (tr("Lo que cobra de más por cada punto de suciedad de cada tarea"), tr("En euros."), 0, 1000),
        "servicio_horas": (tr("Horas que tarda la empresa"), "", 0, 24),
        "convive_orden": (tr("Quien vive contigo: cuánto cuenta lo ordenada que sea"), tr("Se multiplica por su orden, de 10 a 100."), 0, 2),
        "convive_afinidad": (tr("Cuánto cuenta cómo os lleváis"), tr("Se multiplica por la afinidad, de 0 a 100."), 0, 2),
        "convive_finde": (tr("Lo que suma el fin de semana o pedírselo"), _PCT, 0, 100),
        "convive_mucho": (tr("Por cuánto se multiplica con casi siempre"), "", 1, 10),
        "convive_tareas": (tr("Tareas que hace de una vez"), "", 1, 20),
        "convive_empresa_pct": (tr("Probabilidad de que llame a una empresa si está hecha un desastre"), _PCT, 0, 100),
        "hijo_pct": (tr("Probabilidad de que ayude un hijo adolescente"), _PCT, 0, 100),
    },
    "ventanilla_comida": {
        "aguanta_dias": (tr("Días que aguanta lo que pides"), tr("Con cero, caduca esa misma noche."), 0, 30),
        "recargo_pct": (tr("Lo que cuesta de más por la ventanilla, por ciento"), "", 0, 500),
    },
}
# por sección: {clave: (etiqueta, huecos)} para las frases; las demás listas, en _LISTAS
_FRASES = {
    "cesta_ropa": {
        "frases_echar": (tr("Echar algo a la cesta"), "{cosa}"), "frases_quitar": (tr("Quitarlo de la cesta"), "{cosa}"),
        "frases_pagar": (tr("Pagar la cesta"), "{euros}"), "frases_dejar": (tr("Dejar la cesta y salir"), ""),
    },
    "calzado_gasto": {
        "frases_gastado": (tr("El calzado ya está muy gastado"), ""), "frases_roto_prendas": (tr("La ropa que llevas queda inservible"), "{prenda}"),
        "frases_roto_calzado": (tr("El calzado que llevas queda inservible"), "{prenda}"), "frases_suelas": (tr("Suelas nuevas en los arreglos de costura"), "{prenda}"),
    },
    "cocina_pasos": {
        "frases_bien": (tr("Un paso bien hecho"), ""), "frases_mal": (tr("Un paso mal hecho"), ""), "frases_dejar": (tr("Dejar la receta a medias"), ""),
    },
    "venta_patio": {
        "frases_vender": (tr("Al vender huevos, fruta o verdura"), "{lugar}, {detalle} y {euros}"),
        "frases_aves": (tr("Al vender las aves de la caja"), "{detalle} y {euros}"),
        "frases_charla": (tr("Lo que te cuentan cuando hay confianza"), ""),
        "frases_caja_pollitos": (tr("Al meter los pollitos en la caja"), "{n}"),
        "frases_caja_gallina": (tr("Al meter una gallina en la caja"), ""),
        "frases_soltar": (tr("Al soltarlas en el patio"), ""),
        "frases_aceptar": (tr("Al aceptar un encargo"), "{lugar}, {que} y {dias}"),
        "frases_entrega_pollitos": (tr("Al entregar un encargo de pollitos"), "{lugar} y {euros}"),
        "frases_entrega_verdura": (tr("Al entregar una caja de fruta y verdura"), "{lugar} y {euros}"),
        "frases_falla": (tr("Aviso: no llegaste a tiempo"), "{lugar} y {que}"),
    },
    "patio_casa": {
        "frases_preparar": (tr("Al preparar el patio"), "{n}"),
        "frases_bancal": (tr("Un bancal más"), "{n}"),
        "frases_sembrar": (tr("Al plantar"), "{cultivo}, {n} y {dias}"),
        "frases_cuidar": (tr("Al regar y escardar"), ""),
        "frases_coger": (tr("Al coger un bancal"), "{cultivo} y {n}"),
        "frases_quedan": (tr("Si no cabe todo en la bolsa"), "{n}"),
        "frases_lista": (tr("Aviso: hay algo para coger"), "{casa} y {cultivo}"),
        "frases_perdida": (tr("Aviso: se ha secado un bancal"), "{casa} y {cultivo}"),
        "frases_gallinero": (tr("Al montar el gallinero"), ""),
        "frases_gallina": (tr("Al comprar una gallina"), "{n}"),
        "frases_ampliar": (tr("Al ampliar el gallinero"), "{n}"),
        "frases_gallo": (tr("Al comprar un gallo"), ""),
        "frases_clueca": (tr("Aviso: una gallina clueca"), "{casa} y {dias}"),
        "frases_nacen": (tr("Aviso: nacen pollitos"), "{casa} y {n}"),
        "frases_crecen": (tr("Aviso: los pollitos han crecido"), "{casa}, {gallinas} y {gallos}"),
        "frases_canto": (tr("Canta tu gallo"), ""),
        "frases_queja": (tr("Un vecino se queja del gallo"), "{casa}"),
        "frases_dar_gallo": (tr("Un vecino se lleva un gallo"), "{euros}"),
        "frases_dar_pollitos": (tr("Una vecina se lleva los pollitos"), "{euros}"),
        "frases_saco": (tr("Al echar grano"), "{dias}"),
        "frases_sin_grano": (tr("Aviso: las gallinas no tienen grano"), "{casa}"),
        "frases_huevos": (tr("Al coger los huevos"), "{n}"),
        "frases_vecino": (tr("Un vecino se lleva las gallinas"), "{euros}"),
        "frases_flores": (tr("Al plantar flores"), ""),
        "frases_descanso": (tr("Al sentarte un rato"), ""),
        "frases_descanso_flores": (tr("Al sentarte entre las flores"), ""),
        "frases_desmontar": (tr("Al desmontar el patio"), "{euros}"),
    },
    "establo_obra": {
        "frases_manos": (tr("Al empezar la obra con tus manos"), "{n}"),
        "frases_cuadrilla": (tr("Al encargarla a una cuadrilla"), "{n}"),
        "frases_jornada": (tr("Al trabajar una jornada"), "{n}"),
        "frases_acabado": (tr("Al acabar tú el establo"), ""),
        "frases_cuadrilla_acaba": (tr("Aviso: la cuadrilla ha terminado"), "{casa}"),
        "frases_dejar": (tr("Al dejar la obra"), "{euros}"),
        "frases_bebedero": (tr("Al poner el bebedero"), ""),
        "frases_ordenadora": (tr("Al poner la ordeñadora"), ""),
        "frases_ventanas": (tr("Al abrir las ventanas"), ""),
        "frases_pasto": (tr("Al sembrar el pasto"), ""),
    },
    "establo_casa": {
        "frases_construir": (tr("Al construir el establo"), ""),
        "frases_cuadra": (tr("Al arreglar la cuadra"), ""),
        "frases_vaca": (tr("Al comprar una vaca"), "{n}"),
        "frases_vender_vaca": (tr("Al vender una vaca"), "{euros}"),
        "frases_paja": (tr("Al echar comida"), "{dias}"),
        "frases_sin_comida": (tr("Aviso: los animales no tienen comida"), "{casa}"),
        "frases_ordenar": (tr("Al ordeñar"), "{n}"),
        "frases_queda_leche": (tr("Si la leche no cabe en la nevera"), "{n}"),
        "frases_traer": (tr("Al traer un caballo a casa"), "{n}"),
        "frases_devolver": (tr("Al llevarlo al hipódromo"), "{n}"),
        "frases_cepillar": (tr("Al cepillar un caballo"), "{n}"),
        "frases_descuidado": (tr("Aviso: un caballo lleva días sin salir"), "{n}"),
        "frases_casa_perdida": (tr("Un caballo se queda sin establo"), "{n}"),
        "frases_desmontar": (tr("Al desmontar el establo"), "{euros}"),
    },
    "casa_limpia": {
        "frases_sucia": (tr("Entrar en una casa hecha un desastre"), ""), "frases_ordenada": (tr("Dejar la casa en orden"), ""),
        "frases_servicio": (tr("Viene la empresa de limpieza"), "{euros}"), "frases_pareja": (tr("Se queja quien vive contigo"), "{n}"),
        "frases_pareja_limpia": (tr("Te lo agradece quien vive contigo"), "{n}"),
        "frases_convive": (tr("Limpia quien vive contigo"), "{n} y {tareas}"), "frases_convive_empresa": (tr("Llama a una empresa y la paga"), "{n}"),
        "frases_hijo": (tr("Ayuda un hijo"), "{n} y {tareas}"), "frases_pedir_si": (tr("Se lo pides y lo hace"), "{n} y {tareas}"), "frases_pedir_no": (tr("Se lo pides y dice que no"), "{n}"),
    },
    "puerta_sucio": {
        "frases_olor": (tr("No entras por el olor"), ""), "frases_mancha": (tr("No entras por una mancha"), "{mancha}"), "frases_gastada": (tr("No entras por la ropa gastada"), ""),
    },
    "ventanilla_comida": {
        "frases_saludo": (tr("Te atienden en la ventanilla"), ""), "frases_servir": (tr("Te dan la bolsa"), ""),
    },
}
_PASOS_TXT = tr("Uno por línea, en el orden en que se hacen: cortar, fuego, sazonar y punto.")
# {clave: (etiqueta, tipo, ayuda, a qué hace referencia)}
_LISTAS = {
    "mercados": (tr("Mercados donde vender, también las aves"), "textos", tr("Uno por línea, con su identificador."), None),
    "tiendas": (tr("Tiendas de alimentación donde vender"), "textos", tr("Uno por línea, con su identificador."), None),
    "pasos_no": (tr("Pasos de las recetas sin fuego"), "textos", tr("Uno por línea: cortar y sazonar."), None),
    "pasos_freir": (tr("Pasos de lo de sartén"), "textos", _PASOS_TXT, None),
    "pasos_hervir": (tr("Pasos de lo de olla"), "textos", _PASOS_TXT, None),
    "sonidos_gallinas": (tr("Cómo suenan las gallinas"), "refs", "", "sonido"),
    "sonidos_gallo": (tr("Cómo suena el gallo"), "refs", "", "sonido"),
    "sonidos_pollitos": (tr("Cómo suenan los pollitos"), "refs", "", "sonido"),
    "casas_terreno": (tr("Casas con terreno, donde se puede construir un establo"), "textos",
                      tr("Uno por línea, con su identificador. También valen las de un entorno de naturaleza, las que lo dicen en su ficha y las construidas en suelo de campo."), None),
    "sonidos_vaca": (tr("Cómo suena una vaca"), "refs", "", "sonido"),
    "sonidos_caballo": (tr("Cómo suena un caballo"), "refs", "", "sonido"),
    "sonidos_ordenar": (tr("Cómo suena ordeñar"), "refs", "", "sonido"),
    "sonidos_cepillar": (tr("Cómo suena cepillar a un caballo"), "refs", "", "sonido"),
    "sonidos_paja": (tr("Cómo suena echar paja"), "refs", "", "sonido"),
    "sonidos_montar": (tr("Cómo suena salir a montar"), "refs", "", "sonido"),
    "casas_sin_sitio": (tr("Casas de ciudad donde no cabe un establo"), "textos", tr("Uno por línea, con su identificador. Escribe ninguno si no hay."), None),
    "sonidos_manos": (tr("Cómo suena trabajar en la obra"), "refs", "", "sonido"),
    "sonidos_cuadrilla": (tr("Cómo suena la cuadrilla al empezar"), "refs", "", "sonido"),
    "sonidos_acabado": (tr("Cómo suena acabar la obra o dejarla"), "refs", "", "sonido"),
    "sonidos_bebedero": (tr("Cómo suena poner el bebedero"), "refs", "", "sonido"),
    "sonidos_ordenadora": (tr("Cómo suena poner la ordeñadora"), "refs", "", "sonido"),
    "sonidos_ventanas": (tr("Cómo suena abrir las ventanas"), "refs", "", "sonido"),
    "sonidos_pasto": (tr("Cómo suena sembrar el pasto"), "refs", "", "sonido"),
    "sonidos_sal": (tr("Cómo suena echar sal"), "refs", "", "sonido"),
    "sonidos_punto": (tr("Cómo suena cuando está en su punto"), "refs", "", "sonido"),
    "sonidos_abrir": (tr("Cómo suena abrirse la ventanilla"), "refs", "", "sonido"),
    "sonidos_dar": (tr("Cómo suena pagar y que te den la bolsa"), "refs", "", "sonido"),
    "sonidos_cerrar": (tr("Cómo suena cerrarse la ventanilla"), "refs", "", "sonido"),
    "tipos_suave": (tr("Tipos de lugar que se fijan en cómo vas, en suave y en realista"), "textos",
                    tr("Uno por línea, con su identificador: joyeria, casino, club... Los restaurantes caros se cuentan solos."), None),
    "tipos_realista": (tr("Tipos de lugar que se fijan solo en realista"), "textos", tr("Uno por línea, con su identificador: concesionario, cine..."), None),
    "lugares_siempre": (tr("Lugares sueltos que también se fijan"), "textos", tr("Uno por línea, con su identificador. Escribe ninguno si no hay."), None),
    "lugares_nunca": (tr("Lugares que nunca se fijan"), "textos", tr("Uno por línea, con su identificador. Escribe ninguno si no hay."), None),
}


def _campos(seccion, aj):
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, ayuda, minimo, maximo = _NUM[seccion][k]
        entero = all(float(x).is_integer() for x in (serie, minimo, maximo))
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=tr("Números"), defecto=int(serie) if entero else serie))
    for k in aj._l:
        if k in _LISTAS:
            e, tipo, ayuda, ref = _LISTAS[k]
            extra = {"ref": ref} if ref else {}
            campos.append(c(k, e, tipo, ayuda or tr("Uno o varios sonidos del juego o de tu mod: suena uno al azar."), grupo=tr("Sonidos") if ref else tr("Listas"), **extra))
            continue
        e, huecos = _FRASES[seccion][k]
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar. ") + ((tr("Huecos: ") + huecos + ". ") if huecos else "")
                        + tr("[o|a] cambia con tu protagonista."), grupo=tr("Frases")))
    return campos


_TAREA = [
    c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra en minúscula: barrer, fregar...")),
    c("nombre", tr("Nombre"), req=True, ayuda=tr("Como sale en el menú: Barrer el suelo.")),
    c("por_dia", tr("Suciedad que coge cada día"), "decimal", tr("De 0 a 100, en realista; en suave, la mitad."), minimo=0, maximo=100, defecto=10),
    c("minutos", tr("Minutos que lleva hacerla"), "entero", "", minimo=0, maximo=600, defecto=15),
    c("cerrada", tr("También se ensucia en una casa cerrada"), "si_no", tr("El polvo se posa aunque no vayas. Lo demás solo se ensucia en la casa en la que estás.")),
    c("frase", tr("Lo que se dice al hacerla"), ayuda=tr("[o|a] cambia con tu protagonista.")),
    c("sonido", tr("Cómo suena"), "ref", ref="sonido"),
]
_MODULOS = (("cesta_ropa", cesta_ropa.AJ, tr("La cesta de las tiendas de ropa: frases")),
            ("calzado_gasto", ropa_usada.AJC, tr("El calzado que se gasta y lo inservible")),
            ("cocina_pasos", cocina_pasos.AJ, tr("Cocinar por pasos: números, pasos y frases")),
            ("casa_limpia", casa_limpia.AJ, tr("Limpiar la casa: números y frases")),
            ("patio_casa", patio_casa.AJ, tr("El patio de tus casas: números y frases")),
            ("venta_patio", venta_patio.AJ, tr("Vender lo que da tu casa: números, sitios y frases")),
            ("establo_casa", establo_casa.AJ, tr("El establo de tus casas: números y frases")),
            ("establo_obra", establo_obra.AJ, tr("El establo en casas de ciudad y las mejoras: números y frases")),
            ("puerta_sucio", puerta_sucio.AJ, tr("Los sitios que no te dejan entrar con mala pinta")),
            ("ventanilla_comida", ventanilla_comida.AJ, tr("La comida desde el coche: números y frases")))

ESQUEMAS = {"ajuste_" + s: {"titulo": titulo, "campos": _campos(s, aj)} for s, aj, titulo in _MODULOS}
ESQUEMAS["tarea_casa"] = {"titulo": tr("Tarea de limpiar la casa"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": _TAREA}
SECCIONES = [(s, titulo, "ajuste_" + s) for s, _, titulo in _MODULOS]
SECCIONES.insert(4, ("tareas_casa", tr("Limpiar la casa: las tareas"), "tarea_casa"))


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "ropa_olor"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
