"""Entidades del mundo: jugador, vehículos, personas y objetos."""
from .i18n import tr
import math
import random

from .estado_loteria import EstadoLoteria
from .estado_encargos_red import EstadoEncargosRed
from .estado_deterioro import EstadoDeterioro
from .presente_pausa import EstadoPresente
from .estado_votar import EstadoVotar
from .estado_bano import EstadoBano
from .estado_muelle import EstadoMuelle
from .estado_esquiva import EstadoEsquiva
from .estado_gente_conocida import EstadoGenteConocida
from .estado_carretera import EstadoCarretera, EstadoContrabando
from .estado_contenido import EstadoContenido
from .ficha_partida import EstadoFichaPartida
from .estado_suenos_noche import EstadoSuenosNoche
from .estado_funeraria import EstadoFuneraria
from .estado_marli import EstadoMarli
from .estado_vida_civica import EstadoEmergencias, EstadoInformante, EstadoJuicios, EstadoPeriodismo
from .estado_estilos import EstadoEstilos
from .estado_cursos_vacaciones import EstadoCursos, EstadoVacaciones, EstadoViajesFamilia
from .estado_familia_mas import EstadoAbuelos, EstadoNietos, EstadoNineraFija
from .estado_vida_comun import EstadoPrisionFuera, EstadoVidaEnCasa
from .estado_relaciones import EstadoAdicciones, EstadoComplices, EstadoPadrinos, EstadoParejaDia, EstadoParejaViva
from .estado_naturaleza import EstadoNaturaleza
from .estado_ganaderia import EstadoApicultura, EstadoGanaderia, EstadoRiesgosCampo
from .estado_campo_vida import EstadoCampoVida
from .estado_campo_crimen import EstadoCampoConflictos, EstadoCampoCrimen
from .estado_prestigio import EstadoPrestigio
from .estado_grada import EstadoGrada
from .estado_temblores import EstadoTemblores
from .estado_asociacion import EstadoAsociacion
from .estado_grupo import EstadoGrupo
from .estado_locales_perdidos import EstadoLocalesPerdidos
from .estado_banda_ajena import EstadoBandaAjena
from .estado_almacenes import EstadoAlmacenes
from .estado_ampliar import EstadoAmpliaciones, EstadoAtaudes, EstadoCabina, EstadoCuentaNegocio
from .estado_policia_equipo import EstadoPoliciaEquipo
from .estado_policia_pruebas import EstadoPoliciaPruebas
from .estado_agresion_social import EstadoAgresionSocial
from .estado_campo import EstadoAgronomia, EstadoAgroindustria, EstadoAguaCampo, EstadoCertificacionCampo, EstadoHuerto, EstadoRegistroProductos, EstadoSanidadCultivos
from .estado_despensa_campo import EstadoDespensaCampo
from .estado_caza import EstadoCazaFurtiva, EstadoCazaMayor, EstadoEncargosCaza, EstadoRastreoCaza
from .estado_oficios_oido import EstadoEmpresaOficio, EstadoOficiosOido
from .estado_vida_honrada import EstadoCharlaPasajeros, EstadoLicitaciones, EstadoPlantillaOficina, EstadoPuestoMercado
from .estado_evolucion import (EstadoApagones, EstadoCasaHijos, EstadoBandaNegocios, EstadoBandaViva, EstadoBandaEncargos, EstadoProteccionVecinos, EstadoSaludVida, EstadoMovilVivo, EstadoFiestasMas, EstadoCarnes, EstadoOficiosJugados, EstadoDeportes, EstadoMetas, EstadoAlquiler, EstadoFamiliaProta, EstadoReglasMundo, EstadoRoboCasas, EstadoBajosFondos, EstadoHeridas, EstadoNegociosVivos, EstadoPescaMas, EstadoCiudadMas, EstadoVidaMas, EstadoMundoVida, EstadoSonidoMas, EstadoHistoriaMas, EstadoAdultosCiudad, EstadoClientela, EstadoNegociosMas, EstadoArsenal, EstadoAscensos, EstadoAvisos, EstadoIntereses, EstadoPlazosFijos, EstadoRiesgoBanco, EstadoNumerosArmas, EstadoBolsasCompra, EstadoDesgaste, EstadoJoyas, EstadoMascotasMas, EstadoMercado, EstadoLlamarEncargado, EstadoMercadoPrecios,
                               EstadoMundoAbierto, EstadoNegocios, EstadoSedes, EstadoSeguridad, EstadoTalentos, EstadoTallerArmas, EstadoTratosHampa)
from .alarma_golpes import EstadoAlarmaGolpes
from .mal_aparcado import EstadoMalAparcado
from .localidades_mods import EstadoLocalidades
from .aspecto_vehiculos import EstadoAspecto
from .estado_acuicultura import EstadoAcuicultura
from .estado_cocina_negocios import EstadoCocinaNegocios, EstadoEncargosComida
from .estado_conservera import EstadoConservera
from .estado_litoral import EstadoLitoral
from .estado_mar import EstadoCapturas, EstadoMarAbierto, EstadoPiratas
from .estado_bosque import EstadoBosque
from .estado_silvicultura import EstadoSilvicultura
from .estado_maquinaria_campo import EstadoMaquinariaCampo
from .estado_servicios_rurales import EstadoServiciosRurales
from .estado_emergencias_campo import EstadoEmergenciasCampo
from .estado_farmacia_clinica import EstadoFarmaciaClinica
from .estado_avisos_movil import EstadoContestado, EstadoMovimientos
from .cuentas import Cuenta
from .estado_criptas import EstadoCriptas
from .estado_ring_calle import EstadoRingCalle
from .estado_reglas import EstadoAccionesLugar, EstadoSucesosFases
from .estado_calle_cielo import EstadoCaptura, EstadoMascaras
from .estado_comisaria import EstadoTurnoComisaria
from .estado_tiendas_casa import EstadoEstabloCasa, EstadoPatioCasa, EstadoTiendasCasa, EstadoVentaPatio
from .estado_proteccion import EstadoProteccion
from .subsistemas import Estado


class Jugador:
    dinero = Cuenta("dinero")           # lo que llevas y lo del banco: números normales, pero cada cambio se puede oír (cuentas.py)
    banco = Cuenta("banco")

    @property
    def blindaje(self):
        """Lo que aguanta la protección que llevas puesta, en total (estado_proteccion.py)."""
        return self.proteccion.total()

    @blindaje.setter
    def blindaje(self, n):
        self.proteccion.poner_total(n)

    def __init__(self):
        self.x = 0.0
        self.y = 0.0
        self.rumbo = 0.0
        self.salud = 100.0
        self.salud_max = 100.0
        self.mapa = "puerto_bravo"
        self.banco = 0
        self.barcos = []            # [{"modelo", "salud", "nombre", "en": id del embarcadero}]
        self.barco_actual = None    # barco con el que has zarpado (None si es alquilado o robado)
        self.pescado = []           # [{"nombre", "valor"}]
        self.loteria = EstadoLoteria()   # la lotería: boletos, bote y sorteos (estado_loteria.py; issue 102, 1.8.5)
        self.encargos_red = EstadoEncargosRed()   # los pagos cobrados de otros jugadores en un servidor (encargos_red.py, 1.8.9)
        self.presente = EstadoPresente()  # el día en que dejaste el presente para ir a otra época (presente_pausa.py, foro 965)
        self.votar = EstadoVotar()       # tu voto y la mesa electoral en las elecciones de ahora (votar.py, issue 114)
        self.bano = EstadoBano()         # las ganas de ir al baño (bano.py, issue 114)
        self.movimientos = EstadoMovimientos()   # los últimos movimientos de tu dinero (dinero_movimientos.py)
        self.contestado = EstadoContestado()     # lo que has contestado en «Por contestar» (por_contestar.py)
        self.muelle = EstadoMuelle()     # lo que has dicho hoy en lo que publican los tuyos (muelle_gente.py, foro 979)
        self.esquiva = EstadoEsquiva()   # lo tuyo con la persona que no se deja conquistar (esquiva.py, foro 999 a 1001)
        self.joyas = EstadoJoyas()       # las joyas que llevas puestas y las que has regalado (joyas_puestas.py, foro 1012)
        self.arsenal = EstadoArsenal()   # el armero de tu banda y el equipo de cada uno (arsenal_banda.py, foro 1012)
        self.taller_armas = EstadoTallerArmas()   # el taller de armas por modelos (taller_modelos.py, foro 1012)
        self.ascensos = EstadoAscensos()  # quién espera un ascenso que no cabe (ascensos.py, foro 1013)
        self.avisos = EstadoAvisos()     # el parte de la noche y los retos de la semana (avisos_juego.py, 1.8.5)
        self.apagones = EstadoApagones()  # el apagón de hoy (apagones.py, 1.8.5)
        self.sedes = EstadoSedes()       # las sedes de tu banda en el mapa (sedes_banda.py, foro 1013)
        self.seguridad = EstadoSeguridad()   # la seguridad contratada y los almacenes ampliados (seguridad_privada.py, 1.8.5)
        self.talentos = EstadoTalentos()     # los talentos de tus habilidades (habilidades_mas.py, 1.8.5)
        self.mascotas_mas = EstadoMascotasMas()   # tu perro que espera o vigila, su salud y tu gato (mascotas_mas.py)
        self.ninera_fija = EstadoNineraFija()     # la niñera que viene cada día, lo que le debes y lo que te pide (ninera_fija.py)
        self.nietos = EstadoNietos()              # los hijos de tus hijos, los que cuidas y lo que te piden (nietos.py)
        self.abuelos = EstadoAbuelos()            # quién se ha quedado con tus hijos unos días (abuelos_cuidan.py)
        self.casa_hijos = EstadoCasaHijos()       # las casas que les has dado a tus hijos mayores (casa_hijos.py)
        self.desgaste = EstadoDesgaste()     # armas sucias y averías de tus locales (desgaste.py)
        self.mercado_vivo = EstadoMercado()  # lo que has vendido estos días (mercado_vivo.py)
        self.aspecto_vehiculos = EstadoAspecto()   # tus descripciones de los vehículos que tienes en la calle de un servidor (aspecto_vehiculos.py)
        self.alarma_golpes = EstadoAlarmaGolpes()  # la policía que aún no sabe de tu atraco y lo que cuesta despistarla (alarma_golpes.py)
        self.mal_aparcado = EstadoMalAparcado()   # tus multas por dejar el vehículo en la calzada y lo que tienes en el depósito municipal (mal_aparcado.py)
        self.patio_casa = EstadoPatioCasa()       # el patio de cada casa tuya (patio_casa.py)
        self.venta_patio = EstadoVentaPatio()     # lo que vendes de tu casa en los mercados y las tiendas (venta_patio.py)
        self.establo_casa = EstadoEstabloCasa()   # el establo de tus casas con terreno (establo_casa.py)
        self.tiendas_casa = EstadoTiendasCasa()   # el calzado que se gasta y lo sucias que están tus casas (estado_tiendas_casa.py)
        self.mascaras = EstadoMascaras()          # con qué te tapas la cara (mascaras.py)
        self.turno_comisaria = EstadoTurnoComisaria()     # tus turnos dentro de la comisaría (turno_comisaria.py)
        self.temblores = EstadoTemblores()        # el último temblor de tierra, el que viene, las réplicas y los daños (temblores.py)
        self.captura = EstadoCaptura()            # si te tiene una banda, y lo que te quitó (captura.py)
        self.plazos_fijos = EstadoPlazosFijos()   # tus plazos fijos del banco (plazos_fijos.py, issue 258)
        self.riesgo_banco = EstadoRiesgoBanco()   # los problemas del banco: rumores, plazos congelados o quiebra (riesgo_banco.py)
        self.numeros_armas = EstadoNumerosArmas()     # qué arma va en cada número (numeros_armas.py)
        self.bolsas_compra = EstadoBolsasCompra()     # las bolsas de tela para la compra (bolsas_compra.py)
        self.banco_intereses = EstadoIntereses()  # lo que te dio el banco la última medianoche (banco_intereses.py, issue 163)
        self.negocios_vida = EstadoNegocios()  # la plantilla, la especialidad y quién falta (negocios_vida.py)
        self.mundo_abierto = EstadoMundoAbierto()  # las localidades que ya se han abierto (mundo_abierto.py)
        self.localidades = EstadoLocalidades()  # las localidades de los mods que has descubierto (localidades_mods.py)
        self.deterioro = EstadoDeterioro()  # el último nivel de deterioro que se te ha dicho (estado_deterioro.py, issue 122)
        self.adultos_ciudad = EstadoAdultosCiudad()   # despedidas y noches para adultos (adultos_ciudad.py, issue 141)
        self.historia_mas = EstadoHistoriaMas()       # origen, relaciones, heredero, casos e historias (historia_mas.py, issue 145)
        self.sonido_mas = EstadoSonidoMas()           # enciclopedia de sonidos, grabadora y oído (sonido_mas.py, issue 144)
        self.mundo_vida = EstadoMundoVida()           # viajes, granja, salidas, sociedad y catástrofes (mundo_vida.py, issue 144)
        self.agronomia = EstadoAgronomia()            # el silo de grano y los pedidos mayoristas (agronomia.py)
        self.sanidad_cultivos = EstadoSanidadCultivos()  # el suelo y las plagas de la parcela (sanidad_cultivos.py)
        self.huerto = EstadoHuerto()                  # el huerto y los frutales de la granja (huerto.py)
        self.agroindustria = EstadoAgroindustria()    # el obrador de la granja (agroindustria.py)
        self.registro_productos = EstadoRegistroProductos()    # el cuaderno de campo (registro_productos.py)
        self.certificacion_campo = EstadoCertificacionCampo()  # la cámara, la inspección y los sellos (certificacion_campo.py)
        self.agua_campo = EstadoAguaCampo()                    # el agua de riego, el tiempo del campo y el seguro de las cosechas (agua_campo.py)
        self.despensa_campo = EstadoDespensaCampo()   # la cesta de la granja y el reparto a restaurantes (despensa_campo.py)
        self.ganaderia = EstadoGanaderia()            # el ganado de la granja: pienso, crías, lo que da, el seguro y la ayuda (ganaderia.py)
        self.apicultura = EstadoApicultura()          # las colmenas de la granja, la miel y la cera (apicultura.py)
        self.riesgos_campo = EstadoRiesgosCampo()     # el equipo de protección del campo y la vacuna del tétanos (riesgos_campo.py)
        self.campo_vida = EstadoCampoVida()           # la casa rural y el prestigio en la cooperativa (campo_vida.py)
        self.campo_conflictos = EstadoCampoConflictos()      # los cuatreros, los jabalíes y el ganado que robas (campo_conflictos.py)
        self.campo_crimen = EstadoCampoCrimen()       # los delitos del campo y la inspección pendiente (campo_crimen.py)
        self.vida_mas = EstadoVidaMas()               # sueño, crédito, seguros, directo, crónicas, tu casa y aficiones (vida_mas.py, issue 144)
        self.ciudad_mas = EstadoCiudadMas()           # cruceros, barrio de moda, aire y compras por internet (ciudad_mas.py, issue 144)
        self.pesca_mas = EstadoPescaMas()             # el vivero de peces (pesca_mas.py, issue 144)
        self.cocina_negocios = EstadoCocinaNegocios()  # el género por ingredientes de tus negocios de comida (cocina_negocios.py)
        self.encargos_comida = EstadoEncargosComida()  # las raciones que te piden otros (encargos_comida.py)
        self.acuicultura = EstadoAcuicultura()        # el estanque de engorde de la lonja (acuicultura.py)
        self.conservera = EstadoConservera()          # la pesca que se cura en el ahumadero (conservera.py)
        self.capturas, self.mar_abierto, self.piratas = EstadoCapturas(), EstadoMarAbierto(), EstadoPiratas()      # el libro de capturas, alta mar y la tripulación (estado_mar.py)
        self.litoral = EstadoLitoral()                # el permiso de marisqueo, lo sacado del litoral y las eras de la salina (litoral.py)
        self.bosque = EstadoBosque()                  # la parcela forestal, sus árboles y la madera (bosque.py)
        self.silvicultura = EstadoSilvicultura()    # lo recogido de tu bosque, lo elaborado y cómo cuidas el monte (silvicultura.py)
        self.maquinaria_campo = EstadoMaquinariaCampo()  # tractor, cosechadora y alquileres de la granja (maquinaria_campo.py)
        self.servicios_rurales = EstadoServiciosRurales()  # el voluntariado del pueblo (servicios_rurales.py)
        self.emergencias_campo = EstadoEmergenciasCampo()  # el aviso de emergencia del campo y las veces que has acudido (emergencias_campo.py)
        self.farmacia_clinica = EstadoFarmaciaClinica()  # el botiquín de casa y lo que has tomado hoy (farmacia_clinica.py)
        self.criptas = EstadoCriptas()                # las bajadas a las criptas del cementerio (criptas.py)
        self.ring_calle = EstadoRingCalle()           # los rings clandestinos que conoces y los que has denunciado (ring_calle.py)
        self.negocios_vivos = EstadoNegociosVivos()   # reseñas, limpieza, críticos y premios de tus negocios (negocios_vivos.py, issue 144)
        self.heridas = EstadoHeridas()                 # dónde te dan, hemorragias, pólvora en la ropa (heridas.py, issue 143)
        self.bajos_fondos = EstadoBajosFondos()       # la cara nueva, condenas por otro, recursos, infiltrados (bajos_fondos.py, issue 143)
        self.robo_casas = EstadoRoboCasas()           # robar en casas con sigilo (robo_casas.py, issue 143)
        self.reglas_mundo = EstadoReglasMundo()       # las reglas del mundo de los datos y los mods (reglas.py, issues 146 a 148)
        self.sucesos_fases = EstadoSucesosFases()     # los sucesos que duran varios días (sucesos_fases.py)
        self.acciones_lugar = EstadoAccionesLugar()   # las acciones de los sitios que has hecho (acciones_lugar.py)
        self.familia_prota = EstadoFamiliaProta()     # tu madre, tus hermanos y tus primos (familia_prota.py, issue 141)
        self.alquiler = EstadoAlquiler()              # lo que tienes alquilado (alquileres.py, issue 141)
        self.metas = EstadoMetas()                    # metas de vida y resúmenes (metas.py, issue 141)
        self.grada = EstadoGrada()                    # la vuvuzela y el veto del estadio (grada.py)
        self.deportes = EstadoDeportes()              # fútbol, surf y tu caballo (deportes.py, issue 141)
        self.oficios_jugados = EstadoOficiosJugados()   # las jornadas de cada oficio que se juega (oficios_jugados.py, issue 141)
        self.carnes = EstadoCarnes()                  # el carné de moto, el de coche y la licencia de armas (carnes.py, issue 141)
        self.fiestas_mas = EstadoFiestasMas()         # Navidad, enamorados, Todos los Santos... (fiestas_mas.py, issue 141)
        self.movil_vivo = EstadoMovilVivo()           # notificaciones, buzón, modos, tono y batería del móvil (movil_vivo.py, issue 141)
        self.salud_vida = EstadoSaludVida()           # enfermedades, seguro médico, muletas y cicatrices (salud.py, issue 141)
        self.banda_viva = EstadoBandaViva()           # la vida de tu banda: relaciones, avisos, romance y chófer (issue 139)
        self.banda_negocios = EstadoBandaNegocios()   # los turnos de los tuyos en tus negocios (banda_negocios.py, 1.8.6)
        self.banda_encargos = EstadoBandaEncargos()   # los tuyos de encargo, su experiencia y el reparto (banda_encargos.py)
        self.proteccion_vecinos = EstadoProteccionVecinos()   # la prensa y la ayuda de los barrios según lo que cobras (proteccion_vecinos.py)
        self.clientela = EstadoClientela()  # clientes, ventas, repartos y avisos de tus negocios (clientela.py, 1.8.6)
        self.llamar_encargado = EstadoLlamarEncargado()  # las llamadas a tus encargados desde el móvil (llamar_encargado.py)
        self.mercado_precios = EstadoMercadoPrecios()  # el mercado de casas, negocios, armas y vehículos (mercado_precios.py)
        self.almacenes = EstadoAlmacenes()  # la gestión de stock: políticas, caja común, almacenes, fletes, limpieza y producción (gestion_locales.py)
        self.negocios_mas = EstadoNegociosMas()  # los negocios nuevos y los botes de las tragaperras (negocios_mas.py, 1.8.6)
        self.carretera = EstadoCarretera()  # el encargo de carga, las cuentas del camionero y el récord del parque de rampas (carretera.py)
        self.contrabando = EstadoContrabando()  # la mercancía escondida en el tráiler, las deudas con las bandas y las trastiendas (contrabando_pesado.py)
        self.contenido = EstadoContenido()  # las liquidaciones, la escena privada y los negocios propios en línea (contenido_red.py)
        self.suenos_noche = EstadoSuenosNoche()  # qué has soñado y cuándo, y tu diario de sueños (suenos_noche.py)
        self.ampliaciones, self.cabina, self.ataudes_distancia, self.cuenta_negocio = EstadoAmpliaciones(), EstadoCabina(), EstadoAtaudes(), EstadoCuentaNegocio()  # tus negocios: lo que montas, la cabina, lo encargado y la cuenta (estado_ampliar.py)
        self.funeraria = EstadoFuneraria()  # el coche fúnebre, el sepulturero, el taller de ataúdes y tu funeraria (issue 168)
        self.tratos_hampa = EstadoTratosHampa()  # tu infiltrado en la comisaría, el abogado de la banda y el casino (tratos_hampa.py)
        self.marli = EstadoMarli()  # Marli, la curandera de Fuentefría, sus protecciones y su historia (marli.py)
        self.plantilla_oficina = EstadoPlantillaOficina()  # tus negocios en la bolsa de la Oficina de Empleo (plantilla_oficina.py)
        self.ficha_partida = EstadoFichaPartida()  # la nota de la partida guardada (ficha_partida.py)
        self.licitaciones = EstadoLicitaciones()  # los concursos grandes de tu empresa (licitaciones.py)
        self.charla_pasajeros = EstadoCharlaPasajeros()  # lo que oyes trabajando de taxista o de repartidor (charla_pasajeros.py)
        self.oficios_oido = EstadoOficiosOido()      # los oficios que se trabajan de oído (oficios_oido.py)
        self.empresa_oficio = EstadoEmpresaOficio()  # tu empresa de uno de ellos (empresa_oficio.py)
        self.puesto_mercado = EstadoPuestoMercado()  # tu puesto en el mercado y tu equipo (puesto_mercado.py)
        self.policia_equipo = EstadoPoliciaEquipo()  # de agente: quién patrulla contigo, la cámara corporal, informes y denuncias (policia_equipo.py)
        self.policia_pruebas = EstadoPoliciaPruebas()      # de agente: las pruebas que llevas para entregar en la comisaría (policia_pruebas.py)
        self.gente_conocida = EstadoGenteConocida()        # con quién de los que conoces te has cruzado hoy (gente_conocida.py)
        self.agresion_social = EstadoAgresionSocial()      # quien de tu vida social murió a tus manos o te tiene miedo (agresion_social.py)
        self.emergencias = EstadoEmergencias()  # las guardias de emergencias y los barrios que te conocen (emergencias.py)
        self.juicios = EstadoJuicios()  # tu carrera en la sala: defensa, fiscal o juez (juicios_orales.py)
        self.informante = EstadoInformante()  # las pruebas que llevas a la redacción y los expedientes (informante.py)
        self.periodismo = EstadoPeriodismo()  # tu trabajo de periodista: temas, crónicas, demandas (periodismo.py)
        self.estilos = EstadoEstilos()  # el estilo de tu banda, de tu vida honrada y de tu policía, y lo que lleva cada uno (estilos.py)
        self.adicciones = EstadoAdicciones()  # las adicciones de la gente de tu vida social: señales, apoyo, terapia (adicciones_pareja.py)
        self.complices = EstadoComplices()  # lo que has hecho con tu gente al margen de la ley (pareja_complice.py)
        self.padrinos = EstadoPadrinos()  # los padrinos y madrinas de tus ceremonias (padrinos.py)
        self.pareja_dia = EstadoParejaDia()    # lo que has vivido cada día con tu pareja, vuestros recuerdos y las charlas (pareja_dia.py)
        self.pareja_viva = EstadoParejaViva()  # los altibajos de tu pareja, si te es infiel, tu banda y tu oficio (pareja_altibajos.py, pareja_banda.py)
        self.prision_fuera = EstadoPrisionFuera()  # cómo estaba lo tuyo al entrar en la cárcel (prision_fuera.py)
        self.vida_en_casa = EstadoVidaEnCasa()    # lo que pasa en casa con tus hijos, los antojos y las invitaciones de tu pareja (vida_en_casa.py)
        self.vacaciones = EstadoVacaciones()      # los días de vacaciones de tu contrato fijo (vacaciones.py)
        self.cursos = EstadoCursos()              # tus cursos del instituto para adultos (cursos_adultos.py)
        self.viajes_familia = EstadoViajesFamilia()   # los viajes con tu pareja y tus hijos (viaje_familia.py)
        self.naturaleza = EstadoNaturaleza()  # tu cuaderno de campo y tus paseos por la naturaleza (naturaleza.py)
        self.encargos_caza = EstadoEncargosCaza()  # el encargo del coto, su avance y la patrulla contra furtivos (encargos_caza.py)
        self.rastreo_caza = EstadoRastreoCaza()  # la pieza localizada para hoy y los rastros de sangre (rastreo_caza.py)
        self.caza_mayor = EstadoCazaMayor()  # los animales jefe, las batidas, los trofeos y los guisos (caza_mayor.py)
        self.caza_furtiva = EstadoCazaFurtiva()  # el mercado negro de la caza y lo que te ha costado (caza_furtiva.py)
        self.asociacion = EstadoAsociacion()  # tu banda en la asociación de bandas: cuota, acuerdos, fondo y congresos (asociacion_bandas.py)
        self.grupo = EstadoGrupo()      # tu grupo pequeño para dar golpes, sin barrios (grupo_golpes.py)
        self.locales_perdidos = EstadoLocalesPerdidos()      # los negocios que te han quitado y puedes recuperar (locales_perdidos.py)
        self.banda_ajena = EstadoBandaAjena()  # la banda ajena en la que has entrado: rango, respeto, compañeros y el golpe (banda_ajena.py)
        self.prestigio = EstadoPrestigio()  # lo que pasa de 100 de prestigio y tu última buena obra (prestigio_vivo.py)
        self.ropa = tr("ropa de calle")
        self.calzado = tr("zapatillas de calle")
        self.vestuario = {}              # lo que tienes: {"prendas", "calzado", "complementos"} (vestuario.py)
        self.walkman = False             # llevas el reproductor encendido: la radio suena también a pie
        self.accesorios = {}             # complementos que llevas: clase (gafas, cadena...) -> nombre
        self.guardaespaldas = 0
        self.hab = {"conduccion": 0.0, "punteria": 0.0, "resistencia": 0.0, "pesca": 0.0}
        self.logros = []
        self.marcadores = []         # tus marcadores: [{"nombre", "nota", "mapa", "x", "y"}] (marcadores.py)
        self.agenda = []             # tus recordatorios: [{"id", "texto", "min", "repite", "lugar"}] (agenda.py, 1.8.3)
        self.agenda_vistos = []      # los avisos de la agenda ya dados, para no repetirlos
        self.perro = ""
        self.perro_hambre = 0.0      # de 0, recién comido, a 100
        self.perro_confianza = 100.0  # de 0 a 100: baja si le haces daño o pasa hambre
        self.perro_en_casa = False
        self.perro_raza = ""         # la raza de tu perro (perros.py, 1.8.4); vacía, mestizo
        self.perro_adiestra = {}     # su adiestramiento: {"nivel": de 0 a 100, "dia", "hoy": sesiones de hoy}
        self.cobro_negocios = "mano"  # mano: te lo traen cada medianoche; banco: te lo ingresan; recoger: se queda en la caja y vas tú
        self.cajas = {}              # lo que espera en la caja de cada negocio cuando cobras yendo tú
        self.animo = 55.0
        self.personaje = "dani"
        self.nombre = tr("Dani")
        self.apellido = tr("Roca")
        self.genero = "h"            # cómo le hablan: "h" en masculino, "m" en femenino
        self.muebles = {}            # lo que has puesto en cada casa tuya: {id de la casa: [muebles]}
        self.voz = "dani"            # un personaje propio: con cuál de las voces de protagonista habla en las escenas
        self.nombre_dicho = ""       # y cómo se pronuncia su nombre, si no es como se escribe
        self.ciudadania = 20.0
        self.jornada_dia = 0
        self.curso_dia = 0
        self.voluntario_dia = 0
        self.reputacion = 0.0
        self.relaciones = {}
        self.turnos_escena = {}      # escenas privadas: por dónde va la rueda de cada tipo de noche y de los relatos de cada persona
        self.ocultos_social = []     # personas de la vida social que has quitado del móvil: no salen hasta que las recuperes
        self.conocidos = []          # gente de la calle que te ha dado su número
        self.intimos = {}            # artículos íntimos (contenido para adultos): preservativos, velas...
        self.its = 0                 # día en que te contagiaste, o 0
        self.semilla = 0             # la suerte propia de esta partida: precios y cómo viene cada día
        self.hambre = 0.0            # vida realista: de 0 a 100
        self.sueno = 0.0
        self.sed = 0.0
        self.suciedad = 0.0          # de 0, recién duchado, a 100
        self.carne_puntos = 12       # puntos del carné de conducir; con 0, retirado
        self.cargos_helicoptero = 0  # helicópteros de la policía que has derribado y aún no has pagado
        self.pareja = ""
        self.sustancias = {}
        self.efectos = []
        self.adiccion = {}
        self.ultima_dosis = {}
        self.territorios = []
        self.barrios_banda = {}      # barrios que una banda te ha quitado: {barrio: banda}
        self.banda = 0               # cuánta gente tienes en tu banda
        self.banda_nombre = ""
        self.alias = ""
        self.cajero_ingresos = [0, 0]   # [día, euros] ingresados hoy en los cajeros: tienen tope al día             # tu mote en la calle como jefe de banda; vacío, te llaman por tu nombre
        self.laboratorios = []       # casas tuyas con laboratorio (contenido para adultos)
        self.material = 0            # tandas de material de laboratorio que te quedan
        self.ciclo = 0               # cuántas veces has vuelto a empezar conservando lo ganado
        self.amenaza = None          # una banda rival ataca un territorio tuyo: {"territorio", "banda", "dia"}
        self.oferta_pacto = None     # una banda te ofrece un pacto: {"banda", "precio", "dia"}
        self.pacto_hasta = 0         # día hasta el que dura el pacto
        self.redada = None           # la policía te aprieta: {"precio", "dia"}
        self.rep_bandas = {}         # cómo te llevas con cada banda: de -100 a 100
        self.foco = 100.0            # medidor del tiempo lento
        self.dia_nevera = -1         # último día que comiste de la nevera de casa
        self.acciones = {}
        self.coste_acciones = {}     # lo que te han costado las acciones que tienes de cada empresa (bolsa.py)
        self.bolsa_ayer = {}         # los precios de ayer, para saber cuánto han cambiado
        self.bolsa_noticias = []     # las últimas noticias de la bolsa
        self.bolsa = {}
        self.gimnasio_dia = 0
        self.proteccion = EstadoProteccion()     # las prendas de protección, puestas y quitadas (proteccion_piezas.py)
        self.dinero = 50
        self.armas = {"punos": {"cargador": 0, "reserva": 0}}
        self.arma = "punos"
        self.objetos = {"botiquin": 1, "ganzua": 0}
        self.puntos_busqueda = 0.0
        self.estrellas = 0
        self.veh = None
        self.agachado = False
        self.t_ataque = 0.0
        self.propiedades = ["casa_abuela"]
        self.garajes = {}
        self.casetes = []
        self.visitados = []
        self.barrios_vistos = []
        self.recordado = []          # recordatorios que el juego ya te ha dado una vez (disparar desde el vehículo...)
        self.pedido = None           # comida a domicilio en camino: {"casa", "cosas", "llega", "estado", "local", "nombre"}
        self.locales_vetados = {}    # locales que has atracado y aún te recuerdan: {lugar: {"hasta": día, "modo": cerrado u hostil}}
        self.proveedores = {}        # lo que te guarda cada proveedor que has asaltado: {lugar: {"asaltado", "veto", "caro"}}
        self.represalias = []        # gente que viene a por ti: [{"cuando", "lugar", "n"}]
        self.banda_gente = []        # la gente de tu banda, uno por uno: [{"id", "n", "g", "punteria", "conduccion", "nervios", "lealtad", "exp", "baja"}] (golpes.py)
        self.saltos = []             # las rampas que has saltado limpio (acrobacias.py)
        self.paracaidas = 0          # los paracaídas que llevas
        self.paracaidismo = {}       # tu mejor puntuación en cada diana: {diana: puntos}
        self.retos = {}              # los retos de las escuelas: {reto: {"m": medalla de 1 a 3, "s": mejor nota}} (escuelas.py)
        self.pecios = []             # lo que has sacado de los pecios: ["pecio:cosa"] (pecios.py)
        self.equipo_buceo = False    # el equipo de buceo con propulsor
        self.estadio = {}            # el Atlético Bravo: {"temporada", "liga", "inicio", "fuerza", "apoyo", "apuestas", "historial", "vistos"} (estadio.py)
        self.universidad = {}        # la universidad: {"carrera", "progreso": {carrera: {...}}, "companeros", "graduados"} (universidad.py)
        self.biblioteca = {}         # la biblioteca: {"carne", "prestados", "multa", "progreso", "leidos", "saber"} (biblioteca.py)
        self.oficios = {}            # la mina, el campo y el ferry: {"hoy": {...}, "parcela": {...}, "huelga": ""} (trabajos_mundo.py)
        self.museo = {}              # los museos: {"oidas", "pistas", "donadas", "fama", "robadas", "expo", "golpe"...} (museos.py)
        self.cementerio = {}         # la tumba del padre: {"oidos": recuerdos oídos, "visitas", "hoy"} (museos.py)
        self.familia = {}            # los hijos: {"hijos": [...], "plan", "embarazo", "adopcion", "alarma"...} (familia.py, 1.8.3)
        self.cesiones = {}           # los negocios cedidos: {"adquirido": {lugar: día}, "cedidos": {lugar: {...}}, "saludo": {...}} (ceder.py)
        self.trucos = {}             # los trucos: {"activos", "marcada", "avisado", "usos", "espiritu", "bajas", "minas", "noticias"...} (trucos.py)
        self.vida_prot = {}          # la vida del protagonista: {"pelo", "barba", "tatuajes", "peso", "forma", "red", "citas", "consola"...} (vida_protagonista.py)
        self.banda_propia = {}       # tu banda como organización: {"sede", "caja", "invertido", "candidatos", "calma", "refundar", "historial", "caidos"} (banda_propia.py, funeraria.py)
        self.espectaculos = {}       # el teatro y los conciertos: {"vistas": [función], "hoy": {...}} (espectaculos.py, 1.8.3)
        self.talleres = {}           # el oficio de mecánico y tus talleres: {"practica", "mios": {lugar: estado}, "arreglados"} (talleres.py)
        self.mundo_cuenta = {}       # lo tuyo del periódico, la tertulia, el seguro de la gota fría y la feria: {"comprados", "dueno", "tapar", "llamada", "parte"...} (mundo_cuenta.py, 1.8.3)
        self.mascotas = {}           # las mascotas perdidas de El Muelle: el aviso, si la buscas y dónde está (mascotas.py, 1.8.3)
        self.social_foro = {}        # el coche de tu pareja, los sueños de la gente y tus contactos de la cárcel (social_foro.py, 1.8.3)
        self.foro_banda = {}         # el precio de la protección, los vehículos prestados y la reserva de la policía: {"proteccion", "prestamos", "reserva"} (foro_banda.py, 1.8.3)
        self.familia_peligro = {}    # tu familia en peligro: {"amenaza", "secuestro", "guardian", "fuera", "peticion"...} (familia_peligro.py, 1.8.3, issue 83)
        self.portatil = {}           # el ordenador portátil y las aplicaciones de tus aparatos: {"modelo", "bateria", "donde", "externa", "apps"...} (portatil.py, 1.8.4)
        self.caos = {}               # el caos: {"deuda", "reclamado", "rencores", "avisado"} (caos.py, 1.8.4, issue 92)
        self.cafeina = {}            # el café y las bebidas energéticas: {"cuerpo", "freno", "tolerancia", "avisos"} (cafeina.py, 1.8.4, foro)
        self.joyeria = {}            # la joyería: {"metales", "piedras", "piezas", "habilidad", "encargos", "hoy", "n"} (joyeria.py, 1.8.4)
        self.constructor = {}        # el modo constructor: {"proyectos", "habilidad", "carga", "pedidos", "prensa", "vendidas", "xy"...} (constructor.py, 1.8.4, issue 91)
        self.golpes_oficios = {}     # golpes, oficios y encargos: reconocimiento, uniformes, casos, sitios, recados, rituales, asignaturas y carreras (golpes_oficios.py, 1.8.3)
        self.poder = {}              # los secretos y favores de los poderosos: {"saber", "favores", "juicio", "venganzas", "testigo"} (poder.py, 1.8.3)
        self.mente = {}              # la mente y la vida que sigue: {"estres", "pens", "habitos", "diario", "gustos", "ropa", "edad", "testamento", "duelo"...} (mente.py, vida_sigue.py, 1.8.3)
        self.mesa = {}               # los juegos de mesa, el karaoke y los torneos: récords, inscripciones y campeones (karaoke.py, torneos.py, 1.8.3)
        self.crimen = {}             # el crimen tiene memoria: {"rivales", "pruebas", "rumores", "familiares", "conspira", "sucesion", "vigilancia", "grupos"...} (crimen_memoria.py, 1.8.3)
        self.explorado = {}          # los tramos de calle pisados: {mapa: ["H,j,i", ...], "_completos": ["mapa:barrio"]} (orientacion.py, 1.8.3)
        self.justicia = {}           # el juicio y la cárcel: {"causa", "preso", "fugado", "contactos", "trato", "sumario", "salida", "certificado"...} (justicia.py)
        self.iglesia = {}            # la vida en las iglesias: {"base": estadísticas confesadas, "penitencia", "coro", "boda", "cepillo", "hoy"...} (iglesias.py)
        self.tactica = {}            # el mercado negro: {"receptadores", "suministro", "mercancia", "vendidos", "ofertas"...} (tactica.py)
        self.lesion = {}             # lo que te ha dejado un atropello: {"id": pierna, brazo, costillas o herida, "hasta": minuto del juego} (vehiculos_calle.py)
        self.limpieza = {}           # el agua limpia: {"zonas": {zona: 0-100}, "bolsa": [basura pescada], "kilos": {zona: kg}, "balneario", "dia"} (limpieza.py)
        self.hangares = {}           # tus plazas de hangar: {campo: {"propia", "naves": [fichas], "pagado": día, "debe": euros}} (vuelo.py)
        self.tributos = {}           # bandas que te pagan por dejarles estar: {banda: {"euros", "hasta"}}
        self.tratos = {}             # último día que negociaste cada cosa con cada banda: {"banda:asunto": día}
        self.banda_paga = "normal"   # lo que cobra tu gente: baja, normal o alta (capo.py)
        self.deposito_hoy = {}       # el efectivo ingresado hoy en el banco: {"dia", "n"}
        self.casino_hoy = {}         # lo blanqueado hoy en fichas del casino
        self.gestor_pend = []        # lo que tiene el gestor: [{"dia", "euros", "bruto", "estafa"}]
        self.alquiladas = {}         # tus casas alquiladas: {casa: {"desde", "renta", "inquilino", "cobrado", "debe"}} (alquiler.py)
        self.quedadas = []           # con quién has quedado, dónde y a qué hora (encuentros.py)
        self.mochila = []            # lo que llevas en la mochila: [{"id", "robado"}] (mochila.py)
        self.mochila_grande = False
        self.almacen = {}            # el armario de cada casa tuya: {casa: {"objetos", "sust", "armas"}}
        self.desguace = {}           # lo vendido en los desguaces: {"ventas": [[día, modelo]], "hoy": {desguace: [día, n]}} (desguace.py)
        self.seguro_desde = 0        # el seguro de tus vehículos: desde qué día cubre; 0, sin contratar (misvehiculos.py)
        self.seguro_pend = []        # lo que el seguro tiene en reparación: [{"ficha", "dia", "franquicia", "avisado"}]
        self.convive = ""            # la persona de tu vida social que vive contigo (contenido para adultos)
        self.convive_casa = ""       # y en cuál de tus casas
        self.convive_desde = 0
        self.convive_hoy = {}        # lo que ya habéis hecho hoy en casa: {cosa: día}
        self.peticion_pareja = None  # algo que te ha pedido quien vive contigo: {"que", "dia", ...}
        self.mudanza = {}            # mudarte a casa de tu pareja: casas que conoces, su propuesta, gastos y normas (mudanza.py, issue 83)
        self.despensa = {}           # lo guardado en la cocina de cada casa tuya: {casa: [{"id" o "plato", "n", "cad": día en que caduca o 0}]}
        self.encima = []             # la comida y la compra que llevas encima, con el mismo formato
        self.cocina_practica = 0.0   # tu mano en la cocina, de 0 a 100: sube con cada plato
        self.reconquista = {}        # las bandas que intentan recuperar tus barrios: fuerzas, lealtades, guardias, treguas y el asalto en curso (reconquista.py)
        self.antecedentes = []       # antecedentes penales: [{"d": día, "g": gravedad de 1 a 3, "t": texto, "c": día en que caduca}] (honrado.py)
        self.contrato = {}           # tu contrato fijo: empleo, puesto, jefe, turnos del periodo, avisos y méritos
        self.titulos = {}            # estudios: {título: {"s": sesiones hechas, "ok": día en que lo conseguiste o 0}}
        self.locales = {}            # los locales que has tomado y lo de llevar en persona los tuyos: {lugar: {"modo", "como", "dueno", "rencor", ...}} (locales.py)
        self.empresa = {}            # cómo llevas cada negocio tuyo: {lugar: {"nivel", "emp", "rep", "precios", "horario", "tapadera", "visto"}}
        self.creditos = []           # créditos e hipotecas: [{"tipo", "lugar", "cuota", "quedan", "prox", "impagos", "atraso"}]
        self.honra = {}              # lo demás de la vida y sus consecuencias: cobros, deudas, fiado, rumores, asuntos pendientes, abogado
        self.policia = {}            # el oficio de policía: {"alta": día, "expulsado": día, "detenciones", "multas", "avisos", "bajas"}
        self.imperio = {}            # los negocios del crimen (imperio.py): locales tuyos, exportación de coches, contrabando, taller de armas y discotecas
        self.cortos = {}             # ventas en corto en la bolsa: {empresa: {"n", "precio", "dia", "garantia"}} (bolsa.py)
        self.bolsa_golpes = {}       # lo que has hecho hoy contra cada empresa: {empresa: [día, veces]} (bolsa.py)
        self.caza = None             # el encargo de cazarrecompensas en curso: a quién buscas, dónde y lo que pagan (recompensas.py)
        self.caza_hechos = {}        # los buscados que ya has entregado: {id: día}, para que no vuelvan enseguida al tablón
        self.arma_guardada = ""      # la que guardaste con la tecla 0 para ir con los puños (combate.enfundar_arma)
        self.baul_epoca = {}         # lo que se quedó en el baúl al cruzar de época y las localidades de otra época ya vistas (epocas.py, 1.8.4)
        self.ocio = {}               # el tiempo libre: licencias, caza sin vender, récords y partidas (ocio.py)
        self.stats = {"muertes": 0, "detenciones": 0, "enemigos": 0, "vehiculos_robados": 0,
                      "metros_pie": 0.0, "metros_coche": 0.0, "dinero_ganado": 0, "misiones": 0,
                      "carreras_taxi": 0, "pizzas": 0, "carreras": [], "tiempo": 0.0, "vendidos": 0}

    # Los nombres de antes de la 1.8.5 (issue 102), por si algún código antiguo los usa: leen y escriben en j.loteria.
    # Lo nuevo usa j.loteria.boletos, .bote, .ultimo y .botes. Como son propiedades, no son atributos sueltos ni se guardan dos veces.
    boletos = property(lambda s: s.loteria.boletos, lambda s, v: setattr(s.loteria, "boletos", v))
    lot_bote = property(lambda s: s.loteria.bote, lambda s, v: setattr(s.loteria, "bote", v))
    lot_ultimo = property(lambda s: s.loteria.ultimo, lambda s, v: setattr(s.loteria, "ultimo", v))
    lot_botes = property(lambda s: s.loteria.botes, lambda s, v: setattr(s.loteria, "botes", v))
    nivel_aviso = property(lambda s: s.deterioro.nivel_aviso, lambda s, v: setattr(s.deterioro, "nivel_aviso", v))     # issue 122, B8c

    def estados(self):
        """Los estados de las mecánicas que viven en el jugador como objetos propios (subsistemas.Estado): {nombre: estado}."""
        return {k: v for k, v in self.__dict__.items() if isinstance(v, Estado)}

    def a_dict(self):
        d = dict(self.__dict__)
        d.pop("veh", None)
        d.pop("t_ataque", None)
        for k, e in self.estados().items():              # cada estado, con sus claves de siempre, sueltas (issue 102)
            del d[k]
            d.update(e.a_dict())
        return d

    def de_dict(self, d):
        base = Jugador()
        estados = base.estados()
        for k, v in d.items():
            if k in base.__dict__ and k not in ("veh",) and k not in estados:     # «loteria» era un número en las partidas antiguas
                setattr(self, k, v)
        for k, e in estados.items():                     # cada estado lee lo suyo; lo que no esté se queda como estaba, igual que lo demás
            propio = self.__dict__.get(k)
            if not isinstance(propio, type(e)):
                propio = e
                setattr(self, k, propio)
            propio.de_dict(d)
        for k, v in base.stats.items():
            self.stats.setdefault(k, v)
        self.veh = None


class Vehiculo:
    n = 0

    def __init__(self, modelo, x, y, d=0, ia=None):
        Vehiculo.n += 1
        self.id = Vehiculo.n
        self.modelo = modelo
        self.nombre = modelo["nombre"]
        self.x = x
        self.y = y
        self.dir = d
        self.rumbo = d * 90.0
        self.vel = 0.0
        self.salud = float(modelo["salud"])
        self.salud_max = float(modelo["salud"])
        self.ia = ia                # None, 'trafico', 'policia', 'huida', 'aparcado'
        self.giro = 0               # -1 izquierda, 1 derecha, 2 media vuelta
        self.lat = 0.0
        self.canal = None
        self.sirena = None
        self.alarma = None
        self.fuego = None
        self.cerrado = False
        self.con_alarma = False
        self.tag = None
        self.plaza = None
        self.ocupado = False
        self.desplegado = False
        self.t_parado = 0.0
        self.t_choque = 0.0
        self.t_giro = 0.0
        self.t_claxon = 0.0
        self.ardiendo = -1.0
        self.muerto = False
        self.hostil = False
        self.aviso_cruce = None
        self.vel_obj = 11.0

    def dist(self, x, y):
        return math.hypot(self.x - x, self.y - y)

    def callar(self):
        for c in (self.canal, self.sirena, self.alarma, self.fuego):
            if c is not None:
                c.parar()
        self.canal = self.sirena = self.alarma = self.fuego = None


_voces = random.Random()            # aparte del azar del juego: la voz de cada cual no cambia lo que pasa


class Persona:
    n = 0

    def __init__(self, tipo, x, y, nombre=None):
        Persona.n += 1
        self.id = Persona.n
        self.tipo = tipo            # civil, banda, policia, enemigo
        self.nombre = nombre or {"civil": tr("Peatón"), "banda": tr("Calavera"), "policia": tr("Policía")}.get(tipo, tr("Enemigo"))
        self.x = x
        self.y = y
        self.salud = 50.0
        self.arma = None
        self.hostil = False
        self.estado = "pasea"       # pasea, huye, ataca, quieto
        self.tag = None
        self.muerto = False
        self.bloque = None
        self.u = 0.0
        self.sentido = 1
        self.vel = 1.3
        self.t_paso = 0.0
        self.t_disparo = 1.0
        self.t_aviso = 0.0
        self.avisado = False
        self.t_estado = 0.0
        self.t_voz = 0.0
        self.t_arresto = 0.0
        self.activo = True
        # cada persona tiene su voz: unas más graves y otras más agudas. Con ella suenan sus quejas y sus gritos
        self.tono = _voces.uniform(0.80, 0.98) if _voces.random() < 0.5 else _voces.uniform(1.22, 1.42)

    def dist(self, x, y):
        return math.hypot(self.x - x, self.y - y)


class Objeto:
    n = 0

    def __init__(self, tipo, nombre, x, y, sonido="loc_objeto"):
        Objeto.n += 1
        self.id = Objeto.n
        self.tipo = tipo            # mision, casete, botiquin, dinero
        self.nombre = nombre
        self.x = x
        self.y = y
        self.sonido = sonido
        self.canal = None
        self.tag = None
        self.valor = 0

    def dist(self, x, y):
        return math.hypot(self.x - x, self.y - y)
