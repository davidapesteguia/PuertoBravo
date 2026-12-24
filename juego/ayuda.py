"""Textos de ayuda: teclas, tutorial y glosario de sonidos."""
from .i18n import tr
from . import catalogo_sonidos

TECLAS = {
    "general": [
        ("C", tr("dónde estoy: calle, barrio y hacia dónde miro. Con Mayúsculas añade las coordenadas")),
        ("V", tr("estado: salud, dinero, arma, nivel de búsqueda y vehículo")),
        ("T", tr("hora, día y tiempo que hace")),
        (tr("Mayúsculas T"), tr("información táctica: el semáforo más cercano hacia donde vas, de qué color está para ti y cuántos segundos le faltan para cambiar; y si te busca la policía, "
                             "a cuántos metros y hacia dónde está la patrulla más cercana, si viene hacia ti, y cuánto te falta para perderla")),
        ("O", tr("objetivo de la misión o del trabajo en curso: dice primero dónde está, a cuántos metros, en qué dirección y, si se mueve, hacia dónde va, y después lo demás. "
              "Si el objetivo se mueve o corre el tiempo, una pulsación dice solo eso, y dos seguidas leen la explicación entera. En un golpe preparado con tu banda dice además la fase y quién hace qué; "
              "con un vuelo comercial o un aparato secuestrado, adónde tienes que llevarlo")),
        (tr("Mayúsculas O"), tr("volver al objetivo de la misión o del trabajo: deja cualquier desvío, lo marca en el GPS y, si está al alcance, lo deja elegido en el radar. Siempre hace lo mismo")),
        ("N", tr("descripción del lugar o del barrio en el que estás")),
        (tr("Mayúsculas N"), tr("siguiente cruce: qué calle es la próxima que te vas a cruzar hacia donde miras o conduces, y a cuántos metros está")),
        (tr("Mayúsculas V"), tr("solo el hambre, la sed, el sueño y la higiene, con la vida realista activada")),
        (tr("Mayúsculas L"), tr("dónde está el vehículo del que te bajaste: lo dice y lo marca en el GPS. Si ibas a otro sitio, al llegar al vehículo el GPS vuelve solo a ese destino. "
                         "Si tienes más vehículos, dice cuántos: están en el móvil, en Mis vehículos")),
        ("K", tr("hacia dónde miras o conduces, y hace sonar un tono desde el norte para orientarte")),
        (tr("Mayúsculas K"), tr("lo que tienes a los cuatro lados: lo más importante delante, a la derecha, detrás y a la izquierda, con su distancia, y un toque desde cada lado. "
                             "Delante es hacia donde caminas o conduces. En Opciones, Orientación y avisos, eliges si va uno a uno o en una frase")),
        ("F10", tr("jugando con amigos o en un servidor, escribir un mensaje: se lee en voz alta a los demás. Para abrir tu partida a tus amigos o unirte a la de uno, abre el móvil con M y entra en Jugar con amigos")),
        (tr("Mayúsculas F10"), tr("en un servidor con canales de rol, hablar en personaje: lo oye solo quien está cerca de ti")),
        (tr("Control F10"), tr("en un servidor con canales de rol, describir lo que hace tu personaje: escribes «abre la puerta» y los que están cerca oyen tu nombre y «abre la puerta»")),
        ("F9", tr("explorador de mapa: recorre la localidad con un cursor, cruce a cruce, sin mover al personaje. Tabulador dice los lugares junto al cursor e Intro marca el destino")),
        (tr("Tabulador y Mayúsculas Tabulador"), tr("radar: recorre lo que hay alrededor, de lo más cercano a lo más lejano")),
        ("B", tr("pone el GPS y la baliza hacia lo último que dijo el radar. Si ya ibas a algún sitio, es un desvío: al subir a ese vehículo, llegar junto a esa persona, llegar a ese objeto o recogerlo, o llegar a ese lugar, "
              "el GPS vuelve solo a lo que llevabas, y lo dice")),
        ("F6", tr("cambia el filtro del radar: todo, lugares, vehículos, personas, objetos o tus marcadores")),
        (tr("Mayúsculas F6"), tr("cambia el filtro del radar hacia atrás, al anterior")),
        ("L", tr("lista de lugares de la ciudad para marcar un destino. Dentro de un grupo, Tabulador cambia el orden: alfabético, o de más cerca a más lejos. "
              "Con los horarios de los locales, F2 dice el horario del lugar y si ahora está abierto; F1 lo dice también, tras la descripción")),
        ("G", tr("repite la indicación del GPS. En una misión, sin destino marcado, vuelve a marcar lo que pide la misión; sin misión, recupera el último destino que quitaste")),
        (tr("Mayúsculas G"), tr("quita el destino del GPS. Si estabas en un desvío, el GPS vuelve a lo que llevabas; otra pulsación quita también eso")),
        (tr("Control G"), tr("recupera el último destino o desvío que quitaste con Mayúsculas G, sin tener que buscarlo otra vez. Si ahora vas a otro sitio, entra como desvío")),
        ("M", tr("abre el móvil: misiones, lugares, explorador de mapa, marcadores, servicios, habilidades, logros, propiedades y estadísticas. En Vida, reputación y consecuencias "
              "está cómo te ve la ciudad, cómo te ve la calle y qué ganas o pierdes por ello, con tus antecedentes, tu contrato, tus estudios, tus negocios y lo que te van a cobrar")),
        (tr("Control M"), tr("oír la última notificación del móvil sin abrirlo, con su hora, y cuántas te quedan sin leer. Todas están en el móvil, en Notificaciones")),
        (tr("Mayúsculas M"), tr("abre el ordenador portátil, si tienes uno: las mismas aplicaciones que el móvil, cada una en el aparato que elijas en «Aplicaciones de tus aparatos». "
                             "Gasta batería y se carga en casa o en un sitio con enchufe. Al volante con el vehículo en marcha o corriendo, no; andando, te paras. Se compra en algunas tiendas y bazares")),
        (tr("Intro"), tr("interactuar: entrar en un lugar, empezar una misión, recoger un objeto o hablar. Junto a quien te ha atacado y está KO, cegado o rendido, le reduces contra el suelo y llamas al 112; otra vez, le sueltas")),
        ("F", tr("subir a un vehículo o bajarte. También a un tranvía parado en su parada o al tren parado en la estación, para llevártelo")),
        (tr("Mayúsculas F"), tr("en un servidor, sacar a otro jugador de su vehículo y quedártelo: tiene que ir despacio y estar a tu lado")),
        ("Q", tr("fija al enemigo más cercano; púlsala otra vez para pasar al siguiente. Mayúsculas Q fija a cualquiera")),
        (tr("Alt Q"), tr("cambia a quién fija la Q: a todos los enemigos, solo a las bandas, solo a la policía o solo a los peatones. Mayúsculas Q sigue fijando a cualquiera")),
        (tr("Inicio"), tr("cómo va el enemigo fijado: entero, tocado, malherido, a punto de caer o huyendo, y a cuántos metros está")),
        (tr("Números del 1 al 9"), tr("eligen arma. La coma pasa a la siguiente y Mayúsculas coma a la anterior")),
        ("0", tr("guarda el arma que llevas en la mano y te quedas con los puños, sin perderla: así nadie te pregunta por ella al hablar. Otra pulsación la vuelve a sacar")),
        ("I", tr("abre la lista de tus armas para elegir una")),
        ("P", tr("en el mar, lanza la caña para pescar; cuando oigas que pican, pulsa Espacio. En vehículos de emergencias, y en tu coche durante un encargo especial de la reserva, enciende la sirena")),
        ("Z", tr("usa un botiquín, también mientras corres con Mayúsculas. Con tu salud al máximo, cura a uno de los tuyos que tengas al lado")),
        (tr("Mayúsculas H"), tr("rendirte: con la policía buscándote y un agente cerca, levantas las manos. Los agentes dejan de disparar y vienen a detenerte; no te muevas ni ataques. "
                         "Cuanto más nivel de búsqueda, más multa y más horas de calabozo, y con el nivel más alto pierdes todas las armas. Otra pulsación baja las manos")),
        (tr("Re Pág y Av Pág"), tr("repasan los mensajes anteriores. El punto repite el último")),
        (tr("Control Re Pág y Control Av Pág"), tr("van al primer mensaje del historial y al último. En Opciones, Voz, eliges si cada mensaje nuevo te lleva al final")),
        (tr("Mayúsculas Re Pág y Mayúsculas Av Pág"), tr("repasan solo los mensajes de los demás jugadores y del servidor, aparte de todo lo demás: el chat, los avisos y quién entra y sale. "
                                                          "Mayúsculas y el punto dicen el último. Valen también dentro de los menús")),
        ("F1", tr("esta ayuda")),
        (tr("Control F1"), tr("modo para aprender las teclas: cada tecla que pulses dice lo que hace aquí, a pie o al volante, sin hacerlo, con tus teclas cambiadas. Escape o Control F1 sale")),
        ("F2", tr("cambia entre conducción asistida y libre")),
        ("F3", tr("cambia el movimiento a pie entre brújula y giros")),
        ("F4", tr("activa o desactiva la baliza sonora del GPS")),
        ("F5", tr("guardado rápido, fuera de las misiones")),
        (tr("Mayúsculas F1"), tr("pregúntale al juego: escribes lo que quieres saber y te lo dice, buscando en la ayuda")),
        (tr("F7 y F8"), tr("bajan y suben el volumen de la música")),
        (tr("Control F7 y Control F8"), tr("callan la música y el ambiente un rato, para oír bien una conversación, y los devuelven")),
        ("F12", tr("pone una marca en el registro de la sesión. Púlsala cuando notes algo raro: así, quien revise el registro sabrá en qué momento fue")),
        (tr("Escape"), tr("menú de pausa")),
    ],
    "pie": [
        (tr("Flechas"), tr("caminar. En modo brújula cada flecha va hacia un punto cardinal: arriba es norte, derecha es este. En modo giros, izquierda y derecha giran 45 grados y arriba avanza")),
        (tr("Mayúsculas izquierda con las flechas"), tr("correr. La Mayúsculas derecha no hace correr ni cambia entre andar y correr. Las combinaciones, como Mayúsculas N, valen con cualquiera de las dos y no cambian el paso")),
        (tr("W, A, S y D"), tr("escáner direccional: dice qué hay delante, a la izquierda, detrás y a la derecha, y a qué distancia está la pared")),
        (tr("Espacio"), tr("atacar o disparar. Con armas automáticas, mantenla pulsada; o, con el disparo automático con una pulsación de Opciones, una pulsación empieza la ráfaga y otra la para")),
        ("R", tr("recargar")),
        (tr("Mayúsculas R"), tr("el reproductor con auriculares, si lo has comprado: lo enciende y pasa de emisora, para oír la radio y tu música a pie. Una de las emisoras es apagado")),
        (tr("Alt R"), tr("con el reproductor con auriculares puesto, vuelve a la emisora anterior")),
        (tr("Alt punto y Alt coma"), tr("con los auriculares puestos en Mi música, pasan a la canción siguiente y a la anterior")),
        ("X", tr("agacharte o levantarte. Al agacharte te aciertan menos, pero vas más lento")),
        (tr("Mayúsculas X"), tr("ponerte a cubierto tras una pared o un vehículo parado, o salir. A cubierto te alcanzan mucho menos; si te mueves, sales")),
        (tr("Retroceso"), tr("tiempo lento: todo va más despacio mientras te quede concentración. Otra pulsación lo quita")),
        ("H", tr("gritar para espantar a los peatones. De servicio como policía, da el alto a los sospechosos, y al conductor temerario si va despacio o está parado; "
                   "y a quien buscas por una recompensa, también")),
        ("E", tr("con un arma en la mano, atracar al peatón que tengas al lado. Con los puños, intentar quitarle el arma a quien te ataca, si lo tienes a un par de metros")),
        ("Y", tr("si tienes perro, le pides que busque por el olfato el objeto más cercano")),
        (tr("Mayúsculas Y"), tr("el menú de tu perro: cómo está, acariciarlo, darle de comer, mandarlo a casa o llamarlo")),
        ("J", tr("hablar con la persona que tengas al lado. Cada una tiene su nombre, su oficio y su carácter: puedes saludar, preguntar por un sitio, invitar a un café, hacer amigos o escribir lo que quieras decirle. "
                 "Si a tu lado solo están los tuyos, tu banda, tus guardaespaldas o quien te acompaña, abre lo mismo que Mayúsculas J; si quien está al lado no quiere hablar, dice por qué")),
        (tr("Mayúsculas J"), tr("habla con quien va contigo y da órdenes a los tuyos, también a pie: con quien te acompaña de la vida social, la conversación de siempre; con tu banda y tus guardaespaldas, "
                                 "cubrirte, disparar a los enemigos, no disparar, esperar donde están y volver contigo, o disparar también a la policía. "
                                 "Jugando con amigos o en un servidor, si no va nadie tuyo contigo, dice cómo va vestido el jugador que tengas más cerca y su ficha, si la ha escrito; con los tuyos, está en el mismo menú. "
                                 "De servicio como policía, también la emisora: pedir refuerzos durante un aviso")),
        (tr("En caída libre"), tr("con el paracaídas, tras saltar de un aparato o desde lo alto de un sitio de salto: la S, Intro o Espacio lo abren; si no, se abre solo, más abajo, con una toma dura. "
                           "Abierto, izquierda y derecha giran, flecha arriba avanza más y flecha abajo frena: frenar al llegar al suelo es tomar tierra con suavidad. La W dice la altura y dónde está la diana, que marca el GPS")),
        ("U", tr("caminar solo: con un destino marcado en el GPS, el personaje sigue la ruta él solo hasta llegar. Mantén Mayúsculas para que corra. Cualquier flecha, o la U otra vez, lo detiene")),
        (tr("Mayúsculas I"), tr("junto a un coche aparcado, mirar por la ventanilla: el modelo, el color, cómo está, si tiene alarma, si la puerta tiene el seguro puesto y si se ve algo de valor dentro. "
                             "Lo que se ve te lo llevas si robas el coche; pulsándola otra vez enseguida, rompes la ventanilla y coges solo eso")),
    ],
    "coche": [
        (tr("Flecha arriba"), tr("acelerar")),
        (tr("Flecha abajo"), tr("frenar y, parado, marcha atrás")),
        (tr("Espacio"), tr("freno de mano")),
        (tr("Flechas izquierda y derecha"), tr("en conducción asistida ponen el intermitente: el coche girará solo en el próximo cruce. En conducción libre giran el volante")),
        (tr("A y D"), tr("en conducción asistida, mantenlas para cambiar de carril: A invade el carril contrario para adelantar y D te arrima a la acera. "
                  "Pilotando un helicóptero o una avioneta, con el vuelo real, la D sube y la A baja")),
        (tr("Frenada automática"), tr("en conducción asistida el coche frena solo si hay un vehículo delante en tu carril. Se desactiva en Opciones")),
        ("U", tr("media vuelta, con el coche casi parado. Con el piloto del GPS, la da él solo cuando el destino queda a tu espalda")),
        ("Y", tr("piloto del GPS: el coche va solo hasta el destino marcado; acelera, frena, gira, espera en los semáforos y se detiene al llegar")),
        (tr("Mayúsculas Y"), tr("cómo conduce el piloto del GPS: normal; con prisa, que corre más y para en rojo; con mucha prisa, a toda velocidad y sin parar en los semáforos, para huir de la policía; o temerario, que además no frena por el que va delante. De pasajero, le pides a quien te lleva que vaya sin prisa, deprisa o a toda prisa: tu modo del piloto no cuenta cuando conduce otra persona")),
        ("E", tr("en conducción libre, endereza el coche hacia el punto cardinal más cercano")),
        ("W", tr("velocidad actual; volando, también la altura")),
        (tr("Fin"), tr("en conducción asistida, deja el coche a la velocidad que llevas, sin mantener la flecha arriba; otra pulsación la suelta, y frenar también. "
                     "Mayúsculas Fin la fija al límite de la ciudad")),
        (tr("Mayúsculas Fin"), tr("en conducción asistida, fija la velocidad al límite de la ciudad")),
        (tr("Mayúsculas flecha arriba y Mayúsculas flecha abajo"), tr("con la velocidad fija, la suben o la bajan de diez en diez kilómetros por hora")),
        ("S", tr("nitro, si tu vehículo lo lleva: un empujón corto, con su sonido, que gasta una carga. Las cargas se montan y se recargan en un taller")),
        (tr("Mayúsculas S"), tr("volando a buena altura en un helicóptero o una avioneta, y con un paracaídas comprado, saltar: hay que pulsarla dos veces, porque el aparato se pierde. "
                         "También es la salida de un aparato en apuros")),
        (tr("Rampas"), tr("hay rampas escondidas por los mapas. Al acercarte bien alineado, el juego dice a cuántos metros está y a qué velocidad hace falta ir, y un toque metálico se repite, "
                   "más agudo cuando ya la llevas. Entra recto y cae en la calzada para que el salto cuente como limpio. Los que llevas hechos están en el móvil, en Acrobacias, medallas y buceo")),
        (tr("Mayúsculas W"), tr("estado del vehículo: cómo está, sus mejoras, el combustible y las averías; volando, también la altura")),
        (tr("Mayúsculas P"), tr("subir o bajar las ventanillas. Subidas, la calle se oye amortiguada y, con las lunas tintadas, no se te ve la cara; bajadas, la J habla con quien está junto al coche")),
        (tr("Mayúsculas E"), tr("arrancar o apagar el motor. Se apaga con el vehículo parado: no gasta combustible, no anda y no se oye, para esperar en silencio u oír la radio aparcado. Otra vez lo arranca, si queda combustible; muy dañado, puede costar")),
        ("H", tr("claxon. En un helicóptero o una avioneta, la radio con la torre de control: permiso para despegar y para aterrizar, el parte del tiempo, "
                 "declarar una emergencia y dónde estás. En Opciones, Movimiento y conducción, se puede volver a poner el claxon")),
        ("R", tr("cambia de emisora. Mi música es una emisora más; con la opción «Mi música, una sola parada en la R» quitada, dentro de ella la R pasa de canción. Mayúsculas R apaga la radio")),
        (tr("Alt R"), tr("vuelve a la emisora anterior")),
        (tr("Alt punto y Alt coma"), tr("en Mi música, pasan a la canción siguiente y a la anterior")),
        (tr("Control"), tr("disparar desde el vehículo sin bajarte, con un arma de fuego en la mano: primero la Q fija a quien tengas cerca, y Control le dispara. La I cambia de arma. Con un arma automática, mantenla pulsada; o, con el disparo automático con una pulsación, una pulsación empieza la ráfaga y otra la para")),
        ("J", tr("empieza o termina un trabajo con el vehículo: taxi, ambulancia, autobús, coche patrulla o camión. Si eres agente de policía, en un coche patrulla empieza o termina el turno. En otro vehículo, con la ventanilla bajada y casi parado, habla con quien está junto al coche")),
        (tr("Mayúsculas J"), tr("habla con quien va contigo en el vehículo y da órdenes a los tuyos: con tu pareja o quien te acompaña de la vida social, la conversación de siempre; "
                                 "con tu banda y tus guardaespaldas, cubrirte, disparar por la ventanilla, no disparar, agacharse, bajarse a esperar y volver a subir, o disparar también a la policía. "
                                 "También de pasajero, con tu chófer o tu pareja al volante. De servicio como policía, también la emisora: pedir refuerzos durante un aviso")),
        ("X", tr("en un camión de bomberos, abre o cierra la manguera: apaga los fuegos y los vehículos en llamas que tengas cerca y empapa a quien pase; el depósito se llena en el parque de bomberos. "
              "En una grúa, engancha el coche que tengas al lado, a unos metros a la redonda, y otra pulsación lo suelta; si hay varios, eliges cuál: "
              "en un taller te pagan el servicio y en un desguace te lo compran. "
              "En una ambulancia, despliega la camilla para subir o bajar al herido, sin parar del todo, y otra pulsación la recoge. "
              "Con materiales de construcción cargados, parado junto a tu obra, los descarga. "
              "Si estás demasiado lejos, se dice dónde está lo que buscas. El margen se cambia en Opciones, Movimiento y conducción")),
        (tr("Helicóptero"), tr("y avioneta: vuelan por encima de edificios y tráfico y se pilotan a mano, como un barco. Con el vuelo real, flecha arriba despega, la D sube, la A baja y una nota dice la altura; "
                        "para aterrizar, frena y pulsa F. Al llegar al borde de la localidad, o con Intro en un helipuerto o un aeropuerto, eliges destino y haces la travesía: allí, las flechas llevan el rumbo y la altitud, "
                        "Tabulador es el piloto automático, Intro dice cómo va el vuelo, la N lo acelera y F1 lo explica. La H, en el aparato, habla con la torre de control. Con el vuelo real quitado en Opciones, se vuela siempre a la misma altura e Intro en un helipuerto te lleva de un salto")),
        (tr("En el mar"), tr("los barcos se llevan siempre a mano: izquierda y derecha giran el timón y se anuncia el rumbo. Intro junto a un muelle sirve para atracar")),
    ],
}

TUTORIAL = [
    (tr("Narrador"), tr("Tutorial. Puedes saltarlo con Escape y repetir cualquier frase con la flecha arriba. Todas las teclas están siempre en la ayuda, con F1.")),
    (tr("Narrador"), tr("Este juego se juega solo con el oído. Usa auriculares: lo que suena a tu derecha está a tu derecha, y lo que suena apagado está detrás de ti.")),
    (tr("Narrador"), tr("A pie te mueves con las flechas. Por defecto, arriba camina hacia el norte, abajo hacia el sur, derecha al este e izquierda al oeste. Mantén Mayúsculas para correr.")),
    (tr("Narrador"), tr("La ciudad es una cuadrícula: las calles van de oeste a este y las avenidas de sur a norte. Hay un cruce cada 90 metros. Tus pasos suenan distinto en la acera, en el asfalto, en el césped y en la arena.")),
    (tr("Narrador"), tr("Pulsa C en cualquier momento para saber dónde estás. Pulsa Tabulador para recorrer con el radar lo que tienes cerca: cada cosa suena desde su posición y se anuncia con su distancia.")),
    (tr("Narrador"), tr("Las teclas W, A, S y D son tu bastón: dicen qué hay en cada dirección y a qué distancia está la pared.")),
    (tr("Narrador"), tr("Cada tipo de lugar tiene su propio sonido, que oirás al acercarte. Puedes aprenderlos todos en el menú Aprender los sonidos. Ante una puerta, pulsa Intro para entrar.")),
    (tr("Narrador"), tr("Para ir a un sitio, pulsa L, elige el lugar y pulsa Intro. El GPS te dirá por dónde ir y una baliza sonará en la dirección que debes seguir. Con G repites la indicación.")),
    (tr("Narrador"), tr("En los cruces suena el semáforo: un tictac rápido significa que puedes cruzar la calle andando hacia el norte o el sur. Un pío lento, que puedes cruzar la avenida hacia el este o el oeste.")),
    (tr("Narrador"), tr("Con F subes a un vehículo. En conducción asistida el coche sigue su carril él solo: tú aceleras con flecha arriba, frenas con flecha abajo y, antes de cada cruce, pulsas izquierda o derecha si quieres girar. Un pitido te avisa de los coches que tienes delante.")),
    (tr("Narrador"), tr("Si te metes en líos, pulsa Q para fijar al enemigo: oirás un tono que sale de donde está. Espacio ataca, R recarga y Z usa un botiquín. Desde un vehículo también puedes disparar sin bajarte: la Q fija igual y Control dispara, con un arma de fuego en la mano.")),
    (tr("Narrador"), tr("Más allá de Puerto Bravo hay otra ciudad, San Lucero, dos pueblos, Villaseca y Cala Brava, y un mar con una isla. Se llega por carretera con un vehículo, en autobús desde la estación o en barco desde un embarcadero. Por carretera, conduce hasta una salida de la ciudad y, sin bajarte, pulsa Intro. El GPS sabe guiarte entre localidades.")),
    (tr("Narrador"), tr("Para aprenderte una ciudad sin moverte, pulsa F9: el explorador de mapa mueve un cursor de cruce en cruce y te dice qué hay en cada uno.")),
    (tr("Narrador"), tr("Puedes trabajar con un taxi, repartir pizzas, conducir ambulancias, autobuses y camiones, pescar, correr carreras, comprar casas, negocios, coches y barcos, o jugarte el dinero en el casino. El móvil, con la tecla M, lo reúne todo.")),
    (tr("Narrador"), tr("Si tienes un mando de Xbox o de PlayStation, conéctalo: el juego lo reconoce solo, vibra con lo que pasa y la ayuda te dice qué hace cada botón.")),
    (tr("Narrador"), tr("¿No recuerdas qué hace una tecla? Pulsa Control F1: cada tecla que pulses te dirá lo que hace, sin hacerlo. Escape vuelve al juego.")),
    (tr("Narrador"), tr("Eso es todo. Explora a tu ritmo: nadie te obliga a seguir la historia. Bienvenid[o|a] a Puerto Bravo.")),
]

# Las teclas de cuando se recorre por dentro una casa, un local o una tienda. No se pueden cambiar: van aparte de las del juego.
TECLAS_RECORRIDO = [
    (tr("Flecha izquierda y flecha derecha"), tr("ir a la habitación, la sala o el pasillo de al lado. Se oyen tus pasos hacia ese lado y el juego dice adónde llegas")),
    (tr("Intro"), tr("usar el sitio donde estás. En la cocina de casa, guardar la compra, abrir la nevera o la despensa y cocinar. En un pasillo de una tienda de comida, ver sus productos: "
              "Intro o flecha derecha echa uno a la cesta y flecha izquierda lo devuelve. En la caja, pagar la cesta. Trabajando detrás del mostrador, en el mostrador atiendes al cliente "
              "y en cada sección coges lo que pide: Intro o flecha derecha coge uno y flecha izquierda lo devuelve")),
    ("C", tr("en una tienda de comida, qué llevas en la cesta y cuánto suma. Trabajando detrás del mostrador, qué pide el cliente, qué llevas y las tareas pendientes. Con mando, X o Cuadrado")),
    ("F1", tr("dónde estás, qué hace Intro ahí y adónde hay que ir para que te atiendan")),
    (tr("Re Pág y Av Pág"), tr("repasan los mensajes, como fuera; con Control, al primero y al último, y con Mayúsculas, los de los demás jugadores y del servidor. "
                               "Desde la 1.8.5")),
    (tr("Escape"), tr("salir. En una tienda de comida, con algo en la cesta, pregunta antes qué haces con ella: pagar, dejarla, llevártela sin pagar o seguir comprando. "
                      "Trabajando detrás del mostrador, primero avisa, y otro Escape seguido termina la jornada")),
]

# Las teclas de la cabina de un tren o de un tranvía (ferrocarril.py). Van aparte de las del juego, como las de recorrer un local.
TECLAS_CABINA = [
    (tr("Flecha arriba"), tr("un punto más de tracción en el manipulador, o un punto menos de freno. Con las puertas abiertas no hay tracción")),
    (tr("Flecha abajo"), tr("un punto menos de tracción y, pasado el neutro, un punto más de freno")),
    (tr("Espacio"), tr("freno de emergencia. Con el vehículo parado, otra pulsación lo quita")),
    ("H", tr("la bocina del tren, o la campana del tranvía. Tócala antes de cada paso a nivel y si hay algo en la vía")),
    ("P", tr("abre y cierra las puertas, con el vehículo parado en el andén")),
    ("A", tr("da por megafonía el aviso de la próxima parada")),
    (tr("Intro"), tr("la velocidad, el límite, el manipulador, la próxima parada y cómo vas de horario")),
    ("W", tr("solo la velocidad y el límite")),
    (tr("Tabulador"), tr("lo que viene por delante: señales, curvas, pasos a nivel y el andén, con su distancia")),
    ("T", tr("la hora y el horario: cuándo llegas a la próxima parada y si vas adelantado o retrasado")),
    (tr("Inicio"), tr("llama al puesto de mando: para pedir paso ante una señal averiada, avisar de un viajero que se encuentra mal o repetir el último aviso")),
    ("F1", tr("cómo se conduce")),
    (tr("Escape"), tr("el menú de la cabina, para bajarte con el vehículo parado")),
]
# Las teclas al conducir la carretera entre localidades (1.8.6, issue 156, carretera_viaje.py). F1 las dice dentro.
TECLAS_CARRETERA = [
    (tr("Flecha arriba"), tr("acelera")),
    (tr("Flecha abajo"), tr("frena; Espacio también")),
    (tr("Flechas izquierda y derecha"), tr("cambian de carril: el de la derecha es el lento y, en las carreteras de un carril, a la izquierda está el contrario")),
    (tr("Tabulador"), tr("pone y quita el piloto automático, que lleva la velocidad, respeta el límite y adelanta cuando puede")),
    ("N", tr("con el piloto automático puesto, acelera el viaje")),
    ("P", tr("pide parar en la próxima parada del camino")),
    ("B", tr("pone y quita el freno motor, para las bajadas largas con carga")),
    ("F", tr("te aparta al arcén para bajarte a explorar a pie, por el carril derecho y despacio; con el piloto, se lo pide")),
    (tr("Mayúsculas P"), tr("sube y baja las ventanillas")),
    ("H", tr("la bocina")),
    ("T", tr("la hora, el día y el cielo que hace")),
    ("V", tr("cómo estás: la salud, el dinero y lo que llevas; con Mayúsculas, el hambre, la sed y el sueño")),
    ("R", tr("la emisora siguiente; con Mayúsculas, apaga la radio. Alt R vuelve a la anterior, y Alt con el punto o la coma cambia la canción de Mi música")),
    (tr("Intro"), tr("cómo va el viaje: tramo, velocidad, límite, carril, lo que hay delante y lo que queda")),
    ("F1", tr("cómo se conduce la carretera")),
    (tr("Escape"), tr("el menú del viaje: seguir, dar la vuelta o lo que llevas")),
]
# Las teclas de los juegos del tiempo libre (1.8.0): billar, dardos, bolos, golf, tenis, pulsos, caballos, caza y carreras
# deportivas. Son las de las demás pantallas del juego, así que con el mando ya tienen botón (mando.PANTALLA). Dentro de
# cada juego, F1 las dice. Las comunes valen en todos.
TECLAS_OCIO = {
    "comunes": [
        (tr("Tabulador"), tr("cómo va la partida: el marcador, lo que queda y quién tira")),
        ("N", tr("la situación: qué tienes delante, la distancia, el viento o lo último que has oído")),
        ("F1", tr("estas teclas")),
        (tr("Escape"), tr("dejarlo a medias: si había apuesta, la pierdes")),
    ],
    "billar": [
        (tr("Flecha arriba y flecha abajo"), tr("elegir a qué bola tiras: el juego dice hacia qué tronera va y si el tiro es fácil o difícil")),
        (tr("Flecha izquierda y flecha derecha"), tr("apuntar: el tono suena del lado hacia el que tienes que girar, más agudo cuanto más cerca, y da un toque doble cuando estás bien")),
        (tr("Intro"), tr("empezar a apuntar, fijar la puntería y, con el barrido de la fuerza, golpear cuando suene el toque doble")),
    ],
    "dardos": [
        (tr("Flecha arriba y flecha abajo"), tr("elegir a qué zona de la diana tiras: cuanto más vale, más pequeña")),
        (tr("Flecha izquierda y flecha derecha"), tr("apuntar a un lado o a otro, con el tono")),
        (tr("Intro"), tr("empezar a apuntar, fijar la puntería y lanzar cuando el barrido de la altura dé el toque doble")),
    ],
    "bolos": [
        (tr("Flecha izquierda y flecha derecha"), tr("apuntar hacia los bolos, con el tono")),
        (tr("Intro"), tr("coger la bola, fijar la puntería y lanzarla cuando el barrido de la fuerza dé el toque doble")),
    ],
    "golf": [
        (tr("Flecha arriba y flecha abajo"), tr("elegir palo, con lo que alcanza cada uno. En el green, solo el putter")),
        (tr("Flecha izquierda y flecha derecha"), tr("apuntar hacia la bandera, con el tono. Con viento, la N dice cuántos toques compensar")),
        (tr("Intro"), tr("empezar a apuntar, fijar la puntería y golpear cuando el barrido de la fuerza dé el toque doble")),
    ],
    "tenis": [
        (tr("Flecha izquierda, flecha arriba y flecha derecha"), tr("golpear justo después del bote: izquierda, de revés; arriba, una volea por el centro; derecha, de derecha. Hay que acertar el lado por el que llega")),
        (tr("Intro"), tr("sacar, cuando te toca")),
    ],
    "pulsos": [
        (tr("Intro"), tr("empujar, a la vez que el golpe del ritmo. A destiempo pierdes fuerza. El golpe suena más agudo cuanto más ganas")),
    ],
    "caballos": [
        (tr("Intro"), tr("cómo van: los tres primeros y tu caballo")),
    ],
    "caza": [
        (tr("Flecha izquierda y flecha derecha"), tr("girarte. Cuando miras hacia lo último que has oído, suena el toque doble")),
        (tr("Flecha arriba"), tr("acercarte despacio a lo último que has oído. Si te oye, huye")),
        (tr("Flecha abajo"), tr("agacharte o levantarte: agachado haces menos ruido")),
        ("D", tr("el reclamo: lo que acude a él se acerca y se oye más")),
        (tr("Intro"), tr("disparar hacia donde miras")),
    ],
    "pruebas": [
        (tr("Flecha izquierda y flecha derecha"), tr("avanzar, una y otra a ritmo: zancadas, pedaladas o brazadas. Repetir la misma te hace perder el paso")),
        (tr("Flecha arriba"), tr("apretar un rato, gastando fuerzas. Nadando, respirar")),
        (tr("Flecha abajo"), tr("aflojar un rato para recuperar fuerzas")),
        (tr("Intro"), tr("en un triatlón, cambiar de tramo en la transición")),
    ],
    # el ajedrez, el karaoke y el concurso de pesca de los torneos (1.8.3, mesa_ajedrez.py, karaoke.py y torneos.py)
    "ajedrez": [
        (tr("Flechas"), tr("recorrer el tablero casilla a casilla: dice la casilla y lo que hay; suena más aguda cuanto más arriba y desde su lado")),
        (tr("Intro"), tr("coger una pieza tuya, que dice adónde puede ir, y moverla a la casilla en la que estás; en la misma casilla, soltarla")),
        (tr("Escape"), tr("soltar la pieza cogida; sin pieza, pulsado dos veces, rendirte")),
        (tr("Tabulador"), tr("el material de cada uno, lo comido, la jugada y de quién es el turno")),
        ("N", tr("la última jugada, si hay jaque y dónde estás")),
        ("D", tr("tus piezas y las suyas, con sus casillas")),
        ("F1", tr("estas teclas")),
    ],
    "bingo": [
        (tr("Intro"), tr("cantar lo que se juega ahora: línea, cuando tienes una fila entera, o bingo, cuando tienes el cartón entero")),
        (tr("Espacio"), tr("marcar la última bola en tus cartones, si la opción del bingo dice que lo marcas tú")),
        ("N", tr("la última bola y cuántas van")),
        ("D", tr("lo que te falta en cada fila de todos tus cartones")),
        (tr("Flecha arriba y flecha abajo"), tr("pasar de un cartón a otro: dice lo que te falta en ese")),
        (tr("Flecha izquierda"), tr("las últimas bolas que han salido")),
        (tr("Flecha derecha"), tr("pedir al locutor que espere, y seguir")),
        (tr("Tabulador"), tr("qué se juega ahora, lo que paga y lo que llevas ganado")),
        ("F1", tr("estas teclas")),
        (tr("Escape"), tr("pulsado dos veces, dejar la partida: lo pagado no se devuelve")),
    ],
    "karaoke": [
        (tr("Flecha izquierda, flecha arriba, flecha abajo y flecha derecha"), tr("la nota que acaba de sonar: izquierda, la grave; arriba o abajo, la del centro; derecha, la aguda")),
        (tr("Tabulador"), tr("las notas que llevas acertadas")),
        ("F1", tr("estas teclas")),
        (tr("Escape"), tr("dejar la canción a medias")),
    ],
    "pesca": [
        (tr("Intro"), tr("tirar de la caña cuando pican (también con Espacio); si tiras antes, espantas al pez")),
        (tr("Tabulador"), tr("los kilos que llevas, tu puesto y el tiempo que queda")),
        ("F1", tr("estas teclas")),
        (tr("Escape"), tr("dejar el concurso")),
    ],
    # golpes, oficios y encargos (1.8.3): el duelo a navaja (duelos.py), la grabación por capas (grabaciones.py) y los juegos
    # de oído de los rituales del oficio y las asignaturas sueltas (rituales.py)
    "duelo": [
        (tr("Flecha izquierda, flecha derecha y flecha arriba"), tr("parar el acero que suena por ese lado; flecha abajo también para lo de arriba")),
        (tr("Flechas"), tr("después de parar, atacar por el hueco que suena")),
        (tr("Tabulador"), tr("el aguante que os queda a los dos")),
        ("F1", tr("estas teclas")),
        (tr("Escape"), tr("rendirte")),
    ],
    "grabacion": [
        (tr("Flechas izquierda y derecha"), tr("rebobinar y adelantar unos segundos")),
        (tr("Flechas arriba y abajo"), tr("aislar una capa: todo, voces, motor, pasos o fondo")),
        (tr("Inicio"), tr("pausar o seguir; también Espacio")),
        (tr("Intro"), tr("apuntar una pista cuando la acabas de oír bien")),
        ("N", tr("las pistas que llevas")),
        (tr("Tabulador"), tr("el segundo de la grabación y la capa que escuchas")),
        ("F1", tr("estas teclas")),
        (tr("Escape"), tr("terminar de escuchar y decir qué pasó")),
    ],
    "oido": [
        (tr("Intro"), tr("cuando suena la señal (también con Espacio); si te adelantas, pierdes la ronda. En el compás, a cada golpe")),
        (tr("Flechas izquierda y derecha"), tr("en la carrera, alternando, para empujar")),
        (tr("Flechas"), tr("en la serie, repetir los sonidos en el orden en que sonaron")),
        (tr("Tabulador"), tr("cómo vas")),
        ("F1", tr("estas teclas")),
        (tr("Escape"), tr("dejarlo")),
    ],
}
# Las teclas de las ceremonias de la iglesia (1.8.1): la misa, la confesión, la boda, la procesión, el ensayo del coro, los
# bautizos y los funerales (menus_iglesia.py). Los momentos en que se participa son un menú pequeño, con sus teclas de siempre.
# Las teclas de los juegos de la consola de casa (issue 60, menus_vida_prot.py): el de ritmo y el de esquivar.
TECLAS_CONSOLA = [
    (tr("Flechas izquierda, arriba y derecha"), tr("en el de ritmo, el lado de la nota que acaba de sonar: izquierda, centro o derecha")),
    (tr("Flechas izquierda y derecha"), tr("en el de esquivar, cambiar de carril; arriba o abajo dice en qué carril vas")),
    (tr("Tabulador"), tr("la ronda y los puntos que llevas")),
    ("F1", tr("estas teclas")),
    (tr("Escape"), tr("dejar la partida")),
]
TECLAS_CEREMONIA = [
    (tr("Intro"), tr("pasar al momento siguiente sin esperar")),
    ("N", tr("repetir lo último que se ha dicho")),
    (tr("Tabulador"), tr("en qué momento de la ceremonia estás y cuántos quedan")),
    ("F1", tr("estas teclas")),
    (tr("Escape"), tr("salir antes de que acabe. En un momento de elegir, Escape es no hacer nada y la ceremonia sigue")),
]
# Las teclas de las escenas por partes del estadio, la universidad y la biblioteca (1.8.1): un partido, una clase, un examen,
# la graduación, la fiesta de la facultad o un capítulo de un audiolibro (ciudad_viva.py).
TECLAS_ESCENA = [
    (tr("Intro"), tr("pasar al momento siguiente sin esperar, o a la parte siguiente del libro")),
    ("N", tr("repetir lo último que se ha dicho")),
    (tr("Tabulador"), tr("en qué momento estás y cuántos quedan")),
    ("F1", tr("estas teclas")),
    (tr("Escape"), tr("salir antes de que acabe. En un momento de elegir, Escape es no hacer nada y todo sigue")),
]
# En un partido desde la grada del Estadio Municipal (menus_grada.py): las de la escena y, además, las de la grada.
TECLAS_GRADA = TECLAS_ESCENA + [
    ("V", tr("tocar la vuvuzela, si la has comprado en la puerta del estadio")),
    ("G", tr("el menú de la grada: tocar la vuvuzela, lanzar algo al campo o montar un altercado")),
]
# Las teclas de los trabajos de la mina, el campo y el ferry (issue 68, faenas.py), y de la travesía en el ferry. Dentro, F1
# dice las de ese trabajo.
TECLAS_FAENA = [
    (tr("Tabulador"), tr("cómo vas y qué toca ahora")),
    ("N", tr("repetir lo último que se ha dicho")),
    ("R", tr("descansar un momento: baja el cansancio. En la mina y en el campo")),
    ("F1", tr("las teclas de ese trabajo")),
    (tr("Escape"), tr("el menú para seguir o dejarlo. En la travesía de pasajero, llegar ya")),
    (tr("Flechas"), tr("en la mina, avanzar por la galería y elegir camino en los cruces siguiendo los martillos; en el tractor, el volante; al varear o vendimiar, moverte bajo la rama; de marinero, las voces de proa, popa, babor y estribor; en el puente, el telégrafo y el timón")),
    (tr("Flecha abajo"), tr("en la mina, apartarte de un entibado que cruje, correr al refugio antes de la pega y retirarte del grisú")),
    (tr("Espacio"), tr("perforar y picar en la mina, varear o cortar el racimo, echarte un saco al hombro, trincar los coches y lanzar la estacha en el ferry. Con grisú, nunca")),
    (tr("Intro"), tr("cargar una palada, dar la vuelta en la cabecera, recoger la manta o vaciar el cubo, dejar el saco en el remolque, subir la rampa y atender a un pasajero; en la travesía de pasajero, el momento siguiente")),
    ("H", tr("en el puente del ferry, la bocina")),
    ("A", tr("en el puente del ferry, la megafonía")),
    ("W", tr("en el tractor y en el puente, cómo vas de velocidad o de rumbo")),
]
# Las teclas del juicio y de las escenas de la cárcel (1.8.1, menus_justicia.py): el juez de guardia, el juicio, el ingreso,
# la salida, una pelea, el locutorio y la fuga. Son las mismas que las de las ceremonias de la iglesia.
TECLAS_JUSTICIA = [
    (tr("Intro"), tr("pasar al momento siguiente sin esperar")),
    ("N", tr("repetir lo último que se ha dicho")),
    (tr("Tabulador"), tr("en qué momento estás y cuántos quedan")),
    ("F1", tr("estas teclas")),
    (tr("Escape"), tr("salir de la escena. En el juicio, sigue sin ti y se dice la sentencia; en un momento de elegir, Escape es la última opción")),
]
# Las teclas del turno en un taller (issue 72, menus_taller.py): el oficio de mecánico, tu propio taller, tus mejoras y las
# restauraciones. Dentro, F1 las dice.
TECLAS_TALLER = [
    (tr("Intro"), tr("lo que toca: el coche siguiente, el presupuesto, el paso siguiente de desmontar o de montar, probarlo y entregarlo, o la tarea de entre coches")),
    ("C", tr("lo que ha dicho el cliente y lo que toca ahora")),
    ("1", tr("arrancar el motor y escuchar: el golpeteo, el silbido, el fallo de encendido o el chirrido")),
    ("2", tr("una prueba corta por la calle: los frenos, el rodamiento, la caja de cambios y la suspensión")),
    ("3", tr("la máquina de diagnosis, que pita un código de error, si el taller la tiene")),
    ("4", tr("mirar y tocar: la carrocería, las ruedas, las luces y las fugas")),
    ("D", tr("decir qué tiene: eliges la avería")),
    ("E", tr("subir o bajar el coche en el elevador")),
    ("H", tr("la estantería de las herramientas: al moverte suena cada una, e Intro la coge")),
    ("P", tr("la estantería de las piezas")),
    ("G", tr("devolver la herramienta que llevas en la mano a su sitio en la estantería, o a tu caja")),
    ("B", tr("el banco o el carrito: dejar ahí la herramienta de la mano, o coger una que dejaste. Lo que queda fuera al acabar lo ve el jefe, y a domicilio se pierde")),
    ("O", tr("al acabar los coches del turno, pedir horas extra: un coche más, pagado aparte, si el cansancio te deja")),
    (tr("4, ya montado"), tr("repasar el vano del motor por si te dejas una herramienta dentro antes de probarlo")),
    ("A", tr("en un servidor, los avisos de avería de otros jugadores: aceptar uno acaba el turno y el GPS te lleva hasta el coche")),
    ("J", tr("en un servidor, unirte a un compañero de turno con la reparación grande del coche de otro jugador")),
    (tr("Tabulador"), tr("cómo vas: el coche, la fase y los coches que quedan")),
    ("N", tr("repetir lo último que se ha dicho")),
    ("F1", tr("estas teclas")),
    (tr("Escape"), tr("el menú para seguir o dejar el turno")),
]
# Cómo se llama cada juego en la ayuda y en la lista de teclas.
TITULOS_OCIO = {"comunes": tr("En todos los juegos del tiempo libre"), "billar": tr("Billar"), "dardos": tr("Dardos"), "bolos": tr("Bolos"), "golf": tr("Golf"),
                "tenis": tr("Tenis"), "pulsos": tr("Pulsos"), "caballos": tr("Carreras de caballos"), "caza": tr("Caza"), "pruebas": tr("Carreras deportivas"),
                "ajedrez": tr("Ajedrez"), "bingo": tr("Bingo"), "karaoke": tr("Karaoke"), "pesca": tr("Concurso de pesca de los torneos"),
                "duelo": tr("Duelo a navaja"), "grabacion": tr("Escuchar una grabación por capas"), "oido": tr("Juegos de oído de los rituales y las asignaturas")}

INTRO = [
    (tr("Narrador"), tr("Puerto Bravo. Una ciudad de mar, con un puerto que nunca duerme y una playa que nunca descansa.")),
    (tr("Narrador"), tr("Te llamas Dani Roca. Hace tres años te condenaron por un robo que no cometiste. Esta mañana se han abierto las puertas de la prisión de Monteferro.")),
    (tr("Narrador"), tr("El autobús te deja en el Barrio Viejo, donde te criaste. Llevas cincuenta euros, un botiquín y un petate. Tu tía Encarna te espera en su bar, La Gaviota, unos metros al este por la Calle Mayor.")),
]

# El glosario de Aprender los sonidos: (archivo, nombre, explicación) de los más importantes, en el orden en que conviene
# aprenderlos. Los nombres, las explicaciones y ese orden están en el catálogo de sonidos, que es el único sitio donde se escriben.
SONIDOS = [(s, catalogo_sonidos.nombre(s), catalogo_sonidos.describir(s)) for s in catalogo_sonidos.IMPORTANTES]
