"""San Damián, la ciudad del asfalto, y Nadie salió del muelle (PR 308): los dos mods de serie desde la 1.8.9.

Se juegan enteros, con las dos opciones de cada decisión y con protagonista hombre y mujer; no cambian nada de las demás
localidades ni la huella del mundo del servidor; y están traducidos y con voces."""
import json
import os
import sys

import pygame
import pytest

import test_misiones
from juego import enlinea, voces
from juego import mundo as M
from juego.menus import Dialogo, Menu
from test_ronda import BASURA

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODS = ("san_damian", "nadie_salio_del_muelle")
IDIOMAS = ("en", "pl", "pt", "vi", "zh", "ru", "de")
HUELLA = "1d0b33876ae40ff3"


def _mod(nombre):
    with open(os.path.join(RAIZ, "data", "mods", nombre + ".json"), encoding="utf-8") as f:
        return json.load(f)


def _elegir(robot, opcion):
    """Pasa las escenas como robot.saltar_dialogos, pero en cada decisión de la historia elige la opción que se le dice."""
    def saltar(tope=40):
        for _ in range(tope):
            cima = robot.app.pila[-1]
            if isinstance(cima, Dialogo):
                robot.tecla(pygame.K_ESCAPE)
            elif isinstance(cima, Menu) and not cima.escapable and cima is not robot.app.pila[0]:
                assert "fallida" not in str(cima.titulo), robot.app.voz.registro[-4:]
                ms = robot.p.mision
                cima.i = opcion - 1 if ms and ms.get("pantalla") is cima else len(cima.opciones) - 1
                robot.tecla(pygame.K_RETURN)
            else:
                return
    return saltar


TANDAS = [("san_damian", (90, 91, 92))] + [("nadie_salio_del_muelle", (c,)) for c in (80, 81, 82, 83, 84)]


@pytest.mark.parametrize("genero,opcion", [("h", 1), ("m", 2)])
@pytest.mark.parametrize("nombre,capitulos", TANDAS)
def test_se_juega_entera(robot, nombre, capitulos, genero, opcion):
    p = robot.nueva_partida("Dani", genero)
    p.cfg["sucesos"] = False
    robot.saltar_dialogos = _elegir(robot, opcion)
    todas = _mod(nombre)["misiones"]
    p.completadas.append("m01")
    for m in todas:                                                # lo de los capítulos anteriores, ya hecho y decidido
        if m["capitulo"] < min(capitulos):
            p.completadas.append(m["id"])
            for q in m["pasos"]:
                if q["tipo"] == "decision":
                    p.decisiones[q["clave"]] = {"opcion": opcion, "texto": "", "mision": m["id"]}
    jugadas = 0
    for m in todas:
        if m["capitulo"] not in capitulos:
            continue
        assert m["id"] in {x["id"] for x in p.misiones_disponibles()}, m["id"]
        desde = len(robot.app.voz.registro)
        test_misiones._jugar_mision(robot, next(x for x in p.datos["misiones"] if x["id"] == m["id"]))
        robot.saltar_dialogos()
        for frase in robot.app.voz.registro[desde:]:
            assert isinstance(frase, str) and frase.strip() and not BASURA.search(frase) and "|" not in frase, (m["id"], frase)
        for q in m["pasos"]:
            if q["tipo"] == "decision":
                assert p.decisiones[q["clave"]]["opcion"] == opcion, m["id"]
        jugadas += 1
        p.limpiar_busqueda()
        if os.environ.get("ACTA"):                                 # para leer lo que se ha oído: ACTA=carpeta
            with open(os.path.join(os.environ["ACTA"], f"{nombre}_{genero}.txt"), "a", encoding="utf-8") as f:
                f.write(f"\n== {m['id']} {m['titulo']}\n" + "\n".join(robot.app.voz.registro[desde:]) + "\n")
    assert jugadas == sum(m["capitulo"] in capitulos for m in todas) >= 10


# ====================================================================== de serie, sin tocar lo demás
def test_van_de_serie_y_como_componente():
    sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
    import comprobar_limpio
    from juego import cifrado
    for m in MODS:
        assert f"{m}.pbm" in comprobar_limpio.MODS_DE_SERIE
        with open(os.path.join(RAIZ, "compilar.bat"), encoding="utf-8", errors="replace") as f:
            assert f'copy /y "data\\mods\\{m}.json"' in f.read()
        with open(os.path.join(RAIZ, ".gitignore"), encoding="utf-8") as f:
            assert f"!data/mods/{m}.json" in f.read()
        base = os.path.join(RAIZ, "componentes_extra", "mod_" + m)
        with open(os.path.join(base, "componente.json"), encoding="utf-8") as f:
            spec = json.load(f)
        assert spec["id"] == "mod-" + m and spec["tipo"] == "mod"
        for cod in IDIOMAS:
            assert spec["nombres"][cod] and spec["descripciones"][cod]
            assert {"origen": f"../../traduccion/{cod}/mods/{m}.json", "destino": f"data/idiomas/{cod}/mods/{m}.json"} in spec["archivos"]
        for a in spec["archivos"]:
            assert os.path.exists(os.path.join(base, a.get("origen") or a["carpeta"])), a
        assert cifrado.leer_json(os.path.join(base, "_paquete", m + ".pbm")) == _mod(m)      # el paquete lleva lo mismo que el JSON


def test_la_huella_no_cambia_y_solo_se_juegan_sin_conexion(robot):
    d = M.cargar_datos(traducir=False)
    assert enlinea.huella_datos(d) == HUELLA and not d["errores_mods"]
    assert "san_damian" in M.solo_sin_conexion(d, "mapas") and {"sd_salida_mf", "sd_muelle_mar", "nd_oficina"} <= M.solo_sin_conexion(d, "lugares")
    p = robot.nueva_partida()
    assert p.mapa_jugable("san_damian") and {"sd01", "nd01"} <= {m["id"] for m in p.misiones_disponibles()}
    p.en_servidor = True
    try:
        assert not p.mapa_jugable("san_damian") and not {"sd01", "nd01"} & {m["id"] for m in p.misiones_disponibles()}
    finally:
        p.en_servidor = False


def test_lo_de_san_damian_no_cambia_las_demas_localidades(robot):
    """Su gente, su policía y sus precios valen allí y solo allí."""
    from juego import ambito
    d = M.cargar_datos(traducir=False)
    for seccion in ("gente", "policia_persecucion", "tomar_locales", "ropa_olor"):
        propias = [x for x in _mod("san_damian")[seccion]]
        assert propias and all(x.get("mapas") == ["san_damian"] for x in propias), seccion
    for s in _mod("san_damian")["sucesos"]:
        assert s["mapas"] == ["san_damian"], s["id"]
    p = robot.nueva_partida()
    assert ambito is not None and d["gente"][0]["id"] == "general" and not d["gente"][0].get("mapas")
    assert "San Damián" not in json.dumps(d["gente"][0], ensure_ascii=False) + json.dumps(d["policia_persecucion"][0], ensure_ascii=False)
    assert p.mundo.id == "puerto_bravo"


def test_se_llega_por_tierra_y_por_mar_y_se_vuelve(robot):
    p = robot.nueva_partida()
    ida, vuelta = p.lugares["sd_salida_mf"], p.lugares["sd_salida"]
    assert ida.mapa == "monteferro" and ida.get("a_mapa") == "san_damian" and p.lugares[ida.get("a_lugar")].mapa == "san_damian"
    assert vuelta.get("a_mapa") == "monteferro" and p.lugares[vuelta.get("a_lugar")].mapa == "monteferro"
    assert p.lugares["sd_muelle_mar"].get("a_lugar") == "sd_embarcadero"
    assert p.conexion_hacia("san_damian") is not None
    p.cambiar_mapa("san_damian", vuelta.x, vuelta.y)
    robot.frames(30)
    assert p.mundo.id == "san_damian" and len(p.mundo.barrios) == 10 and p.conexion_hacia("puerto_bravo") is not None


# ====================================================================== idiomas y voces
def test_traducidos_enteros():
    for m in MODS:
        claves = None
        for cod in IDIOMAS:
            with open(os.path.join(RAIZ, "traduccion", cod, "mods", m + ".json"), encoding="utf-8") as f:
                textos = json.load(f)["textos"]
            with open(os.path.join(RAIZ, "data", "idiomas", cod, "textos.json"), encoding="utf-8") as f:
                cat = json.load(f)
            cat = cat.get("textos", cat)
            claves = claves or set(textos)
            assert set(textos) == claves, (m, cod)
            assert all(v.strip() for v in textos.values()) and not [k for k in textos if k not in cat], (m, cod)


# Las que se quitaron del polaco porque decían algo mal (las dos terminaciones seguidas, o el género de otra persona): las lee el
# lector de pantalla hasta que se vuelvan a grabar. Phonon no tiene voces en polaco.
POLACO_SIN_VOZ = set("sd06_1_4 sd07_1_4 nd01_5_2 nd02_6_1 nd05_1_1 nd08_2_2 nd12_8_2 n2a02_6_2 n2a05_3_1 n2a10_1_1 n2b05_2_1 n2b05_2_4 n2b07_5_1 "
                     "n2c01_4_1 n2c04_4_1 n2c10_1_2 n2d10_2_2 n2d10_3_1 n2d10_6_1".split())


def test_cada_frase_tiene_su_voz_en_espanol_ingles_y_polaco():
    for m in MODS:
        for cod in ("es", "en", "pl"):
            trad = {}
            if cod != "es":
                with open(os.path.join(RAIZ, "traduccion", cod, "mods", m + ".json"), encoding="utf-8") as f:
                    trad = json.load(f)["textos"]
            hay = {os.path.splitext(f)[0].lower() for f in os.listdir(os.path.join(RAIZ, "data", "voces", f"{m}_{cod}"))}
            faltan = set()
            for q in _mod(m)["misiones"]:
                for k, paso in enumerate(q["pasos"]):
                    for n, (quien, texto) in enumerate(paso["lineas"] if paso["tipo"] == "dialogo" else []):
                        base = voces.nombre(q["id"], k, n)
                        for forma, _, g in voces.formas(quien, trad.get(texto, texto)):
                            if (base + forma).lower() not in hay and not (cod == "pl" and (base in POLACO_SIN_VOZ or g == "m")):
                                faltan.add(base + forma)
            assert not faltan, (m, cod, sorted(faltan)[:10])


# ====================================================================== las fichas de los mods
def test_la_ficha_de_un_mod_se_recorre_en_opciones(robot):
    from juego import gestor_mods
    robot.nueva_partida()
    gestor_mods.menu(robot.app)
    lista = robot.app.pila[-1]
    lista.i = next(k for k, o in enumerate(lista.opciones) if str(o.texto() if callable(o.texto) else o.texto).startswith("Fichas de los mods"))
    robot.tecla(pygame.K_RETURN)
    fichas = robot.app.pila[-1]
    fichas.i = next(k for k, o in enumerate(fichas.opciones) if o.texto.startswith("San Damián"))
    robot.tecla(pygame.K_RETURN)
    una = robot.app.pila[-1]
    textos = [o.texto for o in una.opciones]
    assert una.titulo.startswith("Ficha de San Damián")
    for t in ("Autor: Josué", "Voces hechas por UnDuende", "Versión 1.0", "Está activado", "Solo se juega sin conexión", "Localidades: 1", "Misiones: 11"):
        assert t in textos, (t, textos)
    robot.dicho()
    robot.tecla(pygame.K_DOWN)
    assert "Voces hechas por UnDuende" in robot.dicho()


def test_una_ficha_rota_no_rompe_la_lista(monkeypatch, tmp_path):
    from juego import gestor_mods, rutas
    monkeypatch.setattr(rutas, "MODS", str(tmp_path))
    (tmp_path / "roto.json").write_text("{esto no", encoding="utf-8")
    (tmp_path / "raro.json.desactivado").write_text('{"info": ["x"], "misiones": null}', encoding="utf-8")
    assert gestor_mods.lineas_ficha("roto.json") == ["Está activado"]
    assert gestor_mods.lineas_ficha("raro.json.desactivado") == ["Está desactivado"]


def test_el_vehiculo_que_solo_sirve_para_moverse_se_puede_dejar_atras(robot):
    """n2d07: el coche del muelle no hay que entregarlo, y al subir a la lancha la misión se daba por fallida."""
    p = robot.nueva_partida()
    p.cfg["sucesos"] = False
    p.completadas += [m["id"] for m in _mod("nadie_salio_del_muelle")["misiones"] if m["id"] < "n2d07" or m["id"].startswith("nd")]
    test_misiones._jugar_mision(robot, next(m for m in p.datos["misiones"] if m["id"] == "n2d07"))
    assert "n2d07" in p.completadas


@pytest.mark.parametrize("ident", ["n2c02", "n2c05", "n2d04"])
def test_al_reintentar_en_el_mar_se_vuelve_embarcado(robot, ident):
    """A nado se sale a tierra enseguida: una persecución por mar se daba por fallada nada más reintentarla."""
    p = robot.nueva_partida()
    p.cfg["sucesos"] = False
    m = next(x for x in p.datos["misiones"] if x["id"] == ident)
    l = p.lugares[m["lugar"]]
    p.llevarte_a(l.mapa, l.x, l.y)
    assert p.j.veh is not None and p.j.veh.modelo.get("barco")
    p.iniciar_mision(m)
    robot.saltar_dialogos()
    robot.frames(4)
    p.detener(True)
    robot.tecla(pygame.K_ESCAPE)
    c = robot.app.pila[-1]
    assert "fallida" in c.titulo
    c.i = next(k for k, o in enumerate(c.opciones) if o.texto.startswith("Reintentar desde el principio"))
    robot.tecla(pygame.K_RETURN)
    robot.saltar_dialogos()
    robot.frames(60)
    assert p.mision and p.mision["def"]["id"] == ident and p.mundo.tipo == "mar"
    assert p.j.veh is not None and p.j.veh.modelo.get("barco") and not p.nadando
    assert "Vuelves al mar a bordo de una lancha." in robot.app.voz.registro
