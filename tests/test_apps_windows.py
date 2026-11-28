"""Apps de Windows: lista sin apps críticas, buscador, y desinstalación SIMULADA (no se quita ninguna app)."""
import os
import shutil

from comun import SANDBOX, ventanas, presionar, cuando

from pcmc import app as appmod
from pcmc import history, i18n, leftovers, restore, winapps
from pcmc.i18n import _

history.HIST_FILE = os.path.join(SANDBOX, "historial.json")
history.LOG_DIR = SANDBOX
FAKE_DATA = os.path.join(os.environ["LOCALAPPDATA"], "Packages", "PCMCTest.WorldNationalParks_8wekyb3d8bbwe")
os.makedirs(os.path.join(FAKE_DATA, "LocalState"), exist_ok=True)
open(os.path.join(FAKE_DATA, "LocalState", "cache.bin"), "wb").write(b"x" * 50000)

llamadas = []
winapps.uninstall = lambda a: (llamadas.append(a.full_name) or True, "")  # SIMULADO
winapps.data_folder = lambda a: FAKE_DATA


def borrar_en_prueba(path):
    if os.path.normcase(path) != os.path.normcase(FAKE_DATA):
        print("  !!! intento de borrar algo fuera de la prueba:", path, flush=True)
        return False, "fuera"
    shutil.rmtree(path)
    return True, ""


leftovers.send_to_recycle_bin = borrar_en_prueba
restore.protection_enabled = lambda d="C": True
restore.create_point = lambda description="": (True, "ok", "ok", {"seq": 8, "desc": "PRUEBA", "date": None}, "")
i18n.LANG, i18n.THEME = "es", "dark"
appmod.apply_appearance()
app = appmod.App(admin=True)
app.geometry("1280x800+40+20")
page = None


def p1():
    global page
    app.show("winapps")
    page = app.pages["winapps"]
    cuando(app, lambda: page.apps, p2, etiqueta="lista")


def p2(_r):
    nombres = [a.name.lower() for a in page.apps]
    criticas = ["microsoft.windowsstore", "microsoft.windows.shellexperiencehost",
                "microsoft.windows.startmenuexperiencehost", "microsoft.sechealthui", "microsoft.windows.sechealthui"]
    print("  críticas en la lista:", [c for c in criticas if c in nombres], "(debe estar vacío)", flush=True)
    page.search.insert(0, "xbox")
    page.fill()
    print("  filtro 'xbox':", [a.display for a in page.visible], flush=True)
    page.search.delete(0, "end")
    page.search.insert(0, "National")
    page.fill()
    page.tree.selection_set("0")
    cuando(app, lambda: next((t for t in ventanas(app) if _("Desinstalar") in t.title()), None),
           lambda d: presionar(d, _("Desinstalar")))
    page.uninstall()
    cuando(app, lambda: next((t for t in ventanas(app) if type(t).__name__ == "LeftoversDialog" and hasattr(t, "btn")),
                             None), p3, etiqueta="residuos")


def p3(dlg):
    print("  desinstalación simulada de:", llamadas, flush=True)
    cuando(app, lambda: next((t for t in ventanas(app) if _("¿Eliminar los residuos?") in t.title()), None),
           lambda d: presionar(d, _("Eliminar")))
    presionar(dlg, _("Eliminar seleccionados"))
    cuando(app, lambda: next((t for t in ventanas(app) if _("Residuos eliminados") in t.title()), None), p4)


def p4(w):
    presionar(w, _("Aceptar"))
    print("  carpeta de datos de prueba eliminada:", not os.path.exists(FAKE_DATA), flush=True)
    print("MISSING:", sorted(i18n.MISSING), flush=True)
    app.after(300, app.destroy)


app.after(1200, p1)
app.mainloop()
shutil.rmtree(FAKE_DATA, ignore_errors=True)
