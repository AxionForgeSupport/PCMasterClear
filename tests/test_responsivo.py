"""Diseño responsivo (v1.0.23): al cambiar el tamaño de la ventana nada se distorsiona, se corta ni se encima.

Dos partes:
- Lógica pura (siempre se ejecuta, sin pantalla): reparto de anchos de las columnas, líneas de la barra de
  botones, ancho de línea de los textos.
- Ventana real (customtkinter): recorre todas las pantallas y los diálogos a varios tamaños y busca widgets
  que se salgan de su contenedor, textos cuyo contenido pide más sitio del que tienen y columnas de tabla que
  suman más que la tabla. Necesita pantalla: en Windows funciona directo; en Linux hace falta DISPLAY (Xvfb).
  Sin pantalla se omite. Fuera de Windows, los módulos de Windows (winreg, ctypes.windll) se simulan.

Ejecutar:  python -m unittest tests/test_responsivo.py   (desde la carpeta del proyecto)
"""
import os
import sys
import tempfile
import tkinter as tk
import types
import unittest
from tkinter import ttk
from unittest import mock

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, os.path.join(RAIZ, "src"))

from pcmc.ui_common import fit_column_widths, flush_resize, wrap_rows, wrap_width  # noqa: E402
from pcmc.medicion import Medicion  # noqa: E402
from pcmc.util import APP_VERSION  # noqa: E402

# ----------------------------------------------------------------- lógica pura (sin pantalla)
class TestAnchosDeColumnas(unittest.TestCase):
    def test_si_caben_quedan_como_estaban(self):
        base = {"a": 100, "b": 200}
        self.assertEqual(fit_column_widths(base, {"a": 50, "b": 50}, 400), base)

    def test_si_no_caben_se_achican_juntas_sin_bajar_del_minimo(self):
        base = {"a": 300, "b": 300, "c": 200}
        mins = {"a": 100, "b": 100, "c": 60}
        r = fit_column_widths(base, mins, 500)
        self.assertAlmostEqual(sum(r.values()), 500, places=6)
        for k in base:
            self.assertGreaterEqual(r[k], mins[k] - 1e-9)
            self.assertLessEqual(r[k], base[k] + 1e-9)
        # proporcional: la más ancha pierde más
        self.assertLess(r["a"] - mins["a"], base["a"] - mins["a"])

    def test_si_ni_con_los_minimos_caben_quedan_en_minimos(self):
        base = {"a": 300, "b": 300}
        mins = {"a": 120, "b": 120}
        self.assertEqual(fit_column_widths(base, mins, 100), mins)


class TestLineasDeBarra(unittest.TestCase):
    def test_una_linea_si_todo_cabe(self):
        self.assertEqual(wrap_rows([100, 100, 100], 320), [[0, 1, 2]])

    def test_pasa_a_otra_linea_en_orden_y_ninguna_se_sale(self):
        needs = [100, 100, 100, 100, 50]
        rows = wrap_rows(needs, 250)
        self.assertEqual(rows, [[0, 1], [2, 3, 4]])
        for row in rows:
            self.assertLessEqual(sum(needs[i] for i in row), 250)

    def test_un_elemento_mas_ancho_que_la_linea_va_solo(self):
        self.assertEqual(wrap_rows([400, 100], 300), [[0], [1]])

    def test_sin_elementos_no_hay_lineas(self):
        self.assertEqual(wrap_rows([], 300), [[]])


class TestAnchoDeTexto(unittest.TestCase):
    def test_sin_tamano_todavia_no_se_toca(self):
        self.assertIsNone(wrap_width(None, 10, 900))
        self.assertIsNone(wrap_width(50, 10, 900))

    def test_el_texto_nunca_pasa_del_contenedor(self):
        for ancho in range(300, 2000, 37):
            self.assertLessEqual(wrap_width(ancho, 44, 860), ancho - 44)

    def test_en_ventanas_grandes_queda_el_ancho_de_siempre(self):
        self.assertEqual(wrap_width(1600, 44, 860), 860)
        self.assertEqual(wrap_width(1600, 8, 900), 900)


class TestVersion(unittest.TestCase):
    def test_version_actual(self):
        self.assertEqual(APP_VERSION, "1.0.27")


# ----------------------------------------------------------------- ventana real (con pantalla)
def _preparar_entorno():
    """Carpeta de prueba para los ajustes (no toca la configuración real) y, fuera de Windows, módulos simulados."""
    cfg = tempfile.mkdtemp(prefix="pcmc_resp_")
    os.environ["ProgramData"] = os.path.join(cfg, "pd")
    os.environ["LOCALAPPDATA"] = os.path.join(cfg, "la")
    os.environ["PCMC_NO_UPDATE_CHECK"] = "1"  # v1.0.25: sin consultar GitHub
    if sys.platform == "win32":
        return
    import ctypes
    for nombre in ("winreg", "win32api", "win32com", "win32com.client", "win32timezone"):
        try:
            __import__(nombre)
        except Exception:
            m = types.ModuleType(nombre)
            m.__getattr__ = lambda attr: (lambda *a, **k: None)
            sys.modules.setdefault(nombre, m)
    for nombre, val in (("HKEY_CURRENT_USER", 1), ("HKEY_LOCAL_MACHINE", 2), ("KEY_READ", 0x20019),
                        ("KEY_WOW64_64KEY", 0x100), ("KEY_WOW64_32KEY", 0x200), ("KEY_SET_VALUE", 2),
                        ("REG_SZ", 1), ("REG_DWORD", 4)):
        setattr(sys.modules["winreg"], nombre, val)
    if not hasattr(ctypes, "windll"):
        ctypes.windll = mock.MagicMock()


def _hay_pantalla():
    _preparar_entorno()
    try:
        r = tk.Tk()
        r.destroy()
        return True
    except tk.TclError:
        return False


HAY_PANTALLA = _hay_pantalla()
PAGINAS = ["clean", "disk", "dup", "startup", "apps", "winapps", "restore", "history", "manual", "settings"]
TAMANOS = [(1100, 680), (1280, 800), (1600, 900), (1920, 1080)]  # 1100x680 es el mínimo de la ventana

if HAY_PANTALLA:
    import customtkinter as ctk  # noqa: E402

    from pcmc import app as appmod  # noqa: E402
    from pcmc import i18n  # noqa: E402
    from pcmc.leftovers import Leftover  # noqa: E402
    from pcmc.ui_clean import SummaryDialog, show_item_list  # noqa: E402
    from pcmc.ui_leftovers import LeftoversDialog  # noqa: E402

    class _Item:
        def __init__(self, display, size):
            self.display, self.size = display, size

    def _mapeado(w):
        try:
            return w.winfo_ismapped()
        except tk.TclError:
            return False

    def _texto(w):
        try:
            return str(w.cget("text"))
        except Exception:  # noqa: BLE001 (widgets sin texto)
            return ""

    def auditar(raiz):
        """Lista de problemas visibles dentro de `raiz` (vacía = nada se corta ni se sale)."""
        problemas = []
        textos = (ctk.CTkLabel, ctk.CTkButton, ctk.CTkCheckBox, ctk.CTkSwitch, ctk.CTkSegmentedButton, ctk.CTkEntry)

        def recorrer(x, en_scroll):
            for ch in x.winfo_children():
                if not _mapeado(ch):
                    recorrer(ch, en_scroll)
                    continue
                if isinstance(ch, ttk.Treeview) and ch.winfo_width() > 2:
                    cols = list(ch["columns"]) + (["#0"] if "tree" in str(ch["show"]) else [])
                    suma = sum(int(ch.column(c, "width")) for c in cols)
                    if suma > ch.winfo_width() + 4:
                        problemas.append(f"tabla: columnas suman {suma} y la tabla mide {ch.winfo_width()}")
                # Contenido: lo que pide un texto, un botón o una casilla debe caber en lo que tiene
                if isinstance(ch, textos):
                    txt = _texto(ch)
                    if ch.winfo_width() > 2 and ch.winfo_reqwidth() > ch.winfo_width() + 3:
                        problemas.append(f"{type(ch).__name__} «{txt[:40]}»: pide {ch.winfo_reqwidth()} px "
                                         f"de ancho y tiene {ch.winfo_width()}")
                    if ch.winfo_height() > 2 and ch.winfo_reqheight() > ch.winfo_height() + 3:
                        problemas.append(f"{type(ch).__name__} «{txt[:40]}»: pide {ch.winfo_reqheight()} px "
                                         f"de alto y tiene {ch.winfo_height()}")
                # Posición: un widget dentro de un marco no puede salirse por la derecha (ni por abajo, si el
                # marco no tiene desplazamiento). En un marco con desplazamiento solo importa lo horizontal.
                if isinstance(x, ctk.CTkFrame) and not isinstance(x, ctk.CTkScrollableFrame) and \
                        isinstance(ch, (ctk.CTkFrame,) + textos):
                    derecha = ch.winfo_x() + ch.winfo_width() > x.winfo_width() + 3
                    abajo = ch.winfo_y() + ch.winfo_height() > x.winfo_height() + 3
                    if derecha or (abajo and not en_scroll):
                        problemas.append(f"{type(ch).__name__} se sale de su contenedor "
                                         f"{type(x).__name__} ({'derecha' if derecha else 'abajo'})")
                recorrer(ch, en_scroll or isinstance(ch, (ctk.CTkScrollableFrame, tk.Canvas)))
        recorrer(raiz, False)
        return problemas

    def _toplevels(raiz):
        """Ventanas hijas (diálogos) abiertas bajo `raiz`."""
        out = []

        def walk(w):
            for ch in w.winfo_children():
                if isinstance(ch, ctk.CTkToplevel):
                    out.append(ch)
                walk(ch)
        walk(raiz)
        return out

    def _asentar(*widgets):
        # v1.0.27: el trabajo de redimensionado se agrupa (corre unos ms después): flush_resize lo hace ya
        for _ in range(3):
            for w in widgets:
                w.update()
                w.update_idletasks()
            flush_resize()
        for w in widgets:
            w.update_idletasks()

    @unittest.skipUnless(HAY_PANTALLA, "no hay pantalla (en Linux: DISPLAY con Xvfb)")
    class TestVentanaResponsiva(unittest.TestCase):
        @classmethod
        def setUpClass(cls):
            i18n.LANG, i18n.THEME = "es", "dark"
            appmod.apply_appearance()
            cls.app = appmod.App(admin=False)
            cls.app.geometry(f"{TAMANOS[0][0]}x{TAMANOS[0][1]}+0+0")
            _asentar(cls.app)

        @classmethod
        def tearDownClass(cls):
            cls.app.destroy()

        def _tamano(self, ancho, alto):
            self.app.geometry(f"{ancho}x{alto}+0+0")
            _asentar(self.app)

        def test_cada_pantalla_en_cada_tamano_sin_recortes(self):
            fallos = []
            for ancho, alto in TAMANOS:
                self._tamano(ancho, alto)
                for key in PAGINAS:
                    self.app.show(key)
                    _asentar(self.app)
                    for p in auditar(self.app.content):
                        fallos.append(f"{ancho}x{alto} {key}: {p}")
            self.assertEqual(fallos, [], "\n".join(fallos[:40]))

        def test_al_achicar_y_agrandar_la_ventana_sigue_sin_recortes(self):
            fallos = []
            for ancho, alto in [(1600, 900), (1100, 680), (1920, 1080), (1100, 680)]:
                self._tamano(ancho, alto)
                for key in ("clean", "restore", "winapps"):
                    self.app.show(key)
                    _asentar(self.app)
                    fallos += [f"{ancho}x{alto} {key}: {p}" for p in auditar(self.app.content)]
            self.assertEqual(fallos, [])

        def test_pie_del_menu_siempre_visible(self):
            """Configuración y los avisos del pie quedan dentro de la ventana, en el tamaño mínimo."""
            self._tamano(*TAMANOS[0])
            app = self.app
            top = app.winfo_rooty() + app.winfo_height()
            encontrados = []

            def revisar(x):
                for ch in x.winfo_children():
                    if isinstance(ch, ctk.CTkLabel) and "100%" in str(ch.cget("text")) and _mapeado(ch):
                        encontrados.append(ch)
                        self.assertLessEqual(ch.winfo_rooty() + ch.winfo_height(), top + 2,
                                             "el pie «100% local» queda fuera de la ventana")
                        self.assertLessEqual(ch.winfo_reqheight(), ch.winfo_height() + 3)
                    if isinstance(ch, ctk.CTkButton) and str(ch.cget("text")).strip().startswith("Configuraci") and _mapeado(ch):
                        encontrados.append(ch)
                        self.assertLessEqual(ch.winfo_rooty() + ch.winfo_height(), top + 2,
                                             "Configuración queda fuera de la ventana")
                    revisar(ch)
            revisar(app.side)
            self.assertGreaterEqual(len(encontrados), 2, "no encontré el pie del menú")

        def test_menu_con_desplazamiento_solo_si_no_cabe(self):
            """La barra del menú aparece solo cuando el menú no cabe en la altura de la ventana."""
            for ancho, alto in TAMANOS:
                self._tamano(ancho, alto)
                nav = self.app.navbox
                cabe = nav.inner.winfo_reqheight() <= nav.canvas.winfo_height()
                self.assertEqual(bool(nav.sb.winfo_ismapped()), not cabe, f"{ancho}x{alto}")

        def test_programada_diaria_semanal_y_mensual_sin_recortes(self):
            """Configuración: la fila de frecuencia, día y hora cambia de ancho con cada frecuencia."""
            self.app.show("settings")
            page = self.app.page("settings")
            fallos = []
            for ancho, alto in TAMANOS:
                self._tamano(ancho, alto)
                for etiqueta in ("Diaria", "Semanal", "Mensual"):
                    page.freq_seg.set(page.freq_names[{"Diaria": "diaria", "Semanal": "semanal",
                                                       "Mensual": "mensual"}[etiqueta]])
                    page._on_freq(None)
                    self.app.show("settings")
                    _asentar(self.app)
                    fallos += [f"{ancho}x{alto} {etiqueta}: {p}" for p in auditar(self.app.content)]
            self.assertEqual(fallos, [], "\n".join(fallos[:30]))

        def test_dialogo_de_lista_y_resumen_no_se_cortan(self):
            self._tamano(*TAMANOS[0])
            items = [_Item(f"C:\\Temp\\archivo muy largo {i} con un nombre bastante largo.tmp", 1000 + i)
                     for i in range(30)]
            fallos = []

            def dentro_del_dialogo():
                for dlg in _toplevels(self.app):
                    dlg.geometry("640x480+0+0")
                    _asentar(dlg)
                    fallos.extend(auditar(dlg))
                    dlg.destroy()
            self.app.after(400, dentro_del_dialogo)
            show_item_list(self.app.page("clean"), "Prueba", [("Temporales", items)],
                           warnings=["Aviso largo: " + "texto " * 40], confirm_text="Limpiar ahora")
            self.assertEqual(fallos, [], "\n".join(fallos[:20]))

            fallos = []
            resumen = [{"nombre": "Archivos temporales de Windows con nombre largo", "liberado": 10 ** 9,
                        "borrados": 12, "saltados": 2}]
            dlg = SummaryDialog(self.app, resumen, Medicion(0, 10 ** 9, True), 10 ** 9, 10 ** 8, "C:\\registro.txt", "Punto de prueba " * 6)
            for ancho, alto in [(720, 560), (900, 700)]:  # 720x560 es el mínimo del resumen (ver SummaryDialog)
                dlg.geometry(f"{ancho}x{alto}+0+0")
                _asentar(dlg)
                fallos += [f"resumen {ancho}x{alto}: {p}" for p in auditar(dlg)]
            dlg.destroy()
            self.assertEqual(fallos, [], "\n".join(fallos[:20]))

        def test_dialogo_de_residuos_en_su_minimo(self):
            self._tamano(*TAMANOS[0])
            items = [Leftover(f"C:\\Program Files\\Restos\\carpeta {i} " + "x" * 60, 2 ** 20 * i, "carpeta",
                              "quedó en el disco después de desinstalar") for i in range(1, 15)]
            dlg = LeftoversDialog(self.app, "Programa de prueba con nombre largo", items)
            fallos = []
            for ancho, alto in [(1100, 680), (820, 480)]:
                dlg.geometry(f"{ancho}x{alto}+0+0")
                _asentar(dlg)
                fallos += [f"residuos {ancho}x{alto}: {p}" for p in auditar(dlg)]
            dlg.destroy()
            self.assertEqual(fallos, [], "\n".join(fallos[:20]))



if __name__ == "__main__":
    unittest.main()
