"""Vida realista (opcional): hambre, sed, sueño e higiene.

Con la opción activada, el cuerpo cuenta: hay que comer, beber, dormir y lavarse. Con hambre, con sed o con sueño vas
más despacio y apuntas peor, y si los ignoras del todo, la salud empieza a bajar. Comer en cualquier sitio quita el
hambre y algo de sed; beber quita la sed; dormir en casa, en un hotel o donde sea quita el sueño; una ducha te deja
limpio. Viene desactivada.

Desde la 1.8.5 (issue 114), el ritmo del cuerpo se elige (opción «ritmo_necesidades»): con «suave», que es lo de serie,
el hambre, la sed, el sueño y las ganas de ir al baño suben más despacio, y con un día del juego más corto de lo normal
no suben más deprisa en tiempo real. Con «realista», al ritmo de siempre del reloj del juego. Lo de dormir no cambia:
siete horas reparan del todo. Y las ganas de ir al baño (bano.py) van con su propia opción.

Desde la 1.7.2, ir sucio tiene consecuencias de verdad: la gente de la calle te coge menos confianza, en una cita se
nota, nadie quiere un beso ni una noche contigo hasta que te duches, el portero del club o del casino no te deja pasar,
y en el trabajo rindes menos. Ir con mucha hambre, mucha sed o oliendo mal te va bajando el ánimo. Para asearse, además
de la ducha de casa y la del hotel: los vestuarios del gimnasio, el mar, que quita algo, y lo de la droguería del
súper y de la gasolinera (desodorante, toallitas...), que ayuda, pero no sustituye a una ducha. En los lugares con
fuente (lo dicen sus datos, con el campo «fuente») se bebe gratis. Los números y las frases están en los datos (vida.json, sección necesidades).
"""
from .i18n import tr
from . import realismo
from .ajustes import Ajustes

AJ = Ajustes("necesidades", {
    "sucio_umbral": 70, "apesta_umbral": 90, "cita_sucio_pct": 50, "vendedor_sucio": 15, "turno_sucio": 15,
    "animo_cada": 120, "animo_baja": 2, "ducha_gimnasio_precio": 3, "mar_limpia": 40, "aseo_minimo": 30, "fuente_sed": 60,
    "ritmo_suave": 0.6, "ritmo_muy_suave": 0.35, "dia_referencia": 48,
}, {
    "locales_exigentes": ["club", "casino"],
    "frases_portero": [tr("El portero te para con la mano: «Así no entras. Date una ducha y vuelve.»"), tr("En la puerta te miran de arriba abajo y arrugan la nariz. Hoy no pasas.")],
    "frases_cita_sucio": [tr("{n} se aparta un poco cuando te acercas. Se nota que no te has duchado."), tr("A {n} no le hace gracia el olor. La cita se queda en menos de lo que podía ser.")],
    "frases_gesto_sucio": [tr("{n} arruga la nariz: «Mejor después de una ducha, ¿vale?»"), tr("«Uf. Primero, una ducha», te dice {n}, medio en broma, medio en serio.")],
    "frases_charla_sucio": [tr("Se echa un poco hacia atrás mientras habláis: hueles mal."), tr("Te contesta, pero sin acercarse mucho. El olor no ayuda.")],
    "frases_animo": [tr("Así no se puede estar: tienes el cuerpo pidiendo a gritos lo que le falta."), tr("Te sientes fatal. El cuerpo se queja.")],
}, cero=("cita_sucio_pct", "vendedor_sucio", "turno_sucio", "animo_baja", "ducha_gimnasio_precio", "mar_limpia", "aseo_minimo"))

HAMBRE_POR_MINUTO = 100.0 / (14 * 60)      # de recién comido a desfallecido, unas catorce horas de juego
SUENO_POR_MINUTO = 100.0 / (20 * 60)       # veinte horas despierto


class Necesidades:
    """Mixin de Partida."""

    def vida_realista(self):
        return bool(self.cfg["vida_realista"])

    def ritmo_cuerpo(self):
        """Por cuánto se multiplica lo que suben el hambre, la sed, el sueño y la suciedad (issue 114: con días cortos, agobiaba).
        Con un día más corto que el de referencia, también se frena en proporción, para no ir más deprisa en tiempo real."""
        v = self.cfg["ritmo_necesidades"]
        f = {"realista": 1.0, "suave": AJ("ritmo_suave"), "muy_suave": AJ("ritmo_muy_suave")}.get(v, AJ("ritmo_suave"))
        if v != "realista" and not getattr(self, "en_servidor", False):
            from .duracion_dia import minutos_dia
            f *= min(1.0, minutos_dia(self.cfg) / max(1.0, AJ("dia_referencia")))
        return max(0.05, f)

    def _aviso_necesidad(self, antes, ahora, textos):
        for umbral, texto in textos:
            if antes < umbral <= ahora:
                self.son("animo_baja", cat="interfaz", vol=0.6)
                self.decir(texto)

    def pasar_necesidades(self, minutos, durmiendo=False):
        self.sis.heridos.pasan_horas(minutos, durmiendo)        # los tuyos se recuperan (banda_heridos.py)
        if durmiendo:
            self.sis.vida_mas.al_dormir(minutos)                 # cómo has dormido (vida_mas.py, 1.8.6)
        if not self.vida_realista() or minutos <= 0:
            return
        j = self.j
        if self.truco("sin_necesidades"):                       # con el truco, ni hambre, ni sed, ni sueño (trucos.py)
            j.hambre = j.sed = j.sueno = 0.0
            j.bano.ganas = 0.0
            j.suciedad = min(100.0, j.suciedad + minutos * 100.0 / (realismo.aj("higiene_horas") * 60))
            return
        h0, s0 = j.hambre, j.sueno
        d0, c0 = j.sed, j.suciedad
        real, minutos = minutos, minutos * self.ritmo_cuerpo()  # lo que sube va al ritmo del cuerpo; dormir repara con las horas de verdad
        self.sis.bano.pasar(minutos, durmiendo)
        j.sed = min(100.0, j.sed + minutos * 100.0 / (realismo.aj("sed_horas") * 60) * (0.4 if durmiendo else 1.0) * self.cl_sed())      # con calor, más sed (clima.py)
        j.suciedad = min(100.0, j.suciedad + minutos * 100.0 / (realismo.aj("higiene_horas") * 60))
        self._aviso_necesidad(d0, j.sed, ((60, tr("Tienes sed.")), (85, tr("Tienes mucha sed. Te cuesta correr.")), (100, tr("Llevas demasiado sin beber. Estás perdiendo salud."))))
        self._aviso_necesidad(c0, j.suciedad, ((70, tr("Te vendría bien una ducha.")), (90, tr("Hueles mal. La gente se aparta, y a ti tampoco te hace gracia."))))
        if j.suciedad >= 90 and c0 < 90:
            self.cambiar_animo(-4)
        j.hambre = min(100.0, j.hambre + minutos * HAMBRE_POR_MINUTO * (0.5 if durmiendo else 1.0))
        from . import cafeina                                    # el café: el sueño vuelve más despacio, y con él encima se duerme peor (1.8.4)
        if durmiendo:
            j.sueno = max(0.0, j.sueno - real * 100.0 / (7 * 60) * cafeina.factor_descanso(self))       # siete horas de sueño reparan del todo
        else:
            j.sueno = min(100.0, j.sueno + minutos * SUENO_POR_MINUTO * cafeina.factor_sueno(self))
        cafeina.pasar(self, real)
        self._aviso_necesidad(h0, j.hambre, ((60, tr("Empiezas a tener hambre.")), (82, tr("Tienes mucha hambre. Te cuesta moverte.")), (100, tr("Llevas demasiado sin comer. Estás perdiendo salud."))))
        if h0 < 60 <= j.hambre and "comer_en_casa" not in j.recordado:      # la primera vez que aprieta el hambre, una sola vez por partida
            j.recordado.append("comer_en_casa")
            self.decir(tr("Puedes comer en un bar, pedir comida a domicilio desde una casa tuya, o hacer la compra en una tienda de comida y cocinar en casa, que es lo que más alimenta."))
        if not durmiendo:
            self._aviso_necesidad(s0, j.sueno, ((65, tr("Empiezas a tener sueño.")), (85, tr("Se te cierran los ojos. Apuntas peor y vas más despacio.")), (100, tr("No te tienes en pie. Necesitas dormir ya."))))
        if j.hambre >= 100.0 or j.sueno >= 100.0:
            j.salud = max(10.0, j.salud - real * 0.05)
        if j.sed >= 100.0:
            j.salud = max(10.0, j.salud - real * 0.08)
        # con mucha hambre, mucha sed u oliendo mal, el ánimo se resiente poco a poco
        if j.hambre >= 82 or j.sed >= 85 or j.suciedad >= AJ("apesta_umbral"):
            self._t_animo_cuerpo = getattr(self, "_t_animo_cuerpo", 0.0) + real
            cada = max(1.0, AJ("animo_cada"))
            if self._t_animo_cuerpo >= cada:
                veces = int(self._t_animo_cuerpo // cada)
                self._t_animo_cuerpo -= veces * cada
                if AJ.entero("animo_baja"):
                    self.cambiar_animo(-AJ.entero("animo_baja") * veces)
                    if not durmiendo:
                        self.decir(AJ.frase("frases_animo"))
        else:
            self._t_animo_cuerpo = 0.0

    def ha_comido(self, cuanto=45.0):
        j = self.j
        self.truco_comida()                                      # comer sin hambre te hace crecer, con el truco (trucos.py)
        self.vp_comer(cuanto)                                    # lo que comes cuenta para tu peso (vida_protagonista.py)
        if self.vida_realista() and j.hambre > 0:
            j.hambre = max(0.0, j.hambre - cuanto)
        if self.vida_realista():
            self.sis.bano.bebe(min(j.sed, cuanto * 0.4))
            j.sed = max(0.0, j.sed - cuanto * 0.4)             # con la comida también se bebe algo

    def tomar(self, hambre=0.0, sed=0.0):
        """Comer o beber algo que dice en los datos cuánto quita de hambre y de sed (las cartas de los locales)."""
        if float(hambre or 0) > 0:
            self.truco_comida()
        self.vp_comer(hambre)
        if self.vida_realista():
            self.j.hambre = max(0.0, self.j.hambre - float(hambre or 0))
            self.sis.bano.bebe(min(self.j.sed, float(sed or 0)))
            self.j.sed = max(0.0, self.j.sed - float(sed or 0))

    def ha_bebido(self, cuanto=70.0):
        if self.vida_realista():
            self.sis.bano.bebe(min(self.j.sed, cuanto))
            self.j.sed = max(0.0, self.j.sed - cuanto)

    def ha_duchado(self):
        if self.vida_realista():
            self.j.suciedad = 0.0

    def limpio(self):
        """¿Vas presentable? Sin vida realista, siempre."""
        return not self.vida_realista() or self.j.suciedad < AJ("apesta_umbral")

    def sucio(self):
        """Te hace falta una ducha (sin vida realista, nunca)."""
        return self.vida_realista() and self.j.suciedad >= AJ("sucio_umbral")

    def apesta(self):
        """Hueles mal: la gente lo nota."""
        return self.vida_realista() and self.j.suciedad >= AJ("apesta_umbral")

    def asearse(self, cuanto):
        """Desodorante, toallitas, el mar: ayuda, pero sin ducha no se queda del todo limpio."""
        if self.vida_realista() and cuanto > 0:
            j = self.j
            if j.suciedad > AJ("aseo_minimo"):
                j.suciedad = max(AJ("aseo_minimo"), j.suciedad - cuanto)
            return True
        return False

    def bano_en_el_mar(self):
        self.sis.peinado.al_mojarse()                            # el pelo revuelto y con sal (peinado.py)
        if self.vida_realista() and self.j.suciedad > AJ("mar_limpia"):
            self.j.suciedad = AJ("mar_limpia")

    def tiene_fuente(self, l):
        """¿Hay una fuente para beber? Lo dicen los datos de cada lugar (campo «fuente»), que el editor de mods marca."""
        return bool(l.get("fuente"))

    def beber_en_fuente(self):
        self.mez.sonar("beber", cat="interfaz")                  # el sonido solo: «son» con «beber» ya cuenta un trago entero
        self.ha_bebido(AJ("fuente_sed"))
        return tr("Bebes agua fresca de la fuente.") + self.necesidades_txt()

    def portero_no_deja(self, l):
        """En un sitio exigente, oliendo mal no se entra. Devuelve la frase, o cadena vacía."""
        if self.apesta() and l.tipo in AJ.lista("locales_exigentes") and l.id not in self.j.propiedades and not self.mision:
            return AJ.frase("frases_portero")
        return self.sis.puerta_sucio.no_deja(l) or self.sis.proteccion.no_deja(l)                  # y en más sitios, con su opción (puerta_sucio.py)

    def mod_necesidades(self):
        """Factor de velocidad a pie por hambre y sueño."""
        calzado = self.sis.ropa_usada.factor_andar()             # con la suela abierta se anda peor (ropa_usada.py)
        if not self.vida_realista():
            return calzado
        j = self.j
        return calzado * (0.88 if j.hambre >= 82 else 1.0) * (0.85 if j.sueno >= 85 else 1.0) * (0.88 if j.sed >= 85 else 1.0)

    def mod_punteria_necesidades(self):
        if not self.vida_realista():
            return 0.0
        from . import cafeina                                    # con demasiado café te tiembla el pulso (1.8.4)
        return (-0.12 if self.j.sueno >= 85 else 0.0) + cafeina.temblor(self)

    def necesidades_txt(self):
        if not self.vida_realista():
            return ""
        j = self.j
        h = tr("sin hambre") if j.hambre < 40 else tr("con algo de hambre") if j.hambre < 60 else tr("con hambre") if j.hambre < 82 else tr("con mucha hambre")
        s = tr("sin sueño") if j.sueno < 40 else tr("con algo de cansancio") if j.sueno < 65 else tr("con sueño") if j.sueno < 85 else tr("con muchísimo sueño")
        d = tr("sin sed") if j.sed < 40 else tr("con algo de sed") if j.sed < 60 else tr("con sed") if j.sed < 85 else tr("con muchísima sed")
        c = "" if j.suciedad < AJ("sucio_umbral") else tr(" Te hace falta una ducha.") if j.suciedad < AJ("apesta_umbral") else tr(" Hueles mal: dúchate. La gente lo nota.")
        from . import cafeina
        return tr(' Estás {h}, {d} y {s}.{c}').format(h=(h), d=(d), s=(s), c=(c)) + cafeina.estado_txt(self) + self.sis.bano.estado_txt()
