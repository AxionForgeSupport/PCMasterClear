"""v1.0.32: cinco temas, cada uno con sus colores y su navegación (Oscuro, Claro, Glass, Medianoche, Atardecer).

- Sin pantalla: load_settings() acepta los cinco temas y vuelve a "dark" con un valor inválido; cada tema carga
  su paleta y Oscuro/Claro vuelven a los colores de siempre.
- Con pantalla (sin ella, se salta): en las cinco navegaciones están las 10 pantallas (Manual incluido), Donar y
  los avisos; cada navegación es la de su tema; elegir un tema en Configuración lo guarda y cambia el menú al
  instante; cambiar de tema muchas veces seguidas no rompe nada; el buscador del menú Glass filtra.

Los ajustes van a una carpeta de prueba (no tocan tu configuración real).
Ejecutar:  python -m unittest discover -s tests -p "test_temas.py"   (desde la carpeta del proyecto)
"""
import json
import os
import shutil
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "src"))
sys.path.insert(0, AQUI)

from pcmc import i18n, ui_common  # noqa: E402
from ventana import cerrar, nueva_app  # noqa: E402

TEMAS = ["dark", "light", "glass", "medianoche", "atardecer"]
PANTALLAS = {"clean", "disk", "dup", "startup", "apps", "winapps", "restore", "history", "manual", "settings"}
_ENTORNO = {}


def setUpModule():
    tmp = tempfile.mkdtemp(prefix="pcmc_temas_")
    # v1.0.33: estas pruebas son las de la 1.0.32 (Glass plano). El Glass líquido se prueba en test_liquid_glass.py
    env = mock.patch.dict(os.environ, {"ProgramData": os.path.join(tmp, "pd"),
                                       "LOCALAPPDATA": os.path.join(tmp, "la"), "PCMC_NO_LIQUID": "1"})
    env.start()
    _ENTORNO.update(env=env, tmp=tmp, estado=(i18n.LANG, i18n.THEME))


def tearDownModule():
    i18n.LANG, i18n.THEME = _ENTORNO["estado"]
    ui_common.apply_palette(i18n.THEME)
    _ENTORNO["env"].stop()
    shutil.rmtree(_ENTORNO["tmp"], ignore_errors=True)


def _guardar(tema):
    """Escribe una configuración con ese tema (como la dejaría la app) y la carga."""
    for p in i18n._paths():
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            json.dump({"idioma": "es", "tema": tema}, f)
    i18n.THEME = "dark"
    i18n.load_settings()
    return i18n.THEME


def _tema_guardado():
    for p in i18n._paths():
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                return json.load(f).get("tema")
    return None


# ----------------------------------------------------------------- sin pantalla
class TestAjustesYPaletas(unittest.TestCase):
    def tearDown(self):
        ui_common.apply_palette("dark")

    def test_load_settings_acepta_los_cinco_temas(self):
        for t in TEMAS:
            self.assertEqual(_guardar(t), t)

    def test_un_tema_invalido_vuelve_a_oscuro(self):
        for malo in ("rosa", "", "Glass", None, 3, "light "):
            self.assertEqual(_guardar(malo), "dark", repr(malo))

    def test_save_settings_guarda_el_tema(self):
        for t in TEMAS:
            i18n.save_settings(theme=t)
            self.assertEqual(_tema_guardado(), t)
        i18n.save_settings(theme="dark")

    def test_cada_tema_carga_su_paleta(self):
        fondos = set()
        for t in TEMAS:
            modo = ui_common.apply_palette(t)
            self.assertEqual(modo, ui_common.THEME_MODE[t])
            self.assertEqual(ui_common.ACTIVE["theme"], t)
            fondos.add(ui_common.BG[0 if modo == "light" else 1])  # el fondo que se ve con ese tema
            if t in ui_common.PALETTES:
                self.assertEqual(ui_common.BG, [ui_common.PALETTES[t]["BG"]] * 2)
                self.assertEqual(ui_common.ACCENT, [ui_common.PALETTES[t]["ACCENT"]] * 2)
        self.assertEqual(len(fondos), len(TEMAS), "cada tema tiene su propio fondo")

    def test_oscuro_y_claro_vuelven_a_los_colores_de_siempre(self):
        ui_common.apply_palette("atardecer")
        ui_common.apply_palette("dark")
        self.assertEqual(ui_common.BG, ["#f3f4f8", "#121318"])
        self.assertEqual(ui_common.ACCENT, ["#6246ea", "#7c5cff"])
        from pcmc import icons
        self.assertEqual(icons.COLORS["accent"], ("#6246ea", "#9b82ff"))

    def test_modo_de_customtkinter_de_cada_tema(self):
        self.assertEqual({t for t, m in ui_common.THEME_MODE.items() if m == "light"}, {"light", "glass"})
        self.assertEqual({t for t, m in ui_common.THEME_MODE.items() if m == "dark"},
                         {"dark", "medianoche", "atardecer"})

    def test_todos_los_temas_tienen_todos_los_colores(self):
        from pcmc import icons
        for t, pal in ui_common.PALETTES.items():
            self.assertEqual(set(pal), set(ui_common._NOMBRES), t)
            self.assertEqual(set(ui_common.ICON_PALETTES[t]), set(icons._COLORS_ORIGINAL), t)

    def test_nombres_en_ingles(self):
        from pcmc.i18n_en import EN
        self.assertEqual([EN[x] for x in ("Modo oscuro", "Modo claro", "Glass", "Medianoche", "Atardecer")],
                         ["Dark mode", "Light mode", "Glass", "Midnight", "Sunset"])
        self.assertIn("Colores y menú de la ventana: cada tema navega distinto.", EN)


# ----------------------------------------------------------------- con pantalla
class TestNavegaciones(unittest.TestCase):
    def setUp(self):
        self.app = None

    def tearDown(self):
        cerrar(self.app)
        i18n.THEME = "dark"
        ui_common.apply_palette("dark")

    def _abrir(self, tema, admin=False):
        self.app = nueva_app(admin=admin, theme=tema, geometry="1100x680+0+0")
        return self.app

    def _comprobar_completa(self, app, tema, admin=False):
        self.assertEqual(set(app.nav), PANTALLAS, f"{tema}: faltan pantallas en el menú")
        for k, b in app.nav.items():
            self.assertTrue(b.winfo_exists(), f"{tema}: {k}")
        self.assertTrue(app.donate_btn.winfo_exists(), f"{tema}: falta Donar")
        textos = " ".join(t for _w, t in app.notices)
        self.assertIn("100% local", textos, f"{tema}: falta el aviso «100% local»")
        if not admin:
            self.assertIn("Sin administrador", textos, f"{tema}: falta el aviso de administrador")
        for k in sorted(PANTALLAS):  # cada pantalla se abre desde su botón
            app.nav[k].invoke()
            app.update()
            self.assertEqual(app.current, k, f"{tema}: el botón de {k} no abre su pantalla")

    def test_cada_tema_tiene_su_navegacion_completa(self):
        for tema in TEMAS:
            with self.subTest(tema=tema):
                app = self._abrir(tema)
                self.addCleanup(cerrar, app)
                self._comprobar_completa(app, tema)
                self.assertEqual(app.cget("fg_color"), ui_common.BG)
                if tema in ui_common.PALETTES:
                    self.assertEqual(ui_common.BG[0], ui_common.PALETTES[tema]["BG"])
                info = app.side.grid_info()
                if tema == "dark":  # v1.0.39: riel negro con círculo coral (video «Dasboard Modo Oscuro»)
                    self.assertEqual((int(info["row"]), int(info["column"])), (1, 0))
                    self.assertIsNotNone(app.rail)
                    for k in PANTALLAS:
                        self.assertEqual(app.nav[k].cget("text"), "", k)
                        self.assertTrue(app.nav[k]._pcmc_tip.text, k)
                elif tema == "light":  # v1.0.45: óvalo blanco con círculo negro (video «Dashboard Modo Claro»)
                    self.assertEqual((int(info["row"]), int(info["column"])), (1, 0))
                    self.assertIsNotNone(app.rail)
                    self.assertTrue(app.rail.CON_PILDORA)
                    for k in PANTALLAS:
                        self.assertEqual(app.nav[k].cget("text"), "", k)
                        self.assertTrue(app.nav[k]._pcmc_tip.text, k)
                elif tema == "atardecer":  # v1.0.36: barra de cuero flotante a la izquierda (video «Menu atardecer»)
                    self.assertEqual((int(info["row"]), int(info["column"])), (1, 0))
                    self.assertIsNotNone(app.folio)
                    self.assertGreater(int(str(info["padx"]).strip("()").replace(",", " ").split()[0]), 0)
                elif tema == "medianoche":  # v1.0.37: barra de vidrio curva (video «Menu curva»)
                    self.assertIsNotNone(app.curva)
                    self.assertEqual(int(app.curva.canvas.cget("width")), app.curva.W_EXPANDED)
                elif tema == "glass":  # píldora flotante, separada del borde
                    self.assertIsNotNone(app.glass)
                    self.assertGreater(int(str(info["padx"]).strip("()").replace(",", " ").split()[0]), 0)
                    self.assertEqual(app.glass.pill.cget("corner_radius"), 26)
                cerrar(app)

    def test_glass_plegada_y_expandida(self):
        app = self._abrir("glass")
        g = app.glass
        app._glass_expanded = False
        g.build()
        app.update()
        self.assertEqual(g.pill.cget("width"), g.W_COLLAPSED)
        for k in PANTALLAS:
            self.assertEqual(app.nav[k].cget("text"), "", f"plegada: {k} solo con icono")
            self.assertTrue(getattr(app.nav[k], "_pcmc_tip", None), f"plegada: {k} sin nombre al pasar el mouse")
        self.assertEqual(g.arrow.cget("text"), ">")
        g.arrow.invoke()  # «>» la expande
        app.update()
        self.assertTrue(g.expanded)
        self.assertEqual(g.pill.cget("width"), g.W_EXPANDED)
        self.assertEqual(g.arrow.cget("text"), "<")
        self.assertIsNotNone(g.search)
        self._comprobar_completa(app, "glass expandida")
        # El activo tiene el fondo «escarchado»
        app.show("disk")
        self.assertEqual(app.nav["disk"].cget("fg_color"), ui_common.NAV_ACTIVE)
        self.assertEqual(app.nav["clean"].cget("fg_color"), "transparent")
        g.arrow.invoke()  # «<» la pliega
        app.update()
        self.assertFalse(g.expanded)
        self.assertEqual(set(app.nav), PANTALLAS)

    def test_glass_plegada_en_una_columna_pareja(self):
        """v1.0.61: plegada, el logo, la flecha, buscar, las pantallas, los avisos, el corazón y Configuración van
        en una sola columna centrada, en casillas del mismo tamaño y con el mismo espacio; la píldora mide lo que su
        contenido (no se estira de arriba abajo) y nunca más que la ventana; al expandir, el logo no se mueve."""
        app = self.app = nueva_app(admin=False, theme="glass", geometry="1100x1000+0+0")
        g = app.glass
        app._glass_expanded = False
        g.build()
        app.update()
        g._fit()
        app.update()
        pill = g.pill
        centro = pill.winfo_rootx() + pill.winfo_width() / 2

        def cx(w):
            return w.winfo_rootx() + w.winfo_width() / 2
        columna = [app.version_label, g.arrow, app.donate_btn] + [app.nav[k] for k in PANTALLAS]
        columna += [w for w, _t in app.notices]
        for w in columna:
            self.assertLessEqual(abs(cx(w) - centro), 1.5, f"{w} fuera de la columna")
        casillas = [app.nav[k] for k in PANTALLAS] + [app.donate_btn] + [w for w, _t in app.notices]
        self.assertEqual({(w.winfo_width(), w.winfo_height()) for w in casillas}, {(g.SLOT, g.SLOT)})
        ys = sorted(app.nav[k].winfo_rooty() for k, _i, _l, _c in g.pages)
        self.assertEqual(len({b - a for a, b in zip(ys, ys[1:])}), 1, "mismo espacio entre las pantallas")
        self.assertEqual(pill.winfo_width(), g.W_COLLAPSED)
        self.assertLess(pill.winfo_height(), g.winfo_height() - 40, "la píldora no se estira de arriba abajo")
        logo_x = cx(app.version_label)
        g.toggle()
        app.update()
        self.assertLessEqual(abs(cx(app.version_label) - logo_x), 1.5, "el logo no salta al expandir")
        g.toggle()
        app.update()
        cerrar(app)
        # En una ventana baja la píldora no pasa del alto disponible (las pantallas se desplazan)
        app = self.app = nueva_app(admin=False, theme="glass", geometry="1100x560+0+0")
        app.update()
        app.glass._fit()
        app.update()
        self.assertLessEqual(app.glass.pill.winfo_height(), app.glass.winfo_height())

    def test_flecha_del_riel_en_la_columna_de_los_iconos(self):
        """v1.0.61: en Oscuro y Claro la flecha de expandir va en la misma columna que el logo y los iconos."""
        for tema in ("dark", "light"):
            app = self._abrir(tema)
            r = app.rail
            app.update()
            for exp in (False, True):
                app._rail_expanded = exp
                r._layout(force=True)
                ax = r.canvas.coords(r.canvas.find_withtag("arrow")[0])[0]
                lx = r.canvas.coords(r.canvas.find_withtag("logo")[0])[0]
                ix = {r.canvas.coords(it.img)[0] for it in r.items}
                self.assertEqual({ax, lx} | ix, {ax}, f"{tema} {'expandido' if exp else 'plegado'}")
            app._rail_expanded = False
            cerrar(app)

    def test_barra_de_cuero_de_atardecer(self):
        """v1.0.36: como el video «Menu atardecer»: moneda con el logo, secciones en versalitas, ítem activo como
        pastilla crema, burbuja roja en Configuración si hay versión nueva, tarjeta del disco y «Plegar menú»."""
        from pcmc import ui_nav
        app = self._abrir("atardecer")
        f = app.folio
        self.assertTrue(f.expanded, "empieza expandida, como en el video")
        self.assertEqual(f.bar.cget("fg_color"), ui_nav.FOLIO["leather"])
        textos = []

        def walk(w):
            for ch in w.winfo_children():
                try:
                    textos.append(str(ch.cget("text")))
                except Exception:  # noqa: BLE001
                    pass
                walk(ch)
        walk(f)
        for seccion in ("P R I N C I P A L", "P R O G R A M A S", "S I S T E M A", "A Y U D A", "A J U S T E S"):
            self.assertIn(seccion, textos)
        self.assertTrue(any("Plegar menú" in t for t in textos))
        self.assertIsNotNone(getattr(f, "card", None), "tarjeta crema del disco C:")
        app.show("disk")
        self.assertEqual(app.nav["disk"].cget("fg_color"), ui_nav.FOLIO["active"], "pastilla crema")
        self.assertEqual(app.nav["clean"].cget("text_color"), ui_nav.FOLIO["text"])
        app.update_info = SimpleNamespace(version="9.9.9")
        app._show_update_button()
        self.assertIsNotNone(getattr(app.nav["settings"], "_pcmc_badge", None), "burbuja roja")
        app._hide_update_button()
        self.assertIsNone(getattr(app.nav["settings"], "_pcmc_badge", None))
        f.fold.invoke()  # «Plegar menú»
        app.update()
        self.assertFalse(f.expanded)
        self.assertEqual(f.bar.cget("width"), f.W_COLLAPSED)
        for k in PANTALLAS:
            self.assertEqual(app.nav[k].cget("text"), "", k)
            self.assertTrue(getattr(app.nav[k], "_pcmc_tip", None), k)
        self._comprobar_completa(app, "atardecer plegada")
        f.fold.invoke()
        app.update()
        self.assertTrue(f.expanded)
        self._comprobar_completa(app, "atardecer expandida")

    def test_riel_de_oscuro_con_circulo_que_se_desliza(self):
        """v1.0.39: como el video «Dasboard Modo Oscuro»: riel negro solo con iconos; el activo es un círculo
        coral con brillo que se DESLIZA suave hasta la pantalla elegida; al pasar el mouse sale el nombre."""
        from pcmc import ui_nav
        app = self._abrir("dark", admin=False)
        r = app.rail
        app.update()
        r._layout(force=True)
        self.assertAlmostEqual(r._ind_y, app.nav["clean"].y, delta=1, msg="empieza en Limpieza")
        # Deslizamiento: varios cuadros intermedios, de menos a más, y termina justo en el ítem
        app.nav["history"].invoke()
        ys = []
        while r._anim is not None:
            app.update()
            ys.append(r._ind_y)
        self.assertGreaterEqual(len(ys), 3, "se mueve en varios cuadros (no salta)")
        self.assertEqual(ys, sorted(ys), "siempre hacia el mismo lado")
        self.assertAlmostEqual(r._ind_y, app.nav["history"].y, delta=0.5)
        self.assertTrue(app.nav["history"].active)
        self.assertFalse(app.nav["clean"].active)
        # Al pasar el mouse: el icono se ilumina y sale el nombre
        r._set_hover(app.nav["apps"])
        self.assertIsNotNone(app.nav["apps"]._pcmc_tip._win, "nombre en la pastilla oscura")
        self.assertEqual(r._color(app.nav["apps"]), ui_nav.RAIL["icon_on"])
        r._set_hover(None)
        self.assertIsNone(app.nav["apps"]._pcmc_tip._win)
        # Avisos y pie dentro del riel, en el tamaño mínimo
        h = r.canvas.winfo_height()
        for w, _t in app.notices:
            self.assertTrue(0 < w.y < h)
        self.assertTrue(0 < app.nav["settings"].y < h and 0 < app.donate_btn.y < h)
        # Botón de actualizar: icono verde después del Manual, con su texto al pasar el mouse
        app.update_info = SimpleNamespace(version="9.9.9")
        app._show_update_button()
        app._show_update_button()
        items = r.items
        self.assertEqual(sum(1 for it in items if it.key == "update"), 1, "no se duplica")
        self.assertIs(items[items.index(app.nav["manual"]) + 1], app.update_btn)
        self.assertEqual(app.update_btn._pcmc_tip.text, "Actualizar a la 9.9.9")
        app._hide_update_button()
        self.assertFalse(any(it.key == "update" for it in r.items))

    def test_flecha_para_expandir_el_riel_de_oscuro(self):
        """v1.0.40: una flecha en el riel lo expande (con el nombre de cada pantalla) y lo vuelve a plegar, con
        animación suave; todo sigue funcionando en los dos estados."""
        app = self._abrir("dark", admin=False)
        r = app.rail
        app.update()
        self.assertFalse(r.expanded, "empieza plegado, como en el video")
        self.assertEqual(r.canvas.find_withtag("label"), (), "plegado: sin nombres")
        self.assertTrue(r.canvas.find_withtag("arrow"), "la flecha está")
        r.toggle()
        cuadros = 0
        while r._wanim is not None:
            app.update()
            cuadros += 1
        self.assertGreaterEqual(cuadros, 3, "se anima en varios cuadros")
        self.assertTrue(r.expanded)
        self.assertEqual(int(r.canvas.cget("width")), r.W_EXPANDED + 2 * 10)
        nombres = [r.canvas.itemcget(t, "text") for t in r.canvas.find_withtag("label")]
        for n in ("Limpieza", "Disco", "Manual de usuario", "Configuración", "Donar para el cafecito"):
            self.assertIn(n, nombres)
        self._comprobar_completa(app, "oscuro expandido")
        app.show("apps")
        while r._anim is not None:
            app.update()
        self.assertAlmostEqual(r._ind_y, app.nav["apps"].y, delta=0.5)
        r.toggle()
        while r._wanim is not None:
            app.update()
        self.assertFalse(r.expanded)
        self.assertEqual(int(r.canvas.cget("width")), r.W_COLLAPSED + 2 * 10)
        self._comprobar_completa(app, "oscuro plegado")

    def test_riel_claro_ovalo_blanco_con_circulo_negro(self):
        """v1.0.45: como el video «Dashboard Modo Claro»: un óvalo blanco flotante con los iconos, el activo como
        círculo negro (icono blanco) que se desliza, insignia roja con número en el icono de actualizar, el logo
        arriba y los avisos abajo, fuera del óvalo, y la misma flecha para expandir."""
        from pcmc import ui_nav
        app = self._abrir("light", admin=False)
        r = app.rail
        app.update()
        r._layout(force=True)
        self.assertIsInstance(r, ui_nav.LightRail)
        self.assertEqual(r.P["rail"], "#fbfaf8")
        self.assertEqual(r.P["active"], "#111111", "el activo es un círculo negro")
        self.assertFalse(r.CON_BRILLO, "sin halo ni puntito")
        # El óvalo no ocupa todo el alto: arriba el logo y abajo los avisos quedan fuera de él
        alto = r.canvas.winfo_height()
        self.assertGreater(r._pill_y, 40)
        self.assertLess(r._pill_y + r._pill_h, alto - 20)
        dentro = [it for it in r.items if it.group in ("top", "pie")]
        fuera = [it for it in r.items if it.group == "fuera"]
        self.assertTrue(fuera, "los avisos")
        for it in dentro:
            self.assertTrue(r._pill_y < it.y < r._pill_y + r._pill_h, f"{it.key} dentro del óvalo")
        for it in fuera:
            self.assertGreater(it.y, r._pill_y + r._pill_h, f"{it.key} fuera del óvalo")
        for k in ("settings",):
            self.assertIs(next(i for i in r.items if i.key == k).group, "pie")
        # El círculo se desliza hasta la pantalla elegida
        app.nav["history"].invoke()
        ys = []
        while r._anim is not None:
            app.update()
            ys.append(r._ind_y)
        self.assertGreaterEqual(len(ys), 3)
        self.assertEqual(ys, sorted(ys))
        self.assertAlmostEqual(r._ind_y, app.nav["history"].y, delta=0.5)
        self.assertEqual(r._color(app.nav["history"]), r.P["icon_on"], "icono blanco sobre el círculo negro")
        self.assertEqual(r._color(app.nav["clean"]), r.P["icon"])
        # Insignia roja con número en el icono de actualizar
        self.assertEqual(r.canvas.find_withtag("insignia"), ())
        app.update_info = SimpleNamespace(version="9.9.9")
        app._show_update_button()
        self.assertEqual(len(r.canvas.find_withtag("insignia")), 2, "círculo rojo y su número")
        app._hide_update_button()
        self.assertEqual(r.canvas.find_withtag("insignia"), ())
        # Expandir con la flecha: nombres junto a los iconos, todo sigue funcionando
        r.toggle()
        while r._wanim is not None:
            app.update()
        self.assertTrue(r.expanded)
        self.assertEqual(int(r.canvas.cget("width")), r.W_EXPANDED + 2 * 10)
        nombres = [r.canvas.itemcget(t, "text") for t in r.canvas.find_withtag("label")]
        for n in ("Limpieza", "Manual de usuario", "Configuración", "Donar para el cafecito"):
            self.assertIn(n, nombres)
        self._comprobar_completa(app, "claro expandido")
        r.toggle()
        while r._wanim is not None:
            app.update()
        self.assertFalse(r.expanded)
        self._comprobar_completa(app, "claro plegado")

    def test_entrada_animada_del_riel_claro(self):
        """v1.0.45: como el video: el óvalo crece, los iconos aparecen uno tras otro y el círculo negro aparece con un
        pequeño rebote. Dura menos de 2 s, termina con todo en su sitio y no se repite al cambiar de idioma, pero sí
        al volver a elegir el tema."""
        import time
        with mock.patch.dict(os.environ, {"PCMC_SIN_ENTRADA": ""}):
            app = self._abrir("light", admin=True)
            r = app.rail
            t0 = time.time()
            while not r._entrando and time.time() - t0 < 4:
                app.update()
                time.sleep(0.01)
            self.assertTrue(r._entrando, "la entrada empezó")
            visibles, escalas, formas = [], set(), set()
            t1 = time.time()
            while r._entrando and time.time() - t1 < 4:
                app.update()
                visibles.append(sum(1 for it in r.items if r.canvas.itemcget(it.img, "state") != "hidden"))
                formas.add(r._shape.height())
                escalas.add(r.canvas.itemcget(r._glow_item, "state"))
                time.sleep(0.005)
            self.assertFalse(r._entrando, "la entrada terminó")
            self.assertLess(time.time() - t1, 2.0, "dura menos de 2 s")
            self.assertEqual(visibles, sorted(visibles), "los iconos aparecen, no desaparecen")
            self.assertLess(visibles[0], len(r.items), "al empezar no se ven todos")
            self.assertGreater(len(formas), 3, "el óvalo crece en varios cuadros")
            # al terminar: todo en su sitio y el círculo en el activo
            self.assertNotEqual(r.canvas.itemcget(r._glow_item, "state"), "hidden")  # «» = normal, el valor por defecto
            for it in r.items:
                self.assertNotEqual(r.canvas.itemcget(it.img, "state"), "hidden", it.key)
            self.assertAlmostEqual(r._ind_y, app.nav[app.current].y, delta=1)
            self.assertEqual(r._shape.height(), r._pill_h)
            # el idioma no la repite; elegir otra vez el tema sí
            app.rebuild("clean")
            app.update()
            self.assertFalse(app.rail._entrando)
            self.assertIsNone(app.rail._entrada_job)
            app.show("settings")
            page = app.page("settings")
            page.on_theme(page.theme_names["dark"])
            app.update()
            page = app.page("settings")
            page.on_theme(page.theme_names["light"])
            t0 = time.time()
            while not app.rail._entrando and time.time() - t0 < 4:
                app.update()
                time.sleep(0.01)
            self.assertTrue(app.rail._entrando, "al elegir el tema Claro vuelve a animarse")
            while app.rail._entrando and time.time() - t0 < 8:
                app.update()
                time.sleep(0.01)
            self.assertFalse(app.rail._entrando)

    def test_barra_curva_de_medianoche(self):
        """v1.0.37: como el video «Menu curva»: vidrio con los costados curvos, perfil con insignia, submenú con
        árbol que se abre y se cierra, ítem activo como pastilla de vidrio con borde brillante, borde de luz al
        pasar el mouse, tarjeta tipo «NOTICE» y plegado con animación."""
        from pcmc import ui_nav
        app = self._abrir("medianoche", admin=False)
        cv = app.curva
        self.assertTrue(cv.expanded)
        app.update()
        cv._redraw()
        self.assertIsNotNone(cv._photo, "fondo de vidrio curvo dibujado")
        # La forma: en el medio del costado el vidrio está hacia adentro (se ve el fondo de la ventana)
        img = ui_nav._render_curva(200, 400, "#000000", scale=1, bow=9)
        self.assertEqual(img.getpixel((2, 200)), (0, 0, 0), "costado curvo hacia adentro en el medio")
        self.assertNotEqual(img.getpixel((40, 200)), (0, 0, 0))
        # Insignia «SOLO VER» con el aviso de administrador
        textos = " ".join(t for _w, t in app.notices)
        self.assertIn("Sin administrador", textos)
        # Pastilla de vidrio con borde brillante en el activo
        app.show("disk")
        self.assertEqual(app.nav["disk"].cget("fg_color"), ui_nav.CURVA["active"])
        self.assertEqual(app.nav["disk"].cget("border_width"), 1)
        self.assertEqual(app.nav["clean"].cget("border_width"), 0)
        # Borde de luz al pasar el mouse
        app.nav["clean"].event_generate("<Enter>")
        app.nav["clean"]._canvas.event_generate("<Enter>")
        # Submenú: cerrar y abrir
        self.assertTrue(app.nav["apps"].winfo_ismapped())
        cv.toggle_group()
        app.update()
        self.assertFalse(app.nav["apps"].winfo_ismapped())
        self.assertEqual(set(app.nav), PANTALLAS, "cerrado, sus pantallas siguen existiendo")
        cv.toggle_group()
        app.update()
        self.assertTrue(app.nav["apps"].winfo_ismapped())
        self.assertIsNotNone(getattr(cv, "card", None), "tarjeta tipo NOTICE")
        # Plegar con animación
        cv.fold.invoke()
        while cv._anim is not None:
            app.update()
        app.update()
        self.assertFalse(cv.expanded)
        self.assertEqual(int(cv.canvas.cget("width")), cv.W_COLLAPSED)
        for k in PANTALLAS:
            self.assertEqual(app.nav[k].cget("text"), "", k)
            self.assertTrue(getattr(app.nav[k], "_pcmc_tip", None), k)
        self._comprobar_completa(app, "medianoche plegada")
        cv.fold.invoke()
        while cv._anim is not None:
            app.update()
        self.assertTrue(cv.expanded)
        self._comprobar_completa(app, "medianoche expandida")

    def test_buscador_del_menu_glass(self):
        app = self._abrir("glass")
        app._glass_expanded = True
        app.glass.build()
        app.update()
        g = app.glass
        g.search.insert(0, "apps")
        g._filter()
        app.update()
        visibles = {k for k, b in app.nav.items() if b.winfo_ismapped()}
        self.assertEqual(visibles, {"apps", "winapps", "settings"}, "filtra por nombre mientras se escribe")
        g.search.delete(0, "end")
        g.search.insert(0, "zzzz")
        g._filter()
        app.update()
        self.assertTrue(g._empty.winfo_ismapped(), "sin coincidencias lo dice")
        g.search.delete(0, "end")
        g._filter()
        app.update()
        self.assertEqual({k for k, b in app.nav.items() if b.winfo_ismapped()} - {"settings"},
                         PANTALLAS - {"settings"}, "al borrar la búsqueda vuelven todas")

    def test_boton_de_actualizar_en_cada_navegacion(self):
        for tema in TEMAS:
            with self.subTest(tema=tema):
                app = self._abrir(tema)
                self.addCleanup(cerrar, app)
                app.update_info = SimpleNamespace(version="9.9.9")
                app._show_update_button()
                app._show_update_button()  # no se duplica
                app.update()
                self.assertTrue(app.update_btn.winfo_exists())
                app._set_update_state("Descargando… 50%")
                if getattr(app.update_btn, "_pcmc_compact", False):
                    self.assertEqual(app.update_btn._pcmc_tip.text, "Descargando… 50%")
                else:
                    self.assertEqual(app.update_btn.cget("text"), "Descargando… 50%")
                if tema == "glass":
                    self.assertIsNotNone(getattr(app.nav["settings"], "_pcmc_dot", None), "puntito rojo de aviso")
                app._hide_update_button()
                self.assertIsNone(app.update_btn)
                if tema == "glass":
                    self.assertIsNone(getattr(app.nav["settings"], "_pcmc_dot", None))
                cerrar(app)

    def test_elegir_tema_en_configuracion_guarda_y_cambia_el_menu(self):
        app = self._abrir("dark", admin=True)
        app.show("settings")
        orden = ["glass", "light", "medianoche", "atardecer", "dark"]
        for tema in orden + orden[::-1] + ["glass", "atardecer", "glass"]:  # muchos cambios seguidos
            page = app.page("settings")
            if tema == i18n.THEME:
                continue
            nombre = page.theme_names[tema]
            page.theme_seg.set(nombre)
            page.on_theme(nombre)
            app.update()
            self.assertEqual(i18n.THEME, tema)
            self.assertEqual(_tema_guardado(), tema, "el tema elegido se guarda")
            self.assertEqual(app.current, "settings", "sigue en Configuración")
            self.assertEqual(app.page("settings").theme_seg.get(), nombre)
            self.assertEqual(ui_common.ACTIVE["theme"], tema, "los colores del tema se aplican")
            self.assertEqual((app.glass is not None), tema == "glass", "y su navegación")
            self._comprobar_completa(app, f"Configuración → {tema}", admin=True)
            app.show("settings")

    def test_al_abrir_carga_el_tema_guardado_con_su_menu(self):
        from pcmc import app as appmod
        _guardar("medianoche")
        self.assertEqual(i18n.THEME, "medianoche")
        appmod.apply_appearance()
        self.assertEqual(ui_common.ACTIVE["theme"], "medianoche")
        app = self._abrir(i18n.THEME)
        self.assertIsNotNone(app.curva, "abre con la barra curva de Medianoche")

    def test_nada_se_corta_en_ninguna_navegacion_en_el_tamano_minimo(self):
        """Con cada menú (y el aviso de actualización a la vista) las pantallas caben en 1100 × 680."""
        import test_responsivo as tr
        fallos = []
        for tema, expandida in [(t, False) for t in TEMAS] + [("glass", True)]:
            app = self._abrir(tema)
            self.addCleanup(cerrar, app)
            if tema == "glass":
                app._glass_expanded = expandida
                app.glass.build()
            app.update_info = SimpleNamespace(version="9.9.9")
            app._show_update_button()
            for k in tr.PAGINAS:
                app.show(k)
                tr._asentar(app)
                fallos += [f"{tema}{' expandida' if expandida else ''} {k}: {p}" for p in tr.auditar(app.content)]
            cerrar(app)
        self.assertEqual(fallos, [], "\n".join(fallos[:30]))

    def test_textos_en_ingles_sin_faltantes(self):
        i18n.MISSING.clear()
        for tema in TEMAS:
            app = nueva_app(admin=False, theme=tema, lang="en", geometry="1100x680+0+0")
            app.show("settings")
            if tema == "glass":
                app.glass.toggle()
            app.update()
            cerrar(app)
        i18n.LANG = "es"
        self.assertEqual(sorted(i18n.MISSING), [])


if __name__ == "__main__":
    unittest.main()
