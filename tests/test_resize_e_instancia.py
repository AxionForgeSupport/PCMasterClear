"""v1.0.27/v1.0.28: redimensionado suave y una sola copia abierta.

- Redimensionado: los eventos <Configure> se agrupan (un solo recálculo por grupo, no uno por píxel) y cambiar
  el tamaño no reconstruye widgets.
- v1.0.28: MIENTRAS se arrastra el borde no corre ningún ajuste propio (textos, barras, columnas): todo corre una
  vez cuando la ventana se queda quieta, y el resultado final es correcto. Tampoco se redibujan los marcos
  transparentes ni lo que queda fuera de la ventana, la barra de desplazamiento no fuerza redibujos completos y
  el manejador de tamaño de la ventana no se llama por cada widget.
- Instancia única: el bloqueo de archivo detecta una segunda copia (también entre procesos), se libera solo si
  el proceso muere, y main() no abre ventana si el bloqueo ya está tomado. Con el bloqueo libre arranca normal.

Ejecutar:  python -m unittest discover -s tests -p "test_resize_e_instancia.py"   (desde la carpeta del proyecto)
"""
import os
import subprocess
import types
import sys
import tempfile
import time
import unittest
from unittest import mock

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# v1.0.30: importar no cambia nada. Mientras corren las pruebas de este módulo, los ajustes y el bloqueo van a
# una carpeta de prueba (no tocan C:\ProgramData\PCMasterClear real); al terminar todo vuelve como estaba.
_ENTORNO = {}


def setUpModule():
    import shutil
    tmp = tempfile.mkdtemp(prefix="pcmc_v1027_")
    env = mock.patch.dict(os.environ, {"PCMC_NO_UPDATE_CHECK": "1", "ProgramData": os.path.join(tmp, "pd"),
                                       "LOCALAPPDATA": os.path.join(tmp, "la")})
    env.start()
    _ENTORNO["env"], _ENTORNO["tmp"], _ENTORNO["rm"] = env, tmp, shutil.rmtree


def _simular_windows():
    """Fuera de Windows: módulos simulados (igual que test_responsivo) para poder abrir la ventana real."""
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


_simular_windows()

from pcmc import instancia  # noqa: E402
from pcmc import ui_common  # noqa: E402
from pcmc.ui_common import Coalescer, flush_resize  # noqa: E402

HAY_PANTALLA = os.name == "nt" or bool(os.environ.get("DISPLAY"))  # en Linux: con Xvfb (xvfb-run)
EN_WINDOWS = os.name == "nt"


# ----------------------------------------------------------------- agrupador (sin pantalla)
class _RaizFalsa:
    """Imita lo justo de un widget de Tk: after / after_cancel / winfo_exists."""

    def __init__(self):
        self.tareas = {}
        self.n = 0

    def _root(self):
        return self

    def after(self, _ms, fn):
        self.n += 1
        self.tareas[f"after#{self.n}"] = fn
        return f"after#{self.n}"

    def after_cancel(self, job):
        self.tareas.pop(job, None)

    def winfo_exists(self):
        return True

    def disparar(self):
        tareas, self.tareas = self.tareas, {}
        for fn in tareas.values():
            fn()


class TestAgrupador(unittest.TestCase):
    def test_muchos_eventos_un_solo_recalculo(self):
        raiz, llamadas = _RaizFalsa(), []
        co = Coalescer(raiz, lambda: llamadas.append(1))
        for _ in range(200):  # 200 píxeles de arrastre
            co(None)
        self.assertEqual(len(raiz.tareas), 1, "debe programar una sola tarea por grupo de eventos")
        self.assertEqual(llamadas, [], "no debe trabajar en el mismo evento")
        raiz.disparar()
        self.assertEqual(llamadas, [1])

    def test_despues_de_correr_vuelve_a_programar(self):
        raiz, llamadas = _RaizFalsa(), []
        co = Coalescer(raiz, lambda: llamadas.append(1))
        co(None)
        raiz.disparar()
        co(None)
        co(None)
        raiz.disparar()
        self.assertEqual(len(llamadas), 2)

    def test_flush_resize_ejecuta_lo_pendiente(self):
        raiz, llamadas = _RaizFalsa(), []
        co = Coalescer(raiz, lambda: llamadas.append(1))
        co(None)
        flush_resize()
        self.assertEqual(llamadas, [1])
        raiz.disparar()  # la tarea programada se canceló: no corre dos veces
        self.assertEqual(llamadas, [1])

    def test_mientras_se_arrastra_no_corre_y_al_soltar_corre_una_vez(self):
        """v1.0.28: si la ventana acaba de cambiar de tamaño, la tarea se vuelve a programar sin trabajar."""
        raiz, llamadas = _RaizFalsa(), []
        co = Coalescer(raiz, lambda: llamadas.append(1))
        reloj = {"t": 1000.0}
        with mock.patch.object(ui_common.time, "monotonic", lambda: reloj["t"]):
            ui_common._ultimo["t"] = reloj["t"]  # el borde se está arrastrando ahora
            for paso in range(30):  # 30 pasos de arrastre, uno cada 16 ms
                co(None)
                reloj["t"] += 0.016
                ui_common._ultimo["t"] = reloj["t"]
                raiz.disparar()
                self.assertEqual(llamadas, [], f"no debe trabajar durante el arrastre (paso {paso})")
                self.assertEqual(len(raiz.tareas), 1, "sigue habiendo UNA tarea esperando")
            reloj["t"] += (ui_common.SETTLE_MS - 1) / 1000  # todavía no pasó el tiempo de calma
            raiz.disparar()
            self.assertEqual(llamadas, [])
            reloj["t"] += 0.002  # ya pasó: corre una sola vez
            raiz.disparar()
            self.assertEqual(llamadas, [1])
            self.assertEqual(raiz.tareas, {})
        ui_common._ultimo["t"] = -1e9

    def test_sin_arrastre_corre_a_los_pocos_ms_como_antes(self):
        raiz, llamadas = _RaizFalsa(), []
        co = Coalescer(raiz, lambda: llamadas.append(1))
        ui_common._ultimo["t"] = -1e9
        co(None)
        raiz.disparar()
        self.assertEqual(llamadas, [1])

    def test_una_sola_tarea_para_muchos_agrupadores(self):
        raiz = _RaizFalsa()
        cos = [Coalescer(raiz, lambda: None) for _ in range(50)]
        for _ in range(20):
            for co in cos:
                co(None)
        self.assertEqual(len(raiz.tareas), 1, "un solo temporizador para toda la ventana, no uno por widget")
        raiz.disparar()
        self.assertEqual([co.runs for co in cos], [1] * 50)


# ----------------------------------------------------------------- bloqueo de instancia
@unittest.skipUnless(EN_WINDOWS, "msvcrt.locking solo existe en Windows")
class TestBloqueo(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(prefix="pcmc_lock_"), "sub", "instancia.lock")

    def test_importar_no_toma_el_bloqueo(self):
        # pcmc.app ya se pudo importar (aquí o en otra prueba) y el bloqueo real sigue libre
        import pcmc.app  # noqa: F401
        b = instancia.adquirir()
        self.assertIsInstance(b, instancia.Bloqueo)
        b.soltar()

    def test_segunda_copia_detectada(self):
        b = instancia.adquirir(self.path)
        self.assertIsInstance(b, instancia.Bloqueo)
        try:
            self.assertEqual(instancia.adquirir(self.path), instancia.OCUPADO)
        finally:
            b.soltar()
        b2 = instancia.adquirir(self.path)
        self.assertIsInstance(b2, instancia.Bloqueo, "al soltarlo debe quedar libre")
        b2.soltar()

    def test_otro_proceso_y_cierre_brusco(self):
        """Otro proceso toma el bloqueo: aquí se ve ocupado. Se le mata (cierre brusco): queda libre solo."""
        codigo = ("import sys, time; sys.path.insert(0, sys.argv[2]); from pcmc import instancia; "
                  "b = instancia.adquirir(sys.argv[1]); print('ok' if b not in (None, instancia.OCUPADO) "
                  "else 'no', flush=True); time.sleep(60)")
        p = subprocess.Popen([sys.executable, "-c", codigo, self.path, os.path.join(RAIZ, "src")],
                             stdout=subprocess.PIPE, text=True)
        try:
            self.assertEqual(p.stdout.readline().strip(), "ok")
            self.assertEqual(instancia.adquirir(self.path), instancia.OCUPADO)
        finally:
            p.kill()
            p.wait()
            p.stdout.close()
        b = None
        for _ in range(50):  # Windows suelta el bloqueo al cerrar el proceso (casi siempre al instante)
            b = instancia.adquirir(self.path)
            if isinstance(b, instancia.Bloqueo):
                break
            time.sleep(0.1)
        self.assertIsInstance(b, instancia.Bloqueo, "un cierre brusco no debe dejar la app bloqueada")
        b.soltar()


# ----------------------------------------------------------------- arranque (main) sin abrir ventanas reales
class TestArranque(unittest.TestCase):
    def setUp(self):
        from pcmc import app as appmod
        self.appmod = appmod

    def test_con_otra_copia_no_crea_ventana(self):
        a = self.appmod
        with mock.patch.object(a.instancia, "adquirir", return_value=a.instancia.OCUPADO), \
                mock.patch.object(a.instancia, "traer_al_frente", return_value=True) as frente, \
                mock.patch.object(a, "App") as App, mock.patch.object(a, "admin_gate") as gate:
            a.main()
        App.assert_not_called()
        gate.assert_not_called()
        frente.assert_called_once()

    @unittest.skipUnless(EN_WINDOWS, "msvcrt.locking solo existe en Windows")
    def test_con_bloqueo_libre_arranca_normal_y_lo_suelta_al_cerrar(self):
        a = self.appmod
        path = os.path.join(tempfile.mkdtemp(prefix="pcmc_lock_"), "instancia.lock")
        real = instancia.adquirir
        visto = {}

        class AppFalsa:
            def __init__(self, admin):
                visto["admin"] = admin
                # Mientras la app está abierta, otra copia ve el bloqueo tomado
                visto["durante"] = real(path)

            def mainloop(self):
                pass

        with mock.patch.object(a.instancia, "adquirir", side_effect=lambda p=None: real(path)), \
                mock.patch.object(a.instancia, "traer_al_frente") as frente, \
                mock.patch.object(a, "is_admin", return_value=True), mock.patch.object(a, "App", AppFalsa):
            a.main()
        self.assertEqual(visto["admin"], True)
        self.assertEqual(visto["durante"], instancia.OCUPADO)
        frente.assert_not_called()
        b = real(path)
        self.assertIsInstance(b, instancia.Bloqueo, "al cerrar la app el bloqueo debe quedar libre")
        b.soltar()

    def test_sin_archivo_de_bloqueo_la_app_se_abre_igual(self):
        a = self.appmod
        abierta = []

        class AppFalsa:
            def __init__(self, admin):
                abierta.append(admin)

            def mainloop(self):
                pass
        with mock.patch.object(a.instancia, "adquirir", return_value=None), \
                mock.patch.object(a, "is_admin", return_value=True), mock.patch.object(a, "App", AppFalsa):
            a.main()
        self.assertEqual(abierta, [True])


# ----------------------------------------------------------------- ventana real
_VENTANA = {}


def _ventana():
    """Una sola ventana para todas las pruebas del módulo: los iconos de customtkinter quedan ligados a la
    primera raíz de Tk, así que crear una segunda en el mismo proceso da «image pyimage3 doesn't exist»."""
    if "app" not in _VENTANA:
        from ventana import nueva_app  # sin pantalla: unittest.SkipTest
        app = nueva_app(admin=False, geometry="1280x800+0+0")
        flush_resize()
        _VENTANA["app"] = app
    return _VENTANA["app"]


def tearDownModule():
    app = _VENTANA.pop("app", None)
    if app is not None:
        app.destroy()
    env = _ENTORNO.pop("env", None)
    if env is not None:
        env.stop()
        _ENTORNO["rm"](_ENTORNO.pop("tmp"), True)


@unittest.skipUnless(HAY_PANTALLA, "no hay pantalla")
class TestRedimensionadoLigero(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = _ventana()

    def _todos(self):
        out = []

        def walk(w):
            for ch in w.winfo_children():
                out.append(str(ch))
                walk(ch)
        walk(self.app)
        return out

    def _filas(self):
        from pcmc.ui_clean import CategoryRow
        out = []

        def walk(w):
            for ch in w.winfo_children():
                if isinstance(ch, CategoryRow):
                    out.append(ch)
                walk(ch)
        walk(self.app.page("clean"))
        return out

    def test_rafaga_de_eventos_un_solo_ajuste_por_widget(self):
        self.app.show("clean")
        self.app.update()
        flush_resize()
        filas = self._filas()
        self.assertTrue(filas, "no encontré las filas de Limpieza")
        antes = [f._fit_soon.runs for f in filas]
        nav_antes = self.app.navbox._sync_soon.runs
        # Un cambio de tamaño real llega a cada fila y al menú a través del agrupador
        self.app.geometry("1500x760+0+0")
        self.app.update()
        flush_resize()
        self.assertTrue(all(f._fit_soon.runs > a for f, a in zip(filas, antes)))
        self.assertGreater(self.app.navbox._sync_soon.runs, nav_antes)
        antes = [f._fit_soon.runs for f in filas]
        nav_antes = self.app.navbox._sync_soon.runs
        for _ in range(60):  # 60 eventos seguidos, como al arrastrar el borde
            for f in filas:
                f._fit_soon(None)
            self.app.navbox._sync_soon(None)
        self.assertEqual([f._fit_soon.runs for f in filas], antes, "no debe recalcular en cada evento")
        flush_resize()
        self.assertEqual([f._fit_soon.runs - a for f, a in zip(filas, antes)], [1] * len(filas))
        self.assertEqual(self.app.navbox._sync_soon.runs - nav_antes, 1)

    def test_barra_de_botones_un_solo_acomodo(self):
        self.app.show("apps")
        self.app.update()
        flush_resize()
        from pcmc.ui_common import Toolbar
        barras = []

        def walk(w):
            for ch in w.winfo_children():
                if isinstance(ch, Toolbar):
                    barras.append(ch)
                walk(ch)
        walk(self.app.page("apps"))
        self.assertTrue(barras)
        tb = barras[0]
        antes = tb._relayout.runs
        self.app.geometry("1180x720+0+0")  # un cambio de tamaño real llega a la barra por el agrupador
        self.app.update()
        flush_resize()
        self.assertGreater(tb._relayout.runs, antes)
        antes = tb._relayout.runs
        llamadas = []
        tb._relayout.func = lambda: (llamadas.append(1), tb._layout())
        try:
            for _ in range(80):
                tb._relayout(None)
            self.assertEqual(llamadas, [], "no debe acomodar en cada evento")
            flush_resize()
            self.assertEqual(llamadas, [1])
        finally:
            tb._relayout.func = tb._layout
        self.assertEqual(tb._relayout.runs - antes, 1)

    def test_cambiar_de_tamano_no_reconstruye_widgets(self):
        for key in ("clean", "apps", "settings"):
            self.app.show(key)
        self.app.show("clean")
        self.app.update()
        flush_resize()
        antes = self._todos()
        for ancho, alto in [(1100, 680), (1600, 900), (1920, 1080), (1150, 700), (1280, 800)]:
            self.app.geometry(f"{ancho}x{alto}+0+0")
            self.app.update()
            flush_resize()
        self.assertEqual(self._todos(), antes, "el redimensionado no debe crear ni destruir widgets")


# ----------------------------------------------------------------- v1.0.28: arrastre real del borde
def _recorrer(w, out):
    for ch in w.winfo_children():
        out.append(ch)
        _recorrer(ch, out)
    return out


@unittest.skipUnless(HAY_PANTALLA, "no hay pantalla")
class TestArrastreSuave(unittest.TestCase):
    """Simula arrastrar la esquina: muchos cambios de tamaño seguidos, procesando los eventos en cada paso."""

    @classmethod
    def setUpClass(cls):
        import customtkinter as ctk
        cls.ctk = ctk
        cls.app = _ventana()

    def _asentar(self):
        for _ in range(3):
            self.app.update()
            flush_resize()
        self.app.update_idletasks()

    def _arrastrar(self, pasos):
        """Arrastra por `pasos` [(ancho, alto)] con un tiempo de calma enorme: así, aunque la máquina sea lenta,
        el arrastre no «termina» a la mitad. Devuelve cuántos ajustes propios corrieron durante el arrastre."""
        corridas = []
        orig = Coalescer._run

        def contar(co):
            corridas.append(co)
            return orig(co)
        with mock.patch.object(ui_common, "SETTLE_MS", 60_000), mock.patch.object(Coalescer, "_run", contar):
            for w, h in pasos:
                self.app.geometry(f"{w}x{h}")
                self.app.update()
            durante = len(corridas)
        return durante

    def _soltar(self):
        """Suelta el borde: espera de verdad el tiempo de calma (sin flush) para probar el temporizador real."""
        ui_common._ultimo["t"] = time.monotonic()
        fin = time.monotonic() + (ui_common.SETTLE_MS + 600) / 1000
        while time.monotonic() < fin:
            self.app.update()
            time.sleep(0.01)
        self.app.update_idletasks()

    @staticmethod
    def _pasos(desde, hasta, alto):
        paso = 6 if hasta > desde else -6
        return [(w, alto + (w - desde) // 5) for w in range(desde, hasta, paso)]

    def _filas(self):
        from pcmc.ui_clean import CategoryRow
        return [w for w in _recorrer(self.app.page("clean"), []) if isinstance(w, CategoryRow)]

    def _revisar_final(self, clave):
        """El layout final es correcto: textos partidos al ancho real, fondos dibujados al tamaño real y
        botones de las barras dentro de su barra."""
        from pcmc.ui_common import Toolbar, _invisible
        fallos = []
        todos = _recorrer(self.app.page(clave), [])
        for f in todos:
            if not f.winfo_ismapped():
                continue
            # Fondo con color de customtkinter: su rectángulo debe ocupar el tamaño real del widget
            if isinstance(f, (self.ctk.CTkFrame, self.ctk.CTkLabel)) and not _invisible(f):
                cv = getattr(f, "_canvas", None)
                caja = cv.bbox("inner_parts") if cv is not None else None
                if caja and f.winfo_width() > 30 and abs(caja[2] - f.winfo_width()) > 3:
                    fallos.append(f"{clave}: {f.winfo_class()} {f}: fondo de {caja[2]} px y mide {f.winfo_width()}")
            if isinstance(f, Toolbar):
                for w, *_r in f._items:
                    if w.winfo_ismapped() and w.winfo_x() + w.winfo_width() > f.winfo_width() + 1:
                        fallos.append(f"{clave}: botón fuera de su barra: {w}")
        if clave == "clean":
            for fila in self._filas():
                if abs(fila._wrap - fila.winfo_width()) > 4:
                    fallos.append(f"fila {fila.cat.id}: texto partido para {fila._wrap} px y mide {fila.winfo_width()}")
        return fallos

    def test_arrastrar_la_esquina_no_hace_trabajo_propio_y_el_final_queda_bien(self):
        for clave in ("clean", "apps", "settings"):
            with self.subTest(pantalla=clave):
                self.app.show(clave)
                self.app.geometry("1280x800")
                self._asentar()
                cambios = []
                orig_conf = self.ctk.CTkLabel.configure

                def conf(lbl, *a, **k):
                    if "wraplength" in k:
                        cambios.append(lbl)
                    return orig_conf(lbl, *a, **k)
                pasos = (self._pasos(1280, 1100, 800) + self._pasos(1100, 1700, 740)
                         + self._pasos(1700, 1160, 860))
                with mock.patch.object(self.ctk.CTkLabel, "configure", conf):
                    durante = self._arrastrar(pasos)
                    cambios_durante = len(cambios)
                self.assertEqual(durante, 0, "durante el arrastre no debe correr ningún ajuste propio")
                self.assertEqual(cambios_durante, 0, "durante el arrastre no se vuelven a partir los textos")
                self._soltar()
                self.assertEqual(ui_common._pendientes, {}, "al soltar debe correr todo lo pendiente")
                self.assertEqual(self._revisar_final(clave), [])

    def test_lo_transparente_y_lo_que_no_se_ve_no_se_redibuja_al_arrastrar(self):
        self.app.show("clean")
        self.app.geometry("1280x800")
        self._asentar()
        dibujos = []
        clases = [self.ctk.CTkFrame, self.ctk.CTkLabel]
        origs = {cls: cls._draw for cls in clases}

        def hacer(cls):
            def _draw(w, *a, **k):
                dibujos.append(w)
                return origs[cls](w, *a, **k)
            return _draw
        try:
            for cls in clases:
                cls._draw = hacer(cls)
            # El primer paso marca el inicio del arrastre; se cuentan los siguientes
            self._arrastrar([(1270, 800)])
            dibujos.clear()
            self._arrastrar([(w, 800) for w in range(1270, 1130, -6)])  # solo a lo ancho: el alto no cambia
            from pcmc.ui_common import _invisible
            transparentes = [w for w in dibujos if _invisible(w)]
            self.assertEqual(transparentes, [], "lo transparente no se redibuja al cambiar de tamaño")
            alto = self.app.winfo_height()
            ocultas = [f for f in self._filas() if f.winfo_rooty() - self.app.winfo_rooty() >= alto]
            self.assertTrue(ocultas, "la lista de Limpieza debería tener filas más abajo del borde")
            self.assertEqual([f for f in dibujos if f in ocultas], [], "lo que no se ve se dibuja al soltar")
            self.assertTrue(any(f in dibujos for f in self._filas() if f not in ocultas),
                            "las filas visibles sí se redibujan en cada paso (su fondo se estira)")
        finally:
            for cls in clases:
                cls._draw = origs[cls]
        self._soltar()
        self.assertEqual(ui_common._sucios, {}, "al soltar se dibuja lo aplazado")
        self.assertEqual(self._revisar_final("clean"), [])
        # Las filas que estaban fuera de la vista quedan con su fondo al tamaño real al desplazarse hasta ellas
        lista = self._filas()[-1].master  # la CTkScrollableFrame
        lista._parent_canvas.yview_moveto(1.0)
        self.app.update()
        self.assertEqual(self._revisar_final("clean"), [])

    def test_la_barra_de_desplazamiento_no_fuerza_redibujos(self):
        import tkinter as tk
        bar = self.ctk.CTkScrollbar(self.app, height=200)
        bar.place(x=0, y=0)
        self.app.update()
        forzados, dibujos = [], []
        orig_draw = type(bar)._draw
        with mock.patch.object(tk.Misc, "update_idletasks", lambda w: forzados.append(w)), \
                mock.patch.object(type(bar), "_draw", lambda b, *a, **k: (dibujos.append(1), orig_draw(b, *a, **k))):
            for i in range(20):  # la lista se mueve 20 veces en el mismo ciclo
                bar.set(i / 100, i / 100 + 0.3)
            self.assertEqual(dibujos, [], "set() no dibuja en el acto")
            self.app.update()
            self.assertEqual(len(dibujos), 1, "un solo dibujo para todos los set() del ciclo")
            bar.set(0.19, 0.49)  # misma posición: nada que dibujar
            self.app.update()
            self.assertEqual(len(dibujos), 1)
        self.assertEqual(forzados, [], "la barra no debe forzar el redibujo de toda la ventana")
        self.assertEqual(bar.get(), (0.19, 0.49))
        bar.destroy()

    def test_el_manejador_de_la_ventana_solo_ve_sus_propios_eventos(self):
        script = self.app.tk.call("bind", ".", "<Configure>")
        self.assertIn('if {"%W" eq "."}', script)
        self.app.geometry("1234x777")
        self._asentar()
        # customtkinter sigue enterado del tamaño de la ventana (lo usa para su escala)
        self.assertEqual(round(self.app._current_width), round(self.app._reverse_window_scaling(self.app.winfo_width())))
        self.assertEqual(round(self.app._current_height),
                         round(self.app._reverse_window_scaling(self.app.winfo_height())))

    def test_los_widgets_de_customtkinter_reciben_solo_ancho_y_alto(self):
        f = self.ctk.CTkFrame(self.app, fg_color="red", width=100, height=50)
        f.place(x=0, y=0)
        self.app.update()
        script = self.app.tk.call("bind", f._w, "<Configure>")
        self.assertTrue(script.strip().endswith("%w %h"), script)
        f.place_configure(width=180, height=70)
        self.app.update()
        self.assertEqual((round(f._current_width), round(f._current_height)),
                         (round(f._reverse_widget_scaling(180)), round(f._reverse_widget_scaling(70))))
        self.assertAlmostEqual(f._canvas.bbox("inner_parts")[2], 180, delta=3)
        f.destroy()


if __name__ == "__main__":
    unittest.main()
