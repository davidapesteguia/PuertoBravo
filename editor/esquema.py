"""Esquema de todo lo que puede contener un mod.

Cada sección del editor y cada formulario se generan a partir de estas definiciones, así que
añadir aquí un campo lo añade al editor, a la validación y a la ayuda de Ctrl+H.

Tipos de campo:
  texto, largo, entero, decimal, si_no, opcion (lista fija), ref (identificador de otra cosa),
  refs (varios identificadores), textos (una línea por elemento), par (dos números),
  lista (elementos con su propio formulario) y objeto (un formulario dentro de otro).
"""

from juego.i18n import tr
from juego.extras import AGUAS
TIPOS_LUGAR = [
    ("monumento", tr("Monumento o sitio de interés, solo descripción")), ("casa", tr("Vivienda que se puede comprar")),
    ("negocio", tr("Negocio que da ingresos")), ("armeria", tr("Armería")), ("tienda", tr("Tienda")), ("farmacia", tr("Farmacia")),
    ("comida", tr("Bar o restaurante")), ("pizzeria", tr("Pizzería con trabajo de repartidor")), ("hospital", tr("Hospital")),
    ("comisaria", tr("Comisaría")), ("taller", tr("Taller de reparación y pintura")), ("desguace", tr("Desguace")),
    ("casino", tr("Casino")), ("bar", tr("Bar de Encarna")), ("taberna", tr("Taberna con dados, guardaespaldas y contratos")),
    ("taxi", tr("Parada de taxis")), ("carrera", tr("Salida de carreras")), ("periodico", tr("Periódico")), ("banco", tr("Banco")),
    ("loteria", tr("Lotería")), ("empenos", tr("Casa de empeños")), ("pescaderia", tr("Lonja o pescadería")),
    ("gimnasio", tr("Gimnasio")), ("ropa", tr("Tienda de ropa")), ("cine", tr("Cine")), ("hotel", tr("Hotel")),
    ("concesionario", tr("Concesionario de vehículos")), ("nautica", tr("Náutica, venta de barcos")),
    ("estacion", tr("Estación de autobuses")), ("salida", tr("Salida por carretera a otra localidad")),
    ("embarcadero", tr("Embarcadero, de tierra al mar")), ("muelle", tr("Muelle, del mar a tierra")),
    ("helipuerto", tr("Helipuerto")), ("tranvia", tr("Parada de tranvía, para moverse dentro de la ciudad")),
    ("tren", tr("Estación de tren, a otras localidades por tierra")), ("aeropuerto", tr("Aeropuerto o aeródromo: vuelos, avionetas y helicópteros")), ("pesca", tr("Punto de pesca")), ("protectora", tr("Protectora de animales")),
    ("feria", tr("Feria o recreativos")), ("tesoro", tr("Zona de búsqueda de tesoros")),
    ("empleo", tr("Oficina de empleo")), ("academia", tr("Academia de cursos")), ("ong", tr("Comedor social u organización benéfica")),
    ("club", tr("Club nocturno, contenido para adultos")), ("proveedor", tr("Proveedor de sustancias, contenido para adultos")),
]
TIPOS_PASO = [
    ("dialogo", tr("Diálogo: una conversación")), ("ir", tr("Ir a un lugar")), ("dar", tr("Dar algo al jugador")),
    ("robar", tr("Conseguir un vehículo que aparece junto a un lugar")), ("entregar", tr("Entregar ese vehículo en un lugar")),
    ("eliminar", tr("Eliminar a un grupo de enemigos")), ("recoger", tr("Recoger un objeto")),
    ("policia", tr("Poner nivel de búsqueda y despistar a la policía")), ("perseguir", tr("Perseguir y destruir un vehículo que huye")),
    ("seguir", tr("Seguir a alguien a pie sin que te descubra")), ("escoltar", tr("Acompañar a alguien hasta un lugar")),
    ("sigilo", tr("Llegar a un punto vigilado sin que te oigan")), ("ruta", tr("Pasar por varios lugares, en orden")),
    ("vigilar", tr("Vigilar un lugar un rato sin que te vean")), ("distraer", tr("Distraer a la policía lejos de un lugar hasta que alguien escape, y luego despistarla")),
    ("carrera", tr("Carrera en vehículo contra rivales")),
    ("decision", tr("Una decisión del jugador, con consecuencias")),
    ("practica", tr("Práctica de un tutorial: comprueba que el jugador hace algo")),
]
LADOS = [("N", tr("Fachada norte de la manzana")), ("S", tr("Fachada sur")), ("E", tr("Fachada este")), ("O", tr("Fachada oeste"))]
RITMOS_NOCHE = [("lento", tr("Lento, sin prisa")), ("intenso", tr("Intenso, con ganas")), ("jugando", tr("Jugando, entre risas"))]
BLOQUES = [("pared", tr("Edificios, no se puede pisar")), ("plaza", tr("Plaza")), ("hierba", tr("Césped o campo")), ("arena", tr("Arena")), ("muelle", tr("Muelle de tablones"))]
TRABAJOS = [("taxi", tr("Taxi")), ("ambulancia", tr("Ambulancia")), ("autobus", tr("Autobús")), ("vigilante", tr("Vigilante")), ("camion", tr("Transporte entre localidades")),
            ("helados", tr("Heladero")), ("mensajeria", tr("Mensajería del mar")), ("bomberos", tr("Bombero")), ("grua", tr("Grúa")), ("paqueteria", tr("Mensajero")),
            ("funebre", tr("Coche fúnebre"))]


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


def _es(*tipos):
    return lambda d: d.get("tipo") in tipos


def _es_clase(*clases):
    return lambda d: d.get("clase", "objeto") in clases


ESQUEMAS = {
    "info": {"titulo": tr("Datos del mod"), "campos": [
        c("nombre", tr("Nombre del mod"), req=True, ayuda=tr("El nombre con el que se conoce tu mod.")),
        c("autor", tr("Autor"), ayuda=tr("Quién ha hecho el mod. Se lee en su ficha, dentro del juego, en Opciones, Mods.")),
        c("voces", tr("Voces hechas por"), ayuda=tr("Quién ha grabado o generado las voces del mod, si las trae. Se lee también en su ficha.")),
        c("version", tr("Versión"), defecto="1.0"),
        c("sin_conexion", tr("Solo se juega sin conexión"), "si_no", tr("Con sí, lo que trae el mod (sus localidades, lugares, misiones, armas y vehículos) no se lleva a los servidores en línea "
          "ni cambia la huella del mundo: en un servidor no se puede ir a sus localidades ni empezar sus misiones, y el juego lo dice. Es lo que hace Rocaviva.")),
        c("descripcion", tr("Descripción"), "largo", tr("Qué añade o cambia este mod.")),
        c("novedades", tr("Novedades de esta versión"), "largo", tr("Qué trae esta versión del mod respecto a la anterior. Si el mod se publica como componente, "
                                                                 "el juego lo dice antes de instalarlo y en Opciones, Actualizaciones, Novedades de los componentes. Vacío: no se dice nada propio.")),
    ]},
    "lugar": {"titulo": tr("Lugar"), "resumen": lambda d: f"{d.get('nombre', '?')} ({d.get('tipo', '?')}, {d.get('mapa', 'puerto_bravo')})", "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Nombre interno, único, sin espacios ni tildes. Si coincide con un lugar del juego, lo sustituye.")),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Como lo dirá el juego.")),
        c("tipo", tr("Tipo de lugar"), "opcion", tr("Decide qué se puede hacer en él. Al cambiarlo aparecen los campos propios de ese tipo."), ops=TIPOS_LUGAR, req=True, recarga=True, defecto="monumento"),
        c("mapa", tr("Localidad"), "ref", tr("En qué mapa está."), ref="mapa", defecto="puerto_bravo", recarga=True),
        c("bloque", tr("Manzana"), "par", tr("Número de avenida desde el oeste y número de calle desde el sur, empezando en cero. Déjalo vacío en el mar."), etiquetas=(tr("Manzana: avenida"), tr("Manzana: calle"))),
        c("lado", tr("Fachada"), "opcion", tr("En qué lado de la manzana está la puerta. Déjalo sin valor si usas una posición interior."), ops=LADOS),
        c("pos", tr("Posición en la fachada"), "entero", tr("Metros desde la esquina oeste o sur de la manzana, de 0 a 72."), minimo=0, maximo=72),
        c("orden", tr("Orden en la línea de tranvía"), "entero", tr("El tranvía recorre las paradas por este orden, de menor a mayor, y después de la última vuelve a la primera. "
          "Si lo dejas vacío en todas las paradas de la localidad, el juego las ordena dando la vuelta a la ciudad."), si=_es("tranvia"), minimo=1),
        c("xy", tr("Posición interior o en el mar"), "par", tr("En plazas, parques, playas y muelles: metros dentro de la manzana. En el mar: coordenadas absolutas."), etiquetas=(tr("Posición: metros al este"), tr("Posición: metros al norte")), decimal=True),
        c("desc", tr("Descripción"), "largo", tr("Lo que dice el juego con la tecla N y en las listas.")),
        c("nombre_conquistado", tr("Nombre cuando el barrio cambia de manos"), ayuda=tr("Solo si el nombre menciona a la banda que manda en el barrio, como una guarida. Se usa cuando el barrio pasa a ser del jugador o de otra banda. Vacío: el nombre no cambia.")),
        c("desc_conquistado", tr("Descripción cuando el barrio cambia de manos"), "largo", tr("Solo si la descripción dice quién manda aquí. Se usa cuando el barrio pasa a ser del jugador o de otra banda. Vacío: la descripción no cambia.")),
        c("sonido", tr("Sonido propio"), "ref", tr("Sonido en bucle que emite. Sin valor, usa el de su tipo."), ref="sonido"),
        c("adultos", tr("Solo con el contenido para adultos"), "si_no", tr("Si se marca, el lugar solo existe con esa opción activada.")),
        c("requiere", tr("Misión necesaria para que abra"), "ref", ref="mision"),
        c("vehiculo", tr("Vehículo siempre aparcado en la puerta"), "ref", ref="modelo"),
        c("vehiculo_texto", tr("Opción del menú para coger ese vehículo y trabajar"), ayuda=tr(
            "Si el vehículo de la puerta es de un oficio (el de los helados, el taxi...), el menú del local ofrece cogerlo, como tuyo de servicio, "
            "y empezar a trabajar al momento. Esto es lo que dice esa opción; vacío, «Coger» y el vehículo. Solo en los locales de comida, como la heladería.")),
        c("vehiculos_oficio", tr("Otros vehículos de oficio que ofrece"), "refs", tr(
            "En una estación de autobuses, cada uno es una opción más para cogerlo y trabajar de conductor, además del autobús de la puerta; en una parada de taxis, "
            "otro taxi que se alquila para trabajar de taxista. Solo cuentan los vehículos con un trabajo, como el autobús o el taxi eléctricos."),
          ref="modelo", si=_es("estacion", "taxi")),
        c("precio", tr("Precio"), "entero", tr("De compra en casas, negocios y negocios del crimen; del billete o del vuelo en estaciones y helipuertos. "
          "Una casa o un negocio sin precio, o con cero o menos, no se vende: su menú dice que no está en venta, y el editor y el juego lo avisan."),
          si=_es("casa", "negocio", "estacion", "helipuerto", "aeropuerto", "taller_armas", "exportacion", "contrabando")),
        c("aerodromo", tr("Es un aeródromo, con pista corta"), "si_no", tr("Con sí, es la pista pequeña de un pueblo: llegan y salen avionetas de línea, no aviones grandes, y solo se alquilan avionetas. "
          "Con no, es un aeropuerto de ciudad."), si=_es("aeropuerto")),
        c("garaje", tr("Plazas de garaje"), "entero", si=_es("casa")),
        c("ingresos", tr("Ingresos diarios"), "entero", tr("Lo que da cada medianoche. Un negocio sin ingresos, o con cero o menos, no se vende."), si=_es("negocio")),
        c("especial", tr("Clase de negocio nuevo"), "texto", tr("El identificador de una clase de los negocios nuevos (lavado, taxis, cine, casino...), con lo suyo: flota, programas, producción, servicios y juegos. Vacío: un negocio como los de siempre."), si=_es("negocio")),
        c("casino", tr("Tiene mesas y máquinas de casino"), "si_no", tr("Sus tragaperras son las del casino y tiene mesas de póquer."), defecto=False, si=_es("negocio")),
        c("recreativo", tr("Es un salón recreativo"), "si_no", tr("Sus tragaperras son las del salón recreativo."), defecto=False, si=_es("negocio")),
        c("solo_sin_conexion", tr("Solo sin conexión"), "si_no", tr("No existe en los servidores en línea: no entra en la huella del mundo ni se manda al servidor."), defecto=False),
        c("precio_noche", tr("Precio por noche"), "entero", si=_es("hotel")),
        c("descuento", tr("Factor de precio"), "decimal", tr("Por ejemplo 0,7 para un 30 por ciento de descuento."), si=_es("armeria")),
        c("caro", tr("Precios triples"), "si_no", si=_es("comida")),
        c("carta", tr("Carta: lo que se come y se bebe aquí"), "ref", tr("Una de la sección Cartas de los locales: helados en una heladería, pizzas en una pizzería, tapas en un bar. "
          "Sin carta, un local de comidas sirve la lista general de comidas, y un bar o una taberna, solo la caña con tapa."), ref="carta", si=_es("comida", "pizzeria", "bar", "taberna")),
        c("vende", tr("Qué vende además de comida"), "refs", tr("Botiquines, ganzúas, el reproductor con auriculares, pienso para tu perro, el material de las aficiones (la guitarra, la cámara, pinturas, semillas), cualquier otro objeto de tienda o las armas que se venden en tiendas. "
          "Sin marcar ninguno, vende de todo, como en versiones anteriores."), ref="vendible", si=_es("tienda")),
        c("musica", tr("Suena la radio de fondo al entrar"), "si_no", tr("En tiendas, bares, restaurantes, gimnasios, talleres y otros locales ya suena sin marcar nada: "
          "cada local tiene su emisora, bajita. Márcalo para ponerla en un lugar de otro tipo.")),
        c("sonido_dentro", tr("Ambiente de dentro"), "ref", tr("El fondo que suena mientras estás dentro. Sin valor, el de su clase de sitio."), ref="sonido"),
        c("sin_musica", tr("Aquí no suena música de fondo"), "si_no", tr("Para un local que tendría hilo musical por su tipo y prefieres que esté en silencio.")),
        c("cajero", tr("Tiene un cajero automático"), "si_no", tr("En su menú sale el cajero, para sacar dinero del banco. Lo que se compra se paga con lo que llevas encima.")),
        c("fuente", tr("Tiene una fuente para beber"), "si_no", tr("Con la vida realista, aquí se bebe gratis: en su menú sale Beber agua de la fuente. "
          "Sirve para parques, plazas, paseos o cualquier lugar.")),
        c("ventanilla", tr("Se puede pedir desde el coche"), "si_no", tr("Con la opción Pedir comida desde el coche, quien llega en coche o en moto para, pulsa Intro y pide de la "
          "carta sin bajarse. El lugar tiene que tener carta. Mejor en unos pocos sitios."), si=_es("comida", "pizzeria", "bar", "taberna")),
        c("surtidor", tr("Es una gasolinera: tiene surtidor"), "si_no", tr("Con la opción de combustible activada, aquí se reposta sin bajarse del vehículo y se compran bidones. "
          "Pon al menos una en cada localidad con coches."), si=_es("tienda")),
        c("surtido", tr("Qué clase de tienda de comida es"), "ref", tr("Decide qué pasillos tiene al recorrerla por dentro y lo cara que es: supermercado, mercado, ultramarinos... "
          "Sin valor, el juego lo deduce del nombre de la tienda, según la sección Tipos de tienda de comida."), ref="tipo_tienda", si=_es("tienda")),
        c("precio_litro", tr("Precio del litro en esta gasolinera"), "decimal", tr("Vacío, el precio general, que está en la sección Combustible."), si=lambda d: d.get("tipo") == "tienda" and d.get("surtidor")),
        c("a_mapa", tr("Lleva a la localidad"), "ref", ref="mapa", si=_es("salida", "embarcadero", "muelle")),
        c("a_lugar", tr("Lugar de llegada"), "ref", tr("El lugar del otro mapa en el que apareces."), ref="lugar", si=_es("salida", "embarcadero", "muelle")),
        c("km", tr("Kilómetros de carretera"), "entero", tr("Los cuenta el viaje y también la policía: si te detienen donde no hay comisaría, te llevan a la que esté a menos kilómetros siguiendo las salidas. Igual con el hospital."), si=_es("salida")),
        c("agua", tr("Qué agua es"), "opcion", tr("Decide qué peces pican aquí: cada pez dice en qué aguas vive. Sin valor, el mar, salvo si el lugar suena a río (el sonido lugar_rio), que es río."),
          ops=AGUAS, si=_es("pesca", "embarcadero")),
        c("horas", tr("Horas de viaje"), "decimal", si=_es("salida")),
        c("a_pie", tr("Se cruza a pie, sin vehículo"), "si_no", tr("Una puerta a otro mapa que no es una carretera: una escalera, un pasadizo, un recuerdo. "
          "Se entra andando y no cuenta para el tren ni para los autobuses. Así se entra en New Calder, desde el baúl de la notaría."), si=_es("salida")),
        c("opcion", tr("Texto de la opción para cruzar"), "texto", tr("Lo que dice el menú del lugar. Vacío: «Ir a» y el nombre de la localidad."), si=lambda d: d.get("tipo") == "salida" and d.get("a_pie")),
        c("llegada", tr("Frase al llegar"), "texto", tr("Lo que se oye al aparecer al otro lado; después se dicen la hora y el lugar."), si=lambda d: d.get("tipo") == "salida" and d.get("a_pie")),
        c("sonido_paso", tr("Sonido al cruzar"), "ref", tr("Vacío, el de las salidas."), ref="sonido", si=lambda d: d.get("tipo") == "salida" and d.get("a_pie")),
        c("embarcadero", tr("Embarcadero donde se amarran los barcos comprados"), "ref", ref="lugar", si=_es("nautica")),
        c("modelos", tr("Modelos a la venta"), "refs", tr("Sin marcar ninguno, vende todos los que tienen precio."), ref="modelo", si=_es("concesionario")),
        c("cursos", tr("Cursos que se imparten"), "refs", tr("Sin marcar ninguno, se imparten los cuatro."), ref="habilidad", si=_es("academia")),
        c("factor", tr("Factores de precio por sustancia"), "lista", tr("Por debajo de 1, esa sustancia es barata aquí."), sub="factor", como_dicc=("clave", "valor"), si=_es("proveedor")),
    ]},
    "factor": {"titulo": tr("Factor de precio"), "resumen": lambda d: f"{d.get('clave', '?')}: {d.get('valor', '?')}", "campos": [
        c("clave", tr("Sustancia"), "ref", ref="sustancia", req=True), c("valor", tr("Factor"), "decimal", req=True, defecto=1.0)]},
    "mision": {"titulo": tr("Misión"), "resumen": lambda d: tr('{get}: {get2}, {len} pasos').format(get=(d.get('id', '?')), get2=(d.get('titulo', '?')), len=(len(d.get('pasos', [])))), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Único. Otras misiones lo usan para exigir que esta esté completada.")),
        c("titulo", tr("Título"), req=True),
        c("capitulo", tr("Número de capítulo"), "entero", defecto=5),
        c("historia", tr("Línea argumental"), ayuda=tr("Agrupa esta misión con las de una misma historia. Las misiones sin línea son de todos: tutoriales y encargos sueltos. Un personaje solo ve las misiones de su línea y las que no tienen línea.")),
        c("contacto", tr("Quién la encarga")),
        c("lugar", tr("Lugar donde empieza"), "ref", ref="lugar", req=True),
        c("requiere", tr("Misiones que hay que completar antes"), "refs", ref="mision"),
        c("resumen", tr("Resumen para el móvil"), "largo"),
        c("tutorial", tr("Es un tutorial: mientras dura, la policía no acude"), "si_no"),
        c("recinto", tr("Lugar cerrado donde se juegan sus pasos del lugar de inicio"), "ref", tr("Para un tutorial: sus pasos en el lugar donde empieza se juegan en este lugar cerrado, como la galería del club de tiro, sin nadie de la calle. Al acabar se vuelve a la puerta. En un servidor se juega a la puerta, como antes."), ref="lugar", si=lambda d: bool(d.get("tutorial"))),
        c("explicacion", tr("Es una explicación: no se juega, se lee en el móvil"), "si_no", tr("Con sí, no es una misión que se empiece en un lugar: sale en el móvil, en Misiones, con la palabra Explicación delante, "
          "y al pulsar Intro se leen seguidas las frases de todos sus pasos de diálogo. Los demás pasos no cuentan. Al llegar al final queda hecha y da su recompensa.")),
        c("vehiculo_libre", tr("Se puede hacer con el vehículo del jugador"), "si_no", tr("Solo cuenta si la misión tiene un paso de robar un vehículo. Con no, que es lo normal, la misión exige el suyo: "
          "hay que subir a ese vehículo concreto y entregarlo. Con sí, el jugador puede llegar con el suyo hasta donde está el de la misión, detenerse a su lado y hacerla con él: "
          "al entregar, se lo queda. Tiene que ser de la misma clase: si el de la misión vuela, el suyo también. El resumen de la misión le dice al jugador, antes de aceptarla, "
          "si le dan vehículo y si vale el suyo.")),
        c("si_clave", tr("Solo aparece si se tomó la decisión"), ayuda=tr("Vacío, la misión aparece siempre. Si escribes el nombre de una decisión, solo aparece cuando se eligió la opción que indiques debajo. Sirve para que la historia se bifurque.")),
        c("si_opcion", tr("Número de la opción elegida"), "entero", tr("La primera opción es la 1."), minimo=1, maximo=4, defecto=1),
        c("requiere_alguna", tr("Y al menos una de cada grupo"), ayuda=tr("Para misiones que llegan después de una bifurcación. Escribe los identificadores de las misiones de cada rama separados por espacios, "
          "y los grupos separados por punto y coma. Por ejemplo: fd2 fd3 fd4; vd2 vd3. La misión aparece cuando se ha completado al menos una de cada grupo.")),
        c("si_cruce", tr("Solo aparece si se cruzan estas decisiones"), ayuda=tr("Mira varias decisiones a la vez, aunque sean de historias distintas. Escribe cada una como nombre de la decisión, dos puntos y número de opción, "
          "separadas por comas. Por ejemplo: concejal:1, trono:3. Sin más, hacen falta todas.")),
        c("si_cruce_min", tr("Cuántas de ellas hacen falta como mínimo"), "entero", tr("Vacío, todas. Con un número, basta con que se cumplan esas."), minimo=0, si=lambda d: d.get("si_cruce")),
        c("si_cruce_max", tr("Y cuántas como máximo"), "entero", tr("Vacío, sin tope. Con cero, la misión aparece solo si no se cumple ninguna."), minimo=0, si=lambda d: d.get("si_cruce")),
        c("final_titulo", tr("Nombre de este final"), ayuda=tr("Cómo se apunta en el diario. Por ejemplo: Final honrado. Si lo dejas vacío, se usa el título de la misión.")),
        c("final", tr("Texto del final de la historia"), "largo", tr("Si lo rellenas, al completar esta misión se dice este texto como final y queda apuntado en el diario. Con varias misiones así, cada una tras una decisión distinta, la historia tiene varios finales.")),
        c("adultos", tr("Solo con el contenido para adultos"), "si_no"),
        c("pasos", tr("Pasos"), "lista", tr("Se cumplen en orden."), sub="paso", req=True),
        c("recompensa", tr("Recompensa"), "objeto", sub="recompensa"),
    ]},
    "paso": {"titulo": tr("Paso de la misión"), "resumen": lambda d: f"{d.get('tipo', '?')}: " + (d.get("texto") or d.get("lugar") or (tr('{len} frases').format(len=(len(d.get('lineas', [])))) if d.get("tipo") == "dialogo" else "")), "campos": [
        c("tipo", tr("Tipo de paso"), "opcion", tr("Al cambiarlo aparecen los campos propios de ese tipo."), ops=TIPOS_PASO, req=True, recarga=True, defecto="ir"),
        c("texto", tr("Texto que se dice al empezar el paso"), "largo", si=lambda d: d.get("tipo") not in ("dialogo", "dar", "decision")),
        c("clave", tr("Nombre de la decisión"), ayuda=tr("Una palabra que la identifica, sin espacios: concejal, traicion. Con ella, otras misiones y otros pasos pueden depender de lo que se eligió."), si=_es("decision")),
        c("pregunta", tr("Pregunta que se le hace al jugador"), "largo", si=_es("decision")),
        c("opciones", tr("Opciones entre las que elige"), "lista", tr("De dos a cuatro. Cada una puede dar o quitar dinero, fama y ánimo, y cambiar cómo te llevas con una banda."), sub="opcion_decision", si=_es("decision")),
        c("si_clave", tr("Solo si se tomó la decisión"), ayuda=tr("Vacío, el paso vale siempre. Si escribes el nombre de una decisión, este paso solo se juega cuando se eligió la opción que indiques debajo."),
          si=lambda d: d.get("tipo") != "decision"),
        c("si_opcion", tr("Número de la opción elegida"), "entero", tr("La primera opción es la 1."), si=lambda d: d.get("tipo") != "decision" and d.get("si_clave"), minimo=1, maximo=4, defecto=1),
        c("si_cruce", tr("Solo si se cruzan estas decisiones"), ayuda=tr("Como en la misión: varias decisiones a la vez, cada una como nombre, dos puntos y número de opción, separadas por comas. "
          "Por ejemplo: concejal:2, cooperativa:2. Sirve para que una rama de la historia recuerde lo que decidiste en otra."), si=lambda d: d.get("tipo") != "decision"),
        c("si_cruce_min", tr("Cuántas hacen falta como mínimo"), "entero", tr("Vacío, todas."), minimo=0, si=lambda d: d.get("tipo") != "decision" and d.get("si_cruce")),
        c("si_cruce_max", tr("Y cuántas como máximo"), "entero", tr("Vacío, sin tope."), minimo=0, si=lambda d: d.get("tipo") != "decision" and d.get("si_cruce")),
        c("lineas", tr("Frases del diálogo"), "lista", sub="linea", como_pares=("quien", "texto"), si=_es("dialogo")),
        c("lugar", tr("Lugar"), "ref", ref="lugar", si=_es("ir", "robar", "entregar", "eliminar", "recoger", "perseguir", "seguir", "escoltar", "sigilo", "vigilar", "distraer", "carrera")),
        c("limite", tr("Tiempo límite en segundos"), "entero", tr("Vacío, sin límite."), si=lambda d: d.get("tipo") not in ("dialogo", "dar", "decision")),
        c("radio", tr("Distancia a la que cuenta como llegado"), "entero", tr("En vigilar, a cuántos metros del lugar hay que quedarse; si lo dejas vacío, 25. En distraer, a cuántos metros hay que alejar a la policía; vacío, 80."), si=_es("ir", "vigilar", "distraer")),
        c("segundos", tr("Cuántos segundos hay que aguantar"), "entero", tr("En vigilar, el rato sin que te vean. En distraer, los segundos que debes entretener a la policía lejos del lugar hasta que escape tu contacto."), si=_es("vigilar", "distraer"), minimo=15, maximo=300, defecto=45),
        c("resultado", tr("Frase cuando termina el tiempo"), "largo", tr("Se dice cuando acaba el tiempo de vigilar o cuando la persona logra escapar gracias a tu distracción."), si=_es("vigilar", "distraer")),
        c("rivales", tr("Cuántos rivales"), "entero", si=_es("carrera"), minimo=1, maximo=4, defecto=2),
        c("velocidad", tr("Velocidad de los rivales, en metros por segundo"), "entero", tr("Diez es una carrera asequible; quince, difícil. En el campo Lugar va la salida, y en los lugares por los que hay que pasar, el recorrido: el último es la meta."), si=_es("carrera"), minimo=5, maximo=25, defecto=10),
        c("arma", tr("Arma que se entrega"), "ref", ref="arma", si=_es("dar")),
        c("balas", tr("Balas"), "entero", si=_es("dar")),
        c("balas_arma", tr("Solo munición para el arma"), "ref", ref="arma", si=_es("dar")),
        c("dinero", tr("Dinero"), "entero", si=_es("dar")),
        c("sustancia", tr("Sustancia, contenido para adultos"), "ref", ref="sustancia", si=_es("dar")),
        c("cantidad", tr("Cantidad de sustancia"), "entero", si=_es("dar")),
        c("modelo", tr("Modelo de vehículo"), "ref", ref="modelo", si=_es("robar", "perseguir")),
        c("nombre", tr("Nombre del vehículo"), si=_es("robar", "perseguir")),
        c("destino", tr("Lugar de destino"), "ref", tr("En seguir, adonde va la persona. En escoltar, adonde hay que llevarla. En el campo Lugar va el punto de partida."), ref="lugar", si=_es("seguir", "escoltar")),
        c("persona", tr("Quién es"), ayuda=tr("Cómo llama el juego a la persona: el contable, tu prima Lola, El Diablo."), si=_es("seguir", "escoltar", "distraer")),
        c("puntos", tr("Lugares por los que hay que pasar"), "refs", tr("Se recorren en el orden en que aparecen. El tiempo límite, si lo pones, es para todo el recorrido."), ref="lugar", si=_es("ruta", "carrera")),
        c("guardias", tr("Cuántos vigilantes"), "entero", tr("Pasean alrededor del lugar. Agachado se te oye a menos de tres metros; andando, a seis; corriendo, a once."), si=_es("sigilo"), minimo=1, maximo=8, defecto=3),
        c("abierto", tr("Está abierto, no hay que forzarlo"), "si_no", si=_es("robar")),
        c("busqueda", tr("Nivel de búsqueda al subir"), "entero", si=_es("robar"), minimo=0, maximo=5),
        c("salud_min", tr("Estado mínimo del vehículo, en porcentaje"), "entero", si=_es("entregar"), minimo=0, maximo=100),
        c("enemigos", tr("Grupos de enemigos"), "lista", sub="enemigo", si=_es("eliminar")),
        c("ya", tr("Aparecen al instante, sin esperar a que llegues"), "si_no", si=_es("eliminar")),
        c("objeto", tr("Nombre del objeto"), si=_es("recoger", "sigilo")),
        c("aqui", tr("Aparece donde esté el jugador"), "si_no", si=_es("recoger")),
        c("nivel", tr("Nivel de búsqueda"), "entero", si=_es("policia", "distraer"), minimo=1, maximo=5, defecto=2),
        c("exige", tr("Además de llegar, exige"), "opcion", tr("Para un ejercicio de tutorial: el paso no se cumple al llegar si el jugador no ha hecho antes lo que se enseña. Sin valor, basta con llegar."),
          si=_es("ir"), ops=[("radar", tr("Haber usado el radar, con el Tabulador, durante este paso"))]),
        c("que", tr("Qué tiene que hacer el jugador"), "opcion", tr("El paso se cumple cuando el jugador hace eso de verdad, no al llegar a un sitio. Sirve para los tutoriales."), si=_es("practica"), req=True, defecto="zarpar",
          ops=[("zarpar", tr("Zarpar: estar en el mar a bordo de un barco")), ("timon", tr("Llevar el timón: navegar unos metros y cambiar de rumbo")), ("atracar", tr("Atracar en un muelle")),
               ("trabajar", tr("Empezar a trabajar con un vehículo de trabajo, con la J")), ("servicio", tr("Completar un servicio de ese trabajo"))]),
        c("metros", tr("Metros que hay que navegar"), "entero", si=lambda d: d.get("tipo") == "practica" and d.get("que") == "timon", minimo=10, maximo=5000, defecto=200),
        c("giro", tr("Grados que hay que girar, en total"), "entero", si=lambda d: d.get("tipo") == "practica" and d.get("que") == "timon", minimo=10, maximo=1080, defecto=90),
        c("salud", tr("Resistencia del vehículo"), "entero", si=_es("perseguir")),
    ]},
    "opcion_decision": {"titulo": tr("Opción de la decisión"), "resumen": lambda d: d.get("texto", "")[:70], "campos": [
        c("texto", tr("Lo que elige el jugador"), req=True),
        c("ayuda", tr("Explicación con F1"), "largo"),
        c("dice", tr("Lo que se cuenta al elegirla"), "largo"),
        c("dinero", tr("Dinero que da, o que quita si es negativo"), "entero"),
        c("fama", tr("Fama que da o quita"), "entero"),
        c("animo", tr("Ánimo que da o quita"), "entero"),
        c("renta", tr("Dinero que deja cada medianoche, para siempre"), "entero", tr("Una consecuencia que dura después de la misión y del final de la historia. Negativo, si cuesta dinero.")),
        c("banda", tr("Banda con la que cambia la relación"), ayuda=tr("El nombre tal cual: Los Calaveras, Los Lagartos, Los Barrenos, Los Tiburones o Los Cuervos, o el de una banda de la sección Bandas.")),
        c("banda_puntos", tr("Puntos de relación con esa banda"), "entero", tr("De menos cien a cien. Con treinta o más, esa banda te deja en paz; con menos treinta o menos, va a por ti."), minimo=-100, maximo=100)]},
    "linea": {"titulo": tr("Frase"), "resumen": lambda d: f"{d.get('quien', '?')}: {d.get('texto', '')[:60]}", "campos": [
        c("quien", tr("Quién habla"), req=True, defecto=tr("Narrador"), ayuda=tr("Escribe Narrador para la narración.")),
        c("texto", tr("Qué dice"), "largo", req=True)]},
    "enemigo": {"titulo": tr("Grupo de enemigos"), "resumen": lambda d: f"{d.get('n', 1)} × {d.get('tipo') or d.get('clase') or '?'}" + (tr(' con {arma}').format(arma=(d['arma'])) if d.get("arma") else ""), "campos": [
        c("n", tr("Cuántos"), "entero", req=True, defecto=1, minimo=1),
        c("clase", tr("Tipo de enemigo"), "ref", tr("Uno del catálogo de la sección Tipos de enemigo: de él salen el nombre, el arma, la salud, la puntería, las frases y, si lo tiene, el vehículo en el que llegan. "
          "Si lo eliges, los campos de abajo solo hacen falta para cambiar algo de ese tipo en este grupo. Si lo dejas sin valor, escribe al menos el nombre y el arma."), ref="tipo_enemigo", defecto="maton"),
        c("tipo", tr("Nombre"), ayuda=tr("Cómo los llama el juego. Vacío, el nombre de su tipo de enemigo.")),
        c("arma", tr("Arma"), "ref", tr("Vacío, la de su tipo de enemigo."), ref="arma"),
        c("salud", tr("Salud"), "entero", tr("Vacío, la de su tipo de enemigo. Un peatón aguanta 50 y el jugador, 100."), minimo=1),
        c("punteria", tr("Puntería, de 0 a 1"), "decimal", tr("Lo que acierta a quemarropa. Un enemigo corriente tiene 0,42. Vacío, la de su tipo."), minimo=0.02, maximo=1),
        c("vehiculo", tr("Llegan en este vehículo"), "ref", tr("Vienen por la calle hacia el jugador, paran cerca y se bajan. Vacío, lo que diga su tipo de enemigo, que puede ser ir a pie."), ref="modelo"),
        c("a_pie", tr("Van a pie aunque su tipo tenga vehículo"), "si_no"),
        c("inofensivo", tr("No ataca: es un muñeco de prácticas"), "si_no"),
        c("intimidar", tr("No hay que matarle: se rinde cuando ha recibido bastante"), "si_no", tr("Para un objetivo al que solo hay que dar un escarmiento. Cuando le queda menos de la mitad de la salud, se rinde y cuenta como resuelto. "
          "Si el jugador le mata, la misión falla."))]},
    "recompensa": {"titulo": tr("Recompensa"), "campos": [
        c("dinero", tr("Dinero"), "entero"), c("arma", tr("Arma"), "ref", ref="arma"), c("balas", tr("Balas"), "entero"),
        c("chaleco", tr("Chaleco antibalas"), "si_no"),
        c("barco", tr("Barco de regalo"), "objeto", sub="barco_regalo"),
        c("afinidad", tr("Afinidad con personas, contenido para adultos"), "lista", sub="afinidad", como_dicc=("clave", "valor"))]},
    "barco_regalo": {"titulo": tr("Barco de regalo"), "campos": [
        c("modelo", tr("Modelo"), "ref", ref="modelo", req=True), c("en", tr("Embarcadero donde queda amarrado"), "ref", ref="lugar", req=True)]},
    "afinidad": {"titulo": tr("Afinidad"), "resumen": lambda d: f"{d.get('clave', '?')}: {d.get('valor', '?')}", "campos": [
        c("clave", tr("Persona"), "ref", ref="persona", req=True), c("valor", tr("Puntos"), "entero", req=True, defecto=10)]},
    "arma": {"titulo": tr("Arma"), "resumen": lambda d: f"{d.get('nombre', '?')} ({d.get('tipo', '?')})", "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("tipo", tr("Tipo"), "opcion", ops=[("cuerpo", tr("Cuerpo a cuerpo")), ("fuego", tr("Arma de fuego")), ("explosivo", tr("Explosivo que se lanza"))], req=True, recarga=True, defecto="fuego"),
        c("unidad", tr("Cómo se dice su munición"), ayuda=tr("En singular y en plural, separados por una barra: granada|granadas, cohete|cohetes. Vacío, bala|balas.")),
        c("dano", tr("Daño"), "entero", req=True, defecto=25), c("alcance", tr("Alcance en metros"), "decimal", req=True, defecto=35),
        c("cadencia", tr("Segundos entre ataques"), "decimal", req=True, defecto=0.4),
        c("precision", tr("Precisión, de 0 a 1"), "decimal", req=True, defecto=0.85),
        c("cargador", tr("Balas por cargador"), "entero", si=_es("fuego", "explosivo")),
        c("automatica", tr("Automática: dispara mientras se mantiene pulsado"), "si_no", si=_es("fuego")),
        c("radio", tr("Radio de la explosión"), "entero", si=_es("explosivo")),
        c("sonido", tr("Sonido"), "ref", ref="sonido", req=True, defecto="disparo_pistola"),
        c("ruido", tr("Ruido, de 0 a 3"), "entero", tr("Con 0 nadie oye el disparo."), minimo=0, maximo=3, defecto=2),
        c("precio", tr("Precio"), "entero", defecto=0), c("balas", tr("Balas al comprar"), "entero", si=_es("fuego", "explosivo")),
        c("precio_balas", tr("Precio de la munición"), "entero", si=_es("fuego", "explosivo")),
        c("donde", tr("Dónde se compra"), "opcion", tr("El tipo de local que la vende. Sin valor, en las armerías. La munición se compra también en las armerías, se venda donde se venda el arma."),
          ops=[("armeria", tr("En las armerías")), ("tienda", tr("En las tiendas")), ("empenos", tr("En las casas de empeños"))]),
        c("sin_silenciador", tr("No admite silenciador"), "si_no", si=_es("fuego")),
        c("desc", tr("Descripción"), "largo")]},
    "vehiculo": {"titulo": tr("Vehículo"), "resumen": lambda d: f"{d.get('nombre', '?')} ({'barco' if d.get('barco') else 'aeronave' if d.get('vuela') else 'tierra'})", "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("vel_max", tr("Velocidad máxima, metros por segundo"), "decimal", req=True, defecto=26),
        c("acel", tr("Aceleración"), "decimal", req=True, defecto=7), c("freno", tr("Frenada"), "decimal", req=True, defecto=14),
        c("salud", tr("Resistencia"), "entero", req=True, defecto=120),
        c("motor", tr("Sonido del motor"), "ref", ref="sonido", req=True, defecto="motor_coche"),
        c("tono", tr("Tono del motor"), "decimal", tr("1 es normal; más alto suena más agudo."), req=True, defecto=1.0),
        c("valor", tr("Valor en el desguace"), "entero", defecto=0),
        c("precio", tr("Precio en concesionario o náutica"), "entero", tr("Con precio, se vende en todos los concesionarios que no limitan sus modelos, o en las náuticas si es una embarcación; "
          "para que solo lo venda uno, márcalo en los Modelos a la venta de ese concesionario. Sin precio no se puede comprar en ningún sitio.")),
        c("claxon", tr("Claxon"), "ref", ref="sonido"), c("sirena", tr("Sirena"), "ref", ref="sonido"),
        c("trabajo", tr("Trabajo con la tecla J"), "opcion", ops=TRABAJOS),
        c("barco", tr("Es una embarcación"), "si_no"), c("vuela", tr("Vuela"), "si_no"),
        c("deposito", tr("Litros que caben en el depósito"), "entero", tr("Solo cuenta con la opción de combustible activada. Vacío, el juego lo pone según el motor: 45 litros un coche, "
          "14 una moto, 70 una furgoneta, 60 un deportivo y 160 un camión. Los barcos y lo que vuela no gastan. En un eléctrico, los kilovatios hora de su batería."), minimo=1, maximo=600),
        c("sin_motor", tr("No gasta combustible"), "si_no", tr("Para bicicletas, patinetes y cualquier cosa que no lleve motor de gasolina.")),
        c("desc", tr("Descripción"), "largo"),
        c("aspecto", tr("Cómo es por fuera"), "largo", tr("La forma, el tamaño, el color habitual y los detalles, en una o dos frases y hasta trescientas letras, para quien no lo puede ver. Sin marcas de verdad. "
          "Se oye en Mis vehículos, en las tiendas y al mirar uno aparcado, según la opción Cómo son los vehículos por fuera. Vacío, el juego no dice nada."))]},
    "carrera": {"titulo": tr("Carrera"), "resumen": lambda d: f"{d.get('nombre', '?')} ({d.get('mapa', '?')})", "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("mapa", tr("Localidad"), "ref", ref="mapa", req=True, defecto="puerto_bravo"),
        c("premio", tr("Premio"), "entero", req=True, defecto=500), c("tiempo", tr("Tiempo en segundos"), "entero", req=True, defecto=90),
        c("xy", tr("Los puntos son coordenadas, no cruces"), "si_no", tr("Márcalo en el mar.")),
        c("puntos", tr("Puntos de control"), "lista", tr("El primero es la salida."), sub="punto", como_pares=("a", "b"), req=True)]},
    "punto": {"titulo": tr("Punto"), "resumen": lambda d: f"{d.get('a', '?')}, {d.get('b', '?')}", "campos": [
        c("a", tr("Avenida, o metros al este"), "decimal", req=True, defecto=0), c("b", tr("Calle, o metros al norte"), "decimal", req=True, defecto=0)]},
    "comida": {"titulo": tr("Comida"), "resumen": lambda d: tr('{get}: {get2} euros').format(get=(d.get('nombre', '?')), get2=(d.get('precio', '?'))), "campos": [
        c("nombre", tr("Nombre"), req=True), c("precio", tr("Precio"), "entero", req=True, defecto=10), c("salud", tr("Salud que recupera"), "entero", req=True, defecto=20)]},
    "objeto": {"titulo": tr("Objeto de tienda"), "resumen": lambda d: f"{d.get('nombre', '?')}", "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("El juego usa botiquin, ganzua, pienso, chaleco y walkman, y para las aficiones guitarra, camara_fotos, pinturas y semillas. Aquí puedes cambiarles nombre, precio y descripción, o añadir otros para venderlos en las tiendas.")),
        c("nombre", tr("Nombre"), req=True), c("precio", tr("Precio"), "entero", req=True), c("desc", tr("Descripción"), "largo")]},
    "pez": {"titulo": tr("Pez"), "resumen": lambda d: tr('{get}: {get2} euros').format(get=(d.get('nombre', '?')), get2=(d.get('valor', '?'))), "campos": [
        c("nombre", tr("Nombre con artículo, por ejemplo: una merluza"), req=True), c("valor", tr("Valor"), "entero", req=True, defecto=20),
        c("peso", tr("Frecuencia"), "entero", tr("Cuanto más alto, más veces pica."), req=True, defecto=10),
        c("aguas", tr("En qué aguas vive"), "refs", tr("Mar, río o lago. Solo pica en los puntos de pesca de esas aguas. Sin marcar ninguna, pica en cualquier sitio."), ref="agua"),
        c("mapas", tr("Solo en estas localidades"), "refs", tr("Para un pez propio de un sitio, como el de un río de tu pueblo. Sin marcar ninguna, en todas."), ref="mapa"),
        c("mapas_excluidas", tr("Fuera de estas localidades"), "refs", tr("Localidades donde este pez no pica nunca, aunque no tenga «Solo en estas localidades»."), ref="mapa")]},
    "persona": {"titulo": tr("Persona, contenido para adultos"), "resumen": lambda d: tr('{get}, {get2} años').format(get=(d.get('nombre', '?')), get2=(d.get('edad', '?'))), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("apellido", tr("Apellido"), "texto", tr("Su apellido: se dice junto al nombre, para distinguir a dos que se llaman igual. Si lo dejas vacío, el juego le pone uno de la lista de apellidos de la gente, siempre el mismo. Si escribes el apellido en el nombre, se deja tal cual.")),
        c("genero", tr("Es un hombre o una mujer"), "opcion", tr("El juego lo usa con la opción Me atraen: a quien no te atrae no se le pueden pedir citas románticas. Sin valor, sale para cualquiera."),
          ops=[("h", tr("Hombre")), ("m", tr("Mujer"))]),
        c("edad", tr("Edad"), "entero", tr("Tiene que ser una persona adulta: 18 años o más."), req=True, minimo=18, defecto=30),
        c("lugar", tr("Lugar donde suele estar"), "ref", ref="lugar", req=True),
        c("gustos", tr("Planes favoritos"), "refs", ref="actividad"), c("regalo", tr("Regalo favorito"), "ref", ref="regalo"),
        c("convivir", tr("Si se iría a vivir con el jugador"), "opcion", tr("Solo cuenta con la opción de vida en pareja activada. Sin valor, lo decide el juego para cada partida: la mayoría acepta cuando la relación va muy bien, y alguna no acepta nunca."),
          ops=[("facil", tr("Sí, y con menos afinidad que las demás")), ("si", tr("Sí, cuando la relación va muy bien")), ("nunca", tr("Nunca: no deja su casa por nadie"))]),
        c("estilo", tr("Estilo de ropa que le gusta"), "texto", tr("El identificador de uno de los estilos de El vestuario: calle, deporte, elegante... Si vas así a una cita, se nota. Vacío, lo decide el juego para cada partida.")),
        c("desde", tr("Con horarios, hora a la que llega a su sitio"), "entero", tr("Solo con la opción de horarios. Sin valor, la del local, o la de serie."), minimo=0, maximo=23),
        c("hasta", tr("Y hora a la que se va"), "entero", minimo=1, maximo=24),
        c("libre", tr("Día que libra"), "opcion", tr("Sin valor, lo decide el juego para cada partida."),
          ops=[("lunes", tr("Lunes")), ("martes", tr("Martes")), ("miércoles", tr("Miércoles")), ("jueves", tr("Jueves")), ("viernes", tr("Viernes")), ("sábado", tr("Sábado")), ("domingo", tr("Domingo"))]),
        c("ritmo", tr("Ritmo que le gusta siempre en la noche paso a paso"), "opcion",
          tr("Cada día le apetece un ritmo que cambia, y ese sigue mandando; si eliges este otro día, os acerca algo más que un fallo. Sin valor, solo cuenta el del día."), ops=RITMOS_NOCHE),
        c("despedida", tr("Despedida en las escenas privadas"), "largo",
          tr("Lo que cuenta al final de una escena privada con uno de sus relatos. Vacío, no hay despedida propia.")),
        c("desc", tr("Descripción"), "largo", req=True)]},
    "escena_privada": {"titulo": tr("Escenas privadas de un tipo de noche, contenido para adultos"),
                       "resumen": lambda d: tr('{get}: {len} escenas').format(get=(d.get('id', '?')), len=(len(d.get('escenas') or []))), "campos": [
        c("id", tr("Tipo de noche"), "opcion", tr("Con el identificador de un tipo que ya tiene escenas, las de tu mod las sustituyen."), req=True,
          ops=[("romantico", tr("Una noche romántica")), ("apasionado", tr("Una noche apasionada")), ("jugueton", tr("Una noche de risas y juegos")), ("tranquilo", tr("Una noche tranquila"))]),
        c("momento", tr("El momento a solas, si la persona no tiene relatos"), "largo", tr("Con {n}, el nombre de la otra persona.")),
        c("despues", tr("Lo que pasa después, tras un relato"), "largo", tr("Con {n}.")),
        c("escenas", tr("Escenas"), "lista", tr("Cada una con cómo empieza y cómo acaba. No se repiten hasta haber salido todas."), sub="par_escena", como_pares=("entrada", "final"))]},
    "par_escena": {"titulo": tr("Escena"), "resumen": lambda d: f"{str(d.get('entrada', ''))[:60]}", "campos": [
        c("entrada", tr("Cómo empieza"), "largo", tr("Con {n}."), req=True), c("final", tr("Cómo acaba"), "largo", tr("Con {n}."), req=True)]},
    "acuerdo_privado": {"titulo": tr("Propuesta de una escena privada, contenido para adultos"), "resumen": lambda d: f"{str(d.get('texto', ''))[:60]}", "campos": [
        c("id", tr("Identificador"), req=True), c("texto", tr("Lo que propone la otra persona"), "largo", tr("Con {n}. Acaba con la pregunta: el jugador dice que sí o que no."), req=True),
        c("proteccion", tr("Solo con preservativo"), "si_no", tr("Si se marca y el jugador no lleva, lo dejan para otro día."))]},
    "momento_privado": {"titulo": tr("Momento de la noche paso a paso en una escena privada, contenido para adultos"), "resumen": lambda d: f"{str(d.get('texto', ''))[:60]}", "campos": [
        c("id", tr("Identificador"), req=True), c("texto", tr("Lo que pasa"), "largo", tr("Con {n}."), req=True),
        c("opciones", tr("Lo que puede hacer el jugador"), "lista", tr("Tres suele ir bien. Se juegan en el orden de la lista."), sub="opcion_momento")]},
    "opcion_momento": {"titulo": tr("Lo que puede hacer el jugador"), "resumen": lambda d: f"{d.get('texto', '?')} ({d.get('ritmo', '?')})", "campos": [
        c("texto", tr("Qué hace"), req=True),
        c("ritmo", tr("Cómo es"), "opcion", tr("Si coincide con el ritmo que le apetece hoy, acierta. Preguntar siempre acierta y le hace decir lo que quiere; dejarle decidir casi siempre."), req=True,
          ops=RITMOS_NOCHE + [("pregunta", tr("Preguntar qué le apetece")), ("cede", tr("Dejar que decida la otra persona"))]),
        c("respuesta", tr("Cómo responde"), "largo", tr("Con {n}. Vacío con Preguntar: entonces dice lo que quiere."))]},
    "relato_privado": {"titulo": tr("Relatos de una persona, contenido para adultos"),
                       "resumen": lambda d: tr('{get}: {len} relatos').format(get=(d.get('id', '?')), len=(len(d.get('relatos') or []))), "campos": [
        c("id", tr("De quién son"), "texto", tr("El identificador de una persona de la vida social, como lucia; o, para la gente de la calle, el carácter con el que habla: amable, hablador, seco, timido o chulo."), req=True),
        c("relatos", tr("Relatos"), "lista", tr("Cada uno con cómo empieza y cómo sigue. Salen en el momento a solas de una escena privada y no se repiten hasta haber salido todos."),
          sub="par_relato", como_pares=("inicio", "sigue"))]},
    "par_relato": {"titulo": tr("Relato"), "resumen": lambda d: f"{str(d.get('inicio', ''))[:60]}", "campos": [
        c("inicio", tr("Cómo empieza"), "largo", tr("Con {n}, o con su nombre si es de una persona concreta."), req=True), c("sigue", tr("Cómo sigue"), "largo", req=True)]},
    "actividad": {"titulo": tr("Plan para una cita"), "resumen": lambda d: tr('{get}: {get2} euros').format(get=(d.get('nombre', '?')), get2=(d.get('precio', 0))), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True), c("precio", tr("Precio"), "entero", req=True, defecto=0),
        c("horas", tr("Horas que dura"), "decimal", req=True, defecto=2),
        c("lugares", tr("Tipos de sitio donde se hace"), "textos",
          tr("Un tipo de lugar por línea, por ejemplo cine, o bar, taberna y club. Una cita en persona se viene contigo y el plan pasa al llegar a un sitio de esos; "
          "al quedar, el juego elige uno cerca de donde suele estar esa persona. Vacío, un paseo: se hace caminando, sin sitio fijo. "
          "También vale el identificador de un lugar concreto, como museo o estadio: un plan en el estadio es ir al fútbol, que solo se queda "
          "a la hora de un partido del Atlético Bravo en casa y se vive en la grada.")),
        c("cita_accion", tr("Cita interactiva: qué se elige hacer"), "texto", tr("Con la opción de las citas interactivas, lo que eliges al llegar, por ejemplo Salir a la pista. Vacío, lo de serie.")),
        c("cita_escenas", tr("Cita interactiva: lo que pasa"), "textos", tr("Una por línea, con {n}, su nombre; se cuenta una al azar. Vacío, lo de serie."))]},
    "regalo": {"titulo": tr("Regalo"), "resumen": lambda d: tr('{get}: {get2} euros').format(get=(d.get('nombre', '?')), get2=(d.get('precio', 0))), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True), c("precio", tr("Precio"), "entero", req=True, defecto=20),
        c("afinidad", tr("Afinidad que da"), "entero", req=True, defecto=5)]},
    "sustancia": {"titulo": tr("Sustancia, contenido para adultos"), "resumen": lambda d: tr('{get}: {get2} euros').format(get=(d.get('nombre', '?')), get2=(d.get('precio', '?'))), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Si creas el sonido tomar_ seguido de este identificador en la carpeta de sonidos, sonará al tomarla.")),
        c("nombre", tr("Nombre"), req=True), c("unidad", tr("Unidad"), req=True, defecto="dosis"),
        c("legal", tr("Es legal: no se vende en proveedores"), "si_no"), c("precio", tr("Precio base"), "entero", req=True, defecto=30),
        c("duracion", tr("Duración del efecto en segundos"), "entero", req=True, defecto=100),
        c("animo", tr("Cambio de ánimo al tomarla"), "entero"), c("punteria", tr("Cambio de puntería"), "decimal", tr("Por ejemplo 0,05 o menos 0,05.")),
        c("velocidad", tr("Factor de velocidad al correr"), "decimal", tr("1 no cambia nada; 1,15 es un 15 por ciento más.")),
        c("dano", tr("Factor de daño recibido"), "decimal", tr("Por debajo de 1 recibes menos daño.")),
        c("deriva", tr("Tambaleo al caminar"), "decimal"), c("tono", tr("Distorsión del sonido"), "decimal"),
        c("adiccion", tr("Dependencia que crea cada toma"), "decimal", req=True, defecto=3),
        c("sobredosis", tr("Tomas seguidas que provocan sobredosis"), "entero", req=True, defecto=3, minimo=2),
        c("bajon", tr("Bajón al pasarse el efecto"), "objeto", sub="bajon"), c("desc", tr("Descripción"), "largo", req=True)]},
    "bajon": {"titulo": tr("Bajón"), "campos": [
        c("animo", tr("Cambio de ánimo"), "entero"), c("punteria", tr("Cambio de puntería"), "decimal"), c("salud", tr("Cambio de salud"), "entero"),
        c("duracion", tr("Duración en segundos"), "entero", req=True, defecto=90)]},
    "mapa": {"titulo": tr("Localidad o mapa"), "resumen": lambda d: f"{d.get('nombre', '?')} ({d.get('tipo', 'ciudad')})", "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("tipo", tr("Tipo"), "opcion", ops=[("ciudad", tr("Ciudad")), ("pueblo", tr("Pueblo")), ("isla", tr("Isla")), ("mar", tr("Mar abierto"))], req=True, recarga=True, defecto="pueblo"),
        c("avenidas", tr("Avenidas, de oeste a este"), "textos", tr("Un nombre por línea. Van de sur a norte y están separadas 90 metros."), si=lambda d: d.get("tipo") != "mar", grupo=tr("Calles")),
        c("calles", tr("Calles, de sur a norte"), "textos", tr("Un nombre por línea. Van de oeste a este."), si=lambda d: d.get("tipo") != "mar", grupo=tr("Calles")),
        c("barrios", tr("Barrios"), "lista", tr("Cada manzana debe pertenecer a un barrio."), sub="barrio", si=lambda d: d.get("tipo") != "mar", grupo=tr("Calles")),
        c("bloques", tr("Manzanas que no son edificios"), "lista", tr("Plazas, parques, playas y muelles. Las demás son edificios."), sub="bloque", como_bloques=True, si=lambda d: d.get("tipo") != "mar", grupo=tr("Calles")),
        c("ancho", tr("Ancho del mar en metros"), "entero", si=_es("mar"), grupo=tr("Calles")), c("alto", tr("Alto del mar en metros"), "entero", si=_es("mar"), grupo=tr("Calles")),
        c("islas", tr("Islas"), "lista", sub="isla", si=_es("mar"), grupo=tr("Calles")),
        c("barcos", tr("Barcos que navegan por él"), "refs", ref="modelo", si=_es("mar"), grupo=tr("Calles")),
        c("descripcion", tr("Descripción del mar"), "largo", si=_es("mar"), grupo=tr("Calles")),
        c("trafico", tr("Vehículos circulando"), "entero", defecto=3, grupo=tr("Vida")), c("peatones", tr("Peatones"), "entero", defecto=4, grupo=tr("Vida")),
        c("policia", tr("Hay policía"), "si_no", tr("Con no, aquí no sale ninguna patrulla, la radio de la policía no cuenta ninguna persecución y, si te buscan aquí, "
          "al poco la búsqueda se pierde porque te has ido de su jurisdicción. Cómo es esta policía se dice abajo, en «Cómo es la policía de aquí»."), defecto=True, grupo=tr("Policía")),
        c("perfil_policia", tr("Cómo es la policía de aquí"), "objeto", tr("Opcional. Vacío, la policía de siempre. Con algo puesto, la localidad lleva un perfil de policía: "
          "cuántas patrullas, hasta qué nivel de búsqueda llega, lo que tarda, qué medios tiene, cómo se llama y qué pasa al cruzar a otra localidad con ella detrás. "
          "En el archivo del mod se guarda dentro de «policia», junto con si la hay."), sub="perfil_policia", junto_a="policia", si=lambda d: d.get("tipo") != "mar", grupo=tr("Policía")),
        c("ambiente_general", tr("Ambiente general de la localidad"), "ref", tr("Opcional. Un sonido en bucle que suena más bajo debajo del de cada barrio: el viento de una sierra, el mar de una isla. "
          "Calla en los barrios que ya tienen ese mismo sonido. Vacío, solo suena el de cada barrio."), ref="sonido", grupo=tr("Sonido")),
        c("ambiente_general_volumen", tr("Volumen del ambiente general, por ciento"), "entero", tr("Respecto al del ambiente de los barrios. Vacío, 40."), minimo=1, maximo=100, grupo=tr("Sonido")),
        c("aparcados", tr("Hay coches aparcados"), "si_no", defecto=True, grupo=tr("Vida")),
        c("sucesos", tr("Sucesos callejeros que admite"), "refs", tr("Para un pueblo tranquilo: marca solo los que pegan, como el maletín perdido. Sin marcar ninguno, salen todos. "
          "Cada jugador puede quitar además los que no quiera, en Opciones, La calle."), ref="suceso", si=lambda d: d.get("tipo") != "mar", grupo=tr("Vida")),
        c("sin_sucesos", tr("Aquí no hay sucesos callejeros"), "si_no", tr("Con sí, no sale ninguno en esta localidad, aunque los de arriba estén marcados."), si=lambda d: d.get("tipo") != "mar", grupo=tr("Vida")),
        c("peces_solo_locales", tr("En la pesca, solo peces de esta localidad"), "si_no", tr("Con sí, no pican los peces que no tengan marcada esta localidad en «Solo en estas localidades»: "
          "útil si tu mapa tiene sus propios peces y no quieres que se cuelen los de serie. Si no hay ninguno de esas aguas, pica el pescado local que haya."), grupo=tr("Vida")),
        c("nombre_objeto", tr("Nombre de los objetos de colección"), defecto=tr("Cinta de casete"), grupo=tr("Vida")),
        c("casetes", tr("Posiciones de los objetos de colección"), "lista", sub="punto_xy", como_pares=("a", "b"), grupo=tr("Vida")),
        c("vias", tr("Recorrido de las vías del tranvía"), "lista", tr("Los cruces por los que pasan las vías, en orden. Basta con poner los cruces donde giran: entre uno y el siguiente, "
          "las vías van primero por la calle y luego por la avenida. Después del último vuelven al primero. Cada parada para en el punto de las vías que le queda más cerca. "
          "Si lo dejas vacío, el juego tiende las vías por el cruce más cercano a cada parada."), sub="cruce_via", como_pares=("a", "b"), si=lambda d: d.get("tipo") == "ciudad", grupo=tr("Transporte")),
        c("tren_eje", tr("La vía del tren va por"), "opcion", tr("La vía del tren cruza la localidad de lado a lado, en línea recta, y pasa por la estación. Por ella pasan trenes que se oyen venir. "
          "Si lo dejas sin valor, va por la calle o la avenida que pasa por delante de la estación de tren. Sin estación no hay vía."),
          ops=[("H", tr("Una calle, de oeste a este")), ("V", tr("Una avenida, de sur a norte"))], si=lambda d: d.get("tipo") != "mar", grupo=tr("Transporte")),
        c("tren_n", tr("Número de esa calle o avenida, empezando en cero"), "entero", tr("Las calles se cuentan desde el sur y las avenidas desde el oeste."), minimo=0,
          si=lambda d: d.get("tipo") != "mar", grupo=tr("Transporte")),
        c("transporte", tr("Poner el transporte público que falte"), "si_no", tr("Con sí, si la localidad no trae paradas de tranvía, estación de tren, aeropuerto o aeródromo, el juego se los pone al cargarla. "
          "Con no, la localidad tiene solo lo que tú le pongas."), defecto=True, si=lambda d: d.get("tipo") != "mar", grupo=tr("Transporte")),
        c("salida_agua", tr("Dónde caes al tirarte al agua"), "ref", tr("Opcional. Un lugar de un mapa de mar, por ejemplo el muelle del mar que lleva a tu puerto: "
          "al tirarte al agua desde un muelle o una playa de esta localidad apareces nadando junto a él, y al llegar a él sales a tierra por donde diga. "
          "Vacío, el juego usa tu embarcadero cuyo muelle del mar vuelve aquí, o el muelle del mar que lleva aquí."), ref="lugar", si=lambda d: d.get("tipo") != "mar", grupo=tr("Transporte")),
        c("epoca", tr("Año de otra época"), "entero", tr("Para una localidad de otro tiempo, como New Calder en 1929. Vacío, la de hoy. Con un año, no se llega volando "
          "ni aparece en el mapa de la comarca: solo se entra por sus salidas, por ejemplo una salida a pie."), minimo=1000, maximo=2100, si=lambda d: d.get("tipo") != "mar", grupo=tr("Transporte")),
        c("lugares", tr("Lugares incluidos en el propio mapa"), "lista", tr("También puedes crearlos en la sección Lugares eligiendo esta localidad."), sub="lugar", grupo=tr("Vida")),
    ]},
    "perfil_policia": {"titulo": tr("Policía de la localidad"), "campos": [
        c("densidad", tr("Cuántas patrullas, por uno"), "decimal", tr("1 es lo de serie; 0,5, la mitad; 2, el doble. Vale para las que te persiguen y para las que hacen la ronda. "
          "Siempre sale al menos una."), minimo=0.1, maximo=3),
        c("nivel_max", tr("Nivel de búsqueda más alto que alcanza"), "entero", tr("De 1 a 5. Un pueblo con un cuartelillo puede quedarse en el 2: por mucho que hagas, "
          "aquí la búsqueda no pasa de ese nivel."), minimo=1, maximo=5),
        c("retraso", tr("Segundos de más que tarda en llegar la primera patrulla"), "entero", tr("Para un sitio apartado: da tiempo a irse antes de que llegue nadie."), minimo=0, maximo=600),
        c("vehiculo", tr("Con qué sale la patrulla"), "opcion", tr("Sin valor, con el vehículo de la policía de serie, el coche patrulla. "
          "En la moto y en el cuatrimoto salen dos agentes. La unidad de asalto va siempre en su furgón, y en un servidor sale el coche."),
          ops=[("serie", tr("Lo de serie: el coche patrulla")), ("patrulla", tr("El coche patrulla")), ("moto", tr("En moto")),
               ("cuatrimoto", tr("En cuatrimoto"))]),
        c("controles", tr("Tiene controles de carretera y bandas de pinchos"), "si_no", tr("Vacío o sí, los tiene. También los controles en las salidas de la localidad."), defecto=True),
        c("helicoptero", tr("Tiene helicóptero"), "si_no", defecto=True),
        c("perros", tr("Tiene perros policía"), "si_no", defecto=True),
        c("lanchas", tr("Tiene lanchas para perseguirte si huyes por mar"), "si_no", defecto=True),
        c("especiales", tr("Tiene unidades especiales"), "si_no", tr("Los furgones blindados del nivel más alto."), defecto=True),
        c("jurisdiccion", tr("Cómo se llama esta policía"), ayuda=tr("Lo que dicen la voz y la radio: por ejemplo, la guardia rural de Valdeolmos. Vacío, «la policía de» y el nombre de la localidad.")),
        c("persecucion", tr("Si cambias de localidad con la policía detrás"), "opcion", tr("Lo que pasa al llegar aquí desde otra localidad buscado, o al salir de aquí si la otra no dice nada. "
          "Sin valor, lo de siempre: la búsqueda se acaba al cambiar de localidad, sin aviso. Si adonde llegas no hay policía, siempre se pierden en la frontera."),
          ops=[("sigue", tr("Sigue: la policía de allí toma el relevo con el mismo nivel")), ("control", tr("Control: además, te espera un control en la entrada")),
               ("frontera", tr("Frontera: los pierdes al cruzar, y se dice"))]),
    ]},
    "barrio": {"titulo": tr("Barrio"), "resumen": lambda d: f"{d.get('nombre', '?')}", "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("i", tr("Manzanas, de oeste a este"), "par", tr("Primera y última manzana, empezando en cero."), etiquetas=(tr("Primera manzana, de oeste a este"), tr("Última manzana, de oeste a este")), req=True),
        c("j", tr("Manzanas, de sur a norte"), "par", etiquetas=(tr("Primera manzana, de sur a norte"), tr("Última manzana, de sur a norte")), req=True),
        c("ambiente", tr("Sonido de ambiente"), "ref", ref="sonido", req=True, defecto="amb_residencial"),
        c("vehiculos", tr("Vehículos que circulan y aparcan"), "refs", ref="modelo"),
        c("banda", tr("Banda que manda en el barrio"), ayuda=tr("Déjalo vacío si no es de ninguna. El nombre tal cual: Los Calaveras, Los Lagartos, Los Barrenos, Los Tiburones o Los Cuervos, "
          "o el de una banda de la sección Bandas. El juego dice solo de quién es el barrio en cada momento: de esa banda, del jugador si lo conquista, o en guerra.")),
        c("descripcion", tr("Descripción"), "largo", tr("Cómo es el barrio. No escribas aquí de qué banda es: para eso está el campo anterior, y así la frase cambia cuando el barrio cambia de manos."), req=True),
        c("descripcion_conquistado", tr("Descripción cuando el barrio cambia de manos"), "largo", tr("Solo si la descripción habla de quién manda o de quién se ve por sus calles. Se usa cuando el barrio pasa a ser del jugador o de otra banda. Vacío: la descripción no cambia."))]},
    "bloque": {"titulo": tr("Manzana"), "resumen": lambda d: tr('Manzana {get}, {get2}: {get3}').format(get=(d.get('i', '?')), get2=(d.get('j', '?')), get3=(d.get('tipo', '?'))), "campos": [
        c("i", tr("Avenida, desde el oeste"), "entero", req=True, defecto=0), c("j", tr("Calle, desde el sur"), "entero", req=True, defecto=0),
        c("tipo", tr("Suelo"), "opcion", ops=BLOQUES[1:], req=True, defecto="plaza")]},
    "isla": {"titulo": tr("Isla"), "resumen": lambda d: f"{d.get('nombre', '?')}", "campos": [
        c("nombre", tr("Nombre"), req=True), c("x", tr("Metros al este"), "entero", req=True), c("y", tr("Metros al norte"), "entero", req=True),
        c("r", tr("Radio"), "entero", req=True, defecto=40)]},
    "cruce_via": {"titulo": tr("Cruce por el que pasan las vías"), "resumen": lambda d: tr('avenida {get}, calle {get2}').format(get=(d.get('a', '?')), get2=(d.get('b', '?'))), "campos": [
        c("a", tr("Número de avenida, desde el oeste, empezando en cero"), "entero", req=True, defecto=0, minimo=0),
        c("b", tr("Número de calle, desde el sur, empezando en cero"), "entero", req=True, defecto=0, minimo=0)]},
    "punto_xy": {"titulo": tr("Posición"), "resumen": lambda d: f"{d.get('a', '?')}, {d.get('b', '?')}", "campos": [
        c("a", tr("Metros al este"), "decimal", req=True, defecto=0), c("b", tr("Metros al norte"), "decimal", req=True, defecto=0)]},
    "inicio_personaje": {"titulo": tr("Dónde empieza el personaje"), "resumen": lambda d: f"{d.get('lugar', '?')}", "campos": [
        c("lugar", tr("Lugar de inicio"), "ref", ref="lugar", req=True, ayuda=tr("El sitio exacto donde aparece al empezar una partida nueva. Tiene que estar en una localidad del mod o del juego.")),
        c("mapa", tr("Localidad"), "ref", ref="mapa", ayuda=tr("Vacío, la localidad del lugar de inicio. Solo hace falta si el lugar está en otra localidad.")),
        c("mision", tr("Primera misión"), "ref", ref="mision", ayuda=tr("La que se marca en el móvil al empezar. Tiene que ser de la misma línea argumental que el personaje, o no tener línea.")),
        c("intro", tr("Narración de apertura"), "largo", ayuda=tr("Lo que cuenta el narrador al empezar una partida nueva, en lugar de la introducción de serie de Puerto Bravo. Un párrafo por línea. Vacío, la introducción de serie.")),
    ]},
    "personaje": {"titulo": tr("Personaje para elegir al empezar"), "resumen": lambda d: f"{d.get('nombre', '?')} {d.get('apellido', '')}", "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True, ayuda=tr("En los textos de la historia sustituye a Dani.")),
        c("apellido", tr("Apellido"), req=True),
        c("genero", tr("Le hablan"), "opcion", tr("Si lo dejas sin valor, quien juega elige al empezar si le hablan en masculino o en femenino. Ponlo solo si el personaje tiene que ser él o ella. "
          "En los textos, lo que cambia se escribe entre corchetes con las dos formas: Bienvenid[o|a], [el sobrino|la sobrina]."),
          ops=[("h", tr("En masculino")), ("m", tr("En femenino"))]),
        c("voz", tr("Con qué voz habla"), "opcion", tr("La de uno de los cuatro protagonistas que tienen sus frases grabadas. Sin valor, la de Dani."),
          ops=[("dani", tr("la de Dani")), ("alex", tr("la de Álex")), ("sam", tr("la de Sam")), ("cris", tr("la de Cris"))]),
        c("desc", tr("Descripción"), "largo", tr("Se lee en el menú de elegir personaje. Cuenta sus ventajas."), req=True),
        c("historia", tr("Historia propia"), ayuda=tr("Agrupa sus misiones con las de la misma línea argumental. Las misiones sin línea son de todos. Vacío, ve todas las misiones, como antes.")),
        c("inicio", tr("Dónde empieza"), "objeto", sub="inicio_personaje", ayuda=tr("Su sitio de inicio y su primera misión. Vacío, empieza como siempre: a la puerta del bar donde arranca la historia de serie.")),
        c("dinero", tr("Dinero inicial"), "entero"), c("salud_max", tr("Salud máxima"), "entero", minimo=50, maximo=150),
        c("animo", tr("Ánimo inicial, de 0 a 100"), "entero", minimo=0, maximo=100), c("reputacion", tr("Fama inicial en la calle"), "entero"),
        c("ciudadania", tr("Prestigio inicial entre los vecinos, de 0 a 100"), "entero", minimo=0, maximo=100),
        c("conduccion", tr("Nivel inicial de conducción"), "entero", minimo=0, maximo=10), c("punteria", tr("Nivel inicial de puntería"), "entero", minimo=0, maximo=10),
        c("resistencia", tr("Nivel inicial de resistencia"), "entero", minimo=0, maximo=10), c("pesca", tr("Nivel inicial de pesca"), "entero", minimo=0, maximo=10),
        c("arma", tr("Arma inicial"), "ref", ref="arma"),
        c("balas", tr("Balas de reserva del arma inicial"), "entero", tr("Vacío, las que trae el arma de serie."), minimo=0),
        c("botiquines", tr("Botiquines"), "entero"), c("ganzuas", tr("Ganzúas"), "entero")]},
    "prenda": {"titulo": tr("Prenda de la tienda de ropa"), "resumen": lambda d: tr('{get}: {get2} euros').format(get=(d.get('nombre', '?')), get2=(d.get('precio', '?'))), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Si coincide con una prenda del juego, la sustituye.")),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Como lo dice el juego. Al comprarla dirá: Sales con, y el nombre.")),
        c("precio", tr("Precio"), "entero", req=True, minimo=0),
        c("blindaje", tr("Blindaje que da"), "entero", tr("Vacío, es ropa corriente. Con un número, al ponértela el blindaje sube hasta ese valor si llevabas menos."), minimo=0, maximo=300),
        c("estilo", tr("Estilo"), "texto", tr("El identificador de uno de los estilos de El vestuario: calle, deporte, elegante, trabajo, fiesta, playa, abrigo, tactica o uno que hayas añadido allí. "
          "La tienda agrupa la ropa por estilos. A cada persona de la vida social le gusta uno: ir así a una cita se nota. Elegante, además, ayuda a vender coches.")),
        c("aficion", tr("Es del Atlético Bravo"), "si_no", tr("Con sí, va en el apartado del Atlético de la tienda y, puesto, se nota en el estadio y por la calle. Necesita la opción de la ropa del Atlético."), defecto=False),
        c("tiendas", tr("Tiendas de ropa que lo venden"), "refs", tr("Sin marcar ninguna, todas."), ref="lugar"),
        c("desc", tr("Descripción"), "largo", tr("La dice F1 en la tienda."))]},
    "calzado": {"titulo": tr("Calzado de la tienda de ropa"), "resumen": lambda d: tr('{get}: {get2} euros').format(get=(d.get('nombre', '?')), get2=(d.get('precio', '?'))), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Como lo dice el juego: Zapatillas de correr, Zapatos de tacón.")),
        c("precio", tr("Precio"), "entero", req=True, minimo=0),
        c("estilo", tr("Estilo"), "texto", tr("El identificador de uno de los estilos de El vestuario. Si es el mismo que el de la ropa que llevas, vas conjuntado, y en una cita se nota algo más.")),
        c("animo", tr("Ánimo que da estrenarlo"), "entero", minimo=0, maximo=30, defecto=1),
        c("suela", tr("Suela"), "opcion", tr("Cómo suena al andar: una capa que acompaña a cada paso. Sin valor, blanda."),
          ops=(("blanda", tr("Blanda, de goma")), ("dura", tr("Dura, de tacón o de cuero")), ("bota", tr("De bota, grave y pesada")))),
        c("desc", tr("Descripción"), "largo", tr("La dice F1 en la tienda."))]},
    "ajuste_vestuario": {"titulo": tr("El vestuario: estilo y citas"), "resumen": lambda d: tr('Ir con su estilo a una cita: {get} de afinidad más').format(get=(d.get('cita_estilo_afinidad', 2))), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("estilos", tr("Estilos de ropa"), "textos", tr("Uno por línea: el identificador, un igual y cómo se dice. Por ejemplo, elegante=elegante, o calle=de calle. "
          "La tienda de ropa agrupa por estos estilos, y la ropa, el calzado y las personas usan el identificador.")),
        c("cita_estilo_afinidad", tr("Afinidad de más si vas a una cita con el estilo que le gusta"), "entero", minimo=0, maximo=30, defecto=2),
        c("conjunto_afinidad", tr("Y si además el calzado va a juego"), "entero", minimo=0, maximo=30, defecto=1),
        c("vendedor_elegante", tr("Con ropa elegante, cuánto más vendes en el concesionario, en puntos de cada cien"), "entero", minimo=0, maximo=50, defecto=10),
        c("estilo_se_sabe_citas", tr("Citas que hacen falta para saber qué estilo le gusta"), "entero", tr("Después, su ficha lo dice."), minimo=0, maximo=20, defecto=2),
        c("frases_estilo_gusta", tr("Lo que se dice cuando vas con su estilo"), "textos", tr("Una por línea, con {n}."), grupo=tr("Frases")),
        c("frases_conjunto", tr("Y si vas conjuntado"), "textos", tr("Una por línea."), grupo=tr("Frases"))]},
    "complemento": {"titulo": tr("Complemento"), "resumen": lambda d: tr('{get} ({get2}): {get3} euros').format(get=(d.get('nombre', '?')), get2=(d.get('clase', '?')), get3=(d.get('precio', '?'))), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True),
        c("clase", tr("Clase"), req=True, ayuda=tr("De cada clase se lleva uno solo: gafas, cadena, anillo, reloj, gorra, pendiente, bolso, cinturón, pulsera, bufanda, corbata, perfume, piercing o la que tú inventes. "
          "Comprar otro de la misma clase sustituye al que se llevaba, y el anterior sigue siendo tuyo.")),
        c("precio", tr("Precio"), "entero", req=True, minimo=0),
        c("animo", tr("Ánimo que da estrenarlo"), "entero", minimo=0, maximo=30),
        c("aficion", tr("Es del Atlético Bravo"), "si_no", tr("Con sí, va en el apartado del Atlético de la tienda y, puesto, se nota en el estadio y por la calle. Necesita la opción de la ropa del Atlético."), defecto=False),
        c("tiendas", tr("Tiendas de ropa que lo venden"), "refs", tr("Sin marcar ninguna, todas."), ref="lugar"),
        c("desc", tr("Descripción"), "largo", tr("La dice F1 en la tienda."))]},
    "jornada": {"titulo": tr("Jornada de trabajo"), "resumen": lambda d: tr('{get}: {get2} euros').format(get=(d.get('nombre', '?')), get2=(d.get('paga', '?'))), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Por ejemplo: Jornada de panadero. Sale en la oficina de empleo.")),
        c("paga", tr("Paga por las ocho horas"), "entero", req=True, minimo=0),
        c("salud", tr("Salud que cambia"), "decimal", tr("Negativo si el trabajo es duro y desgasta; cero si no."), defecto=0)]},
    "combate": {"titulo": tr("Combate del gimnasio"), "resumen": lambda d: tr('{get}, {get2} asaltos').format(get=(d.get('nombre', '?')), get2=(d.get('asaltos', 1))), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("El juego trae boxeo y mma. Las victorias se cuentan con este identificador.")),
        c("nombre", tr("Nombre"), req=True),
        c("inscripcion", tr("Inscripción"), "entero", req=True, minimo=0),
        c("asaltos", tr("Asaltos seguidos"), "entero", tr("Cada asalto es un rival distinto, sin descanso entre ellos."), req=True, minimo=1, maximo=6, defecto=1),
        c("rivales", tr("Nombres de los rivales"), "textos", tr("Uno por línea. Se eligen al azar.")),
        c("salud", tr("Salud del primer rival"), "entero", req=True, minimo=10, defecto=60),
        c("salud_asalto", tr("Salud de más en cada asalto"), "entero", minimo=0, defecto=0),
        c("salud_victoria", tr("Salud de más por cada victoria que lleves"), "entero", minimo=0, defecto=20),
        c("premio", tr("Premio"), "entero", req=True, minimo=0),
        c("premio_victoria", tr("Premio de más por cada victoria que lleves"), "entero", minimo=0),
        c("victorias_tope", tr("Victorias que cuentan para subir el premio y la dureza"), "entero", tr("Pasadas esas victorias, el premio y la dureza del rival ya no suben más. De serie, 10."), minimo=0, defecto=10),
        c("deportivo", tr("Es un combate deportivo"), "si_no", tr("Con sí, que es lo normal, tumbar a los rivales no es delito ni baja tu prestigio entre los vecinos. "
          "Con no, es una pelea ilegal: cada rival que cae cuenta como una agresión si alguien lo ve."), defecto=True),
        c("prestigio", tr("Prestigio que da ganar, si es deportivo"), "decimal", tr("Reconocimiento entre los vecinos por cada victoria (issue 96). Una pelea ilegal da fama en la calle, como cualquier encargo."), minimo=0, maximo=20, defecto=1),
        c("forma", tr("Forma física que da ganar, si es deportivo"), "decimal", tr("Puntos de forma física, sobre cien, con la opción de que el cuerpo cambie."), minimo=0, maximo=20, defecto=2),
        c("fama", tr("Fama en la calle que da ganar, si es deportivo"), "decimal", tr("De serie, cero: el deporte reglado no da fama en la calle."), minimo=0, maximo=20, defecto=0),
        c("frases_victoria", tr("Al ganar, si es deportivo"), "textos", tr("Una por línea; se dice una al azar. Hueco: {n}, las victorias que llevas.")),
        c("ayuda", tr("Explicación"), "largo", tr("Lo que se oye con la ayuda de la opción."))]},
    "ajuste_combustible": {"titulo": tr("Combustible"), "resumen": lambda d: tr('Litro a {get} euros').format(get=(d.get('precio_litro', '?'))), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("precio_litro", tr("Precio del litro"), "decimal", req=True, defecto=1.6),
        c("autonomia", tr("Metros que da un depósito lleno a velocidad de crucero"), "entero", req=True, minimo=500, defecto=9000),
        c("reserva", tr("Tanto por ciento en el que avisa la reserva"), "entero", minimo=2, maximo=50, defecto=15),
        c("litros_bidon", tr("Litros de un bidón"), "entero", minimo=1, defecto=10),
        c("precio_bidon", tr("Precio de un bidón"), "entero", minimo=0, defecto=30),
        c("precio_asistencia", tr("Precio de la asistencia en carretera"), "entero", minimo=0, defecto=140),
        c("litros_asistencia", tr("Litros que trae la asistencia"), "entero", minimo=1, defecto=15),
        c("depositos", tr("Litros del depósito según el sonido del motor"), "lista", tr("Para los vehículos que no dicen su depósito. La línea llamada otros es la de los demás."),
          sub="deposito_motor", como_dicc=("clave", "valor"))]},
    "deposito_motor": {"titulo": tr("Depósito por motor"), "resumen": lambda d: tr('{get}: {get2} litros').format(get=(d.get("clave", "?")), get2=(d.get('valor', '?'))), "campos": [
        c("clave", tr("Sonido del motor"), ayuda=tr("Por ejemplo motor_moto. Con otros, vale para todos los que no estén en la lista.")),
        c("valor", tr("Litros"), "entero", req=True, minimo=1, defecto=45)]},
    "mueble": {"titulo": tr("Mueble de la casa"), "resumen": lambda d: tr('{get}: {get2} euros').format(get=(d.get('nombre', '?')), get2=(d.get('precio', '?'))), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("El juego trae recibidor, sofa, cocina, banera, cama y taller, y cada uno tiene su efecto. Puedes cambiarles el nombre, el precio y los textos. "
          "Uno con un identificador nuevo se puede comprar y se describe al entrar en su habitación, pero no tiene efecto propio.")),
        c("habitacion", tr("Habitación"), "opcion", tr("En cuál se nota."), ops=[("salir", tr("El recibidor")), ("salon", tr("El salón")), ("cocina", tr("La cocina")), ("bano", tr("El baño")), ("dormitorio", tr("El dormitorio")), ("garaje", tr("El garaje"))], req=True, defecto="salon"),
        c("nombre", tr("Nombre"), req=True),
        c("precio", tr("Precio"), "entero", req=True, minimo=0),
        c("desc", tr("Lo que se dice al entrar en la habitación"), "largo"),
        c("efecto", tr("Lo que mejora, explicado"), "largo"),
        c("caja_fuerte", tr("Es una caja fuerte"), "si_no", tr("Con sí, el dinero del armario de esa casa está a salvo de los ladrones.")),
        c("contra_robos", tr("Cuánto menos roban en esa casa, por ciento"), "entero", tr("Por ejemplo, una alarma: con 75, entran a robar cuatro veces menos."), minimo=0, maximo=100)]},
    "mejora": {"titulo": tr("Mejora del taller"), "resumen": lambda d: tr('{get}: {get2} niveles, {get3} euros el primero').format(get=(d.get('nombre', '?')), get2=(d.get('niveles', 3)), get3=(d.get('precio', '?'))), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("El juego trae motor, frenos, blindaje, neumaticos, suspension, escape y deposito. Con uno de esos identificadores cambias esa mejora; con uno nuevo, añades otra al taller.")),
        c("nombre", tr("Nombre"), req=True),
        c("efecto", tr("Qué mejora"), "opcion", tr("Lo que hace en el vehículo. Sin valor, la mejora se puede comprar y se describe, pero no cambia nada."),
          ops=[("motor", tr("Motor: más velocidad punta y aceleración, y suena más agudo")), ("frenos", tr("Frenos: frena en menos metros")), ("blindaje", tr("Blindaje: más resistencia")),
               ("neumaticos", tr("Neumáticos: frena mejor con lluvia, pincha menos y rueda con menos ruido")), ("suspension", tr("Suspensión: los choques hacen menos daño")),
               ("escape", tr("Escape: el motor suena más bajo y la policía te oye de menos lejos")), ("deposito", tr("Depósito: caben más litros de combustible"))]),
        c("niveles", tr("Cuántos niveles tiene"), "entero", minimo=1, maximo=5, defecto=3),
        c("aeronaves", tr("Se pone también a helicópteros y avionetas"), "si_no", tr("Con no, el taller no la ofrece a lo que vuela. El juego la ofrece en el motor y el blindaje.")),
        c("por_nivel", tr("Cuánto da cada nivel, en tanto por ciento"), "decimal", tr("Vacío, lo de serie: 7 el motor, 15 los frenos, 25 el blindaje, 25 los neumáticos, 15 la suspensión, 30 el escape y 30 el depósito."), minimo=0, maximo=100),
        c("precio", tr("Precio del primer nivel"), "entero", tr("Cada nivel cuesta este precio multiplicado por el número del nivel."), req=True, minimo=0),
        c("desc", tr("Explicación"), "largo")]},
    "ajuste_realismo": {"titulo": tr("Realismo"), "resumen": lambda d: tr("Sed, higiene, averías y normas de tráfico"), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("sed_horas", tr("Horas de juego hasta morirse de sed"), "entero", minimo=1, defecto=9),
        c("higiene_horas", tr("Horas de juego hasta necesitar una ducha de verdad"), "entero", minimo=1, defecto=30),
        c("pinchazo_km", tr("Cada cuántos kilómetros se pincha, de media"), "entero", minimo=1, defecto=35),
        c("revision_km", tr("Cada cuántos kilómetros toca revisión"), "entero", minimo=1, defecto=50),
        c("precio_rueda", tr("Precio de una rueda de repuesto"), "entero", minimo=0, defecto=80),
        c("precio_cambio_rueda", tr("Precio de cambiar la rueda en el taller"), "entero", minimo=0, defecto=60),
        c("precio_revision", tr("Precio de la revisión"), "entero", minimo=0, defecto=150),
        c("limite_ciudad", tr("Límite de velocidad, en kilómetros por hora"), "entero", minimo=10, defecto=50),
        c("margen_velocidad", tr("Tanto por ciento que se puede pasar del límite sin multa"), "entero", minimo=0, defecto=30),
        c("multa_semaforo", tr("Multa por saltarse un semáforo"), "entero", minimo=0, defecto=90),
        c("multa_velocidad", tr("Multa por exceso de velocidad"), "entero", minimo=0, defecto=120),
        c("puntos_carne", tr("Puntos del carné"), "entero", minimo=1, defecto=12),
        c("puntos_semaforo", tr("Puntos que quita un semáforo"), "entero", minimo=0, defecto=4),
        c("puntos_velocidad", tr("Puntos que quita el exceso de velocidad"), "entero", minimo=0, defecto=3),
        c("precio_carne", tr("Precio del curso de recuperación de puntos"), "entero", minimo=0, defecto=300),
        c("puntos_curso", tr("Puntos que devuelve el curso"), "entero", minimo=1, defecto=8)]},
    "tarifa": {"titulo": tr("Tarifa o precio"), "resumen": lambda d: tr('{get}: {get2} euros').format(get=(d.get('nombre', '?')), get2=(d.get('precio', '?'))), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Es el nombre con el que el juego busca esta tarifa: no lo cambies, o el juego dejará de encontrarla y cobrará el precio de siempre. "
          "Se pueden cambiar el precio y el nombre. Una tarifa con un identificador nuevo no la usa nadie.")),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Explica qué es. Solo se ve aquí, en el editor.")),
        c("precio", tr("Precio o cantidad, en euros"), "entero", tr("Es lo que el juego cobra o paga, y lo que dice en los menús y en las ayudas. "
          "Donde el precio sale de una cuenta, por ejemplo por cada nivel de búsqueda, esta es la base."), req=True, minimo=0)]},
    "ajuste_ambiente": {"titulo": tr("Radio a pie y en los locales"), "resumen": lambda d: tr("Reproductor con auriculares e hilo musical"), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("locales_con_musica", tr("Tipos de local donde suena la radio de fondo"), "textos", tr("Uno por línea, con el nombre interno del tipo: tienda, comida, bar, taberna, ropa, gimnasio... "
          "Cada lugar puede además pedirla o quitarla por su cuenta.")),
        c("volumen_auriculares", tr("Volumen de la radio por los auriculares, a pie, en tanto por ciento"), "entero", minimo=5, maximo=100, defecto=70),
        c("volumen_local", tr("Volumen de la música de fondo de los locales, en tanto por ciento"), "entero", minimo=2, maximo=100, defecto=30),
        c("noticias_movil_min", tr("Las noticias de la radio por el móvil, a pie: segundos entre titulares, como poco"), "entero",
          tr("Con la opción de las noticias a pie por el móvil, si te bajas con la radio en El Faro Noticias, los titulares te llegan al móvil. "
             "Cada vez tarda un tiempo distinto entre este y el de abajo."), minimo=20, maximo=3600, defecto=90),
        c("noticias_movil_max", tr("Y como mucho"), "entero", minimo=20, maximo=3600, defecto=150)]},
    "ajuste_vehiculos": {"titulo": tr("Mis vehículos y chófer"), "resumen": lambda d: tr('Hasta {get} vehículos del jugador en la calle; seguro a {get2} euros al día por vehículo; chófer de la banda').format(get=(d.get('tope_calle', 6)), get2=(d.get('seguro_cuota', 12))), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("tope_calle", tr("Vehículos del jugador que caben en la calle"), "entero", tr("Los vehículos del jugador no desaparecen. Al pasar de este número, el más antiguo va solo a un garaje con sitio; "
          "si no hay sitio, el juego avisa."), minimo=1, maximo=40, defecto=6),
        c("chofer_espera_min", tr("El chófer tarda en llegar, como poco, estos segundos"), "entero", minimo=1, maximo=600, defecto=25, grupo=tr("Chófer")),
        c("chofer_espera_max", tr("Y como mucho"), "entero", tr("Cada vez tarda un tiempo distinto entre los dos. Con lluvia tarda más, y de noche, algo menos."), minimo=1, maximo=900, defecto=75, grupo=tr("Chófer")),
        c("chofer_busqueda_max", tr("Nivel de búsqueda con el que todavía viene"), "entero", tr("Con más nivel de búsqueda que este, ni el chófer ni el mecánico se acercan."), minimo=0, maximo=5, defecto=2, grupo=tr("Chófer")),
        c("motor_parado", tr("Por debajo de esta velocidad se puede apagar el motor, en metros por segundo"), "decimal",
          tr("Con Mayúsculas E el jugador apaga el motor del vehículo y lo vuelve a arrancar. Solo se apaga con el vehículo parado o casi: por debajo de esta velocidad."),
          minimo=0, maximo=20, defecto=1.0, grupo=tr("Motor")),
        c("motor_danado_pct", tr("Por debajo de este estado, en por ciento, puede no arrancar"), "entero",
          tr("Un vehículo muy dañado tose y a veces no arranca. Con cero, arranca siempre."), minimo=0, maximo=100, defecto=15, grupo=tr("Motor")),
        c("motor_fallo_pct", tr("Probabilidad de que no arranque, en por ciento"), "entero",
          tr("Cada intento con el vehículo por debajo del estado de arriba falla con esta probabilidad."), minimo=0, maximo=100, defecto=50, grupo=tr("Motor")),
        c("motor_puente_segundos", tr("Segundos que cuesta arrancar un coche forzado, haciéndole el puente"), "decimal",
          tr("Con la opción Arrancar el motor al subir quitada, un coche cuya cerradura has forzado no tiene llave: al arrancarlo con Mayúsculas E tarda estos segundos. Con cero, arranca al momento."),
          minimo=0, maximo=30, defecto=3.0, grupo=tr("Motor")),
        c("seguro_cuota", tr("Cuota diaria del seguro por cada vehículo en la calle, en euros"), "entero",
          tr("El seguro de los vehículos se contrata en el móvil, en Mis vehículos. Cada medianoche cobra esto por cada vehículo de tierra del jugador que esté en la calle; "
          "los del garaje no pagan. Con cero, el seguro sale gratis."), minimo=0, maximo=5000, defecto=12, grupo=tr("Seguro")),
        c("seguro_franquicia_pct", tr("Franquicia: por ciento del precio del modelo"), "entero",
          tr("Lo que se paga cuando el seguro devuelve reparado un vehículo que ha explotado: este tanto por ciento de lo que cuesta el modelo en el concesionario."),
          minimo=0, maximo=100, defecto=10, grupo=tr("Seguro")),
        c("seguro_franquicia_min", tr("Franquicia mínima, en euros"), "entero",
          tr("La franquicia nunca baja de esto. Es la que pagan los vehículos que no se venden, como un taxi o una ambulancia que hayas hecho tuyos."),
          minimo=0, maximo=100000, defecto=150, grupo=tr("Seguro")),
        c("seguro_dias", tr("Días que tarda el seguro en devolver un vehículo"), "entero",
          tr("Cuando explota un vehículo asegurado, la grúa se lo lleva y lo devuelve reparado pasados estos días, a medianoche, en un garaje del jugador con sitio o a la puerta de un taller. "
          "Como poco, uno."), minimo=1, maximo=60, defecto=1, grupo=tr("Seguro")),
        c("seguro_mejoras", tr("La póliza cubre las mejoras del taller"), "si_no",
          tr("Con sí, que es lo de serie, el vehículo vuelve con todas sus mejoras del taller. Con no, vuelve de serie, sin ellas, y el juego lo dice al contratar el seguro, al llevarse el vehículo y al devolverlo."),
          defecto=True, grupo=tr("Seguro")),
        c("chofer_modelos", tr("Vehículos de la banda con los que puede venir"), "refs", tr("Viene con uno de ellos, al azar, cuando no le pides uno de tu garaje."), ref="modelo", grupo=tr("Chófer")),
        c("chofer_frases_sale", tr("Lo que dice al salir"), "textos", tr("Una frase por línea; dice una al azar. Lo que cambie según el protagonista sea él o ella va entre corchetes: jef[e|a]."), grupo=tr("Frases")),
        c("chofer_frases_llega", tr("Lo que dice al llegar"), "textos", tr("Una por línea."), grupo=tr("Frases")),
        c("chofer_frases_destino", tr("Lo que dice cuando no hay destino marcado"), "textos", tr("Una por línea."), grupo=tr("Frases")),
        c("chofer_frases_marcha", tr("Lo que dice al marcarle un destino"), "textos", tr("Una por línea."), grupo=tr("Frases")),
        c("chofer_frases_llegada", tr("Lo que dice al llegar al destino"), "textos", tr("Una por línea."), grupo=tr("Frases")),
        c("chofer_frases_espera", tr("Lo que dice cuando te bajas"), "textos", tr("Una por línea."), grupo=tr("Frases")),
        c("chofer_frases_adios", tr("Lo que dice al despedirlo"), "textos", tr("Una por línea."), grupo=tr("Frases")),
        c("nombres_propuestos", tr("Nombres propuestos para los vehículos"), "textos", tr("Uno por línea. Al ponerle nombre a un vehículo, Tabulador, o un botón del mando, propone unos cuantos al azar: para no tener que escribir."), grupo=tr("Nombres"))]},
    "ajuste_calle": {"titulo": tr("La calle: reacciones, policía y helicóptero"), "resumen": lambda d: tr('{get} patrullas de ronda; reacciones de la gente, botín, ambulancias, rendición y helicóptero').format(get=(d.get('patrullas', 2))), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("reaccion_cada", tr("Segundos entre dos frases de gente que huye"), "entero", tr("El juego no dice una frase de reacción antes de que pase este tiempo desde la anterior. Los gritos se oyen siempre."), minimo=1, maximo=120, defecto=8),
        c("grito_prob", tr("De cada cien que huyen, cuántos gritan"), "entero", minimo=0, maximo=100, defecto=50),
        c("panico_personas", tr("Gente que tiene que asustarse a la vez para que se oiga el pánico"), "entero", minimo=2, maximo=20, defecto=3),
        c("panico_segundos", tr("En cuántos segundos cuenta como a la vez"), "entero", minimo=1, maximo=20, defecto=3),
        c("panico_cada", tr("Segundos como poco entre un pánico y el siguiente"), "entero", minimo=1, maximo=600, defecto=20),
        c("frases_huye", tr("Lo que se dice cuando huye una persona"), "textos", tr("Una frase por línea. Donde pongas {quien} irá «Un hombre», «Una mujer» o su nombre, si ya te lo ha dicho.")),
        c("frases_huyen", tr("Lo que se dice cuando huyen varias"), "textos", tr("Una por línea. Donde pongas {n} irá cuántas son.")),
        c("frases_aparta", tr("Lo que se dice cuando alguien se aparta del claxon"), "textos", tr("Una por línea, con {quien}.")),
        c("parejas", tr("De cada cien peatones, cuántos pasean con alguien al lado"), "entero", tr("Son las parejas a las que se oye hablar al pasar."), minimo=0, maximo=100, defecto=20, grupo=tr("Gente que habla")),
        c("charla_poco", tr("Segundos entre dos conversaciones, con «pocas veces»"), "entero", tr("Es el tiempo medio; cada vez varía."), minimo=5, maximo=3600, defecto=150, grupo=tr("Gente que habla")),
        c("charla_normal", tr("Y con «de vez en cuando»"), "entero", minimo=5, maximo=3600, defecto=70, grupo=tr("Gente que habla")),
        c("charla_mucho", tr("Y con «a menudo»"), "entero", minimo=5, maximo=3600, defecto=30, grupo=tr("Gente que habla")),
        c("frases_charla", tr("Cómo se presenta lo que dice alguien al pasar"), "textos", tr("Una por línea. {quien} es «Un hombre» o «Una mujer», y {quien_min}, lo mismo en minúscula. Detrás va la frase que dice."), grupo=tr("Gente que habla")),
        c("charla_temas", tr("Temas de los que habla la gente entre sí"), "textos", tr("Uno por línea, con el nombre interno del tema de la base de conversación: tiempo, futbol, trabajo_duro, dinero, comida... "
          "Si lo dejas vacío, valen los de serie."), grupo=tr("Gente que habla")),
        c("municion_prob", tr("De cada cien enemigos caídos, cuántos sueltan munición"), "entero", tr("Solo la sueltan si el jugador lleva un arma igual que la suya."), minimo=0, maximo=100, defecto=70, grupo=tr("Botín y patrullas")),
        c("municion_min", tr("Munición que sueltan, como poco: tanto por ciento de un cargador"), "entero", minimo=1, maximo=1000, defecto=40, grupo=tr("Botín y patrullas")),
        c("municion_max", tr("Y como mucho"), "entero", minimo=1, maximo=1000, defecto=120, grupo=tr("Botín y patrullas")),
        c("arma_prob", tr("Con la opción de soltar armas, de cada cien, cuántos la sueltan"), "entero", minimo=0, maximo=100, defecto=35, grupo=tr("Botín y patrullas")),
        c("patrullas", tr("Patrullas que hacen la ronda cerca del jugador, de día"), "entero", tr("Con cero no hay ninguna."), minimo=0, maximo=8, defecto=2, grupo=tr("Botín y patrullas")),
        c("patrullas_noche", tr("Y de noche"), "entero", minimo=0, maximo=8, defecto=1, grupo=tr("Botín y patrullas")),
        c("auxilio_prob", tr("Si atacan al jugador y no hay patrulla cerca, de cada cien veces, cuántas sale una"), "entero", minimo=0, maximo=100, defecto=60, grupo=tr("Botín y patrullas")),
        c("disparos_cada", tr("Segundos en que una ráfaga de disparos cuenta como un solo delito"), "entero", tr("Disparar sin silenciador por la calle sube la búsqueda, pero los tiros seguidos dentro de este tiempo cuentan una vez. A cero, cuenta cada bala, como antes de la 1.7.6."), minimo=0, maximo=60, defecto=5, grupo=tr("Botín y patrullas")),
        c("disparos_nivel_max", tr("Nivel de búsqueda máximo solo por disparar"), "entero", tr("Disparar sin herir a nadie no sube la búsqueda más allá de este nivel. Herir o matar a gente o a policías sí. Con 5, sin límite."), minimo=1, maximo=5, defecto=2, grupo=tr("Botín y patrullas")),
        c("frases_auxilio", tr("Lo que grita el agente que va a por el agresor"), "textos", tr("Una por línea."), grupo=tr("Botín y patrullas")),
        c("ambulancia_prob", tr("De cada cien veces que cae alguien, cuántas acude una ambulancia"), "entero", minimo=0, maximo=100, defecto=80, grupo=tr("Ambulancias y rendición")),
        c("ambulancia_espera_min", tr("La ambulancia tarda en salir, como poco, estos segundos"), "entero", minimo=1, maximo=600, defecto=12, grupo=tr("Ambulancias y rendición")),
        c("ambulancia_espera_max", tr("Y como mucho"), "entero", minimo=1, maximo=900, defecto=30, grupo=tr("Ambulancias y rendición")),
        c("ambulancia_atiende", tr("Segundos que pasan los sanitarios atendiendo"), "entero", minimo=1, maximo=300, defecto=14, grupo=tr("Ambulancias y rendición")),
        c("rendicion_multa", tr("Rendirse: multa por cada nivel de búsqueda"), "entero", tr("Cuenta desde el nivel 3. Con menos, rendirse es una detención corriente."), minimo=1, defecto=300, grupo=tr("Ambulancias y rendición")),
        c("rendicion_dinero", tr("Y además, tanto por ciento del dinero que llevas, por cada nivel"), "entero", minimo=0, maximo=20, defecto=5, grupo=tr("Ambulancias y rendición")),
        c("rendicion_horas", tr("Horas de calabozo de más por cada nivel a partir del 2"), "entero", tr("La detención corriente son 8 horas."), minimo=1, maximo=48, defecto=8, grupo=tr("Ambulancias y rendición")),
        c("rendicion_nivel_armas", tr("Nivel desde el que se pierden todas las armas y el chaleco"), "entero", tr("Por debajo se pierden solo las de fuego, como en cualquier detención."), minimo=3, maximo=6, defecto=5, grupo=tr("Ambulancias y rendición")),
        c("frases_rendicion", tr("Lo que dice el agente que viene a esposarte"), "textos", tr("Una por línea. Lo que cambie según el protagonista sea él o ella va entre corchetes: quiet[o|a]."), grupo=tr("Ambulancias y rendición")),
        c("ventaja_mision", tr("Segundos de ventaja al volver a una misión tras ser detenido o caer"), "entero", tr("Si el tramo al que vuelves es despistar a la policía, tarda esto en volver a buscarte. Con la opción de Opciones apagada, o a cero, la busca enseguida."), minimo=0, maximo=300, defecto=20, grupo=tr("Ambulancias y rendición")),
        c("frases_ventaja_mision", tr("Lo que se dice al darte esa ventaja"), "textos", tr("Una por línea. {segundos} son los segundos de ventaja."), grupo=tr("Ambulancias y rendición")),
        c("helicoptero_nivel", tr("Nivel de búsqueda con el que sale el helicóptero"), "entero", minimo=1, maximo=5, defecto=5, grupo=tr("Helicóptero")),
        c("helicoptero_llega", tr("Segundos que tarda en llegar"), "entero", minimo=1, maximo=600, defecto=20, grupo=tr("Helicóptero")),
        c("helicoptero_salud", tr("Lo que aguanta"), "entero", tr("Un coche patrulla aguanta 150."), minimo=1, maximo=5000, defecto=260, grupo=tr("Helicóptero")),
        c("helicoptero_altura", tr("Altura a la que vuela, en metros"), "entero", tr("Con el motor de sonido envolvente, se le oye por encima."), minimo=5, maximo=200, defecto=40, grupo=tr("Helicóptero")),
        c("helicoptero_radio", tr("Radio del círculo que da sobre el jugador, en metros"), "entero", tr("Un arma solo le alcanza si llega hasta ahí."), minimo=10, maximo=200, defecto=45, grupo=tr("Helicóptero")),
        c("helicoptero_dano_minimo", tr("Daño mínimo del arma que puede hacerle algo"), "entero", tr("Las armas con menos daño por bala no le hacen nada. Los explosivos, siempre."), minimo=0, maximo=500, defecto=40, grupo=tr("Helicóptero")),
        c("helicoptero_multa", tr("Lo que se paga, al ser detenido, por cada helicóptero derribado"), "entero", minimo=0, defecto=2000, grupo=tr("Helicóptero")),
        c("helicoptero_pierde", tr("Segundos fuera de su vista para que te pierda"), "entero", tr("Pegado a una fachada. Al entrar en un edificio te pierde en el acto."), minimo=1, maximo=120, defecto=8, grupo=tr("Despistar al helicóptero")),
        c("helicoptero_busca", tr("Segundos que sigue buscando antes de irse"), "entero", minimo=1, maximo=600, defecto=35, grupo=tr("Despistar al helicóptero")),
        c("helicoptero_reconoce", tr("Segundos al descubierto para que te reconozca"), "entero", minimo=1, maximo=60, defecto=4, grupo=tr("Despistar al helicóptero")),
        c("helicoptero_vuelve", tr("Segundos hasta que vuelve otro"), "entero", tr("Después de irse o de ser derribado, si el jugador sigue con ese nivel de búsqueda."), minimo=1, maximo=3600, defecto=90, grupo=tr("Despistar al helicóptero")),
        c("megafono", tr("Lo que dice por el altavoz"), "textos", tr("Una frase por línea; dice una al azar."), grupo=tr("Despistar al helicóptero")),
        c("helicoptero_sin_techo", tr("Tipos de lugar que no tienen techo"), "textos", tr("Uno por línea, con el nombre interno del tipo. Al entrar en cualquier otro lugar, el helicóptero deja de ver al jugador."), grupo=tr("Despistar al helicóptero"))]},
    "ajuste_guerra": {"titulo": tr("Guerra de barrios en la calle"), "resumen": lambda d: tr('{get} oleadas para conquistar y {get2} para defender').format(get=(d.get('oleadas', 3)), get2=(d.get('defensa_oleadas', 2))), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("miembros_prob", tr("De cada cien peatones del barrio de una banda, cuántos son de la banda"), "entero", tr("Solo con el modo de guerra de barrios en la calle encendido."), minimo=0, maximo=100, defecto=35),
        c("bajas_para_empezar", tr("Bajas en su barrio con las que la banda declara la guerra"), "entero", minimo=1, maximo=20, defecto=2),
        c("ventana_bajas", tr("Segundos en los que cuentan esas bajas"), "entero", minimo=10, maximo=3600, defecto=180),
        c("oleadas", tr("Oleadas para conquistar un barrio"), "entero", minimo=1, maximo=10, defecto=3),
        c("defensa_oleadas", tr("Oleadas para defender un barrio tuyo"), "entero", minimo=1, maximo=10, defecto=2),
        c("oleada_base", tr("Enemigos de la primera oleada"), "entero", tr("Cada oleada trae uno más que la anterior. La última, si la banda tiene refuerzos con vehículo, trae a algunos en él."), minimo=1, maximo=12, defecto=3),
        c("pausa_min", tr("Segundos de respiro entre oleadas, como poco"), "entero", minimo=1, maximo=300, defecto=8),
        c("pausa_max", tr("Y como mucho"), "entero", minimo=1, maximo=600, defecto=15),
        c("fuera_max", tr("Segundos que se puede estar fuera del barrio sin perder la pelea"), "entero", minimo=5, maximo=600, defecto=25),
        c("premio_conquista", tr("Dinero al conquistar un barrio"), "entero", minimo=0, defecto=2500, grupo=tr("Premios y frases")),
        c("premio_defensa", tr("Dinero al defender un barrio"), "entero", minimo=0, defecto=800, grupo=tr("Premios y frases")),
        c("frases_empieza", tr("Lo que se dice al empezar una conquista"), "textos", tr("Una por línea. {banda} es la banda y {barrio}, el barrio."), grupo=tr("Premios y frases")),
        c("frases_defensa", tr("Lo que se dice al empezar una defensa"), "textos", tr("Una por línea, con {banda} y {barrio}."), grupo=tr("Premios y frases")),
        c("frases_gana", tr("Lo que se dice al ganar"), "textos", tr("Una por línea, con {banda} y {barrio}."), grupo=tr("Premios y frases")),
        c("frases_retirada", tr("Lo que se dice al retirarse"), "textos", tr("Una por línea, con {banda} y {barrio}."), grupo=tr("Premios y frases")),
        c("pelea_base", tr("Enemigos de una pelea buscada"), "entero", tr("Buscar pelea con una banda, en el móvil, Territorios: no hay barrio en juego. Vale con el modo de guerra en la calle apagado."), minimo=1, maximo=12, defecto=3, grupo=tr("Buscar pelea")),
        c("pelea_larga_tandas", tr("Tandas de la pelea larga"), "entero", tr("Cada tanda trae uno más que la anterior."), minimo=2, maximo=6, defecto=2, grupo=tr("Buscar pelea")),
        c("pelea_enfado", tr("Cuánto empeora la relación con la banda al retarla"), "entero", tr("La relación va de menos cien a cien. Aparte, cada baja la empeora como siempre."), minimo=0, maximo=100, defecto=6, grupo=tr("Buscar pelea")),
        c("pelea_espera", tr("Segundos de espera entre una pelea buscada y la siguiente"), "entero", minimo=0, maximo=3600, defecto=45, grupo=tr("Buscar pelea")),
        c("premio_pelea", tr("Dinero al ganar una pelea buscada"), "entero", tr("De serie, nada: solo lo que sueltan al caer."), minimo=0, defecto=0, grupo=tr("Buscar pelea")),
        c("frases_pelea", tr("Lo que se dice al retar a una banda"), "textos", tr("Una por línea, con {banda} y {barrio}."), grupo=tr("Buscar pelea")),
        c("frases_pelea_gana", tr("Lo que se dice al ganar la pelea"), "textos", tr("Una por línea, con {banda} y {barrio}."), grupo=tr("Buscar pelea"))]},
    "ajuste_gente": {"titulo": tr("Gente de la calle"), "resumen": lambda d: tr("Nombres, apellidos, oficios, frases, apodos y nombres de perro") + (tr(", en lugar de los del juego") if d.get("sustituir") else tr(", añadidos a los del juego")), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("sustituir", tr("Mis listas sustituyen a las del juego"), "si_no", tr("Con no, que es lo normal, lo que escribas en cada lista se añade a lo que ya trae el juego. "
          "Con sí, cada lista que rellenes ocupa el sitio de la del juego; las que dejes vacías siguen siendo las del juego.")),
        c("nombres_h", tr("Nombres de hombre"), "textos", tr("Uno por línea. Son los de la gente con la que hablas por la calle."), grupo=tr("Nombres")),
        c("nombres_m", tr("Nombres de mujer"), "textos", tr("Uno por línea."), grupo=tr("Nombres")),
        c("apellidos", tr("Apellidos"), "textos", tr("Uno por línea."), grupo=tr("Nombres")),
        c("apodos", tr("Apodos de los objetivos de los contratos"), "textos", tr("Uno por línea, con su artículo: el Chato, la Culebra."), grupo=tr("Nombres")),
        c("perros", tr("Nombres de perro de la protectora"), "textos", tr("Uno por línea."), grupo=tr("Nombres")),
        c("oficios", tr("Oficios"), "lista", tr("A qué se dedica la gente de la calle. Cada oficio dice entre qué edades se tiene."), sub="oficio", grupo=tr("Oficios y frases")),
        c("frases", tr("Frases sueltas de la gente"), "textos", tr("Una por línea. Es lo que te dice alguien al pulsar Intro a su lado."), grupo=tr("Oficios y frases")),
        c("bandas_propias", tr("Nombres para la banda del jugador"), "textos", tr("Uno por línea. El juego elige uno al reclutar al primero; después se puede cambiar."), grupo=tr("Otros nombres")),
        c("rivales_carrera", tr("Cómo se llama a los rivales de las carreras de las misiones"), "textos", tr("Uno por línea, hasta cuatro: el coche rojo, la furgoneta blanca."), grupo=tr("Otros nombres")),
        c("nombres_servidor", tr("Nombres de los personajes de un servidor en línea"), "textos", tr("Uno por línea. Son los personajes que lleva el servidor cuando alguien entra en él con estos datos."), grupo=tr("Otros nombres")),
        c("frases_chat", tr("Frases ya escritas para el chat"), "textos", tr("Una por línea. Al escribir un mensaje a los demás jugadores, Tabulador, o un botón del mando, pasa por ellas y deja escrita la elegida: para no tener que escribir."), grupo=tr("Frases ya escritas")),
        c("rol_frases_ic", tr("Frases ya escritas para hablar en personaje"), "textos", tr("Una por línea. Se ofrecen al hablar en personaje en un servidor con canales de rol."), grupo=tr("Frases ya escritas")),
        c("rol_frases_yo", tr("Acciones ya escritas para el rol"), "textos", tr("Una por línea, en minúscula y sin el nombre delante: saluda con la mano. El juego pone delante el nombre del personaje."), grupo=tr("Frases ya escritas")),
        c("rol_frases_ooc", tr("Frases ya escritas para hablar fuera de personaje"), "textos", tr("Una por línea."), grupo=tr("Frases ya escritas")),
        c("frases_servidor_paseante", tr("Frases de los paseantes de un servidor en línea"), "textos", tr("Una por línea. Es lo que dice de vez en cuando un personaje de esa clase, de los que lleva el servidor, a quien tiene cerca. Vacío, las que trae el servidor."), grupo=tr("Personajes de un servidor")),
        c("frases_servidor_ratero", tr("Frases de los rateros de un servidor en línea"), "textos", tr("Una por línea. Es lo que dice de vez en cuando un personaje de esa clase, de los que lleva el servidor, a quien tiene cerca. Vacío, las que trae el servidor."), grupo=tr("Personajes de un servidor")),
        c("frases_servidor_pistolero", tr("Frases de los pistoleros de un servidor en línea"), "textos", tr("Una por línea. Es lo que dice de vez en cuando un personaje de esa clase, de los que lleva el servidor, a quien tiene cerca. Vacío, las que trae el servidor."), grupo=tr("Personajes de un servidor")),
        c("frases_servidor_ladron", tr("Frases de los ladrones de coches de un servidor en línea"), "textos", tr("Una por línea. Es lo que dice de vez en cuando un personaje de esa clase, de los que lleva el servidor, a quien tiene cerca. Vacío, las que trae el servidor."), grupo=tr("Personajes de un servidor")),
        c("frases_servidor_atracador", tr("Frases de los atracadores de un servidor en línea"), "textos", tr("Una por línea. Es lo que dice de vez en cuando un personaje de esa clase, de los que lleva el servidor, a quien tiene cerca. Vacío, las que trae el servidor."), grupo=tr("Personajes de un servidor"))]},
    "oficio": {"titulo": tr("Oficio"), "resumen": lambda d: f"{d.get('nombre', '?')}" + (f", {d['femenino']}" if d.get("femenino") else ""), "campos": [
        c("nombre", tr("Nombre, en masculino"), req=True, ayuda=tr("Como lo dice la persona: camarero, en paro.")),
        c("femenino", tr("En femenino"), ayuda=tr("Vacío, si se dice igual: taxista, estudiante.")),
        c("edad_min", tr("Edad mínima"), "entero", tr("Vacío, cualquiera. La gente de la calle tiene entre 19 y 74 años."), minimo=0, maximo=120),
        c("edad_max", tr("Edad máxima"), "entero", tr("Vacío, cualquiera. Por ejemplo 27 para un estudiante, o 66 para un trabajo del que uno se jubila."), minimo=0, maximo=120),
        c("peso", tr("Cuánto abunda"), "decimal", tr("Vacío, 1. Con 3 sale tres veces más que uno corriente entre la gente de su edad."), minimo=0.01, maximo=100)]},
    "caracter": {"titulo": tr("Carácter de la gente"), "resumen": lambda d: f"{d.get('id', '?')}: {d.get('desc', '')}", "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("El juego trae amable, hablador, seco, timido y chulo. Con uno de esos cambias ese carácter; con uno nuevo, añades otro, y la gente de la calle puede salir con él.")),
        c("desc", tr("Cómo te habla"), req=True, ayuda=tr("Completa la frase «Te habla...»: amable, con chulería, de pocas palabras.")),
        c("desc_ia", tr("Cómo es, para el modo de inteligencia artificial"), ayuda=tr("Completa la frase «Eres una persona...», en femenino: amable y cordial, seca, de pocas palabras.")),
        c("habla", tr("Habla con las frases de"), "opcion", tr("El juego trae frases escritas para sus cinco caracteres. Un carácter nuevo usa las de uno de ellos."),
          ops=[("amable", tr("El amable")), ("hablador", tr("El hablador")), ("seco", tr("El seco")), ("timido", tr("El tímido")), ("chulo", tr("El chulo"))]),
        c("saludo", tr("Confianza que gana con un saludo"), "entero", minimo=-100, maximo=100, defecto=4),
        c("cumplido", tr("Confianza que gana con un cumplido"), "entero", minimo=-100, maximo=100, defecto=6),
        c("chiste", tr("Confianza que gana con un chiste que le hace gracia"), "entero", tr("También decide cuántas veces le hace gracia."), minimo=-100, maximo=100, defecto=4),
        c("insulto", tr("Confianza que pierde con un insulto"), "entero", tr("En negativo."), minimo=-100, maximo=0, defecto=-30),
        c("valor", tr("Valor, de 0 a 1"), "decimal", tr("Con mucho valor, se te encara si le insultas y grita pidiendo ayuda si le amenazas; con poco, huye o suelta el dinero."), minimo=0, maximo=1, defecto=0.3)]},
    "banda": {"titulo": tr("Banda"), "resumen": lambda d: f"{d.get('nombre', '?')}", "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Como lo dice el juego, y como se escribe en el campo Banda de un barrio: Los Calaveras.")),
        c("tipos", tr("Tipos de enemigo con los que pelea"), "refs", tr("Los que salen al conquistarle un barrio. El primero es el pandillero corriente y el último, el más duro. Sin marcar ninguno, los pandilleros del juego."), ref="tipo_enemigo"),
        c("refuerzo", tr("Tipo de enemigo de sus refuerzos"), "ref", tr("Si ese tipo va en vehículo, en el último asalto de una conquista llegan en él. Sin valor, no tiene refuerzos."), ref="tipo_enemigo"),
        c("callejero", tr("Tipo de enemigo de los suyos que andan por la calle"), "ref", tr("Sin valor, no se les ve por la calle. Con valor, entre la gente de los barrios que son de esta banda hay alguno de los suyos."), ref="tipo_enemigo")]},
    "tipo_enemigo": {"titulo": tr("Tipo de enemigo"), "resumen": lambda d: tr('{get} ({get2}): {get3}, salud {get4}').format(get=(d.get('nombre', '?')), get2=(d.get('id', '?')), get3=(d.get('arma', '?')), get4=(d.get('salud', 60))) + (tr(', en {vehiculo}').format(vehiculo=(d['vehiculo'])) if d.get("vehiculo") else tr(", a pie")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Con él lo eligen los grupos de enemigos de las misiones, las bandas, la policía y la caja de los locales. Si coincide con uno del juego, lo cambia: "
          "por ejemplo agente, guardaespaldas, vigilante o pandillero.")),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Cómo lo llama el juego: Matón, Vigilante de seguridad.")),
        c("arma", tr("Arma"), "ref", ref="arma", req=True, defecto="pistola"),
        c("armas", tr("O una de estas armas, al azar"), "refs", tr("Si marcas alguna, cada enemigo de este tipo sale con una de ellas. Marca la misma idea varias veces en tipos distintos si quieres más variedad."), ref="arma"),
        c("salud", tr("Salud"), "entero", tr("Un peatón aguanta 50 y el jugador, 100."), req=True, minimo=1, defecto=60),
        c("punteria", tr("Puntería, de 0 a 1"), "decimal", tr("Lo que acierta a quemarropa; de lejos acierta menos. Un enemigo corriente tiene 0,42."), minimo=0.02, maximo=1, defecto=0.42),
        c("vehiculo", tr("Va en este vehículo"), "ref", tr("Sin valor, va a pie. Con valor, llega en él: viene por la calle hacia el jugador, para cerca y se bajan. En la policía es el vehículo de la patrulla."), ref="modelo"),
        c("ocupantes", tr("Cuántos caben en el vehículo"), "entero", tr("Si el grupo es mayor, vienen en varios vehículos. En la policía, cuántos agentes se bajan de cada patrulla."), minimo=1, maximo=8, defecto=2,
          si=lambda d: d.get("vehiculo")),
        c("voz", tr("Voz"), "opcion", tr("El tono de sus gritos. Sin valor, cada uno la suya."), ops=[("grave", tr("Grave")), ("aguda", tr("Aguda"))]),
        c("casco", tr("Lleva casco"), "si_no", tr("Para la mitad de cada golpe hasta que se le rompe, y se dice al verte. Se quita con la opción Enemigos con casco."), defecto=False),
        c("frases", tr("Frases que grita al verte"), "textos", tr("Una por línea. Las dice el lector, con su nombre delante. Lo que cambie según el protagonista sea él o ella va entre corchetes: A por [él|ella]."))]},
    "policia_nivel": {"titulo": tr("Policía de un nivel de búsqueda"), "resumen": lambda d: tr('Nivel {get}: {v}').format(get=(d.get('nivel', '?')), v=(', '.join(d.get('tipos') or []) or tr('sin tipos'))), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("El juego usa nivel_1, nivel_2, nivel_3, nivel_4 y nivel_5: con uno de esos cambias ese nivel.")),
        c("nivel", tr("Nivel de búsqueda"), "entero", req=True, minimo=1, maximo=5, defecto=1),
        c("tipos", tr("Tipos de agente que salen"), "refs", tr("Cada patrulla que sale a por el jugador con este nivel trae agentes de uno de estos tipos, al azar. El tipo dice su arma, su salud, su vehículo y cuántos se bajan."),
          ref="tipo_enemigo", req=True),
        c("aviso", tr("Aviso al llegar a este nivel"), "largo", tr("Se dice después de «Nivel de búsqueda tantos de 5». Sirve para avisar de que sale una unidad especial."))]},
    "caja_local": {"titulo": tr("Caja de un tipo de local"), "resumen": lambda d: tr('{get}: de {get2} a {get3} euros').format(get=(d.get('id', '?')), get2=(d.get('minimo', 0)), get3=(d.get('maximo', 0))) + (tr(', {guardias} de guardia').format(guardias=(d['guardias'])) if d.get("guardias") else ""), "campos": [
        c("id", tr("Tipo de local"), "opcion", tr("Lo que hay en la caja vale para todos los locales de ese tipo."), ops=TIPOS_LUGAR, req=True, defecto="tienda"),
        c("minimo", tr("En la caja hay, como poco"), "entero", req=True, minimo=0, defecto=150),
        c("maximo", tr("Y como mucho"), "entero", tr("Cada día, cada local tiene una cantidad distinta entre las dos."), req=True, minimo=0, defecto=500),
        c("guardias", tr("Cuántos la guardan"), "entero", tr("Vacío o cero, nadie."), minimo=0, maximo=12),
        c("guardia", tr("Tipo de enemigo de la guardia"), "ref", ref="tipo_enemigo"),
        c("busqueda", tr("Nivel de búsqueda al atracarla"), "entero", minimo=0, maximo=5, defecto=2)]},
    "plato_domicilio": {"titulo": tr("Plato o bebida a domicilio"), "resumen": lambda d: tr('{get}: {get2} euros').format(get=(d.get('nombre', '?')), get2=(d.get('precio', '?'))), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Si coincide con uno de la carta del juego, lo cambia; si es nuevo, se añade a la carta.")),
        c("nombre", tr("Nombre"), req=True),
        c("tipo", tr("Qué es"), "opcion", ops=[("comida", tr("Comida")), ("bebida", tr("Bebida"))], defecto="comida"),
        c("precio", tr("Precio"), "entero", req=True, minimo=0, defecto=8),
        c("hambre", tr("Hambre que quita, de 0 a 100"), "entero", tr("Solo cuenta con la vida realista activada. Con 100, quita toda el hambre."), minimo=0, maximo=100, defecto=40),
        c("sed", tr("Sed que quita, de 0 a 100"), "entero", tr("Solo cuenta con la vida realista activada."), minimo=0, maximo=100, defecto=0),
        c("salud", tr("Salud que da"), "entero", minimo=0, maximo=200, defecto=15),
        c("desc", tr("Explicación con F1"), "largo")]},
    "carta": {"titulo": tr("Carta de un local de comida"), "resumen": lambda d: tr('{get}: {len} platos y bebidas').format(get=(d.get('nombre', d.get('id', '?'))), len=(len(d.get('platos') or []))), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Los lugares la eligen por él en su campo Carta. Si coincide con una carta del juego, la sustituye entera.")),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Para reconocerla en el editor, por ejemplo Heladería o Asador.")),
        c("platos", tr("Platos y bebidas"), "lista", tr("Lo que se pide en los locales con esta carta. Cada uno dice cuánta hambre y cuánta sed quita y cuánta salud da."), sub="plato_carta", req=True)]},
    "plato_carta": {"titulo": tr("Plato o bebida de una carta"), "resumen": lambda d: tr('{get}: {get2} euros').format(get=(d.get('nombre', '?')), get2=(d.get('precio', '?'))), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Como lo dice el juego en el menú del local.")),
        c("tipo", tr("Qué es"), "opcion", tr("Una bebida suena al beber y, sin sed, el juego te dice que no la necesitas."), ops=[("comida", tr("Comida")), ("bebida", tr("Bebida"))], defecto="comida"),
        c("precio", tr("Precio"), "entero", tr("En un local de precios triples, se paga el triple."), req=True, minimo=0, defecto=5),
        c("hambre", tr("Hambre que quita, de 0 a 100"), "entero", tr("Solo cuenta con la vida realista activada."), minimo=0, maximo=100, defecto=30),
        c("sed", tr("Sed que quita, de 0 a 100"), "entero", tr("Solo cuenta con la vida realista activada."), minimo=0, maximo=100, defecto=0),
        c("salud", tr("Salud que da"), "entero", minimo=0, maximo=200, defecto=10),
        c("desc", tr("Explicación con F1"), "largo")]},
    "ajuste_domicilio": {"titulo": tr("Comida a domicilio: tiempos y frases"), "resumen": lambda d: tr('El pedido tarda de {get} a {get2} minutos del juego').format(get=(d.get('espera_min', 22)), get2=(d.get('espera_max', 40))), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("espera_min", tr("El pedido tarda, como poco, estos minutos del juego"), "entero", tr("Un minuto del juego son dos segundos de reloj."), minimo=1, maximo=600, defecto=22),
        c("espera_max", tr("Y como mucho"), "entero", tr("Cada vez tarda un tiempo distinto entre los dos."), minimo=1, maximo=900, defecto=40),
        c("lluvia_extra", tr("Tanto por ciento que tarda de más si llueve"), "entero", minimo=0, maximo=300, defecto=25),
        c("tope_cosas", tr("Cosas que caben en un pedido"), "entero", minimo=1, maximo=12, defecto=4),
        c("espera_puerta", tr("Minutos del juego que espera el repartidor si no estás"), "entero", minimo=1, maximo=240, defecto=20),
        c("busqueda_max", tr("Nivel de búsqueda con el que todavía te traen el pedido"), "entero", minimo=0, maximo=5, defecto=1),
        c("radio_casa", tr("Metros a los que cuenta que estás en casa"), "entero", minimo=5, maximo=100, defecto=28),
        c("margen_reloj", tr("Tanto por ciento de margen si el reloj se para o va hacia atrás"), "entero", tr("El pedido cuenta también el tiempo que pasa jugando: llega como mucho este tanto por ciento más tarde de lo que le tocaba, aunque cambies la hora con un truco o el servidor la corrija."), minimo=0, maximo=300, defecto=25),
        c("locales", tr("Nombres de los sitios que reparten"), "textos", tr("Uno por línea. Cada pedido sale de uno, al azar."), grupo=tr("Frases")),
        c("frases_pedido", tr("Lo que te dicen al pedir"), "textos", tr("Una por línea. {local} es el sitio, {cosas} lo que pides, {minutos} lo que tardará y {casa} tu casa."), grupo=tr("Frases")),
        c("frases_llega", tr("Lo que dice el repartidor al llegar"), "textos", tr("Una por línea, con {nombre} y {local}."), grupo=tr("Frases")),
        c("frases_come", tr("Cómo te lo tomas"), "textos", tr("Una por línea."), grupo=tr("Frases")),
        c("frases_espera", tr("El aviso cuando llega y no estás"), "textos", tr("Una por línea, con {nombre}, {local}, {casa} y {minutos}."), grupo=tr("Si no estás")),
        c("frases_se_va", tr("Lo que se dice cuando se va con el pedido"), "textos", tr("Una por línea, con {nombre}, {local} y {casa}."), grupo=tr("Si no estás"))]},
    "pasillo": {"titulo": tr("Pasillo de tienda"), "resumen": lambda d: f"{d.get('nombre', '?')} ({d.get('id', '?')})", "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Con él lo eligen los productos y los tipos de tienda. Si coincide con uno del juego, lo cambia.")),
        c("nombre", tr("Nombre, con su artículo"), req=True, ayuda=tr("Como lo dice el juego al llegar al pasillo, en minúsculas y con el artículo delante: la frutería, los congelados.")),
        c("desc", tr("Descripción"), "largo", tr("Lo que se dice al llegar: qué hay, a qué huele, qué se oye."))]},
    "producto": {"titulo": tr("Producto de tienda de comida"), "resumen": lambda d: tr('{get}: {get2} euros, en {get3}').format(get=(d.get('nombre', '?')), get2=(d.get('precio', '?')), get3=(d.get('pasillo', '?'))), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Con él lo piden las recetas. Si coincide con uno del juego, lo cambia; si es nuevo, se añade a su pasillo.")),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Con la cantidad, si quieres: Tomates, un kilo.")),
        c("pasillo", tr("Pasillo en el que está"), "ref", tr("Se vende en las tiendas que tengan ese pasillo."), ref="pasillo", req=True, defecto="despensa"),
        c("precio", tr("Precio"), "entero", tr("En un supermercado. Cada tipo de tienda le aplica su recargo, y cada día cambia un poco."), req=True, minimo=1, defecto=2),
        c("sitio", tr("Dónde se guarda en casa"), "opcion", tr("La nevera y la despensa tienen cada una su sitio limitado."), ops=[("despensa", tr("En la despensa")), ("nevera", tr("En la nevera"))], defecto="despensa"),
        c("caduca", tr("Días que aguanta"), "entero", tr("Contados desde el día en que se compra. Vacío o cero, no caduca. Lo caducado se tira solo al abrir la nevera o la despensa, avisando."), minimo=0, maximo=365),
        c("hambre", tr("Hambre que quita si se come tal cual, de 0 a 100"), "entero", tr("Déjalo vacío, con la sed, la salud y el ánimo, si es solo para cocinar. El hambre y la sed solo cuentan con la vida realista activada."),
          minimo=0, maximo=100, grupo=tr("Si se come sin cocinar")),
        c("sed", tr("Sed que quita, de 0 a 100"), "entero", minimo=0, maximo=100, grupo=tr("Si se come sin cocinar")),
        c("salud", tr("Salud que da"), "entero", minimo=0, maximo=200, grupo=tr("Si se come sin cocinar")),
        c("animo", tr("Ánimo que da"), "entero", minimo=-20, maximo=20, grupo=tr("Si se come sin cocinar")),
        c("bebida", tr("Es una bebida"), "si_no", tr("Suena a beber y se pide con sed, no con hambre."), grupo=tr("Si se come sin cocinar")),
        c("aseo", tr("Higiene que da, si es de aseo, de 0 a 100"), "entero", tr("Para la droguería: desodorante, toallitas... Se usa desde lo que llevas encima y quita esa suciedad, "
          "pero sin ducha nunca se queda del todo limpio. Solo cuenta con la vida realista. Déjalo vacío si es comida."), minimo=0, maximo=100, grupo=tr("Si se come sin cocinar")),
        c("solo_granja", tr("Solo se consigue en la granja"), "si_no", tr("No aparece en las estanterías de las tiendas: se obtiene en la granja y se lleva a casa en la cesta o se vende a restaurantes."), grupo=tr("Si se come sin cocinar")),
        c("desc", tr("Explicación con F1"), "largo", tr("El juego añade solo en qué recetas entra, dónde se guarda y cuánto aguanta."), grupo=tr("Si se come sin cocinar"))]},
    "tipo_tienda": {"titulo": tr("Tipo de tienda de comida"), "resumen": lambda d: tr('{get}: {len} pasillos, precios al {get2} por ciento').format(get=(d.get('nombre', '?')), len=(len(d.get('pasillos') or [])), get2=(d.get('recargo', 100))), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("El que se elige en el campo Surtido de un lugar de tipo tienda. Si coincide con uno del juego, lo cambia.")),
        c("nombre", tr("Nombre"), req=True),
        c("pasillos", tr("Pasillos que tiene"), "refs", tr("Se recorren en este orden. Sin ninguno, en las tiendas de este tipo no se vende comida para casa."), ref="pasillo"),
        c("recargo", tr("Precios, en tanto por ciento"), "entero", tr("Con 100, el precio de cada producto; con 130, un treinta por ciento más caro; con 90, un diez por ciento más barato."), minimo=10, maximo=500, defecto=100),
        c("lugares", tr("Tiendas que son de este tipo"), "refs", tr("Lo primero que mira el juego, después del campo Surtido del propio lugar."), ref="lugar"),
        c("palabras", tr("O las que lleven en el nombre una de estas palabras"), "textos", tr("Una por línea, en minúsculas: súper, mercado, gasolinera. Gana el primer tipo de la lista que encaje.")),
        c("resto", tr("Y todas las tiendas que no encajen en ningún otro tipo"), "si_no", tr("Márcalo en un solo tipo.")),
        c("genero_coste", tr("Lo que cuesta el género al por mayor, por ciento"), "entero", tr("Lo que le cuesta al dueño el género que encarga, por ciento de su precio de venta: con 45, lo que se vende a 10 se compra a 4,50, y el resto es el margen. 0: el general de Trabajar detrás del mostrador (45)."), minimo=0, maximo=100, defecto=0)]},
    "receta": {"titulo": tr("Receta de cocina"), "resumen": lambda d: tr('{get}: {get2} raciones, {get3} minutos').format(get=(d.get('nombre', '?')), get2=(d.get('raciones', '?')), get3=(d.get('minutos', '?'))), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Si coincide con una del juego, la cambia; si es nueva, se añade al recetario.")),
        c("nombre", tr("Nombre"), req=True),
        c("ingredientes", tr("Ingredientes"), "refs", tr("Se gasta una unidad de cada uno, de lo guardado en la casa o de lo que el jugador lleva encima."), ref="producto", req=True),
        c("minutos", tr("Minutos del juego que tarda"), "entero", req=True, minimo=1, maximo=600, defecto=20),
        c("raciones", tr("Raciones que salen"), "entero", tr("El jugador se come una y las demás van a la nevera."), req=True, minimo=1, maximo=12, defecto=2),
        c("fuego", tr("Cómo se hace"), "opcion", tr("Decide lo que se oye al cocinar. Lo que no lleva fuego no se quema."), ops=[("no", tr("Sin fuego: solo picar")), ("freir", tr("A la sartén")), ("hervir", tr("A la olla"))], req=True, defecto="hervir"),
        c("caduca", tr("Días que aguantan las raciones en la nevera"), "entero", minimo=0, maximo=60, defecto=2),
        c("hambre", tr("Hambre que quita cada ración, de 0 a 100"), "entero", tr("Solo cuenta con la vida realista activada. Lo cocinado debe alimentar más que lo envasado: un sándwich quita 28."), minimo=0, maximo=100, defecto=70, grupo=tr("Cada ración")),
        c("sed", tr("Sed que quita, de 0 a 100"), "entero", minimo=0, maximo=100, defecto=5, grupo=tr("Cada ración")),
        c("salud", tr("Salud que da"), "entero", minimo=0, maximo=200, defecto=30, grupo=tr("Cada ración")),
        c("animo", tr("Ánimo que da"), "entero", minimo=-20, maximo=20, defecto=3, grupo=tr("Cada ración")),
        c("desc", tr("Explicación con F1"), "largo", grupo=tr("Cada ración"))]},
    "ajuste_cocina": {"titulo": tr("La compra, la despensa y la cocina: números y frases"), "resumen": lambda d: tr('Despensa de {get}, nevera de {get2}').format(get=(d.get('capacidad_despensa', 30)), get2=(d.get('capacidad_nevera', 14))), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("capacidad_despensa", tr("Cosas que caben en la despensa de cada casa"), "entero", minimo=1, maximo=500, defecto=30),
        c("capacidad_nevera", tr("Cosas que caben en la nevera"), "entero", tr("Cada unidad de un producto y cada ración cocinada ocupan un sitio."), minimo=1, maximo=500, defecto=14),
        c("nevera_grande", tr("Sitio de más en la nevera con la cocina equipada"), "entero", tr("El mueble Cocina equipada y nevera grande."), minimo=0, maximo=500, defecto=10),
        c("capacidad_encima", tr("Cosas de comida que el jugador puede llevar encima"), "entero", tr("La compra, hasta que la guarda en casa."), minimo=1, maximo=200, defecto=20),
        c("aviso_caduca", tr("Días de antelación con que se avisa de que algo caduca"), "entero", tr("Con cero, solo el mismo día."), minimo=0, maximo=30, defecto=1),
        c("falta_prob", tr("De cada cien productos, cuántos faltan cada día en cada tienda"), "entero", tr("Cambia cada día y en cada tienda. Con cero, nunca falta nada."), minimo=0, maximo=90, defecto=10, grupo=tr("La tienda")),
        c("oferta_descuento", tr("Tanto por ciento de descuento del producto de oferta"), "entero", tr("Cada tienda tiene cada día un producto de oferta. Con cero, no hay ofertas."), minimo=0, maximo=90, defecto=25, grupo=tr("La tienda")),
        c("robo_visto", tr("Salir sin pagar: de cada cien veces, cuántas te ven"), "entero", minimo=0, maximo=100, defecto=50, grupo=tr("La tienda")),
        c("robo_visto_cosa", tr("Y cuánto sube por cada producto de más en la cesta"), "entero", minimo=0, maximo=100, defecto=4, grupo=tr("La tienda")),
        c("robo_puntos", tr("Gravedad del hurto si te ven"), "entero", tr("Como los demás delitos: con 1 o más cae el primer nivel de búsqueda. Con cero, no hay delito."), minimo=0, maximo=20, defecto=2, grupo=tr("La tienda")),
        c("robo_recuerdo", tr("Días que la tienda no te deja entrar si te han visto"), "entero", tr("Con cero, no te lo guardan."), minimo=0, maximo=60, defecto=2, grupo=tr("La tienda")),
        c("prob_quemado", tr("De cada cien platos al fuego, cuántos se queman un poco"), "entero", tr("Sin práctica y sin cocina equipada. Con cero, nunca."), minimo=0, maximo=100, defecto=14, grupo=tr("Cocinar")),
        c("merma_quemado", tr("Tanto por ciento que alimenta de menos un plato quemado"), "entero", minimo=0, maximo=100, defecto=40, grupo=tr("Cocinar")),
        c("animo_quemado", tr("Ánimo que quita un plato quemado"), "entero", minimo=0, maximo=20, defecto=3, grupo=tr("Cocinar")),
        c("prob_especial", tr("De cada cien platos, cuántos salen de categoría"), "entero", tr("Sin práctica. Con cero, solo con la práctica."), minimo=0, maximo=100, defecto=12, grupo=tr("Cocinar")),
        c("bono_especial", tr("Tanto por ciento que alimenta de más un plato de categoría"), "entero", minimo=0, maximo=200, defecto=30, grupo=tr("Cocinar")),
        c("animo_especial", tr("Ánimo que da de más un plato de categoría"), "entero", minimo=0, maximo=20, defecto=4, grupo=tr("Cocinar")),
        c("practica_plato", tr("Práctica que da cada plato cocinado, de 0 a 100"), "entero", tr("La mano en la cocina va de 0 a 100, y se dice en niveles de 0 a 10. Se guarda con la partida."), minimo=0, maximo=100, defecto=5, grupo=tr("La práctica y la casa")),
        c("practica_especial", tr("Con toda la práctica, platos de categoría de más, de cada cien"), "entero", minimo=0, maximo=100, defecto=15, grupo=tr("La práctica y la casa")),
        c("practica_quemado", tr("Con toda la práctica, tanto por ciento menos de platos quemados"), "entero", minimo=0, maximo=100, defecto=75, grupo=tr("La práctica y la casa")),
        c("equipada_salud", tr("Cocina equipada: tanto por ciento de salud de más"), "entero", tr("Con 100, lo cocinado da el doble de salud."), minimo=0, maximo=300, defecto=100, grupo=tr("La práctica y la casa")),
        c("equipada_quemado", tr("Cocina equipada: tanto por ciento menos de platos quemados"), "entero", minimo=0, maximo=100, defecto=50, grupo=tr("La práctica y la casa")),
        c("pareja_afinidad", tr("Afinidad que gana quien vive contigo cuando cocinas"), "entero", tr("Una vez al día; el doble si el plato sale de categoría. Solo con el contenido para adultos y la vida en pareja."),
          minimo=0, maximo=20, defecto=2, grupo=tr("La práctica y la casa")),
        c("frases_caja", tr("Lo que dice el tendero al cobrar"), "textos", tr("Una por línea. {total} es lo que suma la cesta, ya con la palabra euros."), grupo=tr("Frases de la tienda")),
        c("frases_no_llega", tr("Si no llega el dinero"), "textos", tr("Una por línea, con {total}, {dinero} y {falta}, que ya llevan la palabra euros."), grupo=tr("Frases de la tienda")),
        c("frases_dejar", tr("Al dejar la cesta y salir"), "textos", tr("Una por línea."), grupo=tr("Frases de la tienda")),
        c("frases_robo_limpio", tr("Salir sin pagar y que no te vean"), "textos", tr("Una por línea."), grupo=tr("Frases de la tienda")),
        c("frases_robo_visto", tr("Salir sin pagar y que te vean"), "textos", tr("Una por línea."), grupo=tr("Frases de la tienda")),
        c("frases_normal", tr("El plato sale normal"), "textos", tr("Una por línea."), grupo=tr("Frases de la cocina")),
        c("frases_especial", tr("El plato sale de categoría"), "textos", tr("Una por línea. Lo que cambie según el protagonista sea él o ella va entre corchetes: orgullos[o|a]."), grupo=tr("Frases de la cocina")),
        c("frases_quemado", tr("El plato se quema un poco"), "textos", tr("Una por línea."), grupo=tr("Frases de la cocina")),
        c("frases_pareja", tr("Quien vive contigo come de lo que cocinas"), "textos", tr("Una por línea. {n} es su nombre."), grupo=tr("Frases de la cocina")),
        c("frases_caducado", tr("Al tirar lo caducado"), "textos", tr("Una por línea. {cosas} es lo que se tira."), grupo=tr("Frases de la cocina"))]},
    "ajuste_atracos": {"titulo": tr("Atracos a locales y asaltos a proveedores"), "resumen": lambda d: tr('El local te recuerda de {get} a {get2} días').format(get=(d.get('recuerdo_min', 2)), get2=(d.get('recuerdo_max', 4))), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("recuerdo_min", tr("Días que te recuerda un local atracado, como poco"), "entero", tr("Mientras te recuerda, no te atienden. Lo que hay en cada caja y quién la guarda está en la sección Caja de los locales."), minimo=1, maximo=60, defecto=2),
        c("recuerdo_max", tr("Y como mucho"), "entero", minimo=1, maximo=90, defecto=4),
        c("hostil_prob", tr("De cada cien locales atracados, cuántos llaman a la policía al verte volver"), "entero", tr("Los demás, sencillamente, no te abren."), minimo=0, maximo=100, defecto=40),
        c("hostil_busqueda", tr("Nivel de búsqueda que te cae entonces"), "entero", minimo=0, maximo=5, defecto=1),
        c("sin_recuerdo", tr("Tipos de local que no te recuerdan"), "textos", tr("Uno por línea, con el nombre interno del tipo: banco, tienda, taller...")),
        c("no_atracables", tr("Tipos de local que no se atracan desde su menú"), "textos", tr("Uno por línea. El banco y el proveedor tienen su propio atraco.")),
        c("encargados", tr("Quién atiende en cada tipo de local"), "textos", tr("Uno por línea, con el tipo, un signo igual y cómo se le llama: taller=El mecánico. Sale en las frases del atraco.")),
        c("frases_atraco", tr("Atraco sin guardia"), "textos", tr("Una por línea. {quien} es quien atiende y {botin}, el dinero."), grupo=tr("Frases del atraco")),
        c("frases_guardia", tr("Atraco con guardia"), "textos", tr("Una por línea, con {quien} y {guardia}."), grupo=tr("Frases del atraco")),
        c("frases_cerrado", tr("Al volver: no te abren"), "textos", tr("Una por línea, con {lugar}, {quien} y {dias}."), grupo=tr("Frases del atraco")),
        c("frases_hostil", tr("Al volver: llaman a la policía"), "textos", tr("Una por línea, con {lugar} y {quien}."), grupo=tr("Frases del atraco")),
        c("proveedor_descanso", tr("Días hasta que un proveedor asaltado vuelve a tener género"), "entero", minimo=1, maximo=60, defecto=3, grupo=tr("Proveedores")),
        c("proveedor_refuerzos", tr("Refuerzos que pueden llegar en un vehículo"), "entero", tr("Cero, ninguno."), minimo=0, maximo=8, defecto=2, grupo=tr("Proveedores")),
        c("refuerzo_tipos", tr("Tipos de enemigo de esos refuerzos"), "refs", tr("Se usa el primero que vaya en un vehículo."), ref="tipo_enemigo", grupo=tr("Proveedores")),
        c("proveedor_mercancia_min", tr("Mercancía que te llevas, como poco"), "entero", tr("En unidades, repartidas al azar entre las sustancias. No puedes llevar más de cien en total."), minimo=0, maximo=100, defecto=15, grupo=tr("Proveedores")),
        c("proveedor_mercancia_max", tr("Y como mucho"), "entero", minimo=0, maximo=100, defecto=45, grupo=tr("Proveedores")),
        c("frases_asalto", tr("Lo que se dice al empezar el asalto"), "textos", tr("Una por línea, con {lugar}."), grupo=tr("Proveedores")),
        c("peso_veto", tr("Consecuencia: deja de venderte. Cuánto pesa"), "entero", tr("Las tres consecuencias se sortean con estos pesos. Con cero, esa no sale."), minimo=0, maximo=100, defecto=40, grupo=tr("Consecuencias")),
        c("proveedor_veto_min", tr("Días sin venderte, como poco"), "entero", minimo=1, maximo=60, defecto=3, grupo=tr("Consecuencias")),
        c("proveedor_veto_max", tr("Y como mucho"), "entero", minimo=1, maximo=90, defecto=6, grupo=tr("Consecuencias")),
        c("frases_veto", tr("Cómo se dice"), "textos", tr("Una por línea, con {lugar} y {dias}."), grupo=tr("Consecuencias")),
        c("peso_caro", tr("Consecuencia: te sube los precios. Cuánto pesa"), "entero", minimo=0, maximo=100, defecto=30, grupo=tr("Consecuencias")),
        c("proveedor_caro", tr("Tanto por ciento que suben"), "entero", minimo=0, maximo=500, defecto=60, grupo=tr("Consecuencias")),
        c("proveedor_caro_dias", tr("Durante cuántos días"), "entero", minimo=1, maximo=90, defecto=5, grupo=tr("Consecuencias")),
        c("frases_caro", tr("Cómo se dice que suben los precios"), "textos", tr("Una por línea, con {lugar} y {dias}."), grupo=tr("Consecuencias")),
        c("peso_represalia", tr("Consecuencia: manda gente a por ti. Cuánto pesa"), "entero", minimo=0, maximo=100, defecto=30, grupo=tr("Represalia")),
        c("represalia_min", tr("Cuántos vienen, como poco"), "entero", minimo=1, maximo=10, defecto=2, grupo=tr("Represalia")),
        c("represalia_max", tr("Y como mucho"), "entero", minimo=1, maximo=12, defecto=4, grupo=tr("Represalia")),
        c("represalia_horas_min", tr("Horas del juego que tardan, como poco"), "entero", minimo=1, maximo=72, defecto=1, grupo=tr("Represalia")),
        c("represalia_horas_max", tr("Y como mucho"), "entero", minimo=1, maximo=96, defecto=5, grupo=tr("Represalia")),
        c("represalia_tipos", tr("Tipos de enemigo que vienen"), "refs", tr("Se usa el primero que exista. Si va en un vehículo, llegan en él."), ref="tipo_enemigo", grupo=tr("Represalia")),
        c("frases_represalia_aviso", tr("El aviso de que vendrán"), "textos", tr("Una por línea, con {lugar}."), grupo=tr("Represalia")),
        c("frases_represalia_llega", tr("Lo que se dice cuando llegan"), "textos", tr("Una por línea. {quienes} es quién los manda, por ejemplo «Los de La Trastienda» o «Los Lagartos», y {n}, cuántos vienen."), grupo=tr("Represalia"))]},
    "ajuste_escolta": {"titulo": tr("Las misiones se ajustan a tu escolta"), "resumen": lambda d: tr('Moderado: hasta un {get} por ciento más de enemigos. Fuerte: hasta un {get2}').format(get=(d.get('moderado_extra_max', 50)), get2=(d.get('fuerte_extra_max', 100))), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("radio", tr("Metros a los que cuenta uno de los tuyos"), "entero", tr("Los de la banda y los guardaespaldas que estén a esa distancia o menos cuando aparecen los enemigos de la misión."), minimo=10, maximo=1000, defecto=120),
        c("aliados_gratis", tr("Cuántos de los tuyos no cuentan"), "entero", tr("Con uno, ir con un solo acompañante no cambia nada."), minimo=0, maximo=10, defecto=1),
        c("moderado_extra", tr("Enemigos de más por cada uno de los tuyos"), "decimal", tr("Medio enemigo por cada uno quiere decir uno más por cada dos."), minimo=0, maximo=5, defecto=0.5, grupo=tr("Moderado")),
        c("moderado_extra_max", tr("Tope de enemigos de más, en tanto por ciento"), "entero", tr("Sobre los que trae la misión. Con 50, donde había cuatro puede haber seis."), minimo=1, maximo=400, defecto=50, grupo=tr("Moderado")),
        c("moderado_salud", tr("Tanto por ciento más de salud por cada uno de los tuyos"), "entero", minimo=0, maximo=100, defecto=6, grupo=tr("Moderado")),
        c("moderado_salud_max", tr("Tope de salud de más, en tanto por ciento"), "entero", minimo=1, maximo=400, defecto=40, grupo=tr("Moderado")),
        c("moderado_punteria", tr("Tanto por ciento más de puntería por cada uno de los tuyos"), "entero", minimo=0, maximo=100, defecto=3, grupo=tr("Moderado")),
        c("moderado_punteria_max", tr("Tope de puntería de más, en tanto por ciento"), "entero", minimo=1, maximo=200, defecto=15, grupo=tr("Moderado")),
        c("fuerte_extra", tr("Enemigos de más por cada uno de los tuyos"), "decimal", minimo=0, maximo=5, defecto=1, grupo=tr("Fuerte")),
        c("fuerte_extra_max", tr("Tope de enemigos de más, en tanto por ciento"), "entero", minimo=1, maximo=400, defecto=100, grupo=tr("Fuerte")),
        c("fuerte_salud", tr("Tanto por ciento más de salud por cada uno de los tuyos"), "entero", minimo=0, maximo=100, defecto=10, grupo=tr("Fuerte")),
        c("fuerte_salud_max", tr("Tope de salud de más, en tanto por ciento"), "entero", minimo=1, maximo=400, defecto=80, grupo=tr("Fuerte")),
        c("fuerte_punteria", tr("Tanto por ciento más de puntería por cada uno de los tuyos"), "entero", minimo=0, maximo=100, defecto=5, grupo=tr("Fuerte")),
        c("fuerte_punteria_max", tr("Tope de puntería de más, en tanto por ciento"), "entero", minimo=1, maximo=200, defecto=30, grupo=tr("Fuerte")),
        c("frases", tr("Lo que se dice cuando la oposición sube"), "textos", tr("Una por línea. {n} es cuántos de los tuyos van contigo."), grupo=tr("Frases"))]},
    "ajuste_persecuciones": {"titulo": tr("Persecuciones y la tecla del objetivo"), "resumen": lambda d: tr('Por dónde va, cada {get} segundos; con la ayuda, cada {get2}').format(get=(d.get('canta_cada', 12)), get2=(d.get('ayuda_canta_cada', 7))), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("canta_cada", tr("Segundos entre dos avisos de por dónde va"), "decimal", tr("En una persecución en vehículo, cada cuánto dice el juego dónde está quien huye."), minimo=2, maximo=120, defecto=12),
        c("canta_desde", tr("Metros desde los que se avisa"), "entero", tr("Más cerca que eso no hace falta: se le oye."), minimo=1, maximo=500, defecto=45),
        c("afloja_medio", tr("Metros a los que empieza a aflojar"), "entero", tr("Si te quedas así de atrás, quien huye va algo más despacio."), minimo=10, maximo=1000, defecto=90),
        c("factor_medio", tr("Tanto por ciento de su velocidad a esa distancia"), "entero", minimo=10, maximo=100, defecto=80),
        c("afloja_lejos", tr("Metros a los que afloja del todo"), "entero", minimo=10, maximo=2000, defecto=150),
        c("factor_lejos", tr("Tanto por ciento de su velocidad cuando afloja del todo"), "entero", minimo=10, maximo=100, defecto=55),
        c("ayuda_canta_cada", tr("Segundos entre dos avisos"), "decimal", tr("Con la opción Ayuda en las persecuciones puesta."), minimo=2, maximo=120, defecto=7, grupo=tr("Con la ayuda")),
        c("ayuda_canta_desde", tr("Metros desde los que se avisa"), "entero", minimo=1, maximo=500, defecto=25, grupo=tr("Con la ayuda")),
        c("ayuda_afloja_medio", tr("Metros a los que empieza a aflojar"), "entero", minimo=10, maximo=1000, defecto=60, grupo=tr("Con la ayuda")),
        c("ayuda_factor_medio", tr("Tanto por ciento de su velocidad a esa distancia"), "entero", minimo=10, maximo=100, defecto=70, grupo=tr("Con la ayuda")),
        c("ayuda_afloja_lejos", tr("Metros a los que afloja del todo"), "entero", minimo=10, maximo=2000, defecto=110, grupo=tr("Con la ayuda")),
        c("ayuda_factor_lejos", tr("Tanto por ciento de su velocidad cuando afloja del todo"), "entero", minimo=10, maximo=100, defecto=45, grupo=tr("Con la ayuda")),
        c("ayuda_tiempo", tr("Tanto por ciento de tiempo de más"), "entero", tr("En las persecuciones con límite de tiempo. Con cero, ninguno."), minimo=0, maximo=200, defecto=15, grupo=tr("Con la ayuda")),
        c("ayuda_giros_cada", tr("Segundos, como poco, entre dos giros cantados"), "decimal", tr("Con la ayuda, el juego dice cada giro de quien huye."), minimo=1, maximo=60, defecto=3, grupo=tr("Con la ayuda")),
        c("seguir_aviso", tr("Segundos entre dos avisos"), "decimal", tr("Siguiendo a alguien a pie: cada cuánto avisa de que se aleja o de que estás demasiado cerca."), minimo=1, maximo=60, defecto=5, grupo=tr("Seguir a pie")),
        c("seguir_lejos", tr("Metros a los que se le pierde de vista"), "entero", minimo=20, maximo=500, defecto=55, grupo=tr("Seguir a pie")),
        c("ayuda_seguir_aviso", tr("Segundos entre dos avisos, con la ayuda"), "decimal", minimo=1, maximo=60, defecto=3.5, grupo=tr("Seguir a pie")),
        c("ayuda_seguir_lejos", tr("Metros a los que se le pierde de vista, con la ayuda"), "entero", minimo=20, maximo=500, defecto=65, grupo=tr("Seguir a pie")),
        c("ayuda_seguir_aguante", tr("Segundos de más antes de darlo por perdido, con la ayuda"), "decimal", tr("Con cero, ninguno."), minimo=0, maximo=60, defecto=5, grupo=tr("Seguir a pie")),
        c("sigilo_oido_quieto", tr("Metros a los que te oyen agachado y quieto"), "decimal", tr("En los pasos de sigilo. Agachado y andando te oyen a 2,6 metros; de pie, a 6; corriendo, a 11."), minimo=0, maximo=10, defecto=1.2, grupo=tr("Sigilo")),
        c("sigilo_sospecha", tr("Segundos que escucha un vigilante antes de dar la alarma, si vas agachado"), "decimal", tr("Al oír algo se para a escuchar y el juego te avisa: si te quedas quieto en ese tiempo, sigue su ronda."), minimo=0, maximo=10, defecto=1.5, grupo=tr("Sigilo")),
        c("sigilo_sospecha_pie", tr("Segundos que escucha un vigilante antes de dar la alarma, si vas de pie"), "decimal", tr("Con cero, que es lo de serie, da la alarma al momento, como corriendo o en un vehículo."), minimo=0, maximo=10, defecto=0, grupo=tr("Sigilo")),
        c("doble_o", tr("Segundos para la doble pulsación del objetivo"), "decimal", tr("Dos pulsaciones de la tecla del objetivo en menos de ese tiempo leen la explicación entera de la misión."), minimo=0.3, maximo=5, defecto=1.5, grupo=tr("Frases")),
        c("frases_empieza", tr("Lo que se explica al empezar una persecución en vehículo"), "textos", tr("Una por línea."), grupo=tr("Frases")),
        c("frases_a_pie", tr("Lo que se añade si empiezas a pie"), "textos", tr("Una por línea."), grupo=tr("Frases"))]},
    "ajuste_pactos": {"titulo": tr("Negociar con las bandas"), "resumen": lambda d: tr('Un barrio se compra por unos {get} euros; tributo de unos {get2} al día').format(get=(d.get('comprar_base', 6000)), get2=(d.get('tributo_base', 120))), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("devolver_base", tr("Lo que pagan, más o menos, por devolverles un barrio"), "entero", tr("La cifra cambia con la fuerza del jugador y con cómo se lleve con la banda, y baila cada día."), minimo=1, defecto=1800),
        c("comprar_base", tr("Lo que piden, más o menos, por venderte un barrio"), "entero", minimo=1, defecto=6000),
        c("tributo_base", tr("Tributo diario, más o menos"), "entero", tr("Sube con los barrios que tenga esa banda."), minimo=1, defecto=120),
        c("tributo_dias_min", tr("Días que dura un tributo, como poco"), "entero", minimo=1, maximo=90, defecto=5),
        c("tributo_dias_max", tr("Y como mucho"), "entero", minimo=1, maximo=120, defecto=10),
        c("espera_dias", tr("Días hasta poder volver a tratar lo mismo con la misma banda"), "entero", minimo=1, maximo=60, defecto=3),
        c("regateo_extra", tr("Tanto por ciento que se gana al regatear, si sale bien"), "entero", minimo=0, maximo=200, defecto=25),
        c("ofensa_ataque", tr("Si se niegan al tributo y el jugador pesa poco: de cada cien veces, cuántas mandan a alguien a por él"), "entero", minimo=0, maximo=100, defecto=40),
        c("plante_prob", tr("Cada día, de cada cien bandas que pagan tributo, cuántas dejan de pagar"), "entero", tr("El doble si el jugador pesa poco."), minimo=0, maximo=100, defecto=8),
        c("frases_devolver_si", tr("Devolver un barrio: aceptan"), "textos", tr("Una por línea. {banda}, {barrio} y {euros}."), grupo=tr("Devolver")),
        c("frases_devolver_no", tr("Devolver un barrio: se niegan"), "textos", tr("Una por línea, con {banda} y {barrio}."), grupo=tr("Devolver")),
        c("frases_devolver_hecho", tr("Devolver un barrio: trato cerrado"), "textos", tr("Una por línea, con {banda}, {barrio} y {euros}."), grupo=tr("Devolver")),
        c("frases_regateo_si", tr("Regatear: ceden"), "textos", tr("Una por línea, con {banda} y {euros}."), grupo=tr("Devolver")),
        c("frases_regateo_no", tr("Regatear: se levantan de la mesa"), "textos", tr("Una por línea, con {banda}."), grupo=tr("Devolver")),
        c("frases_comprar_si", tr("Comprar un barrio: ponen precio"), "textos", tr("Una por línea, con {banda}, {barrio} y {euros}."), grupo=tr("Comprar")),
        c("frases_comprar_no", tr("Comprar un barrio: no venden"), "textos", tr("Una por línea, con {banda} y {barrio}."), grupo=tr("Comprar")),
        c("frases_comprar_hecho", tr("Comprar un barrio: trato cerrado"), "textos", tr("Una por línea, con {banda}, {barrio} y {euros}."), grupo=tr("Comprar")),
        c("frases_tributo_si", tr("Tributo: aceptan pagar"), "textos", tr("Una por línea, con {banda}, {euros} y {dias}."), grupo=tr("Tributo")),
        c("frases_tributo_no", tr("Tributo: se niegan"), "textos", tr("Una por línea, con {banda}."), grupo=tr("Tributo")),
        c("frases_tributo_ofensa", tr("Tributo: además, se ofenden"), "textos", tr("Una por línea, con {banda}."), grupo=tr("Tributo")),
        c("frases_tributo_cobro", tr("Tributo: el cobro de cada día"), "textos", tr("Una por línea, con {banda} y {euros}."), grupo=tr("Tributo")),
        c("frases_tributo_fin", tr("Tributo: se acaba el plazo"), "textos", tr("Una por línea, con {banda}."), grupo=tr("Tributo")),
        c("frases_tributo_plante", tr("Tributo: dejan de pagar"), "textos", tr("Una por línea, con {banda}."), grupo=tr("Tributo")),
        c("tregua_base", tr("Lo que piden, más o menos, por una tregua"), "entero", tr("Solo con la reconquista de barrios. Sube con la fuerza de la banda y si os lleváis mal."), minimo=1, defecto=900, grupo=tr("Tregua")),
        c("tregua_dias_min", tr("Días que dura una tregua, como poco"), "entero", minimo=1, maximo=90, defecto=6, grupo=tr("Tregua")),
        c("tregua_dias_max", tr("Y como mucho"), "entero", minimo=1, maximo=120, defecto=10, grupo=tr("Tregua")),
        c("tregua_rompe_prob", tr("Cada día, de cada cien bandas en tregua, cuántas la rompen"), "entero", tr("El doble si el jugador pesa poco."), minimo=0, maximo=100, defecto=4, grupo=tr("Tregua")),
        c("frases_tregua_si", tr("Tregua: ponen precio"), "textos", tr("Una por línea, con {banda}, {euros} y {dias}."), grupo=tr("Tregua")),
        c("frases_tregua_no", tr("Tregua: se niegan"), "textos", tr("Una por línea, con {banda}."), grupo=tr("Tregua")),
        c("frases_tregua_hecho", tr("Tregua: trato cerrado"), "textos", tr("Una por línea, con {banda}, {euros}, {dias} y {hasta}."), grupo=tr("Tregua"))]},
    "ajuste_reconquista": {"titulo": tr("Reconquista de barrios"), "resumen": lambda d: tr('Asaltos cada {get} días o más en normal, con {get2} horas para responder').format(get=(d.get('descanso_normal', 4)), get2=(d.get('plazo_normal', 12))), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("calma_min", tr("Días de calma tras conquistarlo todo, como poco"), "entero", tr("Al quedarse con el último barrio de una ciudad, o al llegar a tener muchos."), minimo=1, maximo=60, defecto=3),
        c("calma_max", tr("Y como mucho"), "entero", minimo=1, maximo=90, defecto=5),
        c("calma_carga", tr("Días de calma al cargar una partida anterior que ya tenía los barrios"), "entero", minimo=0, maximo=60, defecto=3),
        c("suave_barrios", tr("Barrios con los que empieza la versión suave"), "entero", tr("Sin tener ninguna ciudad entera. Con una ciudad entera empieza la versión completa."), minimo=1, maximo=99, defecto=4),
        c("suave_ritmo", tr("Tanto por ciento del ritmo en la versión suave"), "entero", minimo=1, maximo=300, defecto=50),
        c("mundo_ritmo", tr("Tanto por ciento del ritmo con todas las ciudades conquistadas"), "entero", minimo=1, maximo=300, defecto=125),
        c("fuerza_inicial_min", tr("Fuerza con la que empieza cada banda, como poco"), "entero", tr("Al empezar la reconquista en una partida. Con más, el primer asalto llega antes."), minimo=0, maximo=100, defecto=10, grupo=tr("Bandas")),
        c("fuerza_inicial_max", tr("Y como mucho"), "entero", minimo=0, maximo=100, defecto=35, grupo=tr("Bandas")),
        c("crece_min", tr("Fuerza que gana cada banda al día, como poco"), "decimal", tr("La fuerza va de 0 a 100."), minimo=0.1, maximo=50, defecto=4, grupo=tr("Bandas")),
        c("crece_max", tr("Y como mucho"), "decimal", minimo=0.1, maximo=50, defecto=8, grupo=tr("Bandas")),
        c("ritmo_tranquilo", tr("Tanto por ciento de ese crecimiento en tranquilo"), "entero", minimo=1, maximo=500, defecto=60, grupo=tr("Bandas")),
        c("ritmo_normal", tr("En normal"), "entero", minimo=1, maximo=500, defecto=100, grupo=tr("Bandas")),
        c("ritmo_duro", tr("En duro"), "entero", minimo=1, maximo=500, defecto=150, grupo=tr("Bandas")),
        c("umbral_min", tr("Fuerza con la que una banda se decide a asaltar, como poco"), "entero", tr("Cada banda tiene su listón, al azar entre estos dos números."), minimo=1, maximo=100, defecto=45, grupo=tr("Bandas")),
        c("umbral_max", tr("Y como mucho"), "entero", minimo=1, maximo=100, defecto=65, grupo=tr("Bandas")),
        c("alianza_prob", tr("De cada cien asaltos, cuántos son de dos bandas aliadas"), "entero", minimo=0, maximo=100, defecto=15, grupo=tr("Bandas")),
        c("alianza_fuerza", tr("Fuerza mínima de la banda que se suma"), "entero", minimo=1, maximo=100, defecto=30, grupo=tr("Bandas")),
        c("alianza_suma", tr("Tanto por ciento de su fuerza que aporta la aliada"), "entero", minimo=1, maximo=200, defecto=70, grupo=tr("Bandas")),
        c("peso_antiguo", tr("Lo que pesa, al elegir barrio, que fuera el suyo"), "entero", tr("Los cuatro pesos se comparan entre sí: el barrio con más puntos es el elegido."), minimo=0, maximo=500, defecto=40, grupo=tr("Objetivo")),
        c("peso_defensa", tr("Lo que pesa que esté mal defendido"), "entero", minimo=0, maximo=500, defecto=35, grupo=tr("Objetivo")),
        c("peso_abandono", tr("Lo que pesa que su lealtad sea baja"), "entero", minimo=0, maximo=500, defecto=30, grupo=tr("Objetivo")),
        c("peso_rentable", tr("Lo que pesa que sea el que más dinero da"), "entero", minimo=0, maximo=500, defecto=20, grupo=tr("Objetivo")),
        c("peso_azar", tr("Puntos al azar que se suman a cada barrio"), "entero", tr("Con cero, eligen siempre el mismo."), minimo=0, maximo=500, defecto=15, grupo=tr("Objetivo")),
        c("prepara_min", tr("Días que tardan en preparar un asalto, como poco"), "entero", tr("Es la antelación con la que puede llegar el mejor aviso."), minimo=1, maximo=30, defecto=2, grupo=tr("Asalto")),
        c("prepara_max", tr("Y como mucho"), "entero", minimo=1, maximo=30, defecto=3, grupo=tr("Asalto")),
        c("hora_min", tr("Hora más temprana a la que empieza un asalto"), "entero", tr("De 0 a 23."), minimo=0, maximo=23, defecto=9, grupo=tr("Asalto")),
        c("hora_max", tr("Hora más tardía"), "entero", minimo=0, maximo=23, defecto=19, grupo=tr("Asalto")),
        c("plazo_tranquilo", tr("Horas para responder en tranquilo"), "entero", minimo=1, maximo=96, defecto=18, grupo=tr("Asalto")),
        c("plazo_normal", tr("En normal"), "entero", minimo=1, maximo=96, defecto=12, grupo=tr("Asalto")),
        c("plazo_duro", tr("En duro"), "entero", minimo=1, maximo=96, defecto=8, grupo=tr("Asalto")),
        c("gracia_horas", tr("Horas que quedan siempre al despertar o al salir del hospital"), "entero", tr("La primera vez en cada asalto: nadie pierde un barrio por dormir una noche."), minimo=1, maximo=48, defecto=4, grupo=tr("Asalto")),
        c("fuerza_tranquilo", tr("Tanto por ciento de su fuerza con el que asaltan en tranquilo"), "entero", minimo=1, maximo=300, defecto=85, grupo=tr("Asalto")),
        c("fuerza_normal", tr("En normal"), "entero", minimo=1, maximo=300, defecto=100, grupo=tr("Asalto")),
        c("fuerza_duro", tr("En duro"), "entero", minimo=1, maximo=300, defecto=115, grupo=tr("Asalto")),
        c("descanso_tranquilo", tr("Días de descanso tras un asalto en tranquilo"), "entero", minimo=1, maximo=90, defecto=7, grupo=tr("Asalto")),
        c("descanso_normal", tr("En normal"), "entero", minimo=1, maximo=90, defecto=4, grupo=tr("Asalto")),
        c("descanso_duro", tr("En duro"), "entero", minimo=1, maximo=90, defecto=2, grupo=tr("Asalto")),
        c("descanso_azar", tr("Días de más, al azar, hasta"), "entero", minimo=0, maximo=30, defecto=2, grupo=tr("Asalto")),
        c("oleadas", tr("Oleadas al defender en persona"), "entero", tr("Una más si llegan con mucha fuerza, y otra si es una alianza."), minimo=1, maximo=5, defecto=2, grupo=tr("En persona")),
        c("oleada_base", tr("Enemigos de la primera oleada"), "entero", tr("Cada oleada trae uno más. En duro, uno más en todas."), minimo=2, maximo=10, defecto=3, grupo=tr("En persona")),
        c("defensa_resta", tr("Tanto por ciento de la defensa del barrio que se resta a su fuerza"), "entero", tr("Con lo que queda se decide cuántos vienen."), minimo=0, maximo=100, defecto=40, grupo=tr("En persona")),
        c("fuerza_oleada_extra", tr("Fuerza desde la que traen una oleada más"), "entero", minimo=1, maximo=300, defecto=60, grupo=tr("En persona")),
        c("fuerza_oleada_menos", tr("Fuerza por debajo de la cual viene uno menos en cada oleada"), "entero", minimo=1, maximo=300, defecto=35, grupo=tr("En persona")),
        c("premio_defensa", tr("Dinero al defender en persona"), "entero", minimo=0, maximo=1000000, defecto=800, grupo=tr("En persona")),
        c("envio_banda", tr("Lo que suma cada miembro de tu banda al enviarla"), "entero", tr("Se suma a la defensa del barrio."), minimo=1, maximo=100, defecto=8, grupo=tr("Enviar gente")),
        c("envio_azar", tr("Suerte de cada bando, hasta"), "entero", tr("A cada bando se le suma o se le resta un número al azar hasta este."), minimo=1, maximo=100, defecto=15, grupo=tr("Enviar gente")),
        c("guardia_sola", tr("Tanto por ciento de la defensa cuando la guardia defiende sola"), "entero", tr("Si el jugador no va ni envía a nadie y hay guardia fija."), minimo=1, maximo=200, defecto=80, grupo=tr("Enviar gente")),
        c("baja_prob", tr("De cada cien defensas apuradas o perdidas, en cuántas cae uno de los tuyos"), "entero", minimo=0, maximo=100, defecto=35, grupo=tr("Enviar gente")),
        c("guardia_max", tr("Guardias fijos que admite un barrio"), "entero", minimo=1, maximo=10, defecto=3, grupo=tr("Defensa")),
        c("guardia_coste", tr("Lo que cobra cada guardia al día"), "entero", minimo=1, maximo=100000, defecto=60, grupo=tr("Defensa")),
        c("defensa_guardia", tr("Defensa que da cada guardia"), "entero", tr("La defensa va de 0 a 100."), minimo=1, maximo=100, defecto=14, grupo=tr("Defensa")),
        c("refuerzo_max", tr("Niveles de refuerzo de un barrio"), "entero", minimo=1, maximo=10, defecto=3, grupo=tr("Defensa")),
        c("refuerzo_precio", tr("Precio del primer nivel de refuerzo"), "entero", tr("El segundo cuesta el doble; el tercero, el triple."), minimo=1, maximo=1000000, defecto=1500, grupo=tr("Defensa")),
        c("defensa_refuerzo", tr("Defensa que da cada nivel de refuerzo"), "entero", minimo=1, maximo=100, defecto=12, grupo=tr("Defensa")),
        c("defensa_banda", tr("Defensa que da cada miembro de tu banda"), "entero", tr("A todos tus barrios."), minimo=0, maximo=100, defecto=4, grupo=tr("Defensa")),
        c("defensa_lealtad", tr("Defensa que da un barrio con la lealtad al máximo"), "entero", minimo=0, maximo=100, defecto=20, grupo=tr("Defensa")),
        c("informante_max", tr("Niveles de informantes"), "entero", tr("El juego distingue tres: rumor, chivatazo y mensaje."), minimo=1, maximo=3, defecto=3, grupo=tr("Defensa")),
        c("informante_coste", tr("Lo que cuesta cada nivel de informantes al día"), "entero", minimo=1, maximo=100000, defecto=45, grupo=tr("Defensa")),
        c("rumor_prob", tr("Sin informantes: de cada cien asaltos, de cuántos llega un rumor el mismo día"), "entero", minimo=0, maximo=100, defecto=40, grupo=tr("Defensa")),
        c("lealtad_inicial", tr("Lealtad con la que empieza un barrio"), "entero", tr("De 0 a 100."), minimo=1, maximo=100, defecto=70, grupo=tr("Lealtad")),
        c("lealtad_dias", tr("Días sin pisar un barrio antes de que empiece a bajar"), "entero", minimo=1, maximo=60, defecto=3, grupo=tr("Lealtad")),
        c("lealtad_baja", tr("Lo que baja cada día después"), "entero", tr("La mitad con guardia fija."), minimo=0, maximo=100, defecto=3, grupo=tr("Lealtad")),
        c("lealtad_visita", tr("Lo que sube al visitarlo, una vez al día"), "entero", minimo=0, maximo=100, defecto=5, grupo=tr("Lealtad")),
        c("lealtad_defensa", tr("Lo que sube al defenderlo"), "entero", minimo=1, maximo=100, defecto=15, grupo=tr("Lealtad")),
        c("lealtad_inversion", tr("Lo que sube al invertir en él"), "entero", minimo=1, maximo=100, defecto=12, grupo=tr("Lealtad")),
        c("inversion_precio", tr("Lo que cuesta invertir en un barrio"), "entero", minimo=1, maximo=1000000, defecto=500, grupo=tr("Lealtad")),
        c("lealtad_impago", tr("Lo que baja si no se paga a los guardias o a la banda"), "entero", minimo=0, maximo=100, defecto=6, grupo=tr("Lealtad")),
        c("lealtad_aviso", tr("Lealtad por debajo de la cual se avisa"), "entero", minimo=1, maximo=100, defecto=45, grupo=tr("Lealtad")),
        c("lealtad_grave", tr("Lealtad por debajo de la cual se avisa en serio"), "entero", minimo=1, maximo=100, defecto=25, grupo=tr("Lealtad")),
        c("fama_defensa", tr("Fama que se gana al defender un barrio"), "entero", minimo=0, maximo=100, defecto=3, grupo=tr("Consecuencias")),
        c("fama_perdida", tr("Fama que se pierde al perderlo"), "entero", minimo=0, maximo=100, defecto=5, grupo=tr("Consecuencias")),
        c("moral_gana", tr("Moral que gana la banda que te quita un barrio"), "entero", tr("Con moral se rehace más deprisa."), minimo=1, maximo=100, defecto=25, grupo=tr("Consecuencias")),
        c("moral_pierde", tr("Moral que pierde la banda rechazada"), "entero", minimo=1, maximo=100, defecto=20, grupo=tr("Consecuencias")),
        c("fuerza_tras_ganar", tr("Tanto por ciento de fuerza que conserva tras quitarte un barrio"), "entero", minimo=1, maximo=100, defecto=50, grupo=tr("Consecuencias")),
        c("fuerza_tras_perder", tr("Tanto por ciento que conserva tras ser rechazada"), "entero", minimo=1, maximo=100, defecto=35, grupo=tr("Consecuencias")),
        c("derrotas_desmantela", tr("Derrotas con las que una banda queda desmantelada"), "entero", tr("Cuentan los asaltos rechazados y los golpes a su escondite. Una victoria suya le perdona una."), minimo=1, maximo=20, defecto=3, grupo=tr("Consecuencias")),
        c("desmantela_min", tr("Días que pasa desmantelada, como poco"), "entero", minimo=1, maximo=365, defecto=20, grupo=tr("Consecuencias")),
        c("desmantela_max", tr("Y como mucho"), "entero", minimo=1, maximo=365, defecto=30, grupo=tr("Consecuencias")),
        c("golpe_fuerza_min", tr("Fuerza mínima de una banda para poder golpear su escondite"), "entero", minimo=1, maximo=100, defecto=20, grupo=tr("Golpe y forasteras")),
        c("golpe_quita", tr("Tanto por ciento de fuerza que pierde con el golpe"), "entero", minimo=1, maximo=100, defecto=60, grupo=tr("Golpe y forasteras")),
        c("golpe_espera", tr("Días hasta poder repetirlo contra la misma banda"), "entero", minimo=1, maximo=90, defecto=4, grupo=tr("Golpe y forasteras")),
        c("golpe_paga", tr("Dinero por cumplir el golpe"), "entero", minimo=0, maximo=1000000, defecto=600, grupo=tr("Golpe y forasteras")),
        c("forastera_dias", tr("Días tras los que puede llegar una banda forastera"), "entero", tr("Desde que empieza la reconquista o desde la anterior."), minimo=1, maximo=365, defecto=30, grupo=tr("Golpe y forasteras")),
        c("forastera_quedan", tr("O antes, si de las bandas de la comarca solo quedan en pie"), "entero", minimo=1, maximo=20, defecto=2, grupo=tr("Golpe y forasteras")),
        c("forastera_prob", tr("Cumplido eso: de cada cien días, en cuántos llega"), "entero", minimo=0, maximo=100, defecto=30, grupo=tr("Golpe y forasteras")),
        c("forastera_fuerza", tr("Fuerza con la que llega"), "entero", minimo=1, maximo=100, defecto=30, grupo=tr("Golpe y forasteras")),
        c("forasteras", tr("Nombres de las bandas forasteras"), "textos", tr("Uno por línea."), grupo=tr("Golpe y forasteras")),
        c("frases_inicio_todo", tr("El aviso de que esto existe: al conquistar una ciudad"), "textos", tr("Una por línea, con {ciudad}. Detrás va la explicación."), grupo=tr("Frases del aviso")),
        c("frases_inicio_muchos", tr("Al tener muchos barrios"), "textos", tr("Una por línea, con {n}."), grupo=tr("Frases del aviso")),
        c("frases_inicio_carga", tr("Al cargar una partida anterior"), "textos", tr("Una por línea."), grupo=tr("Frases del aviso")),
        c("frases_explicacion", tr("La explicación, que se dice una sola vez"), "textos", tr("Una por línea, con {dias}."), grupo=tr("Frases del aviso")),
        c("frases_calma", tr("Los días de calma, las veces siguientes"), "textos", tr("Una por línea, con {ciudad} y {dias}."), grupo=tr("Frases del aviso")),
        c("frases_rumor_vago", tr("Rumor sin detalles, el mismo día"), "textos", tr("Una por línea."), grupo=tr("Frases de amenaza")),
        c("frases_rumor", tr("Rumor con el barrio"), "textos", tr("Una por línea, con {barrio} y {cuando}."), grupo=tr("Frases de amenaza")),
        c("frases_chivatazo", tr("Chivatazo con la banda"), "textos", tr("Una por línea, con {banda}, {barrio} y {cuando}."), grupo=tr("Frases de amenaza")),
        c("frases_mensaje", tr("Mensaje al móvil con todo"), "textos", tr("Una por línea, con {banda}, {barrio}, {cuando}, {hora}, {fuerza} y {motivo}."), grupo=tr("Frases de amenaza")),
        c("frases_alianza", tr("Dos bandas aliadas"), "textos", tr("Una por línea, con {banda} y {aliada}."), grupo=tr("Frases de amenaza")),
        c("frases_asalto", tr("Empieza el asalto"), "textos", tr("Una por línea, con {banda} y {barrio}."), grupo=tr("Frases de amenaza")),
        c("frases_defendido", tr("Barrio defendido"), "textos", tr("Una por línea, con {banda} y {barrio}."), grupo=tr("Frases de resultado")),
        c("frases_perdido", tr("Barrio perdido"), "textos", tr("Una por línea, con {banda} y {barrio}."), grupo=tr("Frases de resultado")),
        c("frases_desmantelada", tr("Banda desmantelada"), "textos", tr("Una por línea, con {banda}."), grupo=tr("Frases de resultado")),
        c("frases_forastera", tr("Llega una banda forastera"), "textos", tr("Una por línea, con {banda}."), grupo=tr("Frases de resultado")),
        c("frases_forastera_fin", tr("La forastera se marcha"), "textos", tr("Una por línea, con {banda}."), grupo=tr("Frases de resultado")),
        c("frases_golpe", tr("Golpe al escondite cumplido"), "textos", tr("Una por línea, con {banda}."), grupo=tr("Frases de resultado")),
        c("frases_golpe_suspende", tr("El golpe suspende un asalto"), "textos", tr("Una por línea, con {barrio}."), grupo=tr("Frases de resultado")),
        c("frases_lealtad_aviso", tr("Un barrio se siente abandonado"), "textos", tr("Una por línea, con {barrio}."), grupo=tr("Frases de lealtad y tregua")),
        c("frases_lealtad_grave", tr("Un barrio está muy descuidado"), "textos", tr("Una por línea, con {barrio}."), grupo=tr("Frases de lealtad y tregua")),
        c("frases_tregua_rota", tr("Una banda rompe la tregua"), "textos", tr("Una por línea, con {banda}."), grupo=tr("Frases de lealtad y tregua")),
        c("frases_tregua_fin", tr("Se acaba una tregua"), "textos", tr("Una por línea, con {banda}."), grupo=tr("Frases de lealtad y tregua")),
        c("frases_tregua_rompes", tr("Rompes tú la tregua, atacando a esa banda"), "textos", tr("Una por línea, con {banda}."), grupo=tr("Frases de lealtad y tregua"))]},
    "contrato": {"titulo": tr("Tipo de contrato del tablón"), "resumen": lambda d: tr('{get} ({get2}): {get3} euros').format(get=(d.get('nombre', '?')), get2=(d.get('situacion', '?')), get3=(d.get('paga', '?'))), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Si coincide con uno del juego, lo cambia; si es nuevo, el tablón de las tabernas puede ofrecerlo.")),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Como lo anuncia el tablón: Objetivo a la fuga.")),
        c("situacion", tr("Cómo es el encargo"), "opcion", tr("El juego monta la misión según esto. Al cambiarlo aparecen sus campos."), req=True, recarga=True, defecto="eliminar",
          ops=[("eliminar", tr("Eliminar al objetivo y a sus guardaespaldas")), ("escolta_vehiculo", tr("Lo mismo, y parte de la escolta llega en un vehículo")), ("huye", tr("El objetivo huye en un vehículo: hay que destrozárselo")),
               ("local", tr("El objetivo está dentro de un local: hay que entrar a por él")), ("seguir", tr("Seguir a pie a su recadero hasta la guarida, y entonces eliminarle")),
               ("intimidar", tr("Darle un escarmiento hasta que se rinda, sin matarle")), ("recuperar", tr("Acabar con quien lo guarda y recuperar un objeto")),
               ("proteger", tr("Proteger a alguien de quienes llegan a por él y llevarle a un sitio seguro")),
               ("distraer", tr("Distraer a la policía lejos de un lugar hasta que alguien escape, y luego despistarla"))]),
        c("peso", tr("Cuánto abunda"), "decimal", tr("Con 3 sale tres veces más que uno con 1."), minimo=0.01, maximo=100, defecto=2),
        c("desde", tr("Contratos que hay que haber cumplido para que aparezca"), "entero", minimo=0, maximo=200, defecto=0),
        c("tablones", tr("Solo en los tablones de estos sitios"), "refs", tr("Sin marcar ninguno, cuelga en el tablón de todas las tabernas. Marcando alguno, solo en el de esos sitios: por ejemplo, los encargos de una agencia, solo en su barra."), ref="lugar"),
        c("paga", tr("Paga base"), "entero", req=True, minimo=0, defecto=600),
        c("paga_escolta", tr("Paga de más por cada enemigo de la escolta"), "entero", tr("La escolta crece con los contratos cumplidos, de uno a cinco."), minimo=0, defecto=380),
        c("resumen", tr("Cómo se anuncia en el tablón"), "largo", tr("Se pueden usar {quien}, el apodo del objetivo; {lugar}; {n}, cuántos le acompañan; {modelo}, el vehículo; {objeto}; {persona} y {destino}.")),
        c("objetivo", tr("Tipo de enemigo del objetivo"), "ref", ref="tipo_enemigo", si=lambda d: d.get("situacion") not in ("huye", "proteger", "distraer")),
        c("escolta", tr("Tipo de enemigo de la escolta"), "ref", ref="tipo_enemigo", si=lambda d: d.get("situacion") not in ("huye", "distraer")),
        c("refuerzo", tr("Tipo de enemigo que llega en un vehículo"), "ref", tr("Tiene que ser un tipo con vehículo."), ref="tipo_enemigo", si=lambda d: d.get("situacion") in ("escolta_vehiculo", "proteger")),
        c("modelos", tr("Vehículos en los que puede huir"), "refs", ref="modelo", si=lambda d: d.get("situacion") == "huye"),
        c("salud_vehiculo", tr("Lo que aguanta ese vehículo"), "entero", minimo=10, maximo=2000, defecto=130, si=lambda d: d.get("situacion") == "huye"),
        c("locales", tr("Tipos de local donde puede estar"), "textos", tr("Uno por línea, con el nombre interno del tipo: bar, taberna, gimnasio..."), si=lambda d: d.get("situacion") == "local"),
        c("objetos", tr("Lo que hay que recuperar"), "textos", tr("Uno por línea, con su artículo: un maletín con documentos."), si=lambda d: d.get("situacion") == "recuperar"),
        c("personas", tr("A quién hay que proteger o sacar del apuro"), "textos", tr("Uno por línea, con su artículo o su nombre: la testigo, el contable, El Diablo."), si=lambda d: d.get("situacion") in ("proteger", "distraer")),
        c("lugar", tr("Lugar fijo de la redada"), "ref", tr("Vacío, un lugar cualquiera de la localidad. Si eliges uno, la policía siempre acude allí: por ejemplo, la propia agencia."), ref="lugar", si=lambda d: d.get("situacion") == "distraer"),
        c("nivel", tr("Nivel de búsqueda de la redada"), "entero", minimo=1, maximo=5, defecto=3, si=lambda d: d.get("situacion") == "distraer"),
        c("segundos", tr("Segundos que hay que distraer a la policía"), "entero", minimo=15, maximo=300, defecto=45, si=lambda d: d.get("situacion") == "distraer"),
        c("radio", tr("Metros que hay que alejar a la policía del lugar"), "entero", minimo=25, maximo=500, defecto=85, si=lambda d: d.get("situacion") == "distraer")]},
    "ajuste_reacciones": {"titulo": tr("La gente actúa: seguirte, pegarte, denunciarte, favores y reclutar"), "resumen": lambda d: tr('Te sigue con confianza {get}; se une a tu banda con {get2}').format(get=(d.get('seguir_confianza', 45)), get2=(d.get('recluta_confianza', 40))), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("seguir_confianza", tr("Confianza con la que alguien puede acompañarte un rato"), "entero", minimo=0, maximo=100, defecto=45),
        c("seguir_prob", tr("De cada cien veces que le caes bien, cuántas te acompaña"), "entero", tr("Los habladores y los amables, más; los secos y los tímidos, menos."), minimo=0, maximo=100, defecto=35),
        c("seguir_min", tr("Segundos que te acompaña, como poco"), "entero", minimo=5, maximo=1800, defecto=40),
        c("seguir_max", tr("Y como mucho"), "entero", minimo=5, maximo=3600, defecto=100),
        c("pegar_prob", tr("Si insistes a quien has ofendido: de cada cien veces, cuántas te pega"), "entero", tr("Se multiplica por su valor: los de poco carácter casi nunca."), minimo=0, maximo=100, defecto=55),
        c("pegar_dano", tr("Daño de ese golpe"), "entero", minimo=1, maximo=100, defecto=9),
        c("denuncia_prob", tr("Si insultas a alguien y se va: de cada cien veces, cuántas te denuncia"), "entero", minimo=0, maximo=100, defecto=35),
        c("denuncia_puntos", tr("Puntos de delito de una denuncia"), "entero", tr("Con cero, la denuncia se dice pero no cuenta."), minimo=0, maximo=10, defecto=1),
        c("favor_confianza", tr("Confianza necesaria para que te haga un favor"), "entero", minimo=0, maximo=100, defecto=50),
        c("recluta_confianza", tr("Confianza necesaria"), "entero", minimo=0, maximo=100, defecto=40, grupo=tr("Reclutar")),
        c("recluta_fama", tr("Fama en la calle necesaria"), "entero", minimo=0, maximo=100, defecto=15, grupo=tr("Reclutar")),
        c("recluta_valor", tr("Valor mínimo de su carácter, de 0 a 100"), "entero", tr("El valor de cada carácter está en la sección Caracteres de la gente, de 0 a 1."), minimo=0, maximo=100, defecto=25, grupo=tr("Reclutar")),
        c("recluta_edad_max", tr("Edad máxima"), "entero", minimo=18, maximo=120, defecto=62, grupo=tr("Reclutar")),
        c("recluta_prima", tr("Prima, en tanto por ciento de la tarifa de reclutar"), "entero", minimo=0, maximo=500, defecto=60, grupo=tr("Reclutar")),
        c("frases_recluta_si", tr("Acepta"), "textos", tr("Una por línea, con {nombre}, {banda} y {alias}, tu alias de jefe o tu nombre."), grupo=tr("Reclutar")),
        c("frases_recluta_no_confianza", tr("No: aún no te conoce"), "textos", tr("Una por línea, con {nombre}. Lo que cambie con el protagonista, entre corchetes."), grupo=tr("Reclutar")),
        c("frases_recluta_no_caracter", tr("No: no vale para eso"), "textos", tr("Una por línea, con {nombre}."), grupo=tr("Reclutar")),
        c("frases_recluta_no_fama", tr("No: no eres nadie"), "textos", tr("Una por línea, con {nombre}."), grupo=tr("Reclutar")),
        c("frases_recluta_no_edad", tr("No: es mayor"), "textos", tr("Una por línea, con {nombre}."), grupo=tr("Reclutar")),
        c("frases_sigue", tr("Empieza a acompañarte"), "textos", tr("Una por línea, con {nombre}."), grupo=tr("Frases")),
        c("frases_sigue_fin", tr("Se despide"), "textos", tr("Una por línea, con {nombre}."), grupo=tr("Frases")),
        c("frases_sigue_susto", tr("Se va porque te busca la policía"), "textos", tr("Una por línea, con {nombre}."), grupo=tr("Frases")),
        c("frases_comentario", tr("Lo que comenta mientras va contigo"), "textos", tr("Una por línea, con {nombre}."), grupo=tr("Frases")),
        c("frases_pega", tr("Te pega"), "textos", tr("Una por línea, con {nombre}."), grupo=tr("Frases")),
        c("frases_pelea", tr("Y quiere pelea"), "textos", tr("Una por línea, con {nombre}."), grupo=tr("Frases")),
        c("frases_denuncia", tr("Te denuncia"), "textos", tr("Una por línea, con {nombre}."), grupo=tr("Frases")),
        c("frases_favor_tapa", tr("Favor: te esconde de la policía"), "textos", tr("Una por línea, con {nombre}."), grupo=tr("Favores")),
        c("frases_favor_cura", tr("Favor: te apaña una herida"), "textos", tr("Una por línea, con {nombre}."), grupo=tr("Favores")),
        c("frases_favor_pista", tr("Favor: te da una pista"), "textos", tr("Una por línea, con {nombre}."), grupo=tr("Favores")),
        c("frases_favor_barrio", tr("Favor: habla bien de ti"), "textos", tr("Una por línea, con {nombre}."), grupo=tr("Favores")),
        c("frases_favor_no", tr("No te hace el favor"), "textos", tr("Una por línea, con {nombre}."), grupo=tr("Favores")),
        c("frases_favor_hoy", tr("Hoy ya te ha hecho uno"), "textos", tr("Una por línea, con {nombre}."), grupo=tr("Favores"))]},
    "plan_pareja": {"titulo": tr("Plan en pareja, contenido para adultos"), "resumen": lambda d: tr('{get}: {get2} euros, {len} escenas').format(get=(d.get('nombre', '?')), get2=(d.get('precio', 0)), len=(len(d.get('escenas') or []))), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("precio", tr("Precio"), "entero", req=True, minimo=0, defecto=0),
        c("horas", tr("Horas que dura"), "entero", minimo=1, maximo=24, defecto=2),
        c("afinidad", tr("Afinidad que da"), "entero", minimo=0, maximo=100, defecto=6),
        c("animo", tr("Ánimo que da"), "entero", minimo=0, maximo=100, defecto=5),
        c("requiere", tr("Tipo de lugar que tiene que haber en la localidad"), "opcion", tr("Sin valor, se puede hacer en cualquier parte."), ops=TIPOS_LUGAR),
        c("en_casa", tr("Solo en la casa en la que vivís"), "si_no"),
        c("adultos", tr("Solo con el contenido para adultos"), "si_no"),
        c("escenas", tr("Escenas"), "textos", tr("Una por línea. Cada vez que se hace el plan se cuentan dos, y no se repiten hasta haberlas oído todas. Donde pongas {n} irá el nombre de tu pareja. "
          "Escríbelas de forma que valgan tanto si tu pareja es un hombre como si es una mujer."))]},
    "ajuste_convivencia": {"titulo": tr("Vivir en pareja, contenido para adultos"), "resumen": lambda d: tr('Acepta mudarse con afinidad {get}, más o menos').format(get=(d.get('afinidad_minima', 70))), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("afinidad_minima", tr("Afinidad con la que acepta, más o menos"), "entero", tr("Cada persona tiene su propio listón, unos puntos por encima o por debajo."), minimo=1, maximo=100, defecto=70),
        c("citas_minimas", tr("Citas que hay que haber tenido"), "entero", minimo=0, maximo=100, defecto=3),
        c("nunca_prob", tr("De cada cien personas, cuántas no se mudan nunca"), "entero", tr("Salvo que su ficha diga otra cosa."), minimo=0, maximo=100, defecto=20),
        c("espera_dias", tr("Días hasta poder volver a pedírselo"), "entero", minimo=1, maximo=60, defecto=5),
        c("ausencia_dias", tr("Días sin pasar por casa para que se resienta"), "entero", minimo=1, maximo=30, defecto=2),
        c("cocina_salud", tr("Salud que da comer juntos en casa"), "entero", minimo=0, maximo=200, defecto=30),
        c("cocina_hambre", tr("Hambre que quita"), "entero", minimo=0, maximo=100, defecto=70),
        c("peticion_prob", tr("De cada cien días que te ve, cuántos te pide algo"), "entero", minimo=0, maximo=100, defecto=30, grupo=tr("Lo que te pide")),
        c("peticion_dias", tr("Días que tienes para hacerlo"), "entero", minimo=1, maximo=30, defecto=2, grupo=tr("Lo que te pide")),
        c("peticion_repite_dias", tr("Días sin volver a pedir lo mismo que ya le hiciste"), "entero", minimo=0, maximo=30, defecto=3, grupo=tr("Lo que te pide")),
        c("peticion_premio", tr("Afinidad que ganas si lo haces"), "entero", minimo=0, maximo=50, defecto=6, grupo=tr("Lo que te pide")),
        c("peticion_castigo", tr("Afinidad que pierdes si no"), "entero", minimo=0, maximo=50, defecto=5, grupo=tr("Lo que te pide")),
        c("frases_peticion_cena", tr("Te pide una cena a domicilio"), "textos", tr("Una por línea. {n} es su nombre."), grupo=tr("Lo que te pide")),
        c("frases_peticion_plan", tr("Te pide un plan"), "textos", tr("Una por línea, con {n}."), grupo=tr("Lo que te pide")),
        c("frases_peticion_dormir", tr("Te pide que duermas en casa"), "textos", tr("Una por línea, con {n}."), grupo=tr("Lo que te pide")),
        c("frases_peticion_mueble", tr("Te pide un mueble"), "textos", tr("Una por línea, con {n}."), grupo=tr("Lo que te pide")),
        c("frases_peticion_regalo", tr("Te pide un detalle"), "textos", tr("Una por línea, con {n}."), grupo=tr("Lo que te pide")),
        c("frases_peticion_dinero", tr("Te pide dinero"), "textos", tr("Una por línea, con {n}. Se cumple dándole al menos lo que diga «Lo menos que cuenta si te pidió dinero»."), grupo=tr("Lo que te pide")),
        c("dinero_afinidad", tr("Afinidad que da cada cien euros que le das"), "entero", tr("Más uno, siempre. Una vez al día."), minimo=0, maximo=50, defecto=2, grupo=tr("Dinero para tu pareja")),
        c("dinero_tope", tr("Afinidad que da como mucho"), "entero", minimo=1, maximo=50, defecto=10, grupo=tr("Dinero para tu pareja")),
        c("dinero_minimo", tr("Lo menos que cuenta si te pidió dinero, en euros"), "entero", minimo=1, maximo=100000, defecto=50, grupo=tr("Dinero para tu pareja")),
        c("cosas_compra", tr("Lo que se compra con tu dinero"), "textos", tr("Una por línea, con su artículo: unas zapatillas nuevas."), grupo=tr("Dinero para tu pareja")),
        c("frases_dinero", tr("Cuando le das el dinero"), "textos", tr("Una por línea, con {n} y {cosa}."), grupo=tr("Dinero para tu pareja")),
        c("frases_compra", tr("Al día siguiente, lo que se compró"), "textos", tr("Una por línea, con {n} y {cosa}."), grupo=tr("Dinero para tu pareja")),
        c("frases_peticion_ok", tr("Cuando lo haces"), "textos", tr("Una por línea, con {n}."), grupo=tr("Lo que te pide")),
        c("frases_peticion_mal", tr("Cuando lo dejas pasar"), "textos", tr("Una por línea, con {n}."), grupo=tr("Lo que te pide")),
        c("frases_si", tr("Acepta mudarse"), "textos", tr("Una por línea, con {n}. Escríbelas de forma que valgan para un hombre y para una mujer."), grupo=tr("Mudarse")),
        c("frases_no_pronto", tr("Todavía no"), "textos", tr("Una por línea, con {n}."), grupo=tr("Mudarse")),
        c("frases_no_nunca", tr("No se muda nunca"), "textos", tr("Una por línea, con {n}."), grupo=tr("Mudarse")),
        c("frases_llega", tr("Llega a tu casa"), "textos", tr("Una por línea, con {n} y {casa}."), grupo=tr("Mudarse")),
        c("frases_se_va", tr("Le pides que se vaya"), "textos", tr("Una por línea, con {n}."), grupo=tr("Mudarse")),
        c("frases_se_va_sola", tr("Se va por su cuenta"), "textos", tr("Una por línea, con {n} y {casa}."), grupo=tr("Mudarse")),
        c("frases_celos_casa", tr("Te encuentra en casa con otra persona"), "textos", tr("Una por línea, con {n}."), grupo=tr("Mudarse")),
        c("frases_mudanza", tr("Os mudáis a otra casa tuya"), "textos", tr("Una por línea, con {n}, {casa} y {antes}, la casa que dejáis."), grupo=tr("Mudarse")),
        c("frases_recibe", tr("Te recibe al llegar"), "textos", tr("Una por línea, con {n}."), grupo=tr("En casa")),
        c("frases_llegais", tr("Al llegar juntos a casa"), "textos", tr("Cuando entráis los dos a la vez, al volver de un paseo. Una por línea, con {n}."), grupo=tr("En casa")),
        c("frases_ausente", tr("No está en casa"), "textos", tr("Una por línea, con {n} y {lugar}."), grupo=tr("En casa")),
        c("frases_ausente_fuera", tr("No está en casa ni en su sitio"), "textos", tr("Cuando no está en casa y tampoco en su sitio de siempre: anda a lo suyo. Una por línea, con {n}."), grupo=tr("En casa")),
        c("frases_charla", tr("Habláis"), "textos", tr("Una por línea, con {n}."), grupo=tr("En casa")),
        c("frases_cocina", tr("Cocina para los dos"), "textos", tr("Una por línea, con {n}."), grupo=tr("En casa")),
        c("frases_cocinas_tu", tr("Te toca cocinar"), "textos", tr("Una por línea, con {n}."), grupo=tr("En casa")),
        c("frases_ausencia", tr("Hace días que no pasas por casa"), "textos", tr("Una por línea, con {n}."), grupo=tr("En casa"))]},
    "ajuste_alquiler": {"titulo": tr("Alquilar tus casas"), "resumen": lambda d: tr('Renta de {get} milésimas del precio al día').format(get=(d.get('renta_milesimas', 4))), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("renta_milesimas", tr("Renta al día, en milésimas del precio de la casa"), "decimal", tr("Cuatro milésimas de una casa de 40000 euros son 160 euros al día."), minimo=0.1, maximo=100, defecto=4),
        c("renta_minima", tr("Renta mínima al día, en euros"), "entero", minimo=1, maximo=100000, defecto=25),
        c("variacion", tr("Cuánto cambia la renta de un día a otro, por ciento arriba o abajo"), "entero", minimo=0, maximo=90, defecto=15),
        c("desperfecto_prob", tr("De cada cien días, cuántos hay un desperfecto que pagas tú"), "entero", minimo=0, maximo=100, defecto=6),
        c("desperfecto_dias", tr("Lo que cuesta un desperfecto, en días de renta"), "entero", minimo=1, maximo=60, defecto=2),
        c("retraso_prob", tr("De cada cien días, cuántos se retrasa el inquilino un día"), "entero", minimo=0, maximo=100, defecto=5),
        c("fianza_dias", tr("Fianza que devuelves al recuperar la casa, en días de renta"), "entero", minimo=0, maximo=60, defecto=2),
        c("inquilinos", tr("Quién alquila"), "textos", tr("Uno por línea, con su artículo: una pareja joven con un bebé."), grupo=tr("Frases")),
        c("frases_alquila", tr("Alquilas la casa"), "textos", tr("Una por línea, con {casa}, {inquilino} y {renta}."), grupo=tr("Frases")),
        c("frases_renta", tr("Cobras los alquileres"), "textos", tr("Una por línea, con {euros} y {n}, que dice cuántas casas."), grupo=tr("Frases")),
        c("frases_desperfecto", tr("Un desperfecto"), "textos", tr("Una por línea, con {casa}, {inquilino} y {euros}."), grupo=tr("Frases")),
        c("frases_retraso", tr("El inquilino se retrasa"), "textos", tr("Una por línea, con {casa} e {inquilino}."), grupo=tr("Frases")),
        c("frases_recupera", tr("Recuperas la casa"), "textos", tr("Una por línea, con {casa}, {inquilino} y {fianza}."), grupo=tr("Frases"))]},
    "ajuste_mochila": {"titulo": tr("La mochila y el armario de casa"), "resumen": lambda d: tr('{get} huecos; la grande, {get2}').format(get=(d.get('capacidad', 20)), get2=(d.get('capacidad_grande', 40))), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("capacidad", tr("Huecos de la mochila de serie"), "entero", tr("Cada objeto de valor ocupa los huecos que diga su ficha; la mercancía, uno por cada tantas unidades."), minimo=1, maximo=500, defecto=20),
        c("capacidad_grande", tr("Huecos de la mochila grande"), "entero", tr("Se compra en las tiendas de ropa."), minimo=1, maximo=500, defecto=40),
        c("mochila_grande_precio", tr("Precio de la mochila grande, en euros"), "entero", minimo=0, maximo=100000, defecto=120),
        c("unidades_por_hueco", tr("Unidades de mercancía que caben en un hueco"), "entero", tr("La mercancía de las sustancias, con el contenido para adultos. Sigue habiendo un tope de cien unidades."), minimo=1, maximo=100, defecto=10),
        c("encontrado_pct", tr("Por un objeto encontrado, la casa de empeños paga este por ciento de su valor"), "entero", minimo=0, maximo=100, defecto=80, grupo=tr("Ventas")),
        c("robado_pct", tr("Por un objeto robado, este por ciento"), "entero", tr("El prestamista sabe de dónde viene lo robado y paga menos."), minimo=0, maximo=100, defecto=35, grupo=tr("Ventas")),
        c("atraco_prob", tr("Al atracar a un peatón, de cada cien veces, cuántas sale además un objeto"), "entero", minimo=0, maximo=100, defecto=45, grupo=tr("De dónde salen")),
        c("guantera_prob", tr("Al forzar un coche, de cada cien, cuántos tienen algo en la guantera"), "entero", minimo=0, maximo=100, defecto=30, grupo=tr("De dónde salen")),
        c("caido_prob", tr("De cada cien que caen, cuántos dejan algo de valor en el suelo"), "entero", tr("No los agentes, los aliados ni los perros. En un servidor, nunca."), minimo=0, maximo=100, defecto=12, grupo=tr("De dónde salen")),
        c("buceo_prob", tr("Buceando, de cada cien vistazos al fondo, cuántos encuentran algo"), "entero", minimo=0, maximo=100, defecto=30, grupo=tr("De dónde salen")),
        c("frases_llena", tr("Lo que se dice cuando no cabe"), "textos", tr("Una por línea, con {objeto}."), grupo=tr("Frases")),
        c("frases_guantera", tr("Lo que se dice al encontrar algo en la guantera"), "textos", tr("Una por línea, con {objeto}."), grupo=tr("Frases")),
        c("frases_atraco", tr("Lo que se dice cuando el atracado lleva algo más"), "textos", tr("Una por línea, con {objeto}."), grupo=tr("Frases")),
        c("frases_cacheo", tr("Lo que se dice cuando un agente te cachea y encuentra algo"), "textos", tr("Una por línea, con {que}: lo que encuentra."), grupo=tr("Frases"))]},
    "objeto_valor": {"titulo": tr("Objeto de valor"), "resumen": lambda d: tr('{get}: {get2} euros, {get3} huecos').format(get=(d.get('nombre', '')), get2=(d.get('valor', 0)), get3=(d.get('peso', 1))), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra sin espacios: reloj, portatil.")),
        c("nombre", tr("Nombre, con su artículo"), req=True, ayuda=tr("Como se dice en una frase: un reloj de pulsera, una cadena de oro.")),
        c("peso", tr("Huecos que ocupa en la mochila"), "entero", minimo=1, maximo=100, defecto=1),
        c("valor", tr("Valor, en euros"), "entero", tr("La casa de empeños paga una parte: más si es encontrado que si es robado."), minimo=0, maximo=1000000, defecto=100),
        c("donde", tr("De dónde puede salir"), "textos", tr("Una palabra por línea: atraco (al atracar a un peatón), guantera (al forzar un coche), caido (del bolsillo de alguien que cae) o buceo (del fondo del mar). "
          "Lo que sale buceando cuenta como encontrado; lo demás, como robado."))]},
    "ajuste_encuentros": {"titulo": tr("Quedar en persona, horarios y confianza"), "resumen": lambda d: tr('Herida de {get} días; plantón, {get2} de afinidad').format(get=(d.get('desconfianza_dias', 10)), get2=(d.get('planton_afinidad', 8))), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("llamada_afinidad", tr("Afinidad que da una llamada"), "entero", tr("En persona, charlar da tres."), minimo=0, maximo=20, defecto=2),
        c("regalo_envio", tr("Envío de un regalo a domicilio, en euros"), "entero", minimo=0, maximo=1000, defecto=15),
        c("regalo_envio_pct", tr("Un regalo a domicilio da este por ciento de la afinidad que daría en mano"), "entero", minimo=1, maximo=100, defecto=60),
        c("aviso_minutos", tr("Minutos antes de una quedada en que se avisa"), "entero", minimo=1, maximo=600, defecto=30, grupo=tr("Quedar")),
        c("espera_minutos", tr("Minutos que espera antes y después de la hora"), "entero", tr("Si llegas en ese margen, la cita pasa; si no, es un plantón."), minimo=5, maximo=240, defecto=30, grupo=tr("Quedar")),
        c("planton_afinidad", tr("Afinidad que se pierde por un plantón"), "entero", minimo=0, maximo=100, defecto=8, grupo=tr("Quedar")),
        c("planton_dias", tr("Días que no quiere volver a quedar contigo tras un plantón"), "entero", tr("Con cero, quiere volver a quedar al momento."), minimo=0, maximo=60, defecto=3, grupo=tr("Quedar")),
        c("planton_amistad", tr("Amistad que pierde un conocido por un plantón, de 100"), "entero", minimo=0, maximo=100, defecto=15, grupo=tr("Quedar")),
        c("ya_juntos_horas", tr("Horas por delante en que una quedada se da por hecha si ya estás con esa persona"), "entero",
          tr("Si se viene contigo, tenéis una cita o pasáis la noche juntos antes de la hora, su quedada de las próximas horas queda cumplida, sin plantón. Las más lejanas siguen en pie. Con cero, cualquiera."),
          minimo=0, maximo=168, defecto=18, grupo=tr("Quedar")),
        c("casa_noche", tr("Hora de la noche desde la que está en casa quien vive contigo"), "entero",
          tr("Salvo que vaya contigo, esté trabajando o hayáis quedado."), minimo=1, maximo=23, defecto=19, grupo=tr("Horarios")),
        c("casa_manana", tr("Hora de la mañana hasta la que está en casa quien vive contigo"), "entero", minimo=0, maximo=23, defecto=9, grupo=tr("Horarios")),
        c("casa_dia_pct", tr("Probabilidad de que esté en casa durante el día, por ciento"), "entero",
          tr("Se decide cada tres horas. El resto del día está en su sitio de trabajo o a lo suyo."), minimo=0, maximo=100, defecto=35, grupo=tr("Horarios")),
        c("metros_banda", tr("Metros a los que la pareja que está en tu banda cuenta como que va contigo"), "entero", minimo=5, maximo=500, defecto=40, grupo=tr("Horarios")),
        c("conocido_precio", tr("Lo que pagas al tomar algo con un conocido"), "entero", minimo=0, maximo=1000, defecto=8, grupo=tr("Quedar")),
        c("conocido_animo", tr("Ánimo que da quedar con un conocido"), "entero", minimo=0, maximo=50, defecto=5, grupo=tr("Quedar")),
        c("conocido_amistad", tr("Amistad que suma cada quedada con un conocido, de 100"), "entero", minimo=0, maximo=100, defecto=10, grupo=tr("Quedar")),
        c("persona_abre", tr("Con horarios, hora a la que llega a su sitio quien no tiene uno fijo"), "entero",
          tr("Si su sitio es un local con horario, se usa el del local. Cada persona, además, libra un día a la semana."), minimo=0, maximo=23, defecto=10, grupo=tr("Horarios")),
        c("persona_cierra", tr("Y hora a la que se va"), "entero", minimo=1, maximo=24, defecto=20, grupo=tr("Horarios")),
        c("variacion_horas", tr("Cuántas horas arriba o abajo cambia el horario de cada local"), "entero", tr("Para que no abran todos a la vez. Con cero, todos los del mismo tipo igual."), minimo=0, maximo=4, defecto=1, grupo=tr("Horarios")),
        c("desconfianza_dias", tr("Días que tu pareja tarda en volver a fiarse de ti si se entera de que hay alguien más"), "entero",
          tr("Mientras dura, lo que hacéis juntos acerca la mitad, y si vuelve a pasar, rompe."), minimo=1, maximo=120, defecto=10, grupo=tr("Confianza")),
        c("perdon_dias", tr("Días que quita pedir perdón si te escucha"), "entero", minimo=1, maximo=60, defecto=4, grupo=tr("Confianza")),
        c("hielo_ex_dias", tr("Días que la expareja te guarda rencor tras romper"), "entero",
          tr("Vale tanto si rompes tú como si te deja. Mientras dura, corta al charlar, cuelga si llamas, no contesta a lo que escribes y dice que no a los gestos, a las citas y a volver. Luego se puede ir recuperando la confianza. Con cero, nada de rencor."),
          minimo=0, maximo=60, defecto=7, grupo=tr("Confianza")),
        c("frases_hielo_charla", tr("Rencor de la expareja: si charlas en persona"), "textos", tr("Una por línea, con {n}, su nombre."), grupo=tr("Frases")),
        c("frases_hielo_llamada", tr("Rencor de la expareja: si la llamas"), "textos", tr("Una por línea, con {n}."), grupo=tr("Frases")),
        c("frases_hielo_mensaje", tr("Rencor de la expareja: si le escribes"), "textos", tr("Una por línea, con {n}."), grupo=tr("Frases")),
        c("frases_hielo_gesto", tr("Rencor de la expareja: un gesto de cariño"), "textos", tr("Una por línea, con {n}."), grupo=tr("Frases")),
        c("frases_hielo_cita", tr("Rencor de la expareja: una cita"), "textos", tr("Una por línea, con {n}."), grupo=tr("Frases")),
        c("frases_hielo_pedir", tr("Rencor de la expareja: le pides volver"), "textos", tr("Una por línea, con {n}."), grupo=tr("Frases")),
        c("frases_planton", tr("Plantón"), "textos", tr("Una por línea, con {n} y {lugar}."), grupo=tr("Frases")),
        c("frases_planton_no", tr("No quiere quedar todavía, tras un plantón"), "textos", tr("Una por línea, con {n} y {d}, los días que le quedan."), grupo=tr("Frases")),
        c("frases_llega", tr("Llegas a la quedada"), "textos", tr("Una por línea, con {n} y {lugar}."), grupo=tr("Frases")),
        c("frases_ya_juntos", tr("La quedada ya está hecha porque estáis juntos"), "textos", tr("Una por línea, con {n}."), grupo=tr("Frases")),
        c("frases_aviso", tr("Aviso antes de la quedada"), "textos", tr("Una por línea, con {hora}, {n} y {lugar}."), grupo=tr("Frases")),
        c("frases_no_esta", tr("No está en su sitio"), "textos", tr("Una por línea, con {n}, {lugar} y {cuando}."), grupo=tr("Frases")),
        c("frases_perdon_si", tr("Pedir perdón sale bien"), "textos", tr("Una por línea, con {n}."), grupo=tr("Frases")),
        c("frases_perdon_no", tr("Pedir perdón sale mal"), "textos", tr("Una por línea, con {n}."), grupo=tr("Frases")),
        c("frases_desconfia", tr("Todavía no se fía"), "textos", tr("Una por línea, con {d}: los días que quedan."), grupo=tr("Frases")),
        c("frases_conocido", tr("Quedada con un conocido"), "textos", tr("Una por línea, con {n}."), grupo=tr("Frases")),
        c("escenas_generica", tr("Escenas de una cita, para cualquier plan"), "textos", tr("Una escena por línea, con {n}. Se cuentan todas, en orden."), grupo=tr("Escenas")),
        c("escenas_cena", tr("Escenas de una cena"), "textos", tr("Una por línea, con {n}."), grupo=tr("Escenas")),
        c("escenas_cine", tr("Escenas del cine"), "textos", tr("Una por línea, con {n}."), grupo=tr("Escenas")),
        c("escenas_copas", tr("Escenas de salir de copas"), "textos", tr("Una por línea, con {n}."), grupo=tr("Escenas")),
        c("escenas_baile", tr("Escenas de ir a bailar"), "textos", tr("Una por línea, con {n}."), grupo=tr("Escenas")),
        c("escenas_paseo", tr("Escenas de un paseo"), "textos", tr("Una por línea, con {n}."), grupo=tr("Escenas")),
        c("cita_accion_generica", tr("Cita interactiva: qué se elige hacer en un plan sin el suyo"), "textos",
          tr("Una por línea; se usa una al azar. Lo de cada plan va en el propio plan, en Planes para citas."), grupo=tr("Citas interactivas")),
        c("cita_escenas_generica", tr("Cita interactiva: lo que pasa en un plan sin escenas propias"), "textos", tr("Una por línea, con {n}; se cuenta una al azar."), grupo=tr("Citas interactivas")),
        c("frases_cita_otro_dia", tr("Cita interactiva: te propone un plan para otro día"), "textos", tr("Una por línea, con {n} y {plan}."), grupo=tr("Citas interactivas")),
        c("invitacion_cada_dias", tr("Días que pasan como poco entre una invitación y la siguiente"), "entero",
          tr("Alguien de tu vida social te propone un plan por el móvil. Solo una invitación a la vez, y ninguna si ya has quedado con alguien."), minimo=1, maximo=60, defecto=3, grupo=tr("Invitaciones")),
        c("invitacion_pct", tr("Probabilidad de que un día te inviten, en por ciento"), "entero", tr("Con cero, nadie te invita."), minimo=0, maximo=100, defecto=60, grupo=tr("Invitaciones")),
        c("invitacion_afinidad", tr("Afinidad que hace falta para que te invite"), "entero", minimo=0, maximo=100, defecto=35, grupo=tr("Invitaciones")),
        c("invitacion_dias_min", tr("Te invita si hace por lo menos estos días que no os veis"), "entero", minimo=0, maximo=60, defecto=1, grupo=tr("Invitaciones")),
        c("invitacion_dias_max", tr("Y como mucho estos"), "entero", minimo=0, maximo=60, defecto=5, grupo=tr("Invitaciones")),
        c("invitacion_margen", tr("Minutos que hay como poco entre la llamada y la hora del plan"), "entero", minimo=0, maximo=1440, defecto=120, grupo=tr("Invitaciones")),
        c("llamada_desde", tr("Hora desde la que puede sonar el móvil"), "entero",
          tr("Nunca suena en una misión, un trabajo, un combate, una persecución, en el pabellón de los combates, con un menú abierto ni en un servidor en línea."), minimo=0, maximo=23, defecto=9, grupo=tr("Invitaciones")),
        c("llamada_hasta", tr("Hora hasta la que puede sonar"), "entero", minimo=1, maximo=24, defecto=21, grupo=tr("Invitaciones")),
        c("llamada_minutos", tr("Minutos que suena antes de ser una llamada perdida"), "entero", minimo=1, maximo=120, defecto=10, grupo=tr("Invitaciones")),
        c("frases_invitacion_llamada", tr("Te llama para invitarte"), "textos", tr("Una por línea, con {n}."), grupo=tr("Invitaciones")),
        c("frases_invitacion_perdida", tr("Llamada perdida"), "textos", tr("Una por línea, con {n}."), grupo=tr("Invitaciones")),
        c("frases_invitacion_titulo", tr("Al contestar"), "textos", tr("Una por línea, con {n}. Detrás se dice el plan."), grupo=tr("Invitaciones")),
        c("frases_invitacion_no", tr("Le dices que mejor otro día"), "textos", tr("Una por línea, con {n}."), grupo=tr("Invitaciones")),
        c("numero_confianza", tr("Confianza que hace falta para intercambiar números para una cita"), "entero",
          tr("Con alguien de la calle a quien le gustas. Pasa a tu Vida social."), minimo=0, maximo=100, defecto=25, grupo=tr("Gente de la calle")),
        c("numero_afinidad", tr("Afinidad, como mucho, con la que empezáis"), "entero", minimo=1, maximo=100, defecto=34, grupo=tr("Gente de la calle")),
        c("frases_numero_si", tr("Os dais el número"), "textos", tr("Una por línea, con {n}."), grupo=tr("Gente de la calle")),
        c("frases_numero_no", tr("No quiere darte el número"), "textos", tr("Una por línea, con {n}."), grupo=tr("Gente de la calle")),
        c("frases_interes_si", tr("Mostrar interés en una cita, apto para todos: le gustas"), "textos", tr("Una por línea, con {n}. Sin nada de contenido para adultos."), grupo=tr("Gente de la calle")),
        c("frases_interes_pronto", tr("Mostrar interés: todavía es pronto"), "textos", tr("Una por línea, con {n}."), grupo=tr("Gente de la calle")),
        c("frases_interes_no", tr("Mostrar interés: te dice que no"), "textos", tr("Una por línea, con {n}."), grupo=tr("Gente de la calle"))]},
    "ajuste_recogida_pareja": {"titulo": tr("Tu pareja pasa a buscarte en su coche"), "resumen": lambda d: tr('Sale {get} minutos antes de la cita').format(get=(d.get('minutos_antes', 25))), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero. En un servidor en línea no hay quedadas, así que tampoco esto.")),
        c("afinidad", tr("Afinidad que hace falta, si no es tu pareja"), "entero", tr("Tu pareja siempre puede pasar a buscarte."), minimo=0, maximo=100, defecto=35),
        c("minutos_antes", tr("Minutos antes de la cita en que sale a buscarte"), "entero", minimo=5, maximo=240, defecto=25),
        c("espera_min", tr("Segundos que tarda en aparecer por la calle, como poco"), "entero", minimo=5, maximo=300, defecto=20),
        c("espera_max", tr("Y como mucho"), "entero", minimo=5, maximo=300, defecto=45),
        c("busqueda_max", tr("Estrellas de búsqueda con las que todavía viene"), "entero", tr("Con más, te escribe que os veis allí."), minimo=0, maximo=5, defecto=1),
        c("modelos", tr("Coches con los que puede venir"), "refs", tr("Uno al azar de estos: su propio coche, nunca uno robado."), ref="modelo"),
        c("frases_ofrece", tr("Al quedar, que puede pasar a buscarte"), "textos", tr("Una por línea, con {n}."), grupo=tr("Frases")),
        c("frases_si", tr("Le dices que sí"), "textos", tr("Una por línea, con {n}."), grupo=tr("Frases")),
        c("frases_no", tr("Le dices que no"), "textos", tr("Una por línea, con {n}."), grupo=tr("Frases")),
        c("frases_sale", tr("Te escribe que sale"), "textos", tr("Una por línea, con {n} y {cuanto}, lo que tarda."), grupo=tr("Frases")),
        c("frases_llega", tr("Llega y toca el claxon"), "textos", tr("Una por línea, con {n}."), grupo=tr("Frases")),
        c("frases_espera", tr("Te espera en el coche"), "textos", tr("Una por línea, con {n}."), grupo=tr("Frases")),
        c("frases_marcha", tr("Arranca contigo dentro"), "textos", tr("Una por línea, con {n}."), grupo=tr("Frases")),
        c("frases_llegada", tr("Llegáis antes de la hora"), "textos", tr("Una por línea, con {n}."), grupo=tr("Frases")),
        c("frases_aparca", tr("Aparca y bajáis juntos"), "textos", tr("Una por línea, con {n}."), grupo=tr("Frases")),
        c("frases_adios", tr("Se da la vuelta"), "textos", tr("Una por línea, con {n}. Al anular la quedada o si se pasa la hora."), grupo=tr("Frases")),
        c("frases_no_puede", tr("No puede pasar a buscarte"), "textos", tr("Una por línea, con {n}. Estás en otra localidad, en una misión, en el mar o con la policía detrás."), grupo=tr("Frases")),
        c("frases_ya_conduces", tr("Ya vas en coche"), "textos", tr("Una por línea, con {n}."), grupo=tr("Frases"))]},
    "horario_local": {"titulo": tr("Horario de un tipo de local"), "resumen": lambda d: tr('{get}: de {get2} a {get3}').format(get=(d.get('tipo', '?')), get2=(d.get('abre', 0)), get3=(d.get('cierra', 24))), "campos": [
        c("tipo", tr("Tipo de local"), req=True, ayuda=tr("El tipo de lugar: tienda, bar, banco, cine... Los tipos que no tengan horario abren siempre.")),
        c("abre", tr("Hora a la que abre"), "entero", minimo=0, maximo=23, defecto=9),
        c("cierra", tr("Hora a la que cierra"), "entero", tr("Si es menor que la de apertura, cierra de madrugada: un bar de 12 a 2."), minimo=1, maximo=24, defecto=21),
        c("cierra_dias", tr("Días que cierra"), "textos", tr("Un día por línea, en minúsculas y con tilde: lunes, martes, miércoles, jueves, viernes, sábado, domingo."))]},
    "ajuste_capo": {"titulo": tr("La vida del capo: tu gente, tu dinero y el blanqueo"), "resumen": lambda d: tr('Traición por debajo de {get} de lealtad; el banco admite {get2} euros al día de dinero negro').format(get=(d.get('traicion_lealtad', 25)), get2=(d.get('deposito_libre', 3000))), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero. Nada de esto cuenta en un servidor en línea.")),
        c("paga_baja_pct", tr("Paga baja de la banda, por ciento del sueldo"), "entero", minimo=0, maximo=100, defecto=50, grupo=tr("Tu gente")),
        c("paga_alta_pct", tr("Paga alta, por ciento del sueldo"), "entero", minimo=100, maximo=500, defecto=180, grupo=tr("Tu gente")),
        c("lealtad_baja_resta", tr("Lealtad que pierden al día con la paga baja"), "entero", minimo=0, maximo=20, defecto=2, grupo=tr("Tu gente")),
        c("lealtad_alta_suma", tr("Lealtad que ganan al día con la paga alta"), "entero", minimo=0, maximo=20, defecto=2, grupo=tr("Tu gente")),
        c("olvido_dias", tr("Días sin hablarles, invitarles ni darles nada para que se sientan olvidados"), "entero", minimo=1, maximo=60, defecto=5, grupo=tr("Tu gente")),
        c("olvido_resta", tr("Lealtad que pierde cada día alguien olvidado"), "entero", minimo=0, maximo=20, defecto=1, grupo=tr("Tu gente")),
        c("impago_resta", tr("Si un día no les pagas, uno se va, el menos leal, y los demás pierden esta lealtad"), "entero", minimo=0, maximo=100, defecto=15, grupo=tr("Tu gente")),
        c("traicion_lealtad", tr("Por debajo de esta lealtad, alguien puede traicionarte"), "entero", minimo=0, maximo=100, defecto=25, grupo=tr("Traiciones")),
        c("traicion_prob", tr("De cada cien días, cuántos traiciona alguien así"), "entero", tr("Te roba lo que guardas en casa y desaparece, se va con otra banda o se va de la lengua y la policía registra una casa tuya."), minimo=0, maximo=100, defecto=8, grupo=tr("Traiciones")),
        c("redada_lab_prob", tr("En un registro, de cada cien veces, cuántas cierran el laboratorio"), "entero", minimo=0, maximo=100, defecto=50, grupo=tr("Traiciones")),
        c("camello_min", tr("Unidades que vende al día un camello, como poco"), "entero", minimo=1, maximo=100, defecto=6, grupo=tr("Tareas")),
        c("camello_max", tr("Y como mucho"), "entero", tr("Con experiencia, vende algo más."), minimo=1, maximo=200, defecto=14, grupo=tr("Tareas")),
        c("camello_comision", tr("Lo que se queda un camello, por ciento"), "entero", minimo=0, maximo=100, defecto=30, grupo=tr("Tareas")),
        c("camello_detencion", tr("De cada cien días, cuántos detienen a un camello"), "entero", minimo=0, maximo=100, defecto=6, grupo=tr("Tareas")),
        c("camello_baja_dias", tr("Días que pasa fuera un camello detenido"), "entero", minimo=1, maximo=60, defecto=3, grupo=tr("Tareas")),
        c("camello_lealtad", tr("Lealtad que gana un camello por cada buen día"), "entero", minimo=0, maximo=20, defecto=1, grupo=tr("Tareas")),
        c("sisa_lealtad", tr("Por debajo de esta lealtad, un camello se queda algo más y, si le detienen, canta"), "entero", minimo=0, maximo=100, defecto=40, grupo=tr("Tareas")),
        c("sisa_pct", tr("Lo que se queda de más, por ciento"), "entero", minimo=0, maximo=100, defecto=30, grupo=tr("Tareas")),
        c("cocinero_min", tr("Unidades que cocina al día alguien en tu laboratorio, como poco"), "entero", tr("Gasta una tanda de material por día."), minimo=1, maximo=100, defecto=5, grupo=tr("Tareas")),
        c("cocinero_max", tr("Y como mucho"), "entero", minimo=1, maximo=200, defecto=10, grupo=tr("Tareas")),
        c("cocinero_incendio", tr("De cada cien tandas, cuántas acaban en incendio"), "entero", minimo=0, maximo=100, defecto=3, grupo=tr("Tareas")),
        c("robo_casa_prob", tr("De cada cien días, cuántos entran a robar en cada casa tuya con algo guardado"), "entero", tr("Una alarma lo reduce."), minimo=0, maximo=100, defecto=3, grupo=tr("Robos")),
        c("robo_casa_dinero_pct", tr("Del dinero del armario, cuánto se llevan, por ciento"), "entero", tr("Con caja fuerte, nada."), minimo=0, maximo=100, defecto=60, grupo=tr("Robos")),
        c("robo_casa_mercancia_pct", tr("De la mercancía guardada, cuánto se llevan, por ciento"), "entero", minimo=0, maximo=100, defecto=50, grupo=tr("Robos")),
        c("robo_casa_objetos", tr("Objetos del armario que se llevan, como mucho"), "entero", minimo=0, maximo=50, defecto=2, grupo=tr("Robos")),
        c("atraco_calle_prob", tr("De noche, a pie y con dinero, de cada cien minutos reales, cuántos intentan atracarte"), "entero", tr("Solo con los sucesos activados."), minimo=0, maximo=100, defecto=3, grupo=tr("Robos")),
        c("atraco_calle_pct", tr("Lo que pierdes de lo que llevas si le das la cartera, por ciento"), "entero", minimo=0, maximo=100, defecto=70, grupo=tr("Robos")),
        c("atraco_calle_minimo", tr("Euros encima a partir de los que te pueden atracar"), "entero", minimo=0, maximo=100000, defecto=150, grupo=tr("Robos")),
        c("deposito_libre", tr("Efectivo que admite el banco al día sin preguntar, si tienes dinero negro"), "entero", tr("Por encima, pide explicaciones, no lo admite y avisa a Hacienda."), minimo=0, maximo=1000000, defecto=3000, grupo=tr("Blanqueo")),
        c("cajero_ingreso_max", tr("Efectivo que se puede ingresar al día en los cajeros"), "entero", tr("Los cajeros admiten poco: para más, el banco. Con cero, en los cajeros solo se saca."), minimo=0, maximo=100000, defecto=500),
        c("tope_alto_pct", tr("Con el tope de ingresos alto, por cuánto se multiplican los topes, por ciento"), "entero", tr("Opciones, Tope diario de ingresos en el banco: el del cajero y el del banco con dinero negro. Con 300, el triple."), minimo=100, maximo=100000, defecto=300),
        c("tope_muy_alto_pct", tr("Con el tope de ingresos muy alto, por cuánto se multiplican, por ciento"), "entero", tr("Con 1000, diez veces. Con sin tope, no hay tope; un tope a cero sigue a cero."), minimo=100, maximo=100000, defecto=1000),
        c("casino_maximo", tr("Lo que se blanquea al día en fichas del casino"), "entero", minimo=0, maximo=1000000, defecto=5000, grupo=tr("Blanqueo")),
        c("casino_comision", tr("Lo que se pierde blanqueando en el casino, por ciento"), "entero", minimo=0, maximo=100, defecto=12, grupo=tr("Blanqueo")),
        c("gestor_minimo", tr("Lo mínimo que acepta el gestor, en euros"), "entero", minimo=1, maximo=1000000, defecto=5000, grupo=tr("Blanqueo")),
        c("gestor_comision", tr("Lo que se queda el gestor, por ciento"), "entero", minimo=0, maximo=100, defecto=25, grupo=tr("Blanqueo")),
        c("gestor_dias", tr("Días que tarda el gestor en ingresarlo"), "entero", minimo=1, maximo=60, defecto=3, grupo=tr("Blanqueo")),
        c("gestor_estafa", tr("De cada cien veces, cuántas desaparece el gestor con el dinero"), "entero", minimo=0, maximo=100, defecto=5, grupo=tr("Blanqueo")),
        c("tareas", tr("Tareas de tu gente"), "textos", tr("Una por línea: el identificador, un igual y cómo se dice. El juego entiende vender y cocinar."), grupo=tr("Frases")),
        c("lugares_gestor", tr("Tipos de lugar donde está el gestor"), "textos", tr("Un tipo de lugar por línea: casino, club..."), grupo=tr("Frases")),
        c("frases_ventas", tr("Ventas"), "textos", tr("Una por línea."), grupo=tr("Frases")),
        c("frases_sisa", tr("Sisa"), "textos", tr("Una por línea."), grupo=tr("Frases")),
        c("frases_camello_detenido", tr("Camello detenido"), "textos", tr("Una por línea."), grupo=tr("Frases")),
        c("frases_cocina", tr("Cocina"), "textos", tr("Una por línea."), grupo=tr("Frases")),
        c("frases_cocina_incendio", tr("Cocina incendio"), "textos", tr("Una por línea."), grupo=tr("Frases")),
        c("frases_cocina_sin_lab", tr("Cocina sin laboratorio"), "textos", tr("Cuando el laboratorio donde cocinaba ya no está. Una por línea."), grupo=tr("Frases")),
        c("frases_traicion_robo", tr("Traicion robo"), "textos", tr("Una por línea."), grupo=tr("Frases")),
        c("frases_traicion_rival", tr("Traicion rival"), "textos", tr("Una por línea."), grupo=tr("Frases")),
        c("frases_traicion_chivato", tr("Traicion chivato"), "textos", tr("Una por línea."), grupo=tr("Frases")),
        c("frases_robo_casa", tr("Robo casa"), "textos", tr("Una por línea."), grupo=tr("Frases")),
        c("frases_atraco_calle", tr("Atraco calle"), "textos", tr("Una por línea."), grupo=tr("Frases")),
        c("frases_banco_sospecha", tr("Banco sospecha"), "textos", tr("Una por línea."), grupo=tr("Frases")),
        c("frases_gestor", tr("Gestor"), "textos", tr("Una por línea."), grupo=tr("Frases")),
        c("frases_gestor_llega", tr("Gestor llega"), "textos", tr("Una por línea."), grupo=tr("Frases")),
        c("frases_gestor_estafa", tr("Gestor estafa"), "textos", tr("Una por línea."), grupo=tr("Frases"))]},
    "ajuste_necesidades": {"titulo": tr("Higiene, hambre y sed: consecuencias"), "resumen": lambda d: tr('Sucio desde {get}; hueles mal desde {get2}').format(get=(d.get('sucio_umbral', 70)), get2=(d.get('apesta_umbral', 90))), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero. Todo esto cuenta solo con la vida realista activada.")),
        c("sucio_umbral", tr("Suciedad desde la que te hace falta una ducha, de 0 a 100"), "entero", tr("Desde aquí, una cita acerca menos, en el trabajo rindes menos y vendes menos coches."), minimo=1, maximo=100, defecto=70),
        c("apesta_umbral", tr("Suciedad desde la que hueles mal"), "entero", tr("Desde aquí, la gente te coge menos confianza, no hay besos ni noches, y en los locales exigentes no entras."), minimo=1, maximo=100, defecto=90),
        c("cita_sucio_pct", tr("Sin ducharte, una cita acerca este por ciento de lo normal"), "entero", minimo=0, maximo=100, defecto=50),
        c("vendedor_sucio", tr("Sin ducharte, cuánto menos vendes en el concesionario, en puntos de cada cien"), "entero", minimo=0, maximo=100, defecto=15),
        c("turno_sucio", tr("Sin ducharte, cuánto baja la calidad de un turno de trabajo"), "entero", minimo=0, maximo=100, defecto=15),
        c("animo_cada", tr("Con mucha hambre, mucha sed u oliendo mal, cada cuántos minutos del juego baja el ánimo"), "entero", minimo=10, maximo=1440, defecto=120),
        c("animo_baja", tr("Y cuánto baja cada vez"), "entero", minimo=0, maximo=30, defecto=2),
        c("ducha_gimnasio_precio", tr("Ducha en los vestuarios del gimnasio sin haber entrenado, en euros"), "entero", tr("Después de entrenar, gratis."), minimo=0, maximo=100, defecto=3),
        c("mar_limpia", tr("Al meterte en el mar, la suciedad baja hasta esto"), "entero", minimo=0, maximo=100, defecto=40),
        c("aseo_minimo", tr("Lo de la droguería no baja la suciedad de esto: hace falta una ducha"), "entero", minimo=0, maximo=100, defecto=30),
        c("fuente_sed", tr("Sed que quita beber en una fuente"), "entero", minimo=0, maximo=100, defecto=60),
        c("ritmo_suave", tr("Con el ritmo suave, por cuánto se multiplica lo que suben el hambre, la sed y el sueño"), "decimal", tr("De 0 a 1: 0,6 es un sesenta por ciento."), minimo=0.05, maximo=1, defecto=0.6),
        c("ritmo_muy_suave", tr("Con el ritmo muy suave, por cuánto se multiplica"), "decimal", tr("De 0 a 1."), minimo=0.05, maximo=1, defecto=0.35),
        c("dia_referencia", tr("Minutos reales del día de referencia: con un día más corto, el cuerpo también va más despacio"), "entero", tr("Lo de serie, 48, es el día normal."), minimo=10, maximo=240, defecto=48),
        c("locales_exigentes", tr("Tipos de local donde no entras oliendo mal"), "textos", tr("Un tipo de lugar por línea: club, casino..."), grupo=tr("Frases")),
        c("frases_portero", tr("El portero no te deja pasar"), "textos", tr("Una por línea."), grupo=tr("Frases")),
        c("frases_cita_sucio", tr("En una cita, sin ducharte"), "textos", tr("Una por línea, con {n}."), grupo=tr("Frases")),
        c("frases_gesto_sucio", tr("Un beso o la noche, oliendo mal"), "textos", tr("Una por línea, con {n}."), grupo=tr("Frases")),
        c("frases_charla_sucio", tr("Hablando con la gente de la calle, oliendo mal"), "textos", tr("Una por línea."), grupo=tr("Frases")),
        c("frases_animo", tr("El cuerpo se queja"), "textos", tr("Una por línea."), grupo=tr("Frases"))]},
    "ajuste_bolsa": {"titulo": tr("La bolsa: dividendos, noticias y avisos"), "resumen": lambda d: tr('Dividendos cada {get} días; noticias, {get2} de cada cien días').format(get=(d.get('dividendo_dias', 7)), get2=(d.get('noticia_prob', 12))), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("dividendo_dias", tr("Cada cuántos días se reparten dividendos"), "entero", tr("Con cero, nunca. Lo que reparte cada empresa está en su ficha."), minimo=0, maximo=90, defecto=7),
        c("noticia_prob", tr("De cada cien días, cuántos tiene noticias cada empresa"), "entero", tr("Una noticia hace que la empresa dé un salto, arriba o abajo."), minimo=0, maximo=100, defecto=12),
        c("noticia_min", tr("Salto mínimo de una noticia, por ciento"), "entero", minimo=0, maximo=90, defecto=8),
        c("noticia_max", tr("Salto máximo de una noticia, por ciento"), "entero", minimo=0, maximo=90, defecto=25),
        c("vuelta_al_precio", tr("Cuánto tira cada día el precio hacia el de partida, por ciento"), "entero", tr("Para que ninguna empresa se dispare ni se hunda para siempre. Con cero, el precio va a su aire."), minimo=0, maximo=50, defecto=3),
        c("aviso_diario", tr("Avisar cada medianoche de cómo van tus acciones"), "entero", tr("Uno, sí; cero, no."), minimo=0, maximo=1, defecto=1),
        c("frases_informe", tr("El aviso de cada medianoche"), "textos", tr("Una por línea, con {valor}, {cambio} y {balance}."), grupo=tr("Frases")),
        c("frases_dividendo", tr("Cuando llegan dividendos"), "textos", tr("Una por línea, con {empresa}, {euros} y {n}."), grupo=tr("Frases"))]},
    "empresa_bolsa": {"titulo": tr("Empresa de la bolsa"), "resumen": lambda d: tr('{get}: {get2} euros').format(get=(d.get('nombre', '?')), get2=(d.get('base', '?'))), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("La historia mueve algunas: belmonte y minas. Una empresa nueva va a su aire.")),
        c("nombre", tr("Nombre"), req=True),
        c("base", tr("Precio de partida de la acción, en euros"), "decimal", tr("El precio vuelve poco a poco hacia este."), req=True, minimo=1, defecto=50),
        c("volatilidad", tr("Cuánto se mueve cada día, por ciento arriba o abajo"), "decimal", minimo=0, maximo=90, defecto=7),
        c("dividendo", tr("Dividendo, por ciento del precio cada periodo"), "decimal", tr("Con cero, no reparte."), minimo=0, maximo=50, defecto=0),
        c("desc", tr("Descripción"), "largo"),
        c("sube", tr("Noticias que la hacen subir"), "textos", tr("Una por línea.")),
        c("baja", tr("Noticias que la hacen bajar"), "textos", tr("Una por línea."))]},
    "ajuste_desguace": {"titulo": tr("Coches aparcados y desguaces"), "resumen": lambda d: tr('Hasta {get} vehículos al día por desguace; lo robado, al {get2} por ciento').format(get=(d.get('cupo_dia', 3)), get2=(d.get('robado_pct', 60))), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("plaza_vacia_prob", tr("De cada cien plazas de aparcamiento, cuántas amanecen vacías cada día"), "entero",
          tr("El modelo de cada plaza se sortea cada día entre los vehículos del barrio, así que la calle cambia de un día a otro."), minimo=0, maximo=90, defecto=12, grupo=tr("Coches aparcados")),
        c("caro_valor", tr("Desde qué valor un vehículo cuenta como caro, en euros"), "entero",
          tr("Es el valor del vehículo, el que usa el desguace, no su precio en el concesionario."), minimo=1, maximo=1000000, defecto=4000, grupo=tr("Coches aparcados")),
        c("caro_peso", tr("Cuánto salen los caros, por ciento de lo que sale uno normal"), "entero",
          tr("Con 20, un coche caro aparca cinco veces menos que uno normal del mismo barrio. Con 100, igual que los demás; con 0, nunca."), minimo=0, maximo=100, defecto=20, grupo=tr("Coches aparcados")),
        c("robado_pct", tr("Por un vehículo que no es tuyo, el desguace paga este por ciento"), "entero",
          tr("Uno tuyo, comprado o mejorado en un taller, se paga entero según su valor y su estado; uno robado, solo esta parte."), minimo=1, maximo=100, defecto=60, grupo=tr("Desguace")),
        c("saturacion_pct", tr("Cuánto baja el precio por cada vehículo igual vendido estos días, por ciento"), "entero",
          tr("Si estos días le han llegado al desguace otros del mismo modelo, paga menos por cada uno."), minimo=0, maximo=100, defecto=25, grupo=tr("Desguace")),
        c("saturacion_min", tr("Lo que paga como poco, aunque esté saturado, por ciento"), "entero", minimo=0, maximo=100, defecto=25, grupo=tr("Desguace")),
        c("saturacion_dias", tr("Días que cuenta el desguace para saber si está saturado"), "entero", minimo=1, maximo=60, defecto=7, grupo=tr("Desguace")),
        c("cupo_dia", tr("Vehículos que compra cada desguace al día"), "entero", tr("Pasado el cupo, hay que volver al día siguiente o ir a otro desguace."), minimo=1, maximo=100, defecto=3, grupo=tr("Desguace")),
        c("radio_aparcado", tr("Metros desde la puerta a los que vale un vehículo aparcado"), "entero", tr("Entrando a pie, se puede vender un vehículo tuyo, o el del que te has bajado, si está aparcado así de cerca. Si está más lejos, el juego dice cuánto falta."), minimo=1, maximo=200, defecto=25, grupo=tr("Desguace")),
        c("mejoras_pct", tr("De lo que costaron las mejoras, cuánto devuelve, por ciento"), "entero",
          tr("Se suma al valor del vehículo, según cómo esté. De uno robado, además, solo la parte de lo robado. Con 0, las mejoras no cuentan."), minimo=0, maximo=100, defecto=35, grupo=tr("Desguace")),
        c("chatarra", tr("Lo que paga como chatarra por los modelos sin valor"), "textos",
          tr("Uno por línea: modelo=euros, por ejemplo autobus=1800. Vale para los modelos que no tienen valor de mercado."), grupo=tr("Desguace")),
        c("chatarra_precio_pct", tr("Por los demás modelos sin valor, este por ciento de su precio"), "entero",
          tr("Un barco o una aeronave sin valor de mercado, pero con precio de venta, se paga como chatarra a esta parte de su precio."), minimo=0, maximo=100, defecto=20, grupo=tr("Desguace")),
        c("oficiales", tr("Modelos oficiales, que no compra nadie"), "textos", tr("Uno por línea, con el identificador del modelo: patrulla, ambulancia..."), grupo=tr("Desguace")),
        c("palmares_legal_pct", tr("Cuánto sube el precio cada carrera legal ganada, por ciento"), "entero",
          tr("Las carreras de siempre, las aéreas, las regatas y las de los mods que ha ganado el vehículo. Se suma al precio que pagaría sin ellas. Con 0, no cuentan."), minimo=0, maximo=100, defecto=4, grupo=tr("Palmarés de los vehículos")),
        c("palmares_ilegal_pct", tr("Cuánto sube el precio cada pique o carrera ilegal ganada, por ciento"), "entero",
          tr("En el desguace. Con 0, no cuentan."), minimo=0, maximo=100, defecto=3, grupo=tr("Palmarés de los vehículos")),
        c("palmares_receptador_pct", tr("Cuánto sube cada pique ante el receptador, por ciento"), "entero",
          tr("Cuando hoy el receptador del mercado negro busca ese modelo en ese desguace: a su gente le gustan los coches con fama en la calle, y los piques valen esto en vez de lo de arriba."), minimo=0, maximo=100, defecto=6, grupo=tr("Palmarés de los vehículos")),
        c("palmares_repetida_pct", tr("Lo que cuenta cada victoria repetida en la misma carrera, por ciento de la anterior"), "entero",
          tr("La primera vez cuenta entera; con 50, la segunda la mitad, la tercera un cuarto... Así repetir siempre la misma carrera rinde cada vez menos. Con 100, todas igual; con 0, solo la primera."), minimo=0, maximo=100, defecto=50, grupo=tr("Palmarés de los vehículos")),
        c("palmares_tope_pct", tr("Lo que puede subir el precio como mucho por el palmarés, por ciento"), "entero", minimo=0, maximo=500, defecto=30, grupo=tr("Palmarés de los vehículos")),
        c("palmares_tope_euros", tr("Lo que puede subir el precio como mucho por el palmarés, en euros"), "entero",
          tr("Para que un coche caro con muchas victorias no sea una mina."), minimo=0, maximo=1000000, defecto=4000, grupo=tr("Palmarés de los vehículos")),
        c("palmares_policia_pct", tr("Cuánto más aparece la policía en una carrera ilegal por cada pique de un coche robado, por ciento"), "entero",
          tr("Con la opción de los piques que hacen reconocible tu coche robado."), minimo=0, maximo=100, defecto=5, grupo=tr("Palmarés de los vehículos")),
        c("palmares_policia_tope", tr("Lo que más puede subir así, por ciento"), "entero", minimo=1, maximo=500, defecto=50, grupo=tr("Palmarés de los vehículos")),
        c("palmares_reconocer_pct", tr("Probabilidad de que una patrulla cerca reconozca el coche robado, por ciento por cada pique"), "entero",
          tr("Se mira cada tantos segundos, con una patrulla o un agente cerca, y una sola vez al día por coche."), minimo=0, maximo=100, defecto=3, grupo=tr("Palmarés de los vehículos")),
        c("palmares_reconocer_tope", tr("Esa probabilidad como mucho, por ciento"), "entero", minimo=1, maximo=100, defecto=25, grupo=tr("Palmarés de los vehículos")),
        c("palmares_reconocer_radio", tr("Metros a los que una patrulla puede reconocerlo"), "entero", minimo=1, maximo=500, defecto=70, grupo=tr("Palmarés de los vehículos")),
        c("palmares_reconocer_cada", tr("Cada cuántos segundos se mira"), "entero", minimo=1, maximo=600, defecto=20, grupo=tr("Palmarés de los vehículos")),
        c("palmares_reconocer_busqueda", tr("Nivel de búsqueda al reconocerlo"), "entero", tr("Con 0, solo te lo dicen."), minimo=0, maximo=5, defecto=2, grupo=tr("Palmarés de los vehículos")),
        c("frases_lleno", tr("Lo que dice el desguace con el cupo del día lleno"), "textos", tr("Una por línea."), grupo=tr("Frases")),
        c("frases_saturado", tr("Lo que dice cuando ya le han traído otros iguales"), "textos", tr("Una por línea, con {modelo} y {n}, que dice cuántos van."), grupo=tr("Frases")),
        c("frases_oficial", tr("Lo que dice ante un vehículo oficial"), "textos", tr("Una por línea; puede llevar {modelo}."), grupo=tr("Frases")),
        c("frases_alquilado", tr("Lo que dice ante un vehículo alquilado"), "textos", tr("Una por línea; puede llevar {modelo}."), grupo=tr("Frases")),
        c("frases_palmares", tr("Lo que dice al tasar un vehículo con carreras y piques ganados"), "textos", tr("Una por línea, con {carreras} y {piques}."), grupo=tr("Palmarés de los vehículos")),
        c("frases_palmares_carreras", tr("Lo que dice al tasar uno con solo carreras legales"), "textos", tr("Una por línea, con {carreras}."), grupo=tr("Palmarés de los vehículos")),
        c("frases_palmares_piques", tr("Lo que dice al tasar uno con solo piques"), "textos", tr("Una por línea, con {piques}."), grupo=tr("Palmarés de los vehículos")),
        c("frases_palmares_receptador", tr("Lo que dice cuando lo compra el receptador y tiene piques"), "textos", tr("Una por línea, con {piques} y {carreras}."), grupo=tr("Palmarés de los vehículos")),
        c("frases_palmares_suma_carrera", tr("Lo que se dice al ganar una carrera"), "textos", tr("Una por línea, con {vehiculo} y {carreras}, las que lleva."), grupo=tr("Palmarés de los vehículos")),
        c("frases_palmares_suma_pique", tr("Lo que se dice al ganar un pique"), "textos", tr("Una por línea, con {vehiculo} y {piques}, los que lleva."), grupo=tr("Palmarés de los vehículos")),
        c("frases_palmares_policia", tr("Lo que se dice cuando una patrulla reconoce el coche robado"), "textos", tr("Una por línea; puede llevar {vehiculo}."), grupo=tr("Palmarés de los vehículos"))]},
    "ajuste_policia": {"titulo": tr("El oficio de policía"), "resumen": lambda d: tr('Ascenso cada {get} avisos; tope de {get2} apercibimientos').format(get=(d.get('ascenso_cada', 6)), get2=(d.get('apercibimientos', 3))), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("ciudadania_minima", tr("Prestigio entre los vecinos para ingresar, de 0 a 100"), "entero", minimo=0, maximo=100, defecto=30),
        c("curso_horas", tr("Horas del curso de ingreso"), "entero", tr("Lo que cuesta está en las tarifas."), minimo=1, maximo=72, defecto=8),
        c("rangos", tr("Rangos, del primero al último"), "textos", tr("Uno por línea. Lo que cambie con el protagonista, entre corchetes: inspector[|a].")),
        c("ascenso_cada", tr("Avisos resueltos para cada ascenso"), "entero", minimo=1, maximo=200, defecto=6),
        c("rango_extra", tr("Tanto por ciento más que se cobra por cada rango"), "entero", minimo=0, maximo=200, defecto=15),
        c("apercibimientos", tr("Tope de apercibimientos"), "entero",
          tr("Al llegar a él, según la opción «Al llegar al tope de apercibimientos», te quitan la placa o te suspenden de empleo y sueldo."), minimo=1, maximo=20, defecto=3),
        c("expulsion_dias", tr("Días sin poder volver a ingresar"), "entero", minimo=1, maximo=365, defecto=7),
        c("curso_reciclaje_horas", tr("Horas del curso de reciclaje para volver de una suspensión"), "decimal",
          tr("Con la opción «Al llegar al tope de apercibimientos: suspensión y curso». Se hace en cualquier comisaría."), minimo=0.5, maximo=72, defecto=4, grupo=tr("Apercibimientos")),
        c("caduca_servicios_lento", tr("Avisos bien resueltos para borrar un apercibimiento, caducidad lenta"), "entero", minimo=1, maximo=200, defecto=10, grupo=tr("Apercibimientos")),
        c("caduca_servicios_normal", tr("Avisos bien resueltos para borrar un apercibimiento, caducidad normal"), "entero", tr("La de serie."), minimo=1, maximo=200, defecto=5, grupo=tr("Apercibimientos")),
        c("caduca_servicios_rapido", tr("Avisos bien resueltos para borrar un apercibimiento, caducidad rápida"), "entero", minimo=1, maximo=200, defecto=3, grupo=tr("Apercibimientos")),
        c("caduca_dias_lento", tr("Días sin faltas para borrar un apercibimiento, caducidad lenta"), "entero", minimo=1, maximo=365, defecto=14, grupo=tr("Apercibimientos")),
        c("caduca_dias_normal", tr("Días sin faltas para borrar un apercibimiento, caducidad normal"), "entero", tr("La de serie."), minimo=1, maximo=365, defecto=7, grupo=tr("Apercibimientos")),
        c("caduca_dias_rapido", tr("Días sin faltas para borrar un apercibimiento, caducidad rápida"), "entero", minimo=1, maximo=365, defecto=3, grupo=tr("Apercibimientos")),
        c("expulsion_puntos", tr("Gravedad que te quita la placa sin más, con el rigor normal"), "entero", tr("Los puntos del delito, sin contar el modo de policía más dura: matar a alguien de la calle son 4 y agredir a un agente, 6. Con el rigor estricto basta con 2; con el tolerante, nunca."), minimo=1, maximo=20, defecto=4, grupo=tr("Apercibimientos")),
        c("falta_cada", tr("Segundos en los que un mismo lance cuenta como una sola falta"), "entero", tr("Salvo con el rigor estricto."), minimo=0, maximo=600, defecto=30, grupo=tr("Apercibimientos")),
        c("peligro_metros", tr("Metros a los que alguien que te ataca justifica la fuerza"), "entero", tr("De servicio, defenderte de quien te ataca a esta distancia, aunque no sea del aviso, no es falta."), minimo=5, maximo=300, defecto=60, grupo=tr("Apercibimientos")),
        c("frases_exceso_rendido", tr("Exceso: abatir a quien se había rendido"), "textos", tr("Una por línea. Se dice detrás de la frase de asuntos internos al cerrar el aviso."), grupo=tr("Apercibimientos")),
        c("frases_exceso_golpes", tr("Exceso: parar a golpes a quien no huía"), "textos", tr("Una por línea."), grupo=tr("Apercibimientos")),
        c("frases_exceso_detener", tr("Exceso: detener al conductor que paró"), "textos", tr("Una por línea."), grupo=tr("Apercibimientos")),
        c("frases_exceso_destrozado", tr("Exceso: destrozar el coche de quien no huía"), "textos", tr("Una por línea."), grupo=tr("Apercibimientos")),
        c("frases_exceso_perdonado", tr("Con el rigor tolerante, el exceso que no se apunta"), "textos", tr("Una por línea. Se dice detrás del motivo."), grupo=tr("Apercibimientos")),
        c("frases_suspension", tr("Te suspenden de empleo y sueldo"), "textos", tr("Una por línea, con {motivo}, {dias} y {dia}, el día en que vuelves."), grupo=tr("Apercibimientos")),
        c("frases_curso_pendiente", tr("Además, el curso de reciclaje"), "textos", tr("Una por línea. Se dice detrás de la suspensión cuando lleva curso."), grupo=tr("Apercibimientos")),
        c("frases_suspendido", tr("Intentas entrar de servicio estando suspendido"), "textos", tr("Una por línea, con {dia}."), grupo=tr("Apercibimientos")),
        c("frases_falta_curso", tr("Intentas entrar de servicio sin el curso de reciclaje"), "textos", tr("Una por línea."), grupo=tr("Apercibimientos")),
        c("frases_curso_hecho", tr("Terminas el curso de reciclaje"), "textos", tr("Una por línea, con {horas}."), grupo=tr("Apercibimientos")),
        c("frases_caduca", tr("Se borra un apercibimiento"), "textos", tr("Una por línea, con {n}, los que quedan."), grupo=tr("Apercibimientos")),
        c("frases_expulsion_vuelta", tr("Al quitarte la placa, cuándo puedes volver"), "textos", tr("Una por línea, con {dia}, el día en que puedes volver a presentarte, y {hoy}."), grupo=tr("Apercibimientos")),
        c("frases_buscado_servicio", tr("De servicio, te busca la policía: se acaba el turno"), "textos", tr("Una por línea, con {motivo}. Cuenta como un apercibimiento."), grupo=tr("Apercibimientos")),
        c("frases_volver_sin_busqueda", tr("Después, cuándo puedes volver al servicio"), "textos", tr("Una por línea. Se dice si con ese apercibimiento no llegas al tope."), grupo=tr("Apercibimientos")),
        c("huida_perder_metros", tr("Metros a los que se pierde a quien huye a pie"), "entero",
          tr("Mientras huye, el GPS le sigue y el pitido del rastro sale de él hasta esta distancia; más lejos, se escapa."), minimo=30, maximo=600, defecto=160, grupo=tr("Avisos")),
        c("alcance_metros", tr("Metros a los que se alcanza a quien huye a pie"), "decimal",
          tr("Así de cerca, Intro le reduce y le detiene."), minimo=1, maximo=10, defecto=3, grupo=tr("Avisos")),
        c("frases_alcanzado", tr("Alcanzas a quien huye a pie"), "textos", tr("Una por línea."), grupo=tr("Frases con sospechosos")),
        c("frases_reducido", tr("Le reduces con Intro"), "textos", tr("Una por línea, con {nombre}."), grupo=tr("Frases con sospechosos")),
        c("bono_rapidez", tr("Paga de más por llegar deprisa"), "entero", minimo=0, defecto=40),
        c("espera_min", tr("Segundos entre dos avisos, como poco"), "entero", minimo=1, maximo=600, defecto=12, grupo=tr("Avisos")),
        c("espera_max", tr("Y como mucho"), "entero", minimo=1, maximo=900, defecto=35, grupo=tr("Avisos")),
        c("llegada_base", tr("Segundos para llegar a un aviso"), "entero", minimo=10, maximo=900, defecto=70, grupo=tr("Avisos")),
        c("llegada_por_metro", tr("Y segundos de más por cada metro de distancia"), "decimal", minimo=0, maximo=5, defecto=0.25, grupo=tr("Avisos")),
        c("radio_fuerza", tr("Metros alrededor de un sospechoso en los que usar la fuerza no es delito"), "entero", minimo=10, maximo=500, defecto=120, grupo=tr("Avisos")),
        c("radio_fuerza_vehiculo", tr("Y alrededor de un vehículo que huye, mientras lo persigues"), "entero", tr("En una persecución el sospechoso se aleja deprisa: disparar al vehículo o embestirlo no es delito hasta esta distancia."), minimo=10, maximo=1000, defecto=300, grupo=tr("Avisos")),
        c("abandono_metros", tr("Metros a los que alejarse de un aviso ya empezado lo da por perdido"), "entero", minimo=50, maximo=1000, defecto=170, grupo=tr("Avisos")),
        c("rendicion_salud", tr("Tanto por ciento de salud con el que un sospechoso se rinde"), "entero", tr("Vale también para los objetivos de los contratos a los que solo hay que asustar."), minimo=1, maximo=95, defecto=45, grupo=tr("Avisos")),
        c("alto_prob", tr("De cada cien veces que das el alto, cuántas obedecen"), "entero", minimo=0, maximo=100, defecto=45, grupo=tr("Avisos")),
        c("alto_arma", tr("Y cuántas más si empuñas un arma de fuego"), "entero", minimo=0, maximo=100, defecto=20, grupo=tr("Avisos")),
        c("pelea_alto_prob", tr("De cada cien peleas, cuántas se acaban con dar el alto"), "entero", minimo=0, maximo=100, defecto=60, grupo=tr("Avisos")), c("pelea_queda_entrega", tr("Si a uno de la pelea se lo llevan, de cada cien veces, cuántas se entrega el otro"), "entero", minimo=0, maximo=100, defecto=45, grupo=tr("Avisos")),
        c("pelea_queda_huye", tr("Y cuántas echa a correr (el resto, te planta cara)"), "entero", minimo=0, maximo=100, defecto=35, grupo=tr("Avisos")),
        c("temerario_obedece", tr("De cada cien conductores temerarios, cuántos paran con la sirena"), "entero", minimo=0, maximo=100, defecto=70, grupo=tr("Tráfico")),
        c("temerario_segundos", tr("Segundos detrás de él con la sirena para que pare"), "entero", minimo=1, maximo=60, defecto=3, grupo=tr("Tráfico")),
        c("persecucion_salud", tr("Tanto por ciento de estado del vehículo con el que se rinde"), "entero", minimo=1, maximo=95, defecto=55, grupo=tr("Tráfico")),
        c("multa_importe", tr("Importe de la multa"), "entero", minimo=0, defecto=120, grupo=tr("Tráfico")),
        c("multa_comision", tr("Tanto por ciento de la multa que se lleva el agente"), "entero", minimo=0, maximo=100, defecto=25, grupo=tr("Tráfico")),
        c("frases_para", tr("El conductor para"), "textos", tr("Una por línea."), grupo=tr("Tráfico")),
        c("frases_no_para", tr("El conductor no para"), "textos", tr("Una por línea."), grupo=tr("Tráfico")),
        c("frases_vehiculo_rinde", tr("El vehículo ya no puede más"), "textos", tr("Una por línea."), grupo=tr("Tráfico")),
        c("frases_conductor_corre", tr("El conductor sale corriendo"), "textos", tr("Una por línea, con {direccion}, hacia dónde huye: norte, sureste..."), grupo=tr("Tráfico")),
        c("frases_multa", tr("Pones la multa"), "textos", tr("Una por línea, con {euros}."), grupo=tr("Tráfico")),
        c("frases_aviso", tr("Lo dejas en un aviso"), "textos", tr("Una por línea."), grupo=tr("Tráfico")),
        c("temerario_metros", tr("Metros detrás de él a los que cuenta que le sigues con la sirena"), "entero", minimo=5, maximo=200, defecto=35, grupo=tr("Tráfico")),
        c("alto_pie_metros", tr("Metros a los que, a pie, la H le da el alto a su coche"), "entero", tr("Solo si va despacio o está parado."), minimo=3, maximo=100, defecto=18, grupo=tr("Tráfico")),
        c("alto_pie_vel", tr("Velocidad, en metros por segundo, por debajo de la cual te oye a pie"), "entero", minimo=0, maximo=40, defecto=6, grupo=tr("Tráfico")),
        c("guia_segundos", tr("Segundos entre dos avisos de distancia mientras le sigues"), "entero", tr("Con la guía de Opciones puesta."), minimo=2, maximo=120, defecto=8, grupo=tr("Tráfico")),
        c("frases_detras", tr("Ya le llevas detrás con la sirena"), "textos", tr("Una por línea, con {segundos}."), grupo=tr("Tráfico")),
        c("frases_retrovisor", tr("Se está dando cuenta"), "textos", tr("Una por línea."), grupo=tr("Tráfico")),
        c("frases_se_aleja", tr("Se te aleja"), "textos", tr("Una por línea, con {metros} y {radio}."), grupo=tr("Tráfico")),
        c("frases_alto_pie_para", tr("Para al darle el alto a pie"), "textos", tr("Una por línea."), grupo=tr("Tráfico")),
        c("frases_demasiado_deprisa", tr("A pie, va demasiado deprisa para oírte"), "textos", tr("Una por línea."), grupo=tr("Tráfico")),
        c("frases_no_dispares", tr("Le has dado sin que huyera"), "textos", tr("Una por línea."), grupo=tr("Tráfico")),
        c("frases_ya_parado", tr("Recordatorio: ha parado y te espera"), "textos", tr("Una por línea, con {situar}."), grupo=tr("Tráfico")),
        c("frases_a_su_lado", tr("Ya estás a su lado"), "textos", tr("Una por línea."), grupo=tr("Tráfico")),
        c("frases_ingreso", tr("Al ingresar"), "textos", tr("Una por línea."), grupo=tr("Frases del turno")),
        c("frases_turno", tr("Al empezar el turno"), "textos", tr("Una por línea. {nombre} es el nombre del protagonista."), grupo=tr("Frases del turno")),
        c("frases_fin", tr("Al terminar el turno"), "textos", tr("Una por línea."), grupo=tr("Frases del turno")),
        c("frases_tarde", tr("Llegas tarde a un aviso"), "textos", tr("Una por línea."), grupo=tr("Frases del turno")),
        c("frases_abandono", tr("Te marchas de un aviso ya empezado"), "textos", tr("Una por línea."), grupo=tr("Frases del turno")),
        c("frases_ascenso", tr("Ascenso"), "textos", tr("Una por línea, con {rango} y {extra}."), grupo=tr("Frases del turno")),
        c("frases_apercibimiento", tr("Apercibimiento"), "textos", tr("Una por línea, con {motivo}, {n} y {tope}."), grupo=tr("Frases del turno")),
        c("frases_expulsion", tr("Te quitan la placa"), "textos", tr("Una por línea, con {motivo}."), grupo=tr("Frases del turno")),
        c("frases_excesivo", tr("Uso excesivo de la fuerza"), "textos", tr("Una por línea."), grupo=tr("Frases del turno")),
        c("frases_alto", tr("Das el alto"), "textos", tr("Una por línea."), grupo=tr("Frases con sospechosos")),
        c("frases_se_rinde", tr("Se rinde"), "textos", tr("Una por línea, con {nombre}."), grupo=tr("Frases con sospechosos")),
        c("frases_no_obedece", tr("No obedece"), "textos", tr("Una por línea, con {nombre}."), grupo=tr("Frases con sospechosos")),
        c("frases_detenido", tr("Le detienes"), "textos", tr("Una por línea."), grupo=tr("Frases con sospechosos")),
        c("frases_abatido", tr("Ha caído"), "textos", tr("Una por línea."), grupo=tr("Frases con sospechosos")),
        c("frases_escapa", tr("Se escapa"), "textos", tr("Una por línea."), grupo=tr("Frases con sospechosos")),
        c("frases_pelea_calma", tr("La pelea se acaba por las buenas"), "textos", tr("Una por línea."), grupo=tr("Frases con sospechosos")),
        c("frases_pelea_bronca", tr("Uno se revuelve contra ti"), "textos", tr("Una por línea."), grupo=tr("Frases con sospechosos")), c("frases_pelea_calma_uno", tr("La pelea se acaba por las buenas, cuando queda uno"), "textos", tr("Una por línea."), grupo=tr("Frases con sospechosos")),
        c("frases_pelea_bronca_uno", tr("El que queda se revuelve contra ti"), "textos", tr("Una por línea."), grupo=tr("Frases con sospechosos")), c("frases_pelea_separados", tr("Se llevan a uno y se acaba la pelea"), "textos", tr("Una por línea."), grupo=tr("Frases con sospechosos")),
        c("refuerzos_max", tr("Veces que se pueden pedir refuerzos en un aviso"), "entero", tr("Con la opción «De servicio, pedir refuerzos por la emisora»."), minimo=1, maximo=10, defecto=2, grupo=tr("Refuerzos")), c("choque_leve_vel", tr("De servicio, a cuánto tiene que ir el golpe contra otra patrulla para que cuente como falta"), "real", tr("En metros por segundo: 8 son unos 29 kilómetros por hora. En una persecución, acudiendo con la sirena o llevando detenidos no cuenta nunca."), minimo=0, maximo=100, defecto=8, grupo=tr("Avisos")),
        c("choque_aviso_cada", tr("Segundos entre una frase y otra de esos golpes que no cuentan"), "entero", minimo=0, maximo=3600, defecto=30, grupo=tr("Avisos")),
        c("refuerzos_llegada", tr("Segundos que tardan en llegar los refuerzos"), "entero", minimo=1, maximo=120, defecto=10, grupo=tr("Refuerzos")),
        c("refuerzos_agentes", tr("Agentes que se bajan de cada patrulla de refuerzo"), "entero", minimo=1, maximo=6, defecto=2, grupo=tr("Refuerzos")),
        c("refuerzos_vel", tr("Velocidad de los agentes de refuerzo, en metros por segundo"), "decimal", tr("Quien huye corre a unos 4,6."), minimo=1, maximo=15, defecto=6.2, grupo=tr("Refuerzos")),
        c("refuerzos_alcance", tr("Metros a los que un agente de refuerzo alcanza y esposa a un sospechoso"), "decimal", minimo=0.5, maximo=10, defecto=1.8, grupo=tr("Refuerzos")),
        c("refuerzos_descuento", tr("Tanto por ciento menos de paga del aviso por cada petición"), "entero", minimo=0, maximo=100, defecto=10, grupo=tr("Refuerzos")),
        c("refuerzos_perder_mult", tr("Con refuerzos, cuántas veces más lejos se pierde a quien huye"), "decimal", minimo=1, maximo=10, defecto=2.5, grupo=tr("Refuerzos")),
        c("frases_refuerzos_pedidos", tr("La central manda refuerzos"), "textos", tr("Una por línea, con {segundos}."), grupo=tr("Refuerzos")),
        c("frases_refuerzos_no", tr("Ya no quedan refuerzos para el aviso"), "textos", tr("Una por línea, con {n}, las veces que se pueden pedir."), grupo=tr("Refuerzos")),
        c("frases_refuerzos_llegan", tr("Llegan los refuerzos"), "textos", tr("Una por línea, con {n}, los agentes, y {situar}, dónde están."), grupo=tr("Refuerzos")),
        c("frases_refuerzos_detienen", tr("Un agente de refuerzo detiene a un sospechoso"), "textos", tr("Una por línea, con {agente} y {nombre}."), grupo=tr("Refuerzos")), c("frases_choque_leve", tr("Un roce con otra patrulla que no cuenta"), "textos", tr("Una por línea."), grupo=tr("Frases con sospechosos")), c("frases_choque_urgente", tr("Un golpe con otra patrulla en plena urgencia"), "textos", tr("Una por línea."), grupo=tr("Frases con sospechosos")),
        c("aturdido_rinde", tr("De cada cien sospechosos rociados o aturdidos, cuántos se rinden"), "entero", tr("De servicio, con el espray o la pistola aturdidora."), minimo=0, maximo=100, defecto=90, grupo=tr("Avisos")),
        c("frases_aturdido_rinde", tr("Un sospechoso aturdido se rinde"), "textos", tr("Una por línea, con {nombre}."), grupo=tr("Frases con sospechosos")),
        c("traslado_plazas", tr("Detenidos que caben en el asiento de atrás"), "entero", tr("Con la opción «De agente, los detenidos: los llevas tú»."), minimo=1, maximo=8, defecto=3, grupo=tr("Traslado de los detenidos")),
        c("traslado_plazo", tr("Segundos para entregar a un detenido en comisaría"), "entero", minimo=30, maximo=3600, defecto=300, grupo=tr("Traslado de los detenidos")),
        c("traslado_extra", tr("Euros de más por cada detenido entregado"), "entero", tr("Con el extra de tu rango."), minimo=0, defecto=50, grupo=tr("Traslado de los detenidos")),
        c("entrega_metros", tr("Metros de la comisaría a los que se entrega al parar"), "entero", minimo=5, maximo=200, defecto=30, grupo=tr("Traslado de los detenidos")),
        c("custodia_metros", tr("Metros del coche patrulla a los que Intro mete detrás al detenido"), "entero", minimo=2, maximo=40, defecto=8, grupo=tr("Traslado de los detenidos")),
        c("frases_esposado_tuyo", tr("Le esposas y se queda a tu lado"), "textos", tr("Una por línea."), grupo=tr("Traslado de los detenidos")),
        c("frases_subir_detenido", tr("Le metes en el asiento de atrás"), "textos", tr("Una por línea, con {nombre}, {n} y {plazas}."), grupo=tr("Traslado de los detenidos")),
        c("frases_lleno", tr("Atrás no cabe nadie más"), "textos", tr("Una por línea, con {plazas}."), grupo=tr("Traslado de los detenidos")),
        c("frases_traslado_gps", tr("La central te manda a la comisaría"), "textos", tr("Una por línea, con {lugar}."), grupo=tr("Traslado de los detenidos")),
        c("frases_entrega", tr("Entregas a los detenidos"), "textos", tr("Una por línea, con {lugar} y {nombres}."), grupo=tr("Traslado de los detenidos")),
        c("frases_traslado_tarde", tr("Tardas demasiado con él en el coche"), "textos", tr("Una por línea, con {nombre}."), grupo=tr("Traslado de los detenidos")),
        c("frases_custodia_escapa", tr("Se te escapa esposado"), "textos", tr("Una por línea, con {nombre}."), grupo=tr("Traslado de los detenidos")),
        c("frases_patrulla_perdida", tr("Te destrozan la patrulla con él dentro"), "textos", tr("Una por línea, con {nombre}."), grupo=tr("Traslado de los detenidos")),
        c("frases_fin_custodia", tr("Al acabar el turno, una unidad recoge a los que llevabas"), "textos", tr("Una por línea."), grupo=tr("Traslado de los detenidos")),
        c("uniforme_paga", tr("Tanto por ciento más por aviso yendo de uniforme"), "entero", tr("Con la opción «De agente, tu taquilla»."), minimo=0, maximo=100, defecto=5, grupo=tr("La taquilla")),
        c("uniforme_alto", tr("Y cuántas veces más de cada cien obedecen al alto"), "entero", minimo=0, maximo=100, defecto=10, grupo=tr("La taquilla")),
        c("frases_taquilla_uniforme", tr("Te pones el uniforme"), "textos", tr("Una por línea."), grupo=tr("La taquilla")),
        c("frases_taquilla_quitar", tr("Te quitas el uniforme"), "textos", tr("Una por línea."), grupo=tr("La taquilla")),
        c("frases_taquilla_dotacion", tr("Recoges la dotación del turno"), "textos", tr("Una por línea, con {lista}."), grupo=tr("La taquilla")),
        c("frases_dotacion_devuelta", tr("Devuelves la dotación al acabar el turno"), "textos", tr("Una por línea, con {lista}."), grupo=tr("La taquilla"))]},
    "aviso_policia": {"titulo": tr("Aviso de la emisora de la policía"), "resumen": lambda d: tr('{get} ({get2}): {get3} euros').format(get=(d.get('nombre', '?')), get2=(d.get('tipo', '?')), get3=(d.get('paga', '?'))), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Si coincide con uno del juego, lo cambia; si es nuevo, la emisora puede pasarlo.")),
        c("nombre", tr("Nombre"), req=True),
        c("tipo", tr("Qué clase de aviso es"), "opcion", tr("El juego sabe llevar estos cuatro. Al cambiarlo aparecen sus campos."), req=True, recarga=True, defecto="robo",
          ops=[("robo", tr("Robo en un local: uno o dos sospechosos a pie")), ("pelea", tr("Pelea en la calle: dos que se pegan")), ("temerario", tr("Conductor temerario: hay que darle el alto con la sirena")),
               ("persecucion", tr("Persecución: un vehículo que no para"))]),
        c("peso", tr("Cuánto abunda"), "decimal", minimo=0.01, maximo=100, defecto=3),
        c("paga", tr("Paga por resolverlo"), "entero", req=True, minimo=0, defecto=150),
        c("sospechoso", tr("Tipo de enemigo de los sospechosos"), "ref", ref="tipo_enemigo", si=lambda d: d.get("tipo") != "temerario"),
        c("n_min", tr("Sospechosos, como poco"), "entero", minimo=1, maximo=6, defecto=1, si=lambda d: d.get("tipo") == "robo"),
        c("n_max", tr("Y como mucho"), "entero", minimo=1, maximo=6, defecto=2, si=lambda d: d.get("tipo") == "robo"),
        c("modelos", tr("Vehículos que puede llevar"), "refs", ref="modelo", si=lambda d: d.get("tipo") in ("temerario", "persecucion")),
        c("frases", tr("Lo que dice la emisora"), "textos", tr("Una por línea; dice una al azar. {lugar} es el sitio y {modelo}, el vehículo."))]},
    "suceso": {"titulo": tr("Suceso callejero"), "resumen": lambda d: f"{d.get('nombre', '?')} ({d.get('clase', '?')})", "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Si coincide con uno del juego (maletin, atraco o banda), lo sustituye.")),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Como sale en Opciones, Qué sucesos callejeros salen.")),
        c("clase", tr("Qué clase de suceso es"), "opcion", tr("El juego sabe llevar estas tres. Al cambiarla aparecen sus campos."), req=True, recarga=True, defecto="objeto",
          ops=[("objeto", tr("Algo perdido que se busca con el radar")), ("atraco", tr("Un atraco: una víctima y quien la atraca")), ("banda", tr("Un grupo que amenaza la calle"))]),
        c("violento", tr("Tiene enemigos"), "si_no", tr("Lo dice Opciones al jugador, para que elija. Ponlo en sí en los atracos y los grupos.")),
        c("peso", tr("Cuánto abunda"), "decimal", tr("Frente a los demás: el maletín del juego tiene 2, y el atraco y los pandilleros, 1."), minimo=0.01, maximo=100, defecto=1),
        c("duracion", tr("Segundos para resolverlo"), "entero", minimo=20, maximo=900, defecto=120),
        c("premio", tr("Premio, de cuánto a cuánto"), "par", tr("En euros. En los que tienen enemigos, por cada uno."), etiquetas=(tr("Premio mínimo"), tr("Premio máximo"))),
        c("aviso", tr("Lo que dice al empezar"), "largo", tr("Escribe {situar} donde vaya el sitio, que empieza por la palabra de abajo. Por ejemplo: Suceso: alguien ha perdido un maletín por aquí cerca. {situar}."), req=True),
        c("situar", tr("Palabra con la que empieza el sitio"), defecto=tr("Está"), ayuda=tr("Está, Ocurre, Están...")),
        c("objeto", tr("Nombre de lo perdido"), ayuda=tr("Lo que dice el radar."), si=_es_clase("objeto")),
        c("victima", tr("Nombre de la víctima"), si=_es_clase("atraco")),
        c("enemigo", tr("Tipo de enemigo"), "ref", ref="tipo_enemigo", si=_es_clase("atraco", "banda")),
        c("nombre_enemigo", tr("Nombre de cada enemigo"), si=_es_clase("atraco", "banda")),
        c("cuantos", tr("Cuántos enemigos, de cuántos a cuántos"), "par", tr("De 1 a 6."), etiquetas=(tr("Enemigos, como poco"), tr("Enemigos, como mucho")), si=_es_clase("atraco", "banda")),
        c("armas", tr("Armas que pueden llevar"), "refs", ref="arma", si=_es_clase("atraco", "banda")),
        c("salud", tr("Salud de cada enemigo"), "entero", minimo=10, maximo=500, defecto=55, si=_es_clase("atraco", "banda")),
        c("gracias", tr("Lo que dice si lo resuelves"), "largo", si=_es_clase("atraco", "banda")),
        c("pierdes", tr("Lo que dice si se acaba el tiempo"), "largo"),
        c("mapas", tr("Solo en estas localidades"), "refs", tr("Para un suceso propio de tu pueblo. Sin marcar ninguna, sale en todas las que lo admitan."), ref="mapa"),
        c("sonido", tr("Sonido al empezar"), "ref", tr("Sin valor, el aviso de suceso de siempre."), ref="sonido")]},
    "capitulo": {"titulo": tr("Capítulo"), "resumen": lambda d: f"{d.get('clave', '?')}: {d.get('valor', '?')}", "campos": [
        c("clave", tr("Número"), req=True), c("valor", tr("Título"), req=True)]},
}

# Secciones de la ventana principal: (clave en el archivo del mod, título, esquema, clave en los datos base)
SECCIONES = [
    ("lugares", tr("Lugares"), "lugar"), ("misiones", tr("Misiones"), "mision"), ("armas", tr("Armas"), "arma"),
    ("vehiculos", tr("Vehículos y barcos"), "vehiculo"), ("carreras", tr("Carreras"), "carrera"), ("mapas", tr("Localidades y mapas"), "mapa"),
    ("comidas", tr("Comidas"), "comida"), ("objetos", tr("Objetos de tienda"), "objeto"), ("peces", tr("Peces"), "pez"), ("sucesos", tr("Sucesos callejeros"), "suceso"),
    ("capitulos", tr("Capítulos"), "capitulo"), ("personajes", tr("Personajes para elegir"), "personaje"),
    ("prendas", tr("Ropa"), "prenda"), ("complementos", tr("Complementos"), "complemento"), ("protecciones", tr("Protecciones de la armería"), "proteccion"),
    ("jornadas", tr("Jornadas de trabajo"), "jornada"), ("combates", tr("Combates del gimnasio"), "combate"), ("combustible", tr("Combustible"), "ajuste_combustible"),
    ("muebles", tr("Muebles de la casa"), "mueble"), ("mejoras", tr("Mejoras del taller"), "mejora"), ("realismo", tr("Realismo"), "ajuste_realismo"),
    ("ambiente", tr("Radio a pie y en los locales"), "ajuste_ambiente"),
    ("tarifas", tr("Tarifas y precios"), "tarifa"), ("vehiculos_propios", tr("Mis vehículos y chófer"), "ajuste_vehiculos"),
    ("calle", tr("La calle: reacciones, policía y helicóptero"), "ajuste_calle"), ("guerra_barrios", tr("Guerra de barrios en la calle"), "ajuste_guerra"),
    ("gente", tr("Gente de la calle"), "ajuste_gente"), ("caracteres", tr("Caracteres de la gente"), "caracter"), ("bandas", tr("Bandas"), "banda"),
    ("tipos_enemigo", tr("Tipos de enemigo"), "tipo_enemigo"), ("policia_niveles", tr("Policía por nivel de búsqueda"), "policia_nivel"),
    ("cajas_locales", tr("Caja de los locales"), "caja_local"),
    ("cartas", tr("Cartas de los locales de comida"), "carta"),
    ("carta_domicilio", tr("Comida a domicilio: la carta"), "plato_domicilio"), ("domicilio", tr("Comida a domicilio: tiempos y frases"), "ajuste_domicilio"),
    ("productos", tr("Productos de las tiendas de comida"), "producto"), ("pasillos", tr("Pasillos de las tiendas"), "pasillo"), ("tipos_tienda", tr("Tipos de tienda de comida"), "tipo_tienda"),
    ("recetas", tr("Recetas de cocina"), "receta"), ("cocina", tr("La compra, la despensa y la cocina: números y frases"), "ajuste_cocina"),
    ("atracos", tr("Atracos a locales y asaltos a proveedores"), "ajuste_atracos"), ("pactos", tr("Negociar con las bandas"), "ajuste_pactos"),
    ("reconquista", tr("Reconquista de barrios"), "ajuste_reconquista"), ("escolta_misiones", tr("Las misiones se ajustan a tu escolta"), "ajuste_escolta"),
    ("persecuciones", tr("Persecuciones y la tecla del objetivo"), "ajuste_persecuciones"),
    ("contratos", tr("Contratos del tablón"), "contrato"), ("reacciones", tr("La gente actúa y se une a tu banda"), "ajuste_reacciones"),
    ("policia_oficio", tr("El oficio de policía"), "ajuste_policia"), ("avisos_policia", tr("Avisos de la emisora de la policía"), "aviso_policia"),
    ("planes_pareja", tr("Planes en pareja, contenido para adultos"), "plan_pareja"), ("convivencia", tr("Vivir en pareja, contenido para adultos"), "ajuste_convivencia"),
    ("alquiler", tr("Alquilar tus casas"), "ajuste_alquiler"), ("desguace", tr("Coches aparcados y desguaces"), "ajuste_desguace"),
    ("capo", tr("La vida del capo: tu gente, tu dinero y el blanqueo"), "ajuste_capo"), ("necesidades", tr("Higiene, hambre y sed: consecuencias"), "ajuste_necesidades"), ("bolsa", tr("La bolsa: dividendos, noticias y avisos"), "ajuste_bolsa"), ("bolsa_empresas", tr("Empresas de la bolsa"), "empresa_bolsa"),
    ("mochila", tr("La mochila y el armario de casa"), "ajuste_mochila"), ("calzado", tr("Calzado"), "calzado"), ("vestuario", tr("El vestuario: estilo y citas"), "ajuste_vestuario"),
    ("encuentros", tr("Quedar en persona, horarios y confianza"), "ajuste_encuentros"), ("recogida_pareja", tr("Tu pareja pasa a buscarte en su coche"), "ajuste_recogida_pareja"), ("horarios_locales", tr("Horarios de los locales"), "horario_local"), ("objetos_valor", tr("Objetos de valor"), "objeto_valor"),
    ("personas", tr("Personas, contenido para adultos"), "persona"), ("sustancias", tr("Sustancias, contenido para adultos"), "sustancia"),
    ("actividades", tr("Planes para citas, contenido para adultos"), "actividad"), ("regalos", tr("Regalos, contenido para adultos"), "regalo"),
    ("escenas_privadas", tr("Escenas privadas de cada tipo de noche, contenido para adultos"), "escena_privada"),
    ("acuerdos_privados", tr("Propuestas de las escenas privadas, contenido para adultos"), "acuerdo_privado"),
    ("momentos_privados", tr("Momentos de la noche en las escenas privadas, contenido para adultos"), "momento_privado"),
    ("relatos_privados", tr("Relatos de cada persona, contenido para adultos"), "relato_privado"),
]


from . import esquema_honrado      # noqa: E402  (la vida honrada y sus consecuencias: sus formularios, y lo que añade a la misión y a la decisión)
esquema_honrado.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_golpes       # noqa: E402  (los golpes preparados con la banda, y lo que añaden a los pasos de recoger y de policía)
esquema_golpes.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_vuelo        # noqa: E402  (volar de verdad: números y frases, aeronaves, mapa del aire y el precio del hangar de un campo)
esquema_vuelo.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_noches       # noqa: E402  (las noches con alguien: tipos, tienda íntima, fantasías, ambientes y gustos de cada persona)
esquema_noches.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_acustica     # noqa: E402  (cómo suena el mundo: lluvia, locales, gente, grupos de la mezcla, ecos y suelas)
esquema_acustica.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_sustancias   # noqa: E402  (los arquetipos de las sustancias, y cómo se pasa el efecto y se mezcla)
esquema_sustancias.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_imperio      # noqa: E402  (los negocios del crimen y lo que añaden a la bolsa, al desguace y a los lugares)
esquema_imperio.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_policia      # noqa: E402  (persecuciones más listas y cazarrecompensas, issue 56: sus formularios y la gente buscada)
esquema_policia.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_tren         # noqa: E402  (conducir el tren y el tranvía: números y frases, modelos, líneas y sucesos)
esquema_tren.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_ocio         # noqa: E402  (el tiempo libre: juegos, rivales, golf, póquer, caballos, caza, licencias y carreras deportivas)
esquema_ocio.aplicar(ESQUEMAS, SECCIONES, TIPOS_LUGAR)
from . import esquema_caza         # noqa: E402  (la caza aparte: encargos y patrulla, rastreo, caza mayor y caza furtiva)
esquema_caza.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_vehiculos    # noqa: E402  (más para los vehículos, issue 58: tuneo, claxones, rampas, paracaídas, retos, buceo y pecios)
esquema_vehiculos.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_locales      # noqa: E402  (trabajar detrás del mostrador y los locales que tomas, issue 55)
esquema_locales.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_limpieza     # noqa: E402  (el agua limpia, issue 67: números y frases, zonas de agua, basura de las rondas y la basura que se pesca)
esquema_limpieza.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_vehiculos_calle  # noqa: E402  (los vehículos en la calle, 1.8.1: números y frases, clases de masa y lesiones de los atropellos)
esquema_vehiculos_calle.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_defensa      # noqa: E402  (el gas pimienta: números y frases, el tipo de arma «defensa» y el suceso «acoso»)
esquema_defensa.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_iglesias     # noqa: E402  (la vida en las iglesias, 1.8.1: números y frases, iglesias, sermones, pecados, penitencias y la congregación)
esquema_iglesias.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_estadio_universidad     # noqa: E402  (el estadio, la universidad y la biblioteca, 1.8.1: números y frases, ligas, carreras y libros)
esquema_estadio_universidad.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_trabajos_mundo  # noqa: E402  (la mina, el campo y el ferry, issue 68: números y frases, minas, cooperativas, faenas, cultivos y líneas del ferry)
esquema_trabajos_mundo.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_museos       # noqa: E402  (los museos y el cementerio, 1.8.1: números y frases, museos, salas, piezas, grupos, exposiciones, compras y recuerdos del padre)
esquema_museos.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_justicia     # noqa: E402  (el juicio y la cárcel, 1.8.1: números y frases, cargos, abogados, jueces, juzgados, presos, bandas, fugas y familias)
esquema_justicia.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_talleres     # noqa: E402  (el oficio de mecánico y tu taller, issue 72: números y frases, talleres, averías, herramientas, piezas, clientes, máquinas y tareas)
esquema_talleres.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_mecanico_mas  # noqa: E402  (1.8.4, issue 89: medio turno, noche, horas extra, trabajos sueltos, a domicilio, chapuzas y tu caja)
esquema_mecanico_mas.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_tactica      # noqa: E402  (información táctica y mercado negro, 1.8.1: números y frases, lo que se ve en los coches, mercancías, contactos y barrios; y los muebles del alquiler)
esquema_tactica.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_banda_propia  # noqa: E402  (tu banda como organización, issue 73: números y frases, rangos y sedes)
esquema_banda_propia.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_vida_protagonista  # noqa: E402  (la vida del protagonista, issue 60: números y frases, cortes, barbas, tatuajes, estudios, tele, consola, red, citas y trabajos a dos)
esquema_vida_protagonista.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_mejoras      # noqa: E402  (las mejoras del foro de la 1.8.2: ceder un negocio, los guardias que reaccionan al robo, la separación y el divorcio)
esquema_mejoras.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_trucos      # noqa: E402  (los trucos, 1.8.2: números y frases, categorías, la lista de trucos y sus armas)
esquema_trucos.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_foro_183    # noqa: E402  (las mejoras del foro de la 1.8.3: los tuyos detenidos, la funeraria, el astillero, el teatro y los conciertos)
esquema_foro_183.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_aliento_motos  # noqa: E402  (1.8.3: cansarse al correr, caerse de la moto y el casco, y las puertas de los pasajeros)
esquema_aliento_motos.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_accesibilidad  # noqa: E402  (1.8.3: la velocidad del juego, el tiempo de más, los reflejos y los perfiles de ayudas del asistente)
esquema_accesibilidad.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_foro_183c   # noqa: E402  (1.8.3, tercera tanda del foro: la pareja en su coche, las órdenes, los aliados y la policía, el laboratorio, el bombero, la camilla, la boda y tus dos bandas)
esquema_foro_183c.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_agenda_ayudas  # noqa: E402  (1.8.3: la agenda del móvil, las ideas para ahora, los marcadores, la velocidad fija, la ráfaga, el enemigo fijado y los colores de la ventana)
esquema_agenda_ayudas.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_familia       # noqa: E402  (1.8.3: los hijos: números, frases y nombres, etapas y momentos)
esquema_familia.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_crimen_memoria  # noqa: E402  (1.8.3: el crimen tiene memoria: testigos, rivales, pruebas, sucesos, rumores, conspiraciones, receptadores, vigilancia y grupos)
esquema_crimen_memoria.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_ocio_mesa    # noqa: E402  (1.8.3: los juegos de mesa, el karaoke, los torneos y el modo de guardar)
esquema_ocio_mesa.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_mundo_cuenta  # noqa: E402  (1.8.3: el narrador de los sucesos, el periódico, la tertulia, la crónica, el clima, las estaciones y las fiestas)
esquema_mundo_cuenta.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_mente_vida   # noqa: E402  (1.8.3: la mente y la vida que sigue: voces, pensamientos, estrés, diario, gustos, ropa, envejecer y fans)
esquema_mente_vida.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_poder  # noqa: E402  (1.8.3: secretos y favores de los poderosos, y la política municipal)
esquema_poder.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_golpes_oficios  # noqa: E402  (1.8.3: reconocimiento, uniformes, duelos, grabaciones y detective, sitios abandonados, fraude al seguro, recados, rituales, asignaturas y carreras ilegales)
esquema_golpes_oficios.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_servidor_social  # noqa: E402  (1.8.3: la calle entre jugadores en un servidor: notas y ecos, lonja, boletín económico y sucesos de temporada)
esquema_servidor_social.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_mudanza  # noqa: E402  (1.8.3, issue 83: mudarte a casa de tu pareja: números, frases, viviendas, normas, y la casa de cada persona)
esquema_mudanza.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_familia_peligro  # noqa: E402  (1.8.3, issue 83: tu familia en peligro: riesgo, avisos, secuestros y rescates)
esquema_familia_peligro.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_familia_vida  # noqa: E402  (1.8.4, issue 96: las salidas en familia y la vida de los hijos adultos)
esquema_familia_vida.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_foro_banda  # noqa: E402  (1.8.3: tu banda y tu placa: precio de la protección, préstamos, tareas a varios, antiguo dueño, reserva, avisos y duración del día)
esquema_foro_banda.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_social_foro  # noqa: E402  (1.8.3: que te lleve alguien que conoces, el coche de tu pareja, los sueños de la gente, dormir en la calle y tus contactos de la cárcel)
esquema_social_foro.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_epocas  # noqa: E402  (1.8.4: las épocas: la época de armas, vehículos, objetos y bandas, la guía al llegar, el baúl, la gente y los coleccionistas)
esquema_epocas.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_joyeria  # noqa: E402  (1.8.4, foro: la joyería, sus materiales y sus piezas; y el tipo de lugar «joyeria» con su seguridad)
esquema_joyeria.aplicar(ESQUEMAS, SECCIONES, TIPOS_LUGAR)
from . import esquema_constructor  # noqa: E402  (1.8.4, issue 91: el modo constructor: parcelas, oficinas, edificios, estancias, obra, materiales y planos)
esquema_constructor.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_policia_golpes  # noqa: E402  (1.8.4, issue 90: la policía en los golpes: cerco, negociador, medios para detenerte, cuándo disparan a matar y el castigo)
esquema_policia_golpes.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_suplantacion  # noqa: E402  (1.8.4, foro: el disfraz de policía y la placa de un agente muerto, con la búsqueda especial)
esquema_suplantacion.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_alarma_golpes  # noqa: E402  (la alarma y el botín de los atracos)
esquema_alarma_golpes.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_mal_aparcado  # noqa: E402  (las multas por dejar el vehículo en la calzada y el depósito municipal)
esquema_mal_aparcado.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_caos  # noqa: E402  (1.8.4, issue 92: el caos: destrozar vehículos y atacar a la gente, con sus consecuencias)
esquema_caos.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_portatil  # noqa: E402  (1.8.4: el ordenador portátil: números, frases, reparto de las aplicaciones, modelos y tiendas)
esquema_portatil.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_vida_cotidiana  # noqa: E402  (1.8.4, foro: cómo se entera tu pareja, el café contra el sueño y vender una casa)
esquema_vida_cotidiana.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_ventanillas  # noqa: E402  (1.8.5, foro 976: las ventanillas del vehículo y desarmar con los puños)
esquema_ventanillas.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_noqueo  # noqa: E402  (noquear con los puños, reducir a quien te ataca y lo que contesta el 112; el campo «noquea» de las armas)
esquema_noqueo.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_vida_185  # noqa: E402  (1.8.5: votar y la mesa, ir al baño, lo que publican los tuyos)
esquema_vida_185.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_esquiva  # noqa: E402  (1.8.5, foro 999 a 1001: la persona que no se deja conquistar)
esquema_esquiva.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_aspecto_gente  # noqa: E402  (1.8.8, issue 213: cómo es la gente)
esquema_aspecto_gente.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_evolucion  # noqa: E402  (1.8.5, foro 1012 y 1013: joyas puestas, armero de la banda, taller por modelos, ascensos e intereses)
esquema_evolucion.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_prestigio_cronicas  # noqa: E402  (el prestigio que pasa de 100 y se olvida; las enfermedades crónicas y sus causas)
esquema_prestigio_cronicas.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_inquilinos  # noqa: E402  (1.8.4, foro: el trato con tus inquilinos: confianza, favores, formas de ser, perfiles y sucesos al llamar)
esquema_inquilinos.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_funeraria  # noqa: E402  (issue 168: el coche fúnebre, el sepulturero y sus tareas, el taller de ataúdes y tu propia funeraria)
esquema_funeraria.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_carretera  # noqa: E402  (issue 156: las carreteras, los tráileres, sus cargas y el parque de rampas)
esquema_carretera.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_suenos_noche  # noqa: E402  (los sueños al dormir, las sustancias que quitan la voluntad y el tiempo real; vel_max en km/h)
esquema_suenos_noche.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_contenido  # noqa: E402  (issues 154 y 155: lo que se juega en línea, lo que nunca, y las capacidades de un mod)
esquema_contenido.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_clasificaciones  # noqa: E402  (issue 165: las tablas de las clasificaciones, los Salones de la Fama y sus números y frases)
esquema_clasificaciones.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_alcaldia  # noqa: E402  (1.8.4, issue 87: ser alcalde o alcaldesa: localidades, grupos, promesas, presupuesto, ordenanzas, obras, crisis, asuntos, corrupción y prensa)
esquema_alcaldia.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_reparto  # noqa: E402  (issue 175: el reparto y el protagonista de una misión o de una escena, y quién dice cada frase)
esquema_reparto.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_marli  # noqa: E402  (Marli, la curandera de Fuentefría, sus protecciones y su historia)
esquema_marli.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_vida_honrada  # noqa: E402  (la Oficina de Empleo y tus negocios, las licitaciones, lo que se oye trabajando y el puesto del mercado)
esquema_vida_honrada.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_vida_civica  # noqa: E402  (la vida cívica: rescates graves, juicios orales e informante del periódico)
esquema_vida_civica.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_estilos  # noqa: E402  (los estilos de juego: tu banda, la vida honrada y la policía)
esquema_estilos.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_almacenes  # noqa: E402  (la gestión de stock: almacenes, políticas, repartos y plantas que producen)
esquema_almacenes.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_cocina  # noqa: E402  (las cocinas de tus negocios y los encargos de comida)
esquema_cocina.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_negocios_ampliar  # noqa: E402  (ampliar tus negocios, la cabina de pintura, la cuenta de la noche, de dónde se paga y los ataúdes por teléfono)
esquema_negocios_ampliar.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_relaciones  # noqa: E402  (las adicciones, el lado malo con tu pareja, tus conocidos y los padrinos de tus ceremonias)
esquema_relaciones.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_pareja_dia  # noqa: E402  (los mensajes y las charlas de tu pareja según lo vivido, y entrar armado en casa)
esquema_pareja_dia.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_avisos_movil  # noqa: E402
esquema_avisos_movil.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_vida_comun  # noqa: E402  (lo tuyo en la cárcel, el final de una cita y la vida en casa)
esquema_vida_comun.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_cursos_vacaciones  # noqa: E402  (las vacaciones del trabajo, el colegio y el instituto por cursos y los viajes en familia)
esquema_cursos_vacaciones.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_familia_mas  # noqa: E402  (la niñera fija, los nietos, los abuelos que cuidan y con qué te quedas al heredar)
esquema_familia_mas.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_banda_ajena  # noqa: E402  (entrar en una banda que ya existe: rangos, encargos, compañeros y el golpe al jefe)
esquema_banda_ajena.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_grupo_golpes  # noqa: E402  (un grupo pequeño para dar golpes, sus traslados y recuperar un negocio perdido)
esquema_grupo_golpes.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_naturaleza  # noqa: E402  (issue 203: la naturaleza, sus entornos y animales, y el entorno de los lugares y los barrios)
esquema_naturaleza.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_sucesos_entorno  # noqa: E402  (dónde sale cada suceso callejero y las situaciones de la calle, y los sucesos del campo y del mar)
esquema_sucesos_entorno.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_policia_equipo  # noqa: E402  (la policía: rendirse, el compañero de patrulla, la unidad que recoge, el rango y la cámara corporal; antes que el ámbito para que sus secciones también lo reciban)
esquema_policia_equipo.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_proteccion  # noqa: E402  (los chalecos, los cascos y las demás prendas de la armería, por piezas)
esquema_proteccion.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_calle_cielo  # noqa: E402  (los avisos a medias, el helicóptero que dispara, el cielo, los nombres de los peatones y cruzarte con quien conoces)
esquema_calle_cielo.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_comisaria  # noqa: E402  (del coche patrulla a la celda y los turnos en el mostrador)
esquema_comisaria.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_fuego_temblores  # noqa: E402  (el fuego que se extiende y los temblores de tierra)
esquema_fuego_temblores.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_acuicultura  # noqa: E402  (la acuicultura: el estanque de engorde y sus especies)
esquema_acuicultura.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_conservera  # noqa: E402  (el ahumadero y las conservas: el ajuste y las recetas)
esquema_conservera.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_bosque  # noqa: E402  (el bosque y la madera: la parcela forestal y las especies de árbol)
esquema_bosque.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_maquinaria_campo  # noqa: E402  (la maquinaria agrícola: tractor, cosechadora y alquileres)
esquema_maquinaria_campo.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_servicios_rurales  # noqa: E402  (los servicios rurales y el voluntariado del pueblo)
esquema_servicios_rurales.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_emergencias_campo  # noqa: E402  (las emergencias del campo)
esquema_emergencias_campo.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_farmacia_clinica  # noqa: E402  (el botiquín y las medicinas)
esquema_farmacia_clinica.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_criptas, esquema_ring_calle  # noqa: E402  (las criptas del cementerio y las peleas clandestinas)
esquema_criptas.aplicar(ESQUEMAS, SECCIONES)
esquema_ring_calle.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_cultivos  # noqa: E402  (el silo de grano, el suelo y las plagas, el huerto, los frutales y el obrador)
esquema_cultivos.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_ganaderia  # noqa: E402  (ganaderia.py: el ganado, el pienso y los productos de la granja)
esquema_ganaderia.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_silvicultura  # noqa: E402  (silvicultura.py: los aprovechamientos del bosque y sus elaborados)
esquema_silvicultura.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_litoral  # noqa: E402  (litoral.py: el marisqueo con permiso, las algas y la salina)
esquema_litoral.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_mar  # noqa: E402  (el mar: lo que se dice de lo que pescas, y los kilos y centímetros de cada pez)
esquema_mar.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_reglas  # noqa: E402  (los sucesos que duran varios días y las acciones de los sitios, sobre las reglas del mundo)
esquema_reglas.aplicar(ESQUEMAS, SECCIONES, TIPOS_LUGAR)
from . import esquema_tiendas_casa  # noqa: E402  (la cesta de la ropa, el calzado que se gasta, cocinar por pasos, limpiar la casa, ir con mala pinta y la ventanilla)
esquema_tiendas_casa.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_turnos  # noqa: E402  (los turnos de cocinero y de camarero: la carta, la clientela y los números)
esquema_turnos.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_oficios_oido  # noqa: E402  (los oficios que se trabajan de oído y la empresa propia)
esquema_oficios_oido.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_localidades  # noqa: E402  (las localidades ocultas hasta una misión y con cuáles conecta cada una)
esquema_localidades.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_ambito  # noqa: E402  (issues 173, 174 y 176: dónde vale cada entrada, los tipos de lugar de los mods, el karma y el objeto de un suceso; al final, con todas las secciones)
esquema_ambito.aplicar(ESQUEMAS, SECCIONES, TIPOS_LUGAR)
from . import esquema_categorias_lugar  # noqa: E402  (issues 188 y 189: los grupos de la lista de lugares, y el grupo de un lugar y de un tipo de un mod)
esquema_categorias_lugar.aplicar(ESQUEMAS, SECCIONES)
from . import esquema_ficha_mod  # noqa: E402  (issues 180 a 184: el identificador del mod, lo que necesita y con qué choca, dónde se ofrece una misión y el prefijo de lo nuevo)
esquema_ficha_mod.aplicar(ESQUEMAS, SECCIONES)

# Pestañas del formulario de lugar: así cada página tiene pocas letras de acceso y ninguna se repite.
for _cp in ESQUEMAS["lugar"]["campos"]:
    if _cp["k"] in ("bloque", "lado", "pos", "xy"):
        _cp["grupo"] = tr("Posición")
    elif _cp["k"] not in ("id", "nombre", "tipo", "mapa", "desc"):
        _cp["grupo"] = tr("Más opciones")
