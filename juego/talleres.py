"""El oficio de mecánico y tu propio taller (issue 72, versión 1.8.1).

Los siete talleres de los mapas (Talleres El Chispas, Chapa y Pintura Arcoíris, Taller Costa, Talleres La Vagoneta,
Talleres Campus, Neumáticos La Marina y el Taller agrícola Hermanos Pardo) y Neumáticos Hierro, el que se compra, tienen
desde esta versión un turno de mecánico que se juega (menus_taller.py):

- Los coches entran de uno en uno. El cliente cuenta la avería con sus palabras y la encuentras tú: arrancar y escuchar
  (el golpeteo de las bielas, el silbido del turbo, el fallo de encendido, el chirrido de la correa), una prueba corta por
  la calle (los frenos, el rodamiento, la caja, la suspensión), la máquina de diagnosis que pita un código, o mirar y
  tocar. Un mal diagnóstico cuesta tiempo y enfada al cliente.
- La reparación se juega: el elevador, la herramienta y la pieza buenas, elegidas de oído en las estanterías, desmontar
  en orden y volver a montar. Trabajos pequeños y grandes, chapa y pintura en la de chapa y tractores en Hermanos Pardo.
- Entre coche y coche: coger el teléfono y dar cita, el pedido de recambios, recoger las herramientas y ayudar a un
  compañero. Y clientes de varios tipos, como en el mostrador (dependiente.py): con prisa, quien lo quiere barato, quien
  no se cree el precio, una persona mayor y un pandillero que lo quiere «ya y gratis».
- Paga base y prima por lo bien hecho y los clientes contentos; un contrato fijo de los talleres (empleos_fijos,
  «talleres»: aprendiz, mecánico, oficial de primera y jefe de taller); y la mano con la mecánica sube con la práctica,
  sumada a lo que enseñan los libros de la biblioteca: lo que te cobran en un taller baja (biblioteca.factor_taller).
- El servicio de grúa (trabajos.py) lleva además coches averiados en la carretera: arreglarlos allí o remolcarlos.
- Tu propio taller (uno tomado que llevas tú, locales.py, o Neumáticos Hierro comprado): el mismo turno con el dinero
  para ti, mecánicos contratados, máquinas que abren trabajos (elevador, diagnosis, cabina de pintura y grúa), piezas,
  precios y fama; las mejoras del taller de tuneo montadas por ti; restaurar chatarra del desguace; y de noche, el
  desguace clandestino, con su riesgo de redada.

Todo se apaga con la opción «El oficio de mecánico y tu taller»: entonces los talleres son lo que eran y queda el trabajo
rápido de ayudante de mecánico en la oficina de empleo, que con la opción también se puede elegir en el taller. En un
servidor en línea el turno de mecánico funciona (la nómina del contrato la lleva el servidor, la prima es un encargo que
reconoce con su tope y en mitad del turno quedas a salvo); tu propio taller, como cualquier local que llevas, es solo sin
conexión. Los números, las frases y las listas están en talleres.json.
"""
from .i18n import tr
from .formato import euros
import random

from .ajustes import Ajustes

EMPLEO = "talleres"                # el contrato fijo de los talleres, en empleos_fijos (vida.json)

AJ = Ajustes("talleres", {
    # el turno
    "coches_min": 3, "coches_max": 4, "turno_horas": 8, "sueldo_turno": 95, "prima_bien": 12, "prima_contento": 8, "propina_max": 10,
    "min_motor": 5, "min_carretera": 15, "min_diagnosis": 8, "min_vista": 4, "min_mal_diagnostico": 25, "min_mal_paso": 10, "min_herramienta": 3,
    "min_explicar": 15, "min_tarea": 15, "min_pedir_pieza": 30, "paciencia": 120, "paciencia_prisa": 60, "prob_tarea": 60, "diagnosticos_max": 3,
    "nota_mal_diagnostico": 25, "nota_mal_paso": 8, "nota_mala_herramienta": 4, "nota_tarea": 6, "nota_buena": 70, "nota_mala": 40,
    "practica_buena": 2, "practica_mala": 0.5, "pista_mecanica": 60, "pista_aprendiz": 40, "pista_oficial": 75, "prestigio_mayor": 1, "prestigio_engano": 3,
    "pandillero_paga": 45, "pandillero_dano": 8, "desguace_pct": 60, "descuento_pct": 10, "prisa_promesa": 30,
    # tu taller
    "piezas_pct": 35, "en_persona_pct": 130, "precios_bajos": 15, "precios_altos": 20, "piezas_tope": 6, "pieza_coste": 30,
    "fama_inicial": 50, "fama_contento": 2, "fama_enfado": 3, "fama_mal": 2, "fama_baja": 1, "coches_fama": 70,
    "mecanico_sueldo": 70, "mecanico_rinde": 140, "mecanicos_max": 4, "mecanico_pct": 60,
    "mejora_piezas_pct": 55, "propio_piezas_pct": 40, "tuneo_pct": 30,
    # la grúa
    "grua_averia_pct": 50, "paga_auxilio": 90, "prima_auxilio": 40, "paga_remolque": 120, "remolque_tuyo": 150,
    # restaurar
    "chatarra_pct": 38, "restaurar_piezas_pct": 12, "restaurado_pct": 115, "concesionario_pct": 100,
    # el lado oscuro
    "noche_desde": 22, "noche_hasta": 6, "repintar_precio": 400, "repintar_sin_cabina": 700, "calor_repintar": 6, "calor_sin_cabina": 9,
    "despiece_pct": 35, "calor_despiece": 8, "calor_exportar": 5, "exportar_quita": 3, "exportar_precio": 250, "calor_baja": 2,
    "redada_calor": 1.5, "redada_multa": 2500, "precinto_dias": 3, "redada_prestigio": 5,
}, {
    "frases_inicio": [tr("Te pones el mono en {taller}. Huele a aceite y a goma caliente, y en la radio suena una canción de las de siempre.")],
    "frases_inicio_propio": [tr("Levantas la persiana de {taller}. Es tu taller: lo que entre hoy, lo cobras tú.")],
    "frases_llega": [tr("Entra un {coche} y se para delante del portón.")],
    "frases_llega_tractor": [tr("Entra un tractor traqueteando por el camino y se para junto al portón.")],
    "frases_sin_coches": [tr("No entra nadie más: es la hora de recoger.")],
    "frases_motor_bien": [tr("Arrancas y escuchas: el motor suena redondo, sin nada raro.")],
    "frases_motor_mal": [tr("Arrancas y escuchas con atención: ahí está, eso no es normal.")],
    "frases_carretera_bien": [tr("En marcha va bien: ni ruidos, ni golpes, ni tirones.")],
    "frases_carretera_mal": [tr("Sales a dar una vuelta corta. En marcha, ahí está el ruido.")],
    "frases_diagnosis_codigo": [tr("Enchufas la máquina de diagnosis. Pita y en la pantalla sale un código: {codigo}. {texto}")],
    "frases_diagnosis_nada": [tr("La máquina de diagnosis pita una vez y dice: sin códigos de error. No es nada eléctrico.")],
    "frases_vista_bien": [tr("Miras y tocas por todas partes: a la vista, todo en orden.")],
    "frases_pista_oido": [tr("Con lo que sabes de mecánica, te suena a {averia}.")],
    "frases_diagnostico_bien": [tr("Bien visto: el fallo está justo ahí.")],
    "frases_diagnostico_mal": [tr("Desmontas lo que crees, pero no era eso. Vuelves a montarlo y has perdido un buen rato.")],
    "frases_diagnostico_se_va": [tr("«Llevo aquí toda la mañana y no sabéis ni lo que tiene». Se lleva el coche a otro taller.")],
    "frases_presupuesto": [tr("Le dices lo que hay que hacer: {trabajo}, {euros}.")],
    "frases_acepta": [tr("«Venga, adelante».")],
    "frases_no_acepta": [tr("«Pues mira, me lo pienso». Se va con el coche sin arreglar.")],
    "frases_elevar": [tr("Pones el coche en el elevador y lo subes a la altura del pecho.")],
    "frases_bajar": [tr("Bajas el elevador hasta que las ruedas tocan el suelo.")],
    "frases_sin_elevador": [tr("Esto no se hace en el suelo: hace falta un elevador.")],
    "frases_elevar_antes": [tr("Primero sube el coche al elevador: tecla E.")],
    "frases_bajar_antes": [tr("Baja antes el coche del elevador: tecla E.")],
    "frases_herramienta_mal": [tr("Con {herramienta} esto no sale. Busca la buena en la estantería: tecla H.")],
    "frases_sin_herramienta": [tr("No llevas ninguna herramienta en la mano: busca la buena en la estantería, tecla H.")],
    "frases_pieza_mal": [tr("{pieza} no es lo que lleva este coche. Busca la buena en la estantería de piezas: tecla P.")],
    "frases_sin_pieza": [tr("Para montar te falta la pieza nueva: búscala en la estantería de piezas, tecla P.")],
    "frases_sin_existencias": [tr("En tu estantería no queda {pieza}. La pides al almacén de recambios: llega en media hora y cuesta {euros}.")],
    "frases_paso_bien": [tr("{paso}. Hecho.")],
    "frases_paso_mal": [tr("Eso todavía no se puede: hay que hacer otra cosa antes. Pierdes un rato.")],
    "frases_desmontado": [tr("Todo desmontado: ya ves la pieza gastada. Ahora a montar.")],
    "frases_montado": [tr("Todo montado y apretado. Falta probarlo: Intro.")],
    "frases_prueba_final": [tr("Arrancas y lo pruebas: suena como debe. Listo para entregar.")],
    "frases_entrega": [tr("Le das las llaves a {cliente}. {dice}")],
    "frases_cobras": [tr("Cobras {euros}.")],
    "frases_tarea_telefono": [tr("Suena el teléfono del taller. Al otro lado: «{pide}».")],
    "frases_tarea_pedido": [tr("Hay que hacer el pedido de recambios: mira qué pieza queda menos en el estante.")],
    "frases_tarea_herramientas": [tr("El banco está lleno de herramientas tiradas: hay que devolver cada una a su sitio.")],
    "frases_tarea_companero": [tr("{companero} te grita desde el foso: «¡Pásame lo de {para}!».")],
    "frases_tarea_bien": [tr("Hecho, y bien hecho.")],
    "frases_tarea_mal": [tr("Eso no era. {companero} resopla.")],
    "frases_fin": [tr("Fin del turno: {coches} coches arreglados, {contentos} clientes contentos. Cobras {euros}. Son las {hora}.")],
    "frases_fin_contrato": [tr("Fin del turno: {coches} coches arreglados y {contentos} clientes contentos. El turno cuenta para tu nómina, y te llevas {euros} de prima y propinas. Son las {hora}.")],
    "frases_fin_propio": [tr("Cierras tu taller: {coches} coches arreglados, {contentos} clientes contentos y {euros} para ti. Son las {hora}.")],
    "frases_nota_buena": [tr("«Así da gusto», te dice {jefe}.")],
    "frases_nota_mala": [tr("«Mañana fíjate más, ¿eh?», te dice {jefe}.")],
    "frases_mejora_montada": [tr("{mejora} montado en tu {coche}. Te ha costado {euros} de piezas, en vez de lo que te cobran en un taller.")],
    "frases_restauracion_fase": [tr("{fase} de la restauración del {coche}: hecho. Queda {quedan}.")],
    "frases_restauracion_lista": [tr("El {coche} está restaurado: parece recién salido de fábrica.")],
    "frases_chatarra": [tr("Te traen del desguace un {coche} hecho polvo por {euros}. Lo dejan en un rincón de tu taller.")],
    "frases_repintar": [tr("De noche, con la persiana bajada, le das color nuevo, le cambias las placas y le haces papeles. El {coche} ya es otro, y tuyo.")],
    "frases_despiece": [tr("Con la persiana bajada, el {coche} se queda en piezas sueltas en dos horas. Te dan {euros} en billetes que no puedes justificar.")],
    "frases_exportar": [tr("Dejas el {coche} como nuevo y le cambias los números del bastidor. En la nave del puerto, la aduana mirará menos.")],
    "frases_redada": [tr("Redada en {taller}: la policía encuentra placas, papeles falsos y piezas de coches robados. Multa de {euros} y el taller precintado {dias} días.")],
    "frases_calor": [tr("En el barrio se comenta que en {taller} entran coches de noche.")],
    "frases_auxilio": [tr("Un {coche} averiado en la cuneta, con las luces de emergencia. {conductor}: «{sintoma}».")],
    "frases_auxilio_arreglado": [tr("Lo arreglas allí mismo, en la cuneta. El conductor te da la mano: «Me has salvado el día».")],
    "frases_auxilio_no": [tr("Esto no se arregla en la cuneta: hay que llevarlo al taller.")],
    "frases_auxilio_enganchado": [tr("Enganchas el {coche} con el cabrestante. Llévalo a {taller}.")],
    "frases_auxilio_entregado": [tr("Dejas el {coche} a la puerta de {taller}.")],
    "frases_auxilio_tuyo": [tr("Dejas el {coche} en tu taller: el próximo turno entra el primero, y lo cobras tú.")],
    "conductores": [tr("Un señor con corbata")],
    "sitios": [tr("el panel de la pared"), tr("el carro de las llaves"), tr("el cajón de abajo")],
}, cero=("prima_bien", "prima_contento", "propina_max", "min_motor", "min_carretera", "min_diagnosis", "min_vista", "min_mal_diagnostico", "min_mal_paso",
         "min_herramienta", "min_explicar", "min_tarea", "min_pedir_pieza", "prob_tarea", "nota_mal_diagnostico", "nota_mal_paso", "nota_mala_herramienta",
         "nota_tarea", "practica_buena", "practica_mala", "prestigio_mayor", "prestigio_engano", "pandillero_dano", "descuento_pct", "piezas_pct",
         "en_persona_pct", "precios_bajos", "precios_altos", "pieza_coste", "fama_contento", "fama_enfado", "fama_mal", "fama_baja", "mecanico_sueldo",
         "grua_averia_pct", "prima_auxilio", "remolque_tuyo", "restaurar_piezas_pct", "calor_repintar", "calor_sin_cabina", "calor_despiece",
         "calor_exportar", "exportar_quita", "exportar_precio", "calor_baja", "redada_calor", "redada_multa", "redada_prestigio", "noche_hasta",
         "propio_piezas_pct", "mejora_piezas_pct", "pandillero_paga", "tuneo_pct"))

CLASES_AVERIA = ("pequena", "grande", "chapa", "tractor", "tuneo", "propia", "restauracion", "domicilio", "campo")      # las dos últimas, a domicilio (1.8.4, mecanico_mas.py)
PRUEBAS = ("motor", "carretera", "diagnosis", "vista")
CLASES_CLIENTE = ("normal", "prisa", "barato", "desconfiado", "mayor", "pandillero")
TIPOS_TAREA = ("telefono", "pedido", "herramientas", "companero")
ESPECIALIDADES = ("general", "chapa", "neumaticos", "agricola")
FASES_RESTAURACION = ("rest_chapa", "rest_motor", "rest_pintura", "rest_interior")
PRECIOS = ("bajos", "normales", "altos")

# ---------------------------------------------------------------------- lo de serie, por si faltan los datos
_AVERIAS_SERIE = [{"id": "pastillas", "nombre": tr("Pastillas de freno gastadas"), "trabajo": tr("Cambio de pastillas de freno"), "clase": "pequena",
                   "sintomas": [tr("Me chirría muchísimo al frenar.")], "pruebas": ["carretera"], "sonido": "averia_pastillas", "herramienta": "llave_impacto",
                   "pieza": "pastillas", "desmontar": [tr("Quitar la rueda"), tr("Soltar la pinza de freno"), tr("Sacar las pastillas gastadas")],
                   "montar": [tr("Poner las pastillas nuevas"), tr("Montar la pinza de freno"), tr("Poner la rueda")], "precio": 90, "minutos": 45}]
_HERRAMIENTAS_SERIE = [{"id": "llave_impacto", "nombre": tr("La llave de impacto"), "para": tr("las tuercas de las ruedas"), "sonido": "llave_impacto", "sitio": tr("el panel de la pared")}]
_PIEZAS_SERIE = [{"id": "pastillas", "nombre": tr("Pastillas de freno"), "coste": 30}]
_CLIENTES_SERIE = [{"id": "normal", "nombre": tr("El cliente"), "clase": "normal", "peso": 1, "entra": [tr("Se baja un vecino del barrio, con las llaves en la mano.")],
                    "contento": [tr("«Perfecto, muchas gracias. Volveré».")], "enfado": [tr("«Vaya servicio», murmura, y se va.")]}]

from . import mecanico_mas  # noqa: E402,F401  (más formas de trabajar y dejar las herramientas, 1.8.4: apunta sus ajustes al cargarse)

TALLERES = []
_POR_LUGAR = {}
AVERIAS = []
_AVERIA = {}
HERRAMIENTAS = []
_HERRAMIENTA = {}
PIEZAS = []
_PIEZA = {}
CLIENTES = []
MAQUINAS = []
_MAQUINA = {}
TAREAS = []


def _num(v, serie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return float(serie)


def _textos(v):
    return [str(x) for x in v if str(x).strip()] if isinstance(v, list) else []


def _paso(x):
    """Un paso de una reparación: {"texto", "sonido"}. En los datos puede ser un texto suelto."""
    if isinstance(x, dict) and str(x.get("texto", "")).strip():
        return {"texto": str(x["texto"]), "sonido": str(x.get("sonido") or "")}
    if isinstance(x, str) and x.strip():
        return {"texto": x, "sonido": ""}
    return None


def configurar(datos):
    TALLERES.clear()
    _POR_LUGAR.clear()
    for d in datos.get("talleres_mapa") or []:
        if not isinstance(d, dict) or not d.get("id") or not d.get("lugar"):
            continue
        t = {"id": str(d["id"]), "lugar": str(d["lugar"]), "especialidad": d.get("especialidad") if d.get("especialidad") in ESPECIALIDADES else "general",
             "jefe": str(d.get("jefe") or ""), "companero": str(d.get("companero") or ""),
             "maquinas": [x for x in _textos(d.get("maquinas"))], "clases": [x for x in _textos(d.get("clases")) if x in CLASES_AVERIA] or ["pequena"]}
        TALLERES.append(t)
        _POR_LUGAR[t["lugar"]] = t
    AVERIAS.clear()
    _AVERIA.clear()
    for d in datos.get("averias_taller") or _AVERIAS_SERIE:
        if not isinstance(d, dict) or not d.get("id") or not d.get("nombre"):
            continue
        desm = [x for x in (_paso(y) for y in d.get("desmontar") or []) if x]
        mont = [x for x in (_paso(y) for y in d.get("montar") or []) if x]
        if not desm or not mont:
            continue
        a = {"id": str(d["id"]), "nombre": str(d["nombre"]), "trabajo": str(d.get("trabajo") or d["nombre"]),
             "clase": d.get("clase") if d.get("clase") in CLASES_AVERIA else "pequena", "sintomas": _textos(d.get("sintomas")) or [str(d["nombre"])],
             "pruebas": [x for x in _textos(d.get("pruebas")) if x in PRUEBAS], "sonido": str(d.get("sonido") or ""),
             "codigo": str(d.get("codigo") or ""), "codigo_txt": str(d.get("codigo_txt") or ""), "vista": str(d.get("vista") or ""),
             "sonido_vista": str(d.get("sonido_vista") or ""),
             "herramienta": str(d.get("herramienta") or ""), "pieza": str(d.get("pieza") or ""), "desmontar": desm, "montar": mont,
             "precio": max(0, int(_num(d.get("precio"), 50))), "minutos": max(5, int(_num(d.get("minutos"), 30))),
             "requiere": str(d.get("requiere") or ""), "mejora": str(d.get("mejora") or ""), "niveles": _niveles(d.get("niveles"))}
        AVERIAS.append(a)
        _AVERIA[a["id"]] = a
    HERRAMIENTAS.clear()
    _HERRAMIENTA.clear()
    for d in datos.get("herramientas_taller") or _HERRAMIENTAS_SERIE:
        if isinstance(d, dict) and d.get("id") and d.get("nombre"):
            h = {"id": str(d["id"]), "nombre": str(d["nombre"]), "para": str(d.get("para") or ""), "sonido": str(d.get("sonido") or "carraca"),
                 "sitio": str(d.get("sitio") or "")}
            HERRAMIENTAS.append(h)
            _HERRAMIENTA[h["id"]] = h
    PIEZAS.clear()
    _PIEZA.clear()
    for d in datos.get("piezas_taller") or _PIEZAS_SERIE:
        if isinstance(d, dict) and d.get("id") and d.get("nombre"):
            x = {"id": str(d["id"]), "nombre": str(d["nombre"]), "coste": max(0, int(_num(d.get("coste"), 0)))}
            PIEZAS.append(x)
            _PIEZA[x["id"]] = x
    CLIENTES.clear()
    for d in datos.get("clientes_taller") or _CLIENTES_SERIE:
        if isinstance(d, dict) and d.get("id") and d.get("clase", "normal") in CLASES_CLIENTE:
            CLIENTES.append({"id": str(d["id"]), "nombre": str(d.get("nombre") or tr("El cliente")), "clase": d.get("clase", "normal"),
                             "peso": max(0.0, _num(d.get("peso"), 1)), "paciencia": _num(d.get("paciencia"), 0),
                             "entra": _textos(d.get("entra")), "extra": _textos(d.get("extra")), "contento": _textos(d.get("contento")), "enfado": _textos(d.get("enfado"))})
    if not CLIENTES:
        CLIENTES.extend(_CLIENTES_SERIE)
    MAQUINAS.clear()
    _MAQUINA.clear()
    for d in datos.get("maquinas_taller") or []:
        if isinstance(d, dict) and d.get("id") and d.get("nombre"):
            m = {"id": str(d["id"]), "nombre": str(d["nombre"]), "precio": max(0, int(_num(d.get("precio"), 1000))), "desc": str(d.get("desc") or "")}
            MAQUINAS.append(m)
            _MAQUINA[m["id"]] = m
    TAREAS.clear()
    for d in datos.get("tareas_taller") or []:
        if isinstance(d, dict) and d.get("id") and d.get("tipo") in TIPOS_TAREA:
            TAREAS.append({"id": str(d["id"]), "tipo": d["tipo"], "pide": str(d.get("pide") or ""), "franja": "tarde" if d.get("franja") == "tarde" else "manana"})
    mecanico_mas.configurar(datos)                              # las llamadas a domicilio, las chapuzas y tu caja de herramientas (1.8.4)


# ====================================================================== consultas
def activo(p):
    return bool(p.cfg["vida_talleres"]) and bool(AVERIAS)


def averia(ident):
    return _AVERIA.get(ident)


def _niveles(v):
    """Lo que cambia en cada nivel de una mejora de tuneo: su pieza y, si los trae, su herramienta y sus pasos. Sin valor, todos iguales."""
    out = []
    for d in v if isinstance(v, list) else []:
        if isinstance(d, dict):
            out.append({"pieza": str(d.get("pieza") or ""), "herramienta": str(d.get("herramienta") or ""), "desmontar": [x for x in (_paso(y) for y in d.get("desmontar") or []) if x],
                        "montar": [x for x in (_paso(y) for y in d.get("montar") or []) if x]})
    return out


def averia_nivel(a, n):
    """El trabajo de tuneo para montar el nivel n (desde 1): con la pieza y los pasos de ese nivel, si los trae."""
    niv = a.get("niveles") or []
    if not niv:
        return a
    x = niv[max(0, min(len(niv), int(n)) - 1)]
    return dict(a, pieza=x["pieza"] or a["pieza"], herramienta=x["herramienta"] or a["herramienta"], desmontar=x["desmontar"] or a["desmontar"], montar=x["montar"] or a["montar"])


def herramienta(ident):
    return _HERRAMIENTA.get(ident)


def pieza(ident):
    return _PIEZA.get(ident)


def maquina(ident):
    return _MAQUINA.get(ident)


def info(l):
    """Lo que se sabe de un taller del mapa: especialidad, jefe, compañero, máquinas y qué trabajos entran. Uno que no esté
    en los datos es un taller general con elevador."""
    lid = getattr(l, "id", l)
    return _POR_LUGAR.get(lid) or {"id": str(lid), "lugar": str(lid), "especialidad": "general", "jefe": "", "companero": "",
                                   "maquinas": ["elevador"], "clases": ["pequena", "grande"]}


def es_taller(p, l):
    """¿Es un taller donde se trabaja de mecánico (los siete del mapa, Neumáticos Hierro y cualquier otro de tipo taller)?"""
    return l is not None and activo(p) and (l.tipo == "taller" or l.id in _POR_LUGAR)


def es_mio(p, l):
    """¿Es un taller tuyo que llevas tú: tomado y llevado en persona, o comprado (como Neumáticos Hierro)?"""
    if l is None or p.en_servidor:
        return False
    from . import locales
    c = locales.clase_de(p, l) or {}
    if c.get("id") != "taller" and l.tipo != "taller":
        return False
    if l.id in p.j.propiedades:
        return True
    e = locales.estado(p, l)
    return bool(e and e.get("modo") == "propio")


def mios(p):
    return [l for l in p.lugares.values() if (l.tipo == "taller" or l.id in _POR_LUGAR) and es_mio(p, l)]


def hueco(texto, **kw):
    from .ajustes import quien_es
    for k, v in kw.items():
        texto = texto.replace("{" + k + "}", str(v))
    return quien_es(texto)


def paso_txt(x):
    return x["texto"] if isinstance(x, dict) else str(x)


def averias_de(clases, vehiculo="coche"):
    """Las averías que pueden entrar en un taller según sus clases de trabajo. Los tractores, solo en el agrícola."""
    return [a for a in AVERIAS if a["clase"] in clases and (a["clase"] != "tractor" or vehiculo == "tractor")]


class Talleres:
    """Mixin de Partida."""

    def talleres_iniciar(self):
        pass

    def tal(self):
        d = self.j.talleres
        if not isinstance(d, dict):
            d = self.j.talleres = {}
        d.setdefault("practica", 0.0)       # la mano con la mecánica que da trabajar, de 0 a 100
        d.setdefault("mios", {})            # {lugar: estado de tu taller}
        d.setdefault("arreglados", 0)
        return d

    def tal_mio(self, l):
        """El estado de un taller tuyo: máquinas, mecánicos, precios, piezas, fama, el calor del desguace clandestino,
        el precinto, las restauraciones y los coches que te ha traído tu grúa."""
        mios = self.tal()["mios"]
        e = mios.get(l.id)
        if not isinstance(e, dict):
            e = mios[l.id] = {}
        e.setdefault("maquinas", [])
        e.setdefault("mecanicos", 0)
        e.setdefault("precios", "normales")
        e.setdefault("piezas", {x["id"]: AJ.entero("piezas_tope") for x in PIEZAS if x["coste"] > 0})
        e.setdefault("fama", float(AJ("fama_inicial")))
        e.setdefault("calor", 0.0)
        e.setdefault("precinto", 0)
        e.setdefault("restauraciones", [])
        e.setdefault("cola", [])
        e.setdefault("en_persona", -1)
        return e

    # ------------------------------------------------------------------ la mano con la mecánica
    def tal_mecanica(self):
        """Lo que sabes de mecánica, de 0 a 100: lo que da la práctica en el taller más lo que enseñan los libros."""
        from . import biblioteca
        return max(0.0, min(100.0, _num(self.tal().get("practica"), 0) + biblioteca.saber(self, "mecanica")))

    def tal_practicar(self, n):
        d = self.tal()
        d["practica"] = round(max(0.0, min(100.0, _num(d.get("practica"), 0) + n)), 2)
        return d["practica"]

    def tal_mecanica_txt(self):
        return tr("Tu mano con la mecánica: {n} de 100. Con la práctica en el taller y los libros, lo que te cobran por reparar tus vehículos baja.").format(n=int(self.tal_mecanica()))

    # ------------------------------------------------------------------ el contrato
    def tal_puesto(self):
        """El puesto en los talleres (0 aprendiz, 1 mecánico, 2 oficial de primera, 3 jefe de taller), o -1 si no trabajas en ellos."""
        ct = self.j.contrato
        if not ct or ct.get("empleo") != EMPLEO:
            return -1
        return int(ct.get("puesto", 0))

    def tal_calidad(self, nota):
        """La nota del turno cuenta en tu evaluación: se mezcla con la calidad del turno que acaba de apuntarse."""
        ct = self.j.contrato
        if ct and ct.get("empleo") == EMPLEO and ct.get("calidad"):
            ct["calidad"][-1] = max(0.0, min(100.0, 0.4 * ct["calidad"][-1] + 0.6 * float(nota)))

    # ------------------------------------------------------------------ máquinas y fama
    def tal_maquinas(self, l):
        """Las máquinas que hay en un taller: las del taller del mapa, o las que has comprado en el tuyo."""
        if es_mio(self, l):
            return list(self.tal_mio(l)["maquinas"])
        return list(info(l)["maquinas"])

    def tal_clases(self, l):
        """Qué trabajos entran en un taller. En el tuyo, los que abren tus máquinas, y el tuneo."""
        if es_mio(self, l):
            maq = self.tal_mio(l)["maquinas"]
            clases = ["pequena", "tuneo"] + (["grande"] if "elevador" in maq else []) + (["chapa"] if "cabina" in maq else [])
            return clases + (["tractor"] if "tractor" in info(l)["clases"] else [])
        return list(info(l)["clases"])

    def tal_fama(self, l):
        return float(self.tal_mio(l)["fama"])

    def tal_cambiar_fama(self, l, n):
        e = self.tal_mio(l)
        e["fama"] = max(0.0, min(100.0, float(e["fama"]) + n))
        return e["fama"]

    def tal_fama_txt(self, l):
        f = self.tal_fama(l)
        return (tr("el mejor taller de la zona") if f >= 85 else tr("con muy buena fama") if f >= 65 else tr("normal") if f >= 40
                else tr("con mala fama") if f >= 20 else tr("de los que se habla mal"))

    def tal_es_noche(self):
        h = self.reloj / 60.0
        return h >= AJ("noche_desde") or h < AJ("noche_hasta")

    def tal_precintado(self, l):
        """Días que le quedan al precinto de la policía, o 0."""
        return max(0, int(self.tal_mio(l).get("precinto", 0)) - self.dia) if es_mio(self, l) else 0

    def tal_motivo_turno(self, l):
        """Por qué no puedes hacer un turno de mecánico ahora, o cadena vacía."""
        j = self.j
        if j.veh:
            return tr("Bájate antes del vehículo.")
        if j.estrellas:
            return tr("Con la policía buscándote no te dejan ni ponerte el mono.")
        if self.mision:
            return tr("Ahora estás con una misión.")
        if self.trabajo:
            return tr("Termina antes lo que tienes entre manos.")
        if es_mio(self, l):
            if self.tal_precintado(l):
                return tr("Tu taller está precintado por la policía: quedan {n} días.").format(n=self.tal_precintado(l))
            if self.tal_mio(l)["en_persona"] == self.dia:
                return tr("Hoy ya has llevado tu taller en persona. Vuelve mañana.")
            return ""
        if j.jornada_dia == self.dia:
            return tr("Hoy ya has trabajado una jornada. Vuelve mañana.")
        return ""

    # ------------------------------------------------------------------ cada medianoche
    def dia_talleres(self):
        """Cada medianoche, en tus talleres: lo que hacen los mecánicos contratados, la fama que vuelve poco a poco, el calor
        del desguace clandestino que baja y, si te has pasado, la redada."""
        if self.en_servidor or not activo(self):
            return
        for l in mios(self):
            e = self.tal_mio(l)
            base = AJ("fama_inicial")
            f = float(e["fama"])
            e["fama"] = f + (AJ("fama_baja") * 0.5 if f < base else -AJ("fama_baja") * 0.25 if f > base else 0.0)
            n = int(e.get("mecanicos", 0))
            if n > 0 and not self.tal_precintado(l):
                bruto = n * AJ("mecanico_rinde") * (0.5 + float(e["fama"]) / 100.0) * (1.0 + (0.25 if "elevador" in e["maquinas"] else 0.0))
                bruto *= self.sis.clientela.factor_taller(l, e, n)     # gastan piezas de tu estantería: sin piezas, menos (1.8.6)
                neto = int(bruto * AJ("mecanico_pct") / 100.0 - n * AJ("mecanico_sueldo"))
                if neto > 0:
                    self.j.banco += neto
                    self.j.stats["dinero_ganado"] += neto
                    self.decir(tr("Tus mecánicos de {taller} han dejado {euros} en el banco, ya con sus sueldos pagados.").format(taller=l.nombre, euros=euros(neto)))
                elif neto < 0:
                    self.j.banco += neto
                    self.decir(tr("En {taller} hoy ha entrado poco trabajo: los sueldos de tus mecánicos te cuestan {euros}.").format(taller=l.nombre, euros=euros(-neto)))
            calor = float(e.get("calor", 0.0))
            if calor > 0:
                if random.random() * 100 < calor * AJ("redada_calor"):
                    self.tal_redada(l)
                else:
                    e["calor"] = max(0.0, calor - AJ("calor_baja"))
                    if e["calor"] >= 15 and random.random() < 0.3:
                        self.decir(AJ.frase("frases_calor", taller=l.nombre))

    def tal_redada(self, l):
        e = self.tal_mio(l)
        multa = AJ.entero("redada_multa")
        self.imp_multa(multa)
        e["precinto"] = self.dia + AJ.entero("precinto_dias")
        e["calor"] = 0.0
        self.imp_pillado(tr("Desguace clandestino de coches robados"), 2, AJ("redada_prestigio"))
        self.j.stats["redadas_taller"] = self.j.stats.get("redadas_taller", 0) + 1
        self.son("redada", cat="interfaz")
        self.decir(AJ.frase("frases_redada", taller=l.nombre, euros=euros(multa), dias=AJ.entero("precinto_dias")))

    def tal_calentar(self, l, n):
        e = self.tal_mio(l)
        e["calor"] = float(e.get("calor", 0.0)) + n
        return e["calor"]
