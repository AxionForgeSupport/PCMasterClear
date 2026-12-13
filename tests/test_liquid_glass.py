"""v1.0.33: tema Glass con el efecto «Liquid Glass» (desenfoque acrílico real de Windows detrás de la ventana).

- Sin pantalla: la paleta líquida tiene TODO lo que va encima en colores claros (sobre el vidrio de Windows un
  color oscuro desaparece) y con buen contraste; si el efecto está apagado o falló, Glass usa la paleta plana de
  la 1.0.32; los otros cuatro temas no cambiaron ni un color; liquid.activar() nunca lanza errores.
- Con pantalla (sin ella, se salta): la app abre con Glass y el efecto (si Windows lo permite); si la llamada a
  Windows falla, abre igual con el Glass plano; al cambiar a otro tema el efecto se quita.

Los ajustes van a una carpeta de prueba (no tocan tu configuración real).
Ejecutar:  python -m unittest discover -s tests -p "test_liquid_glass.py"   (desde la carpeta del proyecto)
"""
import hashlib
import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "src"))
sys.path.insert(0, AQUI)

from pcmc import i18n, icons, liquid, ui_common  # noqa: E402
from ventana import cerrar, nueva_app  # noqa: E402

# Huella de los colores de Oscuro, Claro, Medianoche y Atardecer tal como quedaron en la 1.0.32
HUELLA_OTROS_TEMAS = "758e8ad95924b3d420ef4a384fc45fcfc7f576cc2b14a0470626fa32f3ca83ea"
# Lo que va ENCIMA del vidrio (texto, iconos, texto de botones): tiene que ser claro
CLAROS = ["TEXT", "MUTED", "YELLOW", "LOG_TEXT", "WARN_TEXT", "ON_GREEN", "CHECK_BORDER"]
# Fondos sobre los que va texto (en el vidrio, Windows los suma al fondo desenfocado)
FONDOS = ["SIDEBAR", "CARD", "CARD2", "LOG_BG", "WARN_BG", "SAFE_BG", "TAB_SELECTED", "NAV_ACTIVE", "ACCENT",
          "GREEN", "RED", "BG"]
_ENTORNO = {}


def setUpModule():
    tmp = tempfile.mkdtemp(prefix="pcmc_liquid_")
    env = mock.patch.dict(os.environ, {"ProgramData": os.path.join(tmp, "pd"),
                                       "LOCALAPPDATA": os.path.join(tmp, "la")})
    env.start()
    os.environ.pop("PCMC_NO_LIQUID", None)
    _ENTORNO.update(env=env, tmp=tmp, estado=(i18n.LANG, i18n.THEME), fallo=liquid.ESTADO["fallo"])


def tearDownModule():
    i18n.LANG, i18n.THEME = _ENTORNO["estado"]
    liquid.ESTADO["fallo"] = _ENTORNO["fallo"]
    ui_common.apply_palette(i18n.THEME)
    _ENTORNO["env"].stop()
    shutil.rmtree(_ENTORNO["tmp"], ignore_errors=True)


def _lum(h):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = (lambda x: x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4)
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def _contraste(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def _sumar(a, b):
    """Lo que hace Windows sobre el vidrio: suma el color al fondo (cada canal, hasta 255)."""
    a, b = a.lstrip("#"), b.lstrip("#")
    return "#" + "".join(f"{min(255, int(a[i:i + 2], 16) + int(b[i:i + 2], 16)):02x}" for i in (0, 2, 4))


# ----------------------------------------------------------------- sin pantalla
class TestPaletaLiquida(unittest.TestCase):
    def tearDown(self):
        liquid.ESTADO["fallo"] = False
        ui_common.apply_palette("dark")

    def test_todo_lo_de_encima_es_claro(self):
        pal = ui_common.PALETTES["glass_liquid"]
        for n in CLAROS:
            self.assertGreater(_lum(pal[n]), 0.45, f"{n} = {pal[n]}: un color oscuro desaparece sobre el vidrio")
        for n, v in ui_common.ICON_PALETTES["glass_liquid"].items():
            self.assertGreater(_lum(v), 0.45, f"icono {n} = {v}")
        self.assertEqual(ui_common.PALETTES["glass_liquid"]["TEXT"], "#ffffff")

    def test_texto_legible_sobre_cada_fondo(self):
        """El texto normal contra cada fondo pintado tal cual (diálogos, o vidrio sobre un fondo muy oscuro), y
        sumado a un fondo desenfocado gris medio (lo que hace el acrílico oscuro de Windows con casi cualquier
        imagen detrás)."""
        pal = ui_common.PALETTES["glass_liquid"]
        fondo_desenfocado = "#2a2a2a"
        for fondo in FONDOS:
            for texto, minimo in (("TEXT", 4.5), ("MUTED", 3.0)):
                for base in (pal[fondo], _sumar(fondo_desenfocado, pal[fondo])):
                    self.assertGreaterEqual(_contraste(pal[texto], base), minimo,
                                            f"{texto} sobre {fondo} ({base})")

    def test_tiene_todos_los_colores(self):
        self.assertEqual(set(ui_common.PALETTES["glass_liquid"]), set(ui_common._NOMBRES))
        self.assertEqual(set(ui_common.ICON_PALETTES["glass_liquid"]), set(icons._COLORS_ORIGINAL))

    def test_glass_usa_la_paleta_liquida_solo_si_el_efecto_se_puede(self):
        with mock.patch.object(liquid, "disponible", return_value=True):
            modo = ui_common.apply_palette("glass")
        self.assertTrue(ui_common.ACTIVE["liquid"])
        self.assertEqual(modo, "dark")
        self.assertEqual(ui_common.BG[0], ui_common.PALETTES["glass_liquid"]["BG"])
        with mock.patch.object(liquid, "disponible", return_value=False):
            modo = ui_common.apply_palette("glass")
        self.assertFalse(ui_common.ACTIVE["liquid"])
        self.assertEqual(modo, "light")
        self.assertEqual(ui_common.BG, [ui_common.PALETTES["glass"]["BG"]] * 2, "Glass plano de la 1.0.32")

    def test_pcmc_no_liquid_apaga_el_efecto(self):
        with mock.patch.dict(os.environ, {"PCMC_NO_LIQUID": "1"}):
            self.assertFalse(liquid.disponible())

    def test_los_otros_cuatro_temas_no_cambiaron(self):
        d = {"medianoche": ui_common.PALETTES["medianoche"], "atardecer": ui_common.PALETTES["atardecer"],
             "orig": {k: list(v) for k, v in ui_common._ORIGINAL.items()},
             "icons": {k: ui_common.ICON_PALETTES[k] for k in ("medianoche", "atardecer")},
             "icons_orig": {k: list(v) for k, v in icons._COLORS_ORIGINAL.items()},
             "modes": {k: ui_common.THEME_MODE[k] for k in ("dark", "light", "medianoche", "atardecer")}}
        self.assertEqual(hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest(), HUELLA_OTROS_TEMAS)
        for t in ("dark", "light", "medianoche", "atardecer"):
            ui_common.apply_palette(t)
            self.assertFalse(ui_common.ACTIVE["liquid"], t)

    def test_vidrio_tambien_con_la_ventana_inactiva(self):
        """v1.0.34: se usa el acento acrílico (sigue con la ventana sin foco), no el fondo de sistema de
        Windows 11, que se vuelve gris sólido cuando la ventana no está activa."""
        llamadas = []

        class Ventana:
            def update_idletasks(self):
                pass

            def winfo_id(self):
                return 1234

        with mock.patch.object(liquid, "disponible", return_value=True), \
                mock.patch.object(liquid, "_hwnd", return_value=5678), \
                mock.patch.object(liquid, "_poner_llave", lambda w: None), mock.patch.object(liquid, "_accent", side_effect=lambda h, st, color=0: llamadas.append(st) or 1), \
                mock.patch.object(liquid, "_dwm_attr") as dwm:
            self.assertTrue(liquid.activar(Ventana()))
        self.assertEqual(llamadas, [liquid.ACCENT_ENABLE_ACRYLICBLURBEHIND])
        dwm.assert_not_called()
        liquid.ESTADO.update(hwnd=None, modo=None)

    def test_activar_nunca_lanza_errores(self):
        class Rota:
            def update_idletasks(self):
                raise RuntimeError("Windows dice que no")
        with mock.patch.object(liquid, "disponible", return_value=True):
            self.assertFalse(liquid.activar(Rota()))
        self.assertTrue(liquid.ESTADO["fallo"], "después de un fallo ya no se vuelve a intentar")
        self.assertFalse(liquid.disponible())
        liquid.desactivar(Rota())  # tampoco lanza


# ----------------------------------------------------------------- con pantalla
class TestVentanaLiquida(unittest.TestCase):
    def setUp(self):
        self.app = None
        liquid.ESTADO["fallo"] = False

    def tearDown(self):
        cerrar(self.app)
        liquid.ESTADO.update(fallo=False, hwnd=None, modo=None)
        i18n.THEME = "dark"
        ui_common.apply_palette("dark")

    def test_abre_con_glass_y_el_efecto_si_windows_lo_permite(self):
        self.app = app = nueva_app(admin=False, theme="glass", geometry="1100x680+0+0")
        app.update()
        self.assertEqual(i18n.THEME, "glass")
        self.assertIsNotNone(app.glass, "la navegación Glass sigue siendo la misma")
        self.assertEqual(set(app.nav), {"clean", "disk", "dup", "startup", "apps", "winapps", "restore",
                                        "history", "manual", "settings"})
        if liquid.disponible():
            self.assertTrue(ui_common.ACTIVE["liquid"])
            self.assertTrue(liquid.activo(app), "el desenfoque de Windows quedó puesto en esta ventana")
            self.assertEqual(app.cget("fg_color"), "#000000", "fondo negro puro = vidrio de Windows")
            self.assertIsNotNone(app.glass.shell, "la píldora lleva su borde de luz")
            self.assertEqual(app._nav_look["text"], "#ffffff")
        else:
            self.assertFalse(ui_common.ACTIVE["liquid"])
            self.assertEqual(app.cget("fg_color"), ui_common.BG)

    def test_si_windows_falla_abre_con_el_glass_plano(self):
        with mock.patch.object(liquid, "disponible", side_effect=lambda: not liquid.ESTADO["fallo"]), \
                mock.patch.object(liquid, "_hwnd", side_effect=OSError("DWM no responde")):
            self.app = app = nueva_app(admin=False, theme="glass", geometry="1100x680+0+0")
            app.update()
            self.assertTrue(liquid.ESTADO["fallo"])
            self.assertFalse(ui_common.ACTIVE["liquid"], "cayó al Glass plano")
            self.assertEqual(ui_common.BG[0], ui_common.PALETTES["glass"]["BG"])
            self.assertEqual(app.cget("fg_color"), ui_common.BG)
            self.assertIsNone(app.glass.shell)
            for k in ("clean", "settings", "apps"):  # y todo funciona normal
                app.show(k)
                app.update()
                self.assertEqual(app.current, k)

    def test_si_la_llamada_devuelve_error_tambien_cae_al_plano(self):
        with mock.patch.object(liquid, "disponible", side_effect=lambda: not liquid.ESTADO["fallo"]), \
                mock.patch.object(liquid, "_accent", return_value=0):  # Windows dice que no
            self.app = app = nueva_app(admin=False, theme="glass", geometry="1100x680+0+0")
            app.update()
        self.assertFalse(ui_common.ACTIVE["liquid"])
        self.assertFalse(liquid.activo())

    def test_al_cambiar_de_tema_se_quita_el_efecto(self):
        with mock.patch.object(liquid, "disponible", side_effect=lambda: not liquid.ESTADO["fallo"]), \
                mock.patch.object(liquid, "activar", side_effect=lambda w: liquid.ESTADO.update(hwnd=1) or True), \
                mock.patch.object(liquid, "activo", side_effect=lambda w=None: liquid.ESTADO["hwnd"] is not None), \
                mock.patch.object(liquid, "desactivar",
                                  side_effect=lambda w=None, h=None: liquid.ESTADO.update(hwnd=None)) as quitar:
            self.app = app = nueva_app(admin=True, theme="glass", geometry="1100x680+0+0")
            self.assertTrue(ui_common.ACTIVE["liquid"])
            app.show("settings")
            page = app.page("settings")
            page.on_theme(page.theme_names["medianoche"])
            app.update()
            quitar.assert_called()
            self.assertFalse(ui_common.ACTIVE["liquid"])
            self.assertEqual(app.cget("fg_color"), ui_common.BG)
            self.assertEqual(ui_common.BG[1], ui_common.PALETTES["medianoche"]["BG"], "Medianoche sin cambios")
            page = app.page("settings")
            page.on_theme(page.theme_names["glass"])  # y se vuelve a poner al volver a Glass
            app.update()
            self.assertTrue(ui_common.ACTIVE["liquid"])
            self.assertEqual(app.cget("fg_color"), "#000000")

    def test_v1034_arreglos_de_la_captura(self):
        """Los problemas de la captura de la 1.0.33 (fondo pintado, esquinas de la píldora, botones grises)."""
        with mock.patch.object(liquid, "disponible", return_value=True), \
                mock.patch.object(liquid, "activar", return_value=True), \
                mock.patch.object(liquid, "activo", return_value=False):
            self.app = app = nueva_app(admin=True, theme="glass", geometry="1100x680+0+0")
            app.show("settings")
            app.update()
            page = app.page("settings")
            # El área que se desplaza no pinta un gris propio: deja ver el vidrio (negro = vidrio)
            self.assertEqual(str(page.body._parent_canvas.cget("bg")).lower(), "#000000")
            # La píldora es un solo marco con borde redondeado (sin marcos anidados que asomen en las esquinas)
            g = app.glass
            self.assertEqual(g.pill.cget("border_width"), 2)
            marcos = [w for w in g.winfo_children() if isinstance(w, ui_common.ctk.CTkFrame)]
            self.assertEqual(marcos, [g.pill])
            # Los botones grises llevan borde de luz para distinguirse de la tarjeta
            self.assertEqual(page.check_btn.cget("border_width"), 1)
            self.assertNotEqual(ui_common.CARD2[0], ui_common.CARD[0])

    def test_v1035_la_tuerca_de_configuracion_cabe_en_la_pildora_plegada(self):
        """El botón redondo de Configuración (abajo de la píldora plegada) no puede ser más ancho que la píldora:
        si lo es, la tuerca sale recortada y no se entiende para qué sirve."""
        self.app = app = nueva_app(admin=True, theme="glass", geometry="1100x680+0+0")
        app._glass_expanded = False
        app.glass.build()
        app.update()
        b, pill = app.nav["settings"], app.glass.pill
        self.assertLessEqual(b.winfo_width(), pill.winfo_width() - 2 * 8, "más ancho que la píldora")
        self.assertLessEqual(b.cget("corner_radius") * 2, b.cget("width"))

    def test_v1041_si_el_cambio_de_tema_falla_la_ventana_no_queda_vacia(self):
        """Si algo falla a la mitad del cambio de tema, se anota en errores.log y la ventana vuelve a armarse con
        un tema seguro (nunca queda solo el fondo desenfocado)."""
        from pcmc.util import data_dir
        self.app = app = nueva_app(admin=True, theme="dark", geometry="1100x680+0+0")
        log = os.path.join(data_dir(), "registros", "errores.log")
        antes = os.path.getsize(log) if os.path.exists(log) else 0

        def roto():
            raise RuntimeError("falla simulada al cambiar de tema")
        app._cambiar_tema = roto
        i18n.THEME = "glass"
        app.apply_theme()
        app.update()
        self.assertEqual(i18n.THEME, "dark", "volvió al tema anterior")
        self.assertTrue(app.side.winfo_exists())
        self.assertTrue(app.pages[app.current].winfo_ismapped(), "la ventana quedó armada")
        self.assertFalse(liquid.activo(), "sin el vidrio de Windows")
        with open(log, encoding="utf-8") as f:
            f.seek(antes)
            self.assertIn("falla simulada al cambiar de tema", f.read())

    def test_v1041_al_poner_el_vidrio_se_redibuja_la_ventana(self):
        llamadas = []
        with mock.patch.object(liquid, "disponible", return_value=True), \
                mock.patch.object(liquid, "_hwnd", return_value=5678), \
                mock.patch.object(liquid, "_accent", return_value=1), mock.patch.object(liquid, "_poner_llave", lambda w: None), \
                mock.patch.object(liquid, "redibujar", side_effect=lambda h=None: llamadas.append(h)):
            self.assertTrue(liquid.activar(object()))
        self.assertEqual(llamadas, [5678])
        liquid.ESTADO.update(hwnd=None, modo=None)

    def test_v1042_interruptor_para_apagar_el_desenfoque(self):
        """Configuración → Tema: el interruptor apaga el desenfoque de Windows en Glass (queda el Glass plano), se
        guarda y se nota al instante; al encenderlo vuelve."""
        with mock.patch.object(liquid, "activar", side_effect=lambda w: liquid.ESTADO.update(hwnd=1) or True), \
                mock.patch.object(liquid, "activo", side_effect=lambda w=None: liquid.ESTADO["hwnd"] is not None), \
                mock.patch.object(liquid, "desactivar",
                                  side_effect=lambda w=None, h=None: liquid.ESTADO.update(hwnd=None)):
            i18n.VIDRIO = True
            self.app = app = nueva_app(admin=True, theme="glass", geometry="1100x680+0+0")
            self.assertTrue(ui_common.ACTIVE["liquid"])
            app.show("settings")
            page = app.page("settings")
            page.vidrio_var.set(False)
            page.on_vidrio()
            app.update()
            self.assertFalse(i18n.VIDRIO)
            self.assertFalse(ui_common.ACTIVE["liquid"], "Glass plano")
            self.assertEqual(ui_common.BG[0], ui_common.PALETTES["glass"]["BG"])
            self.assertEqual(app.cget("fg_color"), ui_common.BG)
            from pcmc.i18n import _paths
            with open(_paths()[0], encoding="utf-8") as f:
                self.assertIs(json.load(f)["vidrio"], False, "se guarda")
            page = app.page("settings")
            page.vidrio_var.set(True)
            page.on_vidrio()
            app.update()
            self.assertTrue(i18n.VIDRIO)
            self.assertTrue(ui_common.ACTIVE["liquid"], "vuelve el desenfoque")
        i18n.VIDRIO = True

    def test_v1042_al_mover_la_ventana_se_redibuja(self):
        with mock.patch.object(liquid, "disponible", return_value=True), \
                mock.patch.object(liquid, "activar", side_effect=lambda w: liquid.ESTADO.update(hwnd=1) or True), \
                mock.patch.object(liquid, "activo", return_value=True):
            self.app = app = nueva_app(admin=True, theme="glass", geometry="900x560+50+50")
            llamadas = []
            with mock.patch.object(liquid, "redibujar", side_effect=lambda h=None: llamadas.append(1)):
                for i in range(8):
                    app.geometry(f"+{50 + i * 15}+60")
                    app.update()
                from pcmc.ui_common import flush_resize
                flush_resize()
                self.assertGreaterEqual(len(llamadas), 1, "se redibuja al mover")
                self.assertLessEqual(len(llamadas), 3, "una vez cuando se queda quieta, no en cada paso")

    # ---------------------------------------------------------------- v1.0.43
    def _bombear(self, seg):
        import time
        t0 = time.time()
        while time.time() - t0 < seg:
            self.app.update()
            time.sleep(0.01)

    def _errores_de_tk(self, app):
        errores = []
        app.report_callback_exception = lambda e, v, t: errores.append(f"{e.__name__}: {v}")
        return errores

    def test_v1043_los_nombres_de_comando_de_tcl_no_se_reutilizan(self):
        """La causa del «<lambda>() missing 2 required positional arguments: 'w' and 'h'»: un `after` que un widget
        dejó pendiente al destruirse disparaba, con el nombre reutilizado, el lambda de OTRO widget sin argumentos."""
        import tkinter
        import time
        raiz = tkinter.Tk()
        raiz.withdraw()
        errores = []
        raiz.report_callback_exception = lambda e, v, t: errores.append(f"{e.__name__}: {v}")
        try:
            nombres = []
            for _ in range(300):
                f = tkinter.Frame(raiz)
                f.after(15, lambda: None)  # `after` pendiente con un lambda
                f.destroy()                # se borra su comando, pero el `after` sigue en la cola de Tcl
                nombres.append(raiz.register(lambda w, h: None))  # lambda de tamaño nuevo (w, h)
            self.assertEqual(len(set(nombres)), len(nombres), "ningún nombre se repite")
            t0 = time.time()
            while time.time() - t0 < 0.15:
                raiz.update()
                time.sleep(0.005)
            self.assertEqual(errores, [], "los `after` viejos no pueden llamar a un lambda ajeno")
        finally:
            raiz.destroy()

    def test_v1043_el_lambda_de_tamano_acepta_llamadas_sin_argumentos(self):
        self.app = app = nueva_app(admin=True, theme="dark", geometry="1100x680+0+0")
        errores = self._errores_de_tk(app)
        app.show("settings")
        app.update()
        widgets = []

        def buscar(w):
            for ch in w.winfo_children():
                if isinstance(ch, ui_common.ctk.CTkFrame):
                    widgets.append(ch)
                buscar(ch)
        buscar(app.content)
        self.assertTrue(widgets)
        probados = 0
        for w in widgets[:12]:
            guion = str(app.tk.call("bind", w._w, "<Configure>"))
            cmd = guion.split()[0]
            self.assertIn("%w %h", guion)
            app.tk.call(cmd)                       # sin argumentos (lo que fallaba)
            app.tk.call(cmd, "120", "80")          # lo normal: %w %h
            app.tk.call(cmd, "", "")               # %w y %h vacíos
            probados += 1
        self.assertGreaterEqual(probados, 3)
        self.assertEqual(errores, [])

    def test_v1043_si_el_manejador_de_tamano_falla_la_ventana_se_recupera(self):
        self.app = app = nueva_app(admin=True, theme="dark", geometry="1100x680+0+0")
        self._errores_de_tk(app)
        app.show("settings")
        self._bombear(0.3)
        from pcmc.util import data_dir
        log = os.path.join(data_dir(), "registros", "errores.log")
        antes = os.path.getsize(log) if os.path.exists(log) else 0
        with mock.patch.object(ui_common.ctk.CTkFrame, "_update_dimensions_event",
                               side_effect=RuntimeError("el manejador de tamaño se rompió")):
            roto = ui_common.ctk.CTkFrame(app.content, width=50, height=50)
            roto.place(x=0, y=0)
            app.update()
            llamadas = []
            real = app._recuperar_ventana
            app._recuperar_ventana = lambda motivo="", forzar=False: (llamadas.append(motivo), real(motivo, forzar))
            roto.configure(width=120, height=90)  # dispara <Configure> en el widget roto
            self._bombear(0.7)
        self.assertTrue(llamadas, "la ventana se recuperó")
        self.assertTrue(app._esta_armada())
        self.assertTrue(app.content.winfo_viewable(), "el contenido se ve")
        with open(log, encoding="utf-8") as f:
            f.seek(antes)
            self.assertIn("el manejador de tamaño", f.read())

    def test_v1043_si_la_ventana_no_quedo_armada_se_vuelve_a_armar(self):
        self.app = app = nueva_app(admin=True, theme="dark", geometry="1100x680+0+0")
        app.show("clean")
        self._bombear(0.2)
        armada = iter([False, True, True, True])
        with mock.patch.object(app, "_esta_armada", side_effect=lambda: next(armada, True)),                 mock.patch.object(app, "rebuild", wraps=app.rebuild) as rearmar:
            app._recuperar_ventana("prueba", forzar=True)
        rearmar.assert_called_once()
        self._bombear(0.2)
        self.assertTrue(app._esta_armada())
        self.assertTrue(app.content.winfo_viewable())

    def test_v1043_al_cambiar_de_monitor_se_acomoda_y_se_redibuja(self):
        with mock.patch.object(liquid, "disponible", return_value=True),                 mock.patch.object(liquid, "activar", side_effect=lambda w: liquid.ESTADO.update(hwnd=1) or True),                 mock.patch.object(liquid, "activo", return_value=True),                 mock.patch.object(liquid, "reaplicar", return_value=True) as reaplicar:
            self.app = app = nueva_app(admin=True, theme="glass", geometry="1100x680+60+60")
            self._bombear(0.3)
            self.assertTrue(ui_common.ACTIVE["liquid"])
            app._monitor = None    # sin línea base: la primera medición solo la anota
            monitor = {"id": 101}  # el monitor «actual» lo decide la prueba (los eventos reales no lo cambian)
            with mock.patch.object(app, "_monitor_actual", side_effect=lambda: monitor["id"]):
                motivos = []
                real = app._recuperar_ventana
                app._recuperar_ventana = lambda motivo="", forzar=False: (motivos.append(motivo),
                                                                          real(motivo, True))
                app._al_mover(60, 60)    # primera vez: solo se anota en qué monitor está
                app._al_mover(80, 60)    # sigue en el mismo monitor
                self._bombear(0.4)
                self.assertEqual(motivos, [], "dentro del mismo monitor no hace falta")
                monitor["id"] = 202
                app._al_mover(2700, 60)  # pasó a otro monitor
                self._bombear(0.5)
            self.assertEqual(len(motivos), 1)
            self.assertIn("monitor", motivos[0])
            reaplicar.assert_called()
            self.assertTrue(app._esta_armada())
            self.assertTrue(app.content.winfo_viewable())

    def test_nada_se_corta_con_el_glass_liquido(self):
        import test_responsivo as tr
        with mock.patch.object(liquid, "disponible", return_value=True), \
                mock.patch.object(liquid, "activar", return_value=True), \
                mock.patch.object(liquid, "activo", return_value=False):
            fallos = []
            for expandida in (False, True):
                self.app = app = nueva_app(admin=False, theme="glass", geometry="1100x680+0+0")
                app._glass_expanded = expandida
                app.glass.build()
                for k in tr.PAGINAS:
                    app.show(k)
                    tr._asentar(app)
                    fallos += [f"{'expandida' if expandida else 'plegada'} {k}: {p}" for p in tr.auditar(app.content)]
                cerrar(app)
        self.assertEqual(fallos, [], "\n".join(fallos[:20]))


if __name__ == "__main__":
    unittest.main()
