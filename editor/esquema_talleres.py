"""Esquema del editor para el oficio de mecánico y tu taller (versión 1.8.1, issue 72; data/datos/talleres.json,
juego/talleres.py): los números y las frases, los talleres del mapa, las averías y los trabajos con sus pasos, las
herramientas, las piezas, los clientes, las máquinas que se compran y las tareas de entre coches."""
from juego.i18n import tr
from juego import talleres


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_G_TURNO = tr("El turno")
_G_TIEMPO = tr("Lo que tarda cada cosa, en minutos")
_G_NOTA = tr("La nota y la práctica")
_G_CLIENTES = tr("Los clientes")
_G_PROPIO = tr("Tu taller")
_G_GRUA = tr("La grúa")
_G_RESTAURAR = tr("Restaurar coches")
_G_OSCURO = tr("El desguace clandestino")

# clave: (etiqueta, grupo, ayuda, mínimo, máximo)
_NUMEROS = {
    "coches_min": (tr("Coches que entran en un turno, como poco"), _G_TURNO, "", 1, 20),
    "coches_max": (tr("Y como mucho"), _G_TURNO, "", 1, 20),
    "turno_horas": (tr("Horas que puede durar un turno, como mucho"), _G_TURNO, tr("Lo que pasa de verdad depende de lo que tardes: dos horas más, como mucho."), 1, 16),
    "sueldo_turno": (tr("Sueldo de un turno sin contrato, en euros"), _G_TURNO, tr("Con el contrato de los talleres no se cobra: lo paga la nómina."), 0, 10000),
    "prima_bien": (tr("Prima por cada coche bien arreglado"), _G_TURNO, "", 0, 10000),
    "prima_contento": (tr("Prima por cada cliente contento"), _G_TURNO, "", 0, 10000),
    "propina_max": (tr("Propina máxima de un cliente contento"), _G_TURNO, "", 0, 10000),
    "min_motor": (tr("Arrancar y escuchar"), _G_TIEMPO, "", 0, 600), "min_carretera": (tr("Una prueba por la calle"), _G_TIEMPO, "", 0, 600),
    "min_diagnosis": (tr("La máquina de diagnosis"), _G_TIEMPO, "", 0, 600), "min_vista": (tr("Mirar y tocar"), _G_TIEMPO, "", 0, 600),
    "min_mal_diagnostico": (tr("Un mal diagnóstico"), _G_TIEMPO, "", 0, 600), "min_mal_paso": (tr("Un paso fuera de orden"), _G_TIEMPO, "", 0, 600),
    "min_herramienta": (tr("Coger una herramienta"), _G_TIEMPO, "", 0, 600), "min_explicar": (tr("Explicarle algo al cliente"), _G_TIEMPO, "", 0, 600),
    "min_tarea": (tr("Una tarea de entre coches"), _G_TIEMPO, "", 0, 600), "min_pedir_pieza": (tr("Esperar una pieza que se ha acabado"), _G_TIEMPO, "", 0, 600),
    "paciencia": (tr("Minutos que espera un cliente a que encuentres la avería"), _G_CLIENTES, "", 1, 1000),
    "paciencia_prisa": (tr("Y uno con prisa"), _G_CLIENTES, tr("También es el rato desde el que alguien con prisa se lo piensa."), 1, 1000),
    "prob_tarea": (tr("Probabilidad de una tarea entre coche y coche, por ciento"), _G_TURNO, "", 0, 100),
    "diagnosticos_max": (tr("Malos diagnósticos hasta que el cliente se va"), _G_CLIENTES, "", 1, 10),
    "nota_mal_diagnostico": (tr("Lo que baja la nota de un coche un mal diagnóstico"), _G_NOTA, "", 0, 100),
    "nota_mal_paso": (tr("Lo que baja un paso fuera de orden"), _G_NOTA, "", 0, 100),
    "nota_mala_herramienta": (tr("Lo que baja una herramienta o una pieza equivocada"), _G_NOTA, "", 0, 100),
    "nota_tarea": (tr("Lo que sube la nota del turno cada tarea bien hecha"), _G_NOTA, "", 0, 100),
    "nota_buena": (tr("Nota desde la que un arreglo está bien hecho"), _G_NOTA, "", 0, 100), "nota_mala": (tr("Nota por debajo de la que el turno es malo"), _G_NOTA, "", 0, 100),
    "practica_buena": (tr("Práctica de mecánica que da un coche bien arreglado"), _G_NOTA, tr("De cero a cien, sumada a lo aprendido en los libros."), 0, 100),
    "practica_mala": (tr("Y uno mal arreglado"), _G_NOTA, "", 0, 100),
    "pista_mecanica": (tr("Mano con la mecánica desde la que las pruebas dicen a qué te suena"), _G_NOTA, "", 0, 101),
    "pista_aprendiz": (tr("Mano con la mecánica hasta la que se dice la herramienta de cada paso"), _G_NOTA,
                       tr("Con la opción En el taller, decir la herramienta de cada paso en mientras aprendes. Por debajo, se dice la herramienta por su nombre."), 0, 101),
    "pista_oficial": (tr("Y hasta la que se da una pista de la herramienta"), _G_NOTA, tr("Entre los dos números, solo para qué sirve; desde este, nada."), 0, 101),
    "prestigio_mayor": (tr("Prestigio por explicarle bien las cosas a una persona mayor"), _G_CLIENTES, "", 0, 100),
    "prestigio_engano": (tr("Prestigio que se pierde por engañarla"), _G_CLIENTES, "", 0, 100),
    "pandillero_paga": (tr("Probabilidad de que el pandillero pague si te pones firme, por ciento"), _G_CLIENTES, tr("Sube con tu fama en la calle."), 0, 100),
    "pandillero_dano": (tr("Salud que quita su empujón si no paga"), _G_CLIENTES, "", 0, 100),
    "desguace_pct": (tr("Lo que cuesta con una pieza de desguace, por ciento del precio"), _G_CLIENTES, "", 1, 100),
    "descuento_pct": (tr("Descuento que se le hace a un cliente, por ciento"), _G_CLIENTES, "", 0, 100),
    "prisa_promesa": (tr("Minutos que se le prometen a quien tiene prisa"), _G_CLIENTES, "", 1, 600),
    "piezas_pct": (tr("Parte del coste de las piezas que cuenta en tu taller, por ciento"), _G_PROPIO, tr("Las piezas salen de tu estantería; se pagan al pedirlas."), 0, 100),
    "en_persona_pct": (tr("Extra por llevar tu taller en persona, por ciento de lo que da al día"), _G_PROPIO, "", 0, 1000),
    "precios_bajos": (tr("Rebaja de los precios bajos, por ciento"), _G_PROPIO, "", 0, 100), "precios_altos": (tr("Subida de los precios altos, por ciento"), _G_PROPIO, "", 0, 300),
    "piezas_tope": (tr("Piezas de cada clase que caben en la estantería"), _G_PROPIO, "", 1, 100),
    "pieza_coste": (tr("Lo que se encarece una pieza pedida con urgencia, por ciento"), _G_PROPIO, "", 0, 300),
    "fama_inicial": (tr("Fama con la que empieza tu taller, de 0 a 100"), _G_PROPIO, "", 0, 100),
    "fama_contento": (tr("Fama que gana con un cliente contento"), _G_PROPIO, "", 0, 100), "fama_enfado": (tr("Fama que pierde con uno enfadado"), _G_PROPIO, "", 0, 100),
    "fama_mal": (tr("Fama que pierde cada mal diagnóstico"), _G_PROPIO, "", 0, 100), "fama_baja": (tr("Fama que vuelve cada día hacia la de partida"), _G_PROPIO, "", 0, 100),
    "coches_fama": (tr("Fama desde la que entran más coches"), _G_PROPIO, tr("Uno más cada quince puntos por encima."), 0, 100),
    "mecanico_sueldo": (tr("Sueldo al día de un mecánico contratado"), _G_PROPIO, "", 0, 10000),
    "mecanico_rinde": (tr("Lo que factura al día un mecánico contratado"), _G_PROPIO, tr("Con la fama del taller y el elevador, más o menos."), 0, 100000),
    "mecanicos_max": (tr("Mecánicos que caben"), _G_PROPIO, "", 1, 20),
    "mecanico_pct": (tr("Parte de lo que factura que te queda, por ciento"), _G_PROPIO, "", 0, 100),
    "mejora_piezas_pct": (tr("Lo que cuesta una mejora que montas tú, por ciento de su precio en el taller"), _G_PROPIO, "", 0, 100),
    "propio_piezas_pct": (tr("Lo que cuesta reparar tú tu vehículo, por ciento de lo que te cobran"), _G_PROPIO, "", 0, 100),
    "tuneo_pct": (tr("De cada cien clientes de tu taller, cuántos vienen a tunear"), _G_PROPIO, tr("Da igual cuántos trabajos de tuneo haya: piden uno cualquiera."), 0, 100),
    "grua_averia_pct": (tr("Probabilidad de que la grúa vaya a un coche averiado, por ciento"), _G_GRUA, tr("Si no, retira uno mal aparcado, como siempre."), 0, 100),
    "paga_auxilio": (tr("Paga por arreglar un coche en la carretera"), _G_GRUA, "", 0, 10000), "prima_auxilio": (tr("Prima por arreglarlo allí"), _G_GRUA, "", 0, 10000),
    "paga_remolque": (tr("Paga por remolcarlo al taller"), _G_GRUA, "", 0, 10000), "remolque_tuyo": (tr("Extra si lo remolcas a tu taller"), _G_GRUA, "", 0, 10000),
    "chatarra_pct": (tr("Lo que cuesta un coche para restaurar, por ciento de su precio de nuevo"), _G_RESTAURAR, "", 1, 100),
    "restaurar_piezas_pct": (tr("Piezas de cada fase, por ciento de su precio de nuevo"), _G_RESTAURAR, tr("Son cuatro fases. Con lo de serie, comprarlo y arreglarlo cuesta el 86 por ciento y se vende por el 115: ganas un tercio de lo que gastas."), 0, 100),
    "restaurado_pct": (tr("Lo que pagan por él restaurado, por ciento de su precio de nuevo"), _G_RESTAURAR, "", 1, 1000),
    "concesionario_pct": (tr("Por ciento que cuenta como coste en tu concesionario"), _G_RESTAURAR, "", 0, 1000),
    "noche_desde": (tr("Hora desde la que es de noche para el desguace clandestino"), _G_OSCURO, "", 0, 23), "noche_hasta": (tr("Hora hasta la que es de noche"), _G_OSCURO, "", 0, 23),
    "repintar_precio": (tr("Repintar y hacer papeles, con cabina de pintura"), _G_OSCURO, "", 0, 100000), "repintar_sin_cabina": (tr("Y sin cabina"), _G_OSCURO, "", 0, 100000),
    "calor_repintar": (tr("Lo que se habla en el barrio por repintar uno, con cabina"), _G_OSCURO, "", 0, 100), "calor_sin_cabina": (tr("Y sin cabina"), _G_OSCURO, "", 0, 100),
    "despiece_pct": (tr("Lo que dan por despiezar un coche, por ciento de lo que vale"), _G_OSCURO, "", 0, 100), "calor_despiece": (tr("Lo que se habla por despiezar uno"), _G_OSCURO, "", 0, 100),
    "calor_exportar": (tr("Lo que se habla por preparar uno para la exportación"), _G_OSCURO, "", 0, 100),
    "exportar_quita": (tr("Lo que baja la sospecha en la nave del puerto"), _G_OSCURO, "", 0, 100), "exportar_precio": (tr("Lo que cuesta prepararlo"), _G_OSCURO, "", 0, 100000),
    "calor_baja": (tr("Lo que se olvida cada día"), _G_OSCURO, "", 0, 100),
    "redada_calor": (tr("Probabilidad de redada cada medianoche por cada punto de lo que se habla, por ciento"), _G_OSCURO, "", 0, 100),
    "redada_multa": (tr("Multa de una redada"), _G_OSCURO, "", 0, 1000000), "precinto_dias": (tr("Días que queda precintado el taller"), _G_OSCURO, "", 0, 60),
    "redada_prestigio": (tr("Prestigio que se pierde con una redada"), _G_OSCURO, "", 0, 100),
}
_FRASES = {
    "frases_inicio": (tr("Empieza un turno en un taller ajeno"), "{taller} y {jefe}"), "frases_inicio_propio": (tr("Abres tu taller"), "{taller}"),
    "frases_llega": (tr("Llega un coche"), "{coche}"), "frases_llega_tractor": (tr("Llega un tractor"), ""), "frases_sin_coches": (tr("Ya no entran más coches"), ""),
    "frases_motor_bien": (tr("El motor suena bien"), ""), "frases_motor_mal": (tr("El motor suena mal"), ""),
    "frases_carretera_bien": (tr("En la prueba por la calle, todo bien"), ""), "frases_carretera_mal": (tr("En la prueba por la calle, el ruido"), ""),
    "frases_diagnosis_codigo": (tr("La máquina da un código"), "{codigo} y {texto}"), "frases_diagnosis_nada": (tr("La máquina no da códigos"), ""),
    "frases_vista_bien": (tr("A la vista, todo en orden"), ""), "frases_pista_oido": (tr("Con mano, te suena a algo"), "{averia}"),
    "frases_diagnostico_bien": (tr("Aciertas el diagnóstico"), "{cliente}"), "frases_diagnostico_mal": (tr("Fallas el diagnóstico"), "{cliente}"),
    "frases_diagnostico_se_va": (tr("El cliente se cansa y se va"), ""), "frases_presupuesto": (tr("El presupuesto"), "{trabajo} y {euros}"),
    "frases_acepta": (tr("El cliente acepta"), ""), "frases_no_acepta": (tr("El cliente no acepta"), ""),
    "frases_elevar": (tr("Subes el coche al elevador"), ""), "frases_bajar": (tr("Bajas el elevador"), ""), "frases_sin_elevador": (tr("Hace falta elevador"), ""),
    "frases_elevar_antes": (tr("Hay que subirlo antes"), ""), "frases_bajar_antes": (tr("Hay que bajarlo antes"), ""),
    "frases_herramienta_mal": (tr("Herramienta equivocada"), "{herramienta}"), "frases_sin_herramienta": (tr("No llevas herramienta"), ""),
    "frases_pieza_mal": (tr("Pieza equivocada"), "{pieza}"), "frases_sin_pieza": (tr("Falta la pieza nueva"), ""),
    "frases_sin_existencias": (tr("Se ha acabado una pieza en tu estantería"), "{pieza} y {euros}"),
    "frases_paso_bien": (tr("Un paso bien hecho"), "{paso}"), "frases_paso_mal": (tr("Un paso fuera de orden"), ""),
    "frases_desmontado": (tr("Todo desmontado"), ""), "frases_montado": (tr("Todo montado"), ""), "frases_prueba_final": (tr("La prueba final"), ""),
    "frases_entrega": (tr("Entregas el coche"), "{cliente} y {dice}"), "frases_cobras": (tr("Cobras en tu taller"), "{euros}"),
    "frases_tarea_telefono": (tr("Suena el teléfono"), "{pide}"), "frases_tarea_pedido": (tr("Toca el pedido de recambios"), ""),
    "frases_tarea_herramientas": (tr("Toca recoger las herramientas"), ""), "frases_tarea_companero": (tr("El compañero te pide algo"), "{companero} y {para}"),
    "frases_tarea_bien": (tr("Tarea bien hecha"), ""), "frases_tarea_mal": (tr("Tarea mal hecha"), "{companero}"),
    "frases_fin": (tr("Fin del turno sin contrato"), "{coches}, {contentos}, {euros} y {hora}"),
    "frases_fin_contrato": (tr("Fin del turno con contrato"), "{coches}, {contentos}, {euros} y {hora}"),
    "frases_fin_propio": (tr("Cierras tu taller"), "{coches}, {contentos}, {euros} y {hora}"),
    "frases_nota_buena": (tr("Buena nota"), "{jefe}"), "frases_nota_mala": (tr("Mala nota"), "{jefe}"),
    "frases_mejora_montada": (tr("Montas una mejora en tu coche"), "{mejora}, {coche} y {euros}"),
    "frases_restauracion_fase": (tr("Acabas una fase de una restauración"), "{fase}, {coche} y {quedan}"), "frases_restauracion_lista": (tr("Acabas una restauración"), "{coche}"),
    "frases_chatarra": (tr("Te traen chatarra del desguace"), "{coche} y {euros}"), "frases_repintar": (tr("Repintas un coche de noche"), "{coche}"),
    "frases_despiece": (tr("Despiezas un coche"), "{coche} y {euros}"), "frases_exportar": (tr("Preparas uno para la exportación"), "{coche}"),
    "frases_redada": (tr("Redada en tu taller"), "{taller}, {euros} y {dias}"), "frases_calor": (tr("En el barrio se habla de tu taller"), "{taller}"),
    "frases_auxilio": (tr("La grúa llega a un coche averiado"), "{coche}, {conductor} y {sintoma}"), "frases_auxilio_arreglado": (tr("Lo arreglas en la carretera"), ""),
    "frases_auxilio_no": (tr("No se arregla en la carretera"), ""), "frases_auxilio_enganchado": (tr("Lo enganchas"), "{coche} y {taller}"),
    "frases_auxilio_entregado": (tr("Lo dejas en un taller"), "{coche} y {taller}"), "frases_auxilio_tuyo": (tr("Lo dejas en tu taller"), "{coche}"),
    "conductores": (tr("Quién conduce un coche averiado"), ""), "sitios": (tr("Los sitios de las herramientas, para recogerlas"), ""),
}
_ENTEROS = ("coches_min", "coches_max", "turno_horas", "sueldo_turno", "prima_bien", "prima_contento", "propina_max", "diagnosticos_max", "piezas_tope",
            "mecanicos_max", "noche_desde", "noche_hasta", "repintar_precio", "repintar_sin_cabina", "exportar_precio", "redada_multa", "precinto_dias",
            "paga_auxilio", "prima_auxilio", "paga_remolque", "remolque_tuyo", "mecanico_sueldo", "mecanico_rinde")


def _campos(aj):
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, grupo, ayuda, minimo, maximo = _NUMEROS[k]
        campos.append(c(k, e, "entero" if k in _ENTEROS else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=grupo,
                        defecto=int(serie) if float(serie).is_integer() else serie))
    for k in aj._l:
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos else "")).strip(), grupo=tr("Frases")))
    return campos


ESPECIALIDADES = [("general", tr("Un taller general")), ("chapa", tr("Chapa y pintura")), ("neumaticos", tr("Neumáticos y lo rápido")), ("agricola", tr("Un taller agrícola"))]
CLASES = [("pequena", tr("Un trabajo pequeño")), ("grande", tr("Un trabajo grande, con elevador")), ("chapa", tr("Chapa y pintura")), ("tractor", tr("Un tractor")),
          ("tuneo", tr("Una mejora de tuneo, en tu taller")), ("propia", tr("La puesta a punto de tu vehículo")), ("restauracion", tr("Una fase de una restauración")),
          ("domicilio", tr("A domicilio o en la carretera, con tu caja")), ("campo", tr("En el campo: un tractor, a domicilio"))]
PRUEBAS = [("motor", tr("Arrancar y escuchar")), ("carretera", tr("Una prueba por la calle")), ("diagnosis", tr("La máquina de diagnosis")), ("vista", tr("Mirar y tocar"))]
CLIENTES = [("normal", tr("Normal")), ("prisa", tr("Con prisa")), ("barato", tr("Lo quiere barato")), ("desconfiado", tr("No se cree el precio")),
            ("mayor", tr("Una persona mayor")), ("pandillero", tr("Un pandillero"))]
TAREAS = [("telefono", tr("El teléfono: dar una cita")), ("pedido", tr("El pedido de recambios")), ("herramientas", tr("Recoger las herramientas")),
          ("companero", tr("Pasarle algo a un compañero"))]
MAQUINAS = [("elevador", tr("El elevador")), ("diagnosis", tr("La máquina de diagnosis")), ("cabina", tr("La cabina de pintura")), ("grua", tr("La grúa"))]
_G_PRUEBAS = tr("Cómo se encuentra")
_G_REPARAR = tr("Cómo se arregla")

ESQUEMAS = {
    "ajuste_taller": {"titulo": tr("El oficio de mecánico: números y frases"),
                      "resumen": lambda d: tr('{a} a {b} coches por turno').format(a=d.get("coches_min", 3), b=d.get("coches_max", 4)), "campos": _campos(talleres.AJ)},
    "taller_mapa": {"titulo": tr("Taller del mapa"), "resumen": lambda d: tr('{get}: {get2}').format(get=d.get("lugar", "?"), get2=d.get("jefe", "")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("lugar", tr("Lugar del mapa"), "ref", tr("Un taller, o un negocio que es un taller, que ya está en el mapa."), ref="lugar", req=True),
        c("especialidad", tr("Especialidad"), "opcion", ops=ESPECIALIDADES, defecto="general"),
        c("jefe", tr("Quién manda"), ayuda=tr("Su nombre, con el artículo si lo lleva.")), c("companero", tr("El compañero de trabajo")),
        c("maquinas", tr("Máquinas que tiene"), "textos", tr("Una por línea: elevador, diagnosis o cabina.")),
        c("clases", tr("Trabajos que entran"), "textos", tr("Una por línea: pequena, grande, chapa, tractor o tuneo."))]},
    "averia_taller": {"titulo": tr("Avería o trabajo del taller"), "resumen": lambda d: tr('{get}: {get2}').format(get=d.get("clase", "?"), get2=d.get("nombre", "?")), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Qué es, como lo diagnosticas"), req=True), c("trabajo", tr("Cómo se llama el arreglo")),
        c("clase", tr("Clase de trabajo"), "opcion", ops=CLASES, defecto="pequena"),
        c("sintomas", tr("Lo que cuenta el cliente"), "textos", tr("Una frase por línea, sin comillas.")),
        c("pruebas", tr("Pruebas que lo descubren"), "textos", tr("Una por línea: motor, carretera, diagnosis o vista."), grupo=_G_PRUEBAS),
        c("sonido", tr("Lo que suena al probarlo"), "ref", tr("Al arrancar o en la prueba por la calle."), ref="sonido", grupo=_G_PRUEBAS),
        c("codigo", tr("Código de la máquina de diagnosis"), grupo=_G_PRUEBAS, ayuda=tr("Sin valor, la máquina no da código.")),
        c("codigo_txt", tr("Lo que significa el código"), grupo=_G_PRUEBAS), c("vista", tr("Lo que se ve al mirar y tocar"), "largo", grupo=_G_PRUEBAS),
        c("sonido_vista", tr("Lo que suena al mirar y tocar"), "ref", tr("Sin valor, mirar no suena. El tic-tac de un intermitente, por ejemplo."), ref="sonido", grupo=_G_PRUEBAS),
        c("herramienta", tr("Herramienta buena"), "ref", ref="herramienta_taller", req=True, grupo=_G_REPARAR),
        c("pieza", tr("Pieza nueva"), "ref", tr("Sin valor, no lleva pieza nueva: un arranque con pinzas, cambiar la rueda."), ref="pieza_taller", grupo=_G_REPARAR),
        c("desmontar", tr("Pasos para desmontar, en orden"), "lista", sub="paso_taller", req=True, grupo=_G_REPARAR),
        c("montar", tr("Pasos para montar, en orden"), "lista", sub="paso_taller", req=True, grupo=_G_REPARAR),
        c("precio", tr("Precio para el cliente"), "entero", minimo=0, maximo=1000000, defecto=100, grupo=_G_REPARAR),
        c("minutos", tr("Minutos que lleva"), "entero", minimo=5, maximo=2000, defecto=30, grupo=_G_REPARAR),
        c("requiere", tr("Máquina que hace falta"), "opcion", tr("Sin valor, ninguna."), ops=MAQUINAS, grupo=_G_REPARAR),
        c("mejora", tr("Mejora del taller que monta"), ayuda=tr("Solo en los trabajos de tuneo: el identificador de una mejora, como nitro o turbo."), grupo=_G_REPARAR),
        c("niveles", tr("Lo que cambia en cada nivel de la mejora"), "lista", tr("Solo en los trabajos de tuneo, y si quieres: el primero es el nivel 1. Lo que no digas, como arriba."),
          sub="nivel_tuneo", grupo=_G_REPARAR)]},
    "nivel_tuneo": {"titulo": tr("Un nivel de una mejora de tuneo"), "resumen": lambda d: str(d.get("pieza") or "?"), "campos": [
        c("pieza", tr("Pieza nueva"), "ref", ref="pieza_taller"), c("herramienta", tr("Herramienta buena"), "ref", tr("Sin valor, la del trabajo."), ref="herramienta_taller"),
        c("desmontar", tr("Pasos para desmontar, en orden"), "lista", tr("Sin pasos, los del trabajo."), sub="paso_taller"),
        c("montar", tr("Pasos para montar, en orden"), "lista", tr("Sin pasos, los del trabajo."), sub="paso_taller")]},
    "paso_taller": {"titulo": tr("Paso de una reparación"), "resumen": lambda d: str(d.get("texto", "?")), "campos": [
        c("texto", tr("Qué se hace"), req=True), c("sonido", tr("Lo que suena"), "ref", tr("Sin valor, la herramienta."), ref="sonido")]},
    "herramienta_taller": {"titulo": tr("Herramienta del taller"), "resumen": lambda d: str(d.get("nombre", "?")), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre, con su artículo"), req=True), c("para", tr("Para qué sirve")),
        c("sonido", tr("Cómo suena en la estantería"), "ref", ref="sonido"), c("sitio", tr("Su sitio, para recogerla"))]},
    "pieza_taller": {"titulo": tr("Pieza del taller"), "resumen": lambda d: tr('{get}: {get2} euros').format(get=d.get("nombre", "?"), get2=d.get("coste", 0)), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("coste", tr("Lo que cuesta pedirla"), "entero", tr("Con cero, no va en la estantería de tu taller."), minimo=0, maximo=1000000)]},
    "cliente_taller": {"titulo": tr("Cliente del taller"), "resumen": lambda d: str(d.get("nombre", "?")), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Quién es, con su artículo"), req=True),
        c("clase", tr("Cómo es"), "opcion", ops=CLIENTES, defecto="normal"), c("peso", tr("Cuánto viene"), "decimal", minimo=0, maximo=1000, defecto=10),
        c("paciencia", tr("Minutos que espera"), "decimal", tr("Sin valor, lo de serie."), minimo=0, maximo=1000),
        c("entra", tr("Cómo llega"), "textos"), c("extra", tr("Lo que dice al darle el presupuesto"), "textos"),
        c("contento", tr("Lo que dice contento"), "textos"), c("enfado", tr("Lo que dice enfadado"), "textos")]},
    "maquina_taller": {"titulo": tr("Máquina para tu taller"), "resumen": lambda d: tr('{get}: {get2} euros').format(get=d.get("nombre", "?"), get2=d.get("precio", 0)), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("elevador, diagnosis, cabina o grua: es lo que abre cada una.")),
        c("nombre", tr("Nombre, con su artículo"), req=True), c("precio", tr("Precio"), "entero", minimo=0, maximo=10000000), c("desc", tr("Qué abre"), "largo")]},
    "tarea_taller": {"titulo": tr("Tarea de entre coches"), "resumen": lambda d: str(d.get("pide") or d.get("tipo", "?")), "campos": [
        c("id", tr("Identificador"), req=True), c("tipo", tr("Qué tarea es"), "opcion", ops=TAREAS, defecto="telefono"),
        c("pide", tr("Lo que pide quien llama"), ayuda=tr("Solo en las del teléfono.")),
        c("franja", tr("Cuándo quiere la cita"), "opcion", ops=[("manana", tr("Por la mañana")), ("tarde", tr("Por la tarde"))], defecto="manana")]},
}
SECCIONES = [("talleres", tr("El oficio de mecánico: números y frases"), "ajuste_taller"), ("talleres_mapa", tr("Talleres del mapa"), "taller_mapa"),
             ("averias_taller", tr("Averías y trabajos del taller"), "averia_taller"), ("herramientas_taller", tr("Herramientas del taller"), "herramienta_taller"),
             ("piezas_taller", tr("Piezas del taller"), "pieza_taller"), ("clientes_taller", tr("Clientes del taller"), "cliente_taller"),
             ("maquinas_taller", tr("Máquinas para tu taller"), "maquina_taller"), ("tareas_taller", tr("Tareas de entre coches"), "tarea_taller")]


# ====================================================================== los mecánicos entre jugadores, en un servidor (taller_red.py)
from juego import taller_red    # noqa: E402

_G_RED_TALLER = tr("En el taller, el coche de otro jugador")
_G_RED_AVISO = tr("Los avisos de avería")
_G_RED_JUNTOS = tr("Trabajar juntos")
_NUMEROS_RED = {
    "metros_taller": (tr("Metros a los que tienen que estar del taller el coche, el cliente y el mecánico"), _G_RED_TALLER, "", 5, 200),
    "tarifa_base": (tr("Lo que cuesta como poco una reparación, en euros"), _G_RED_TALLER, tr("El servidor la multiplica por su propio por ciento y no pasa de su tope."), 0, 100000),
    "tarifa_punto": (tr("Euros por cada punto de daño del coche"), _G_RED_TALLER, "", 0, 10000),
    "tarifa_grande": (tr("Recargo de una reparación grande"), _G_RED_TALLER, "", 0, 100000),
    "dano_minimo": (tr("Daño desde el que hay algo que arreglar, por ciento"), _G_RED_TALLER, "", 0, 100),
    "dano_chapa": (tr("Daño desde el que la avería es de chapa, por ciento"), _G_RED_TALLER, "", 1, 100),
    "dano_grande": (tr("Daño desde el que la reparación es grande, por ciento"), _G_RED_JUNTOS, tr("En una reparación grande se puede unir otro mecánico."), 1, 100),
    "segundos_paso": (tr("Segundos que lleva como poco cada paso"), _G_RED_TALLER, tr("Así nadie termina una reparación de golpe con un juego trucado."), 0, 120),
    "espera_cliente": (tr("Segundos que espera un coche a que lo coja un mecánico"), _G_RED_TALLER, "", 30, 7200),
    "auxilio_base": (tr("Lo que cuesta como poco una asistencia en carretera"), _G_RED_AVISO, "", 0, 100000),
    "auxilio_punto": (tr("Euros por cada punto de daño, en la carretera"), _G_RED_AVISO, "", 0, 10000),
    "remolque_extra": (tr("Lo que cuesta de más remolcarlo a un taller"), _G_RED_AVISO, "", 0, 100000),
    "espera_aviso": (tr("Segundos que espera un aviso a que lo acepte alguien"), _G_RED_AVISO, tr("Después, sigue la grúa de siempre. Quien lleva el servidor puede poner otra cifra."), 10, 3600),
    "dano_aviso": (tr("Daño desde el que se puede pedir un mecánico, por ciento"), _G_RED_AVISO, tr("Con una rueda pinchada se puede siempre."), 0, 100),
    "metros_auxilio": (tr("Metros a los que el mecánico tiene que estar del coche"), _G_RED_AVISO, "", 5, 200),
    "auxilio_max": (tr("Segundos que puede durar una asistencia aceptada"), _G_RED_AVISO, tr("Si no se termina, se anula y se devuelve lo pagado."), 60, 7200),
    "parte_diagnostico": (tr("Cuántos pasos vale encontrar la avería, al repartir la paga"), _G_RED_JUNTOS, "", 0, 20),
    "juntos_max": (tr("Mecánicos que caben en un mismo coche"), _G_RED_JUNTOS, "", 2, 6),
    "grua_recargo": (tr("Recargo de la grúa de siempre cuando nadie acepta un aviso"), _G_RED_AVISO, tr("Se suma a lo que costaría reparar el coche en un taller."), 0, 100000),
    "metros_llegar": (tr("Metros a los que el mecánico ha llegado al coche"), _G_RED_AVISO, "", 3, 60),
}
_FRASES_RED = {
    "frases_cliente_espera": (tr("Dejas tu coche en el taller"), "{coche}, {taller}, {mecanicos} y {euros}"),
    "frases_cliente_cogido": (tr("El mecánico coge tu coche"), "{mecanico} y {coche}"),
    "frases_cliente_diagnostico": (tr("El mecánico encuentra la avería de tu coche"), "{mecanico} y {averia}"),
    "frases_cliente_paso": (tr("Un paso de la reparación de tu coche"), "{mecanico}, {paso}, {hechos} y {pasos}"),
    "frases_cliente_listo": (tr("Tu coche está listo"), "{mecanico} y {coche}"),
    "frases_cliente_ayuda": (tr("Otro mecánico se une a tu reparación"), "{mecanico}"),
    "frases_mecanico_llega": (tr("Llega a tu taller el coche de otro jugador"), "{cliente}, {coche}, {dano} y {euros}"),
    "frases_mecanico_coge": (tr("Coges el coche de otro jugador"), "{coche} y {cliente}"),
    "frases_mecanico_cobra": (tr("El servidor te paga"), "{euros} y {motivo}"),
    "frases_juntos": (tr("Te unes a un compañero"), "{companero}, {coche}, {cliente}, {mios} y {quedan}"),
    "frases_le_toca": (tr("Ese paso es de tu compañero"), "{companero}"),
    "frases_aviso": (tr("Te llega un aviso de avería"), "{cliente}, {coche}, {metros}, {direccion} y {euros}"),
    "frases_aviso_enviado": (tr("Pides un mecánico"), "{n}, {euros} y {remolque}"),
    "frases_aviso_aceptado": (tr("Alguien acepta tu aviso"), "{mecanico}"),
    "frases_aviso_nadie": (tr("Nadie acepta tu aviso"), ""),
    "frases_auxilio_vas": (tr("Aceptas un aviso"), "{cliente} y {coche}"),
    "frases_auxilio_llegas": (tr("Llegas al coche averiado"), "{coche} y {cliente}"),
    "frases_auxilio_arreglado": (tr("Te arreglan el coche en la carretera"), "{mecanico}"),
    "frases_auxilio_remolcado": (tr("Te dejan el coche en un taller"), "{mecanico} y {taller}"),
    "frases_remolcando": (tr("Se llevan tu coche con la grúa"), "{mecanico}"),
    "frases_grua_siempre": (tr("La grúa de siempre"), ""),
}


def _campos_red(aj):
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, grupo, ayuda, minimo, maximo = _NUMEROS_RED[k]
        campos.append(c(k, e, "entero", ayuda, minimo=minimo, maximo=maximo, grupo=grupo, defecto=int(serie)))
    for k in aj._l:
        e, huecos = _FRASES_RED[k]
        campos.append(c(k, e, "textos", (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos else "")).strip(), grupo=tr("Frases")))
    return campos


ESQUEMAS["ajuste_taller_red"] = {"titulo": tr("Mecánicos entre jugadores, en un servidor"),
                                 "resumen": lambda d: tr('{a} euros y {b} por punto de daño').format(a=d.get("tarifa_base", 40), b=d.get("tarifa_punto", 6)),
                                 "campos": _campos_red(taller_red.AJ)}
SECCIONES.append(("talleres_en_linea", tr("Mecánicos entre jugadores, en un servidor"), "ajuste_taller_red"))


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "congregaciones"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
