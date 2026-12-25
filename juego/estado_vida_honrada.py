"""Lo que guardan del protagonista las mecánicas de la vida honrada de plantilla_oficina.py, licitaciones.py,
charla_pasajeros.py y puesto_mercado.py, cada una en su Estado (juego/subsistemas.py).

Las claves van sueltas dentro de «jugador», como las de los demás estados: una partida sin ellas se lee como una nueva.
Las personas que la Oficina de Empleo manda a tus negocios viven en la plantilla de negocios_vida (j.negocios_vida),
con su rasgo apuntado; aquí solo lo que no es de nadie más."""
from .subsistemas import Estado


class EstadoPlantillaOficina(Estado):
    """j.plantilla_oficina (plantilla_oficina.py): tus negocios en la bolsa de la Oficina de Empleo y lo que pasa con su gente."""
    CAMPOS = (("registrados", "po_registrados", []),      # los identificadores de tus negocios dados de alta en la bolsa
              ("candidatos", "po_candidatos", {}),        # {negocio: [{"n", "g", "rasgo", "pista"}]}: los que manda hoy
              ("dia_candidatos", "po_dia_candidatos", -1),
              ("refuerzos", "po_refuerzos", {}),          # {negocio: {"n", "g", "rasgo", "dia", "efecto", "frase"}}: quien cubre un turno
              ("hoy", "po_hoy", {}),                      # {negocio: lo que multiplica la caja de esta jornada}
              ("asuntos", "po_asuntos", []),              # [{"lid", "uid"}]: lo que tienes que decidir de alguien
              ("historial", "po_historial", []))          # lo último que ha pasado, en frases


class EstadoLicitaciones(Estado):
    """j.licitaciones (licitaciones.py): el concurso abierto, tu oferta, el contrato en marcha y cómo te ha ido."""
    CAMPOS = (("abierta", "lic_abierta", {}),             # {"id", "cierre", "rivales": [{"id", "trampa"}], "ofertas": [{"lid", "precio", "juego"}]}
              ("contrato", "lic_contrato", {}),           # {"id", "lid", "hechas", "entregas", "fin", "valor", "ultima"}
              ("inhabilitado", "lic_inhabilitado", -1),   # el día hasta el que no puedes presentarte
              ("precintos", "lic_precintos", {}),         # {negocio: el día hasta el que está precintado}
              ("ganadas", "lic_ganadas", 0),
              ("perdidas", "lic_perdidas", 0),
              ("historial", "lic_historial", []))


class EstadoCharlaPasajeros(Estado):
    """j.charla_pasajeros (charla_pasajeros.py): los datos que has oído trabajando y aún te sirven."""
    CAMPOS = (("pistas", "chp_pistas", []),               # [{"id", "hasta"}]
              ("oidas", "chp_oidas", 0),                  # conversaciones oídas
              ("usadas", "chp_usadas", 0))


class EstadoPuestoMercado(Estado):
    """j.puesto_mercado (puesto_mercado.py): tu puesto en el mercado, a quién ayudas y tu equipo."""
    CAMPOS = (("puesto", "pm_puesto", ""),                # el lugar del mercado donde tienes puesto, o nada
              ("pagado_hasta", "pm_pagado", -1),          # el día hasta el que está pagado el alquiler
              ("ventas", "pm_ventas", 0),                 # lo que has vendido en total
              ("dias", "pm_dias", 0),                     # los días que has trabajado en él
              ("trabajado", "pm_trabajado", -1),          # el último día que trabajaste tú
              ("pescadero", "pm_pescadero", 0.0),         # la confianza del pescadero, de 0 a 100
              ("banco", "pm_banco", 0.0),                 # la del banco de alimentos
              ("ayudas", "pm_ayudas", {}),                # {"pescadero" | "banco": último día que echaste una mano}
              ("equipo", "pm_equipo", []),                # [{"n", "g", "historia", "animo", "tentado"}]
              ("candidatos", "pm_candidatos", []),        # los jóvenes del barrio que buscan trabajo
              ("dia_candidatos", "pm_dia_candidatos", -1))
