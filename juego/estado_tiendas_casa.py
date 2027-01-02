"""Lo que se guarda del calzado que se gasta (ropa_usada.py) y de lo sucia que está cada casa tuya (casa_limpia.py), y de los
patios (patio_casa.py) y los establos (establo_casa.py), y de lo que vendes de tu casa (venta_patio.py)."""
from .subsistemas import Estado


class EstadoTiendasCasa(Estado):
    CAMPOS = (
        ("calzado", "calzado_gasto", {}),         # {par en minúsculas: desgaste, de 0 a 100}
        ("roto_dicho", "ropa_rota_dicha", []),    # lo que ya se ha dicho que está inservible, para no repetirlo
        ("casas", "casas_suciedad", {}),          # {id de la casa: {id de la tarea: suciedad, de 0 a 100}}
        ("casa_usada", "casas_usadas", {}),       # {id de la casa: último día que entraste}
        ("casa_dias", "casas_dias", {}),          # {"animo": día, "pareja": día}: lo que solo cuenta una vez al día
    )


class EstadoPatioCasa(Estado):
    CAMPOS = (
        ("casas", "patios_casas", {}),            # {id de la casa: {"bancales", "gallinero", "gallinas", "huevos", "grano", "flores",
                                                  # "ampliado", "gallos", "clueca" y "pollitos": [días que le faltan a cada uno]}}
        ("descanso", "patio_descanso", 0),        # el último día que te subió el ánimo sentarte en uno
    )


class EstadoVentaPatio(Estado):
    CAMPOS = (
        ("confianza", "venta_confianza", {}),     # {id del lugar: de 0 a 100}
        ("vendido", "venta_vendido", {}),         # {id del lugar: [día, unidades vendidas ese día]}
        ("pollitos", "venta_pollitos", []),       # los de la caja: los días que le faltan a cada uno para ser mayor
        ("gallinas", "venta_gallinas", 0),        # las de la caja
        ("encargo", "venta_encargo", {}),         # {"que", "lugar", "n", "pago", "hasta"}, o vacío
        ("libre", "venta_libre", 0),              # el día a partir del que te hacen otro encargo
    )


class EstadoEstabloCasa(Estado):
    CAMPOS = (
        ("casas", "establos_casas", {}),          # {id de la casa: {"vacas", "leche", "comida", "cuidado", "costo"}}; los caballos, en j.deportes.
                                                  # Desde la 1.8.12, también "calidad" y "mejoras", que pueden faltar (establo_obra.py)
        ("obras", "establos_obras", {}),          # {id de la casa: {"como", "costo", "quedan", "ultimo"}}
    )
