"""v1.0.27: redimensionado ligero y una sola copia abierta.

- Redimensionado: los eventos <Configure> se agrupan (un solo recálculo por grupo, no uno por píxel) y cambiar
  el tamaño no reconstruye widgets.
- Instancia única: el bloqueo de archivo detecta una segunda copia (también entre procesos), se libera solo si
  el proceso muere, y main() no abre ventana si el bloqueo ya está tomado. Con el bloqueo libre arranca normal.

Ejecutar:  python -m unittest discover -s tests -p "test_resize_e_instancia.py"   (desde la carpeta del proyecto)
"""
import os
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "src"))
os.environ["PCMC_NO_UPDATE_CHECK"] = "1"  # nunca consultar GitHub en las pruebas
# Ajustes y bloqueo en una carpeta de prueba (no tocan C:\ProgramData\PCMasterClear real)
_TMP = tempfile.mkdtemp(prefix="pcmc_v1027_")
os.environ["ProgramData"] = os.path.join(_TMP, "pd")
os.environ["LOCALAPPDATA"] = os.path.join(_TMP, "la")

from pcmc import instancia  # noqa: E402
from pcmc.ui_common import Coalescer, flush_resize  # noqa: E402

HAY_PANTALLA = os.name == "nt" or bool(os.environ.get("DISPLAY"))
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
@unittest.skipUnless(HAY_PANTALLA, "no hay pantalla")
class TestRedimensionadoLigero(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from pcmc import app as appmod
        from pcmc import i18n
        i18n.LANG, i18n.THEME = "es", "dark"
        appmod.apply_appearance()
        cls.app = appmod.App(admin=False)
        cls.app.geometry("1280x800+0+0")
        cls.app.update()
        flush_resize()

    @classmethod
    def tearDownClass(cls):
        cls.app.destroy()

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


if __name__ == "__main__":
    unittest.main()
