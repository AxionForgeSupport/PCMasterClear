"""Residuos tras desinstalar, de punta a punta, con una app falsa "Zebrafoo Tester".
Program Files y Escritorio son carpetas de prueba; AppData, ProgramData y menú Inicio son reales pero solo con
carpetas creadas aquí. Lo eliminado se borra solo dentro de lo creado por la prueba (no va a tu Papelera)."""
import os
import shutil
import sys
import time
import winreg

from comun import SANDBOX, ventanas, presionar, cuando

from pcmc import app as appmod
from pcmc import history, i18n, leftovers, restore
from pcmc.i18n import _

SB = os.path.join(SANDBOX, "zebra")
history.HIST_FILE = os.path.join(SANDBOX, "historial.json")
history.LOG_DIR = SANDBOX
APPDATA, LOCAL, PD = os.environ["APPDATA"], os.environ["LOCALAPPDATA"], os.environ["ProgramData"]
START = os.path.join(APPDATA, r"Microsoft\Windows\Start Menu\Programs")
FAKE_PF, FAKE_DESK = os.path.join(SB, "Program Files"), os.path.join(SB, "Desktop")
KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\PCMC_ZebrafooTester"
C = {
    "pf_app": os.path.join(FAKE_PF, "Zebrafoo Tester"), "appdata": os.path.join(APPDATA, "Zebrafoo Tester"),
    "local_pub": os.path.join(LOCAL, "Zebrafoo Labs"), "pd": os.path.join(PD, "Zebrafoo Tester"),
    "start_dir": os.path.join(START, "Zebrafoo Tester"), "desk_orphan": os.path.join(FAKE_DESK, "Zebrafoo Tester.lnk"),
    "decoy_common": os.path.join(FAKE_PF, "Common Files", "Zebrafoo Tester"),
    "decoy_ms": os.path.join(FAKE_PF, "Microsoft"), "decoy_brand": os.path.join(FAKE_PF, "Zebrafoo"),
    "decoy_zebra": os.path.join(FAKE_PF, "Zebra Tools"), "decoy_desk_ok": os.path.join(FAKE_DESK, "Zebrafoo Notas.lnk"),
}


def mklnk(path, target):
    import pythoncom
    import win32com.client
    pythoncom.CoInitialize()
    sc = win32com.client.Dispatch("WScript.Shell").CreateShortcut(path)
    sc.TargetPath = target
    sc.Save()


def setup():
    shutil.rmtree(SB, ignore_errors=True)
    for k in ("pf_app", "appdata", "pd", "start_dir", "decoy_common", "decoy_ms", "decoy_brand", "decoy_zebra"):
        os.makedirs(C[k], exist_ok=True)
    os.makedirs(os.path.join(C["local_pub"], "cache"), exist_ok=True)
    os.makedirs(FAKE_DESK, exist_ok=True)
    exe = os.path.join(C["pf_app"], "zebrafoo.exe")
    for p in (exe, os.path.join(C["pf_app"], "config.ini"), os.path.join(C["appdata"], "settings.json"),
              os.path.join(C["local_pub"], "cache", "c.bin"), os.path.join(C["pd"], "data.db"),
              os.path.join(C["decoy_common"], "s.dll"), os.path.join(C["decoy_ms"], "x.dll"),
              os.path.join(C["decoy_brand"], "b.dat"), os.path.join(C["decoy_zebra"], "z.dat")):
        with open(p, "wb") as f:
            f.write(b"z" * 20000)
    mklnk(os.path.join(C["start_dir"], "Zebrafoo Tester.lnk"), exe)
    mklnk(C["desk_orphan"], exe)
    mklnk(C["decoy_desk_ok"], r"C:\Windows\notepad.exe")
    cmd = os.path.join(SB, "uninstall.cmd")
    with open(cmd, "w") as f:  # sale enseguida; un proceso hijo termina el trabajo 4 s después
        f.write('@echo off\r\nstart "" /min cmd /c "ping -n 5 127.0.0.1 >nul & del /f /q \"%s\" & '
                'reg delete HKCU\\%s /f >nul"\r\nexit /b 0\r\n' % (exe, KEY))
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, KEY) as k:
        for n, v in (("DisplayName", "Zebrafoo Tester 2.1"), ("Publisher", "Zebrafoo Labs"),
                     ("UninstallString", f'cmd /c "{cmd}"'), ("InstallLocation", C["pf_app"])):
            winreg.SetValueEx(k, n, 0, winreg.REG_SZ, v)


def cleanup():
    for k in ("appdata", "local_pub", "pd", "start_dir"):
        shutil.rmtree(C[k], ignore_errors=True)
    shutil.rmtree(SB, ignore_errors=True)
    try:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, KEY)
    except OSError:
        pass


real_bases = leftovers._bases
leftovers._bases = lambda: {**real_bases(), "program_files": [FAKE_PF]}
leftovers._shortcut_dirs = lambda: {"desktop": [FAKE_DESK], "start_menu": [START]}


def borrar_en_prueba(path):
    permitido = [SB] + [C[k] for k in ("appdata", "local_pub", "pd", "start_dir")]
    if not any(os.path.normcase(path).startswith(os.path.normcase(a)) for a in permitido):
        print("  !!! intento de borrar algo fuera de la prueba:", path, flush=True)
        return False, "fuera de la prueba"
    shutil.rmtree(path) if os.path.isdir(path) else os.remove(path)
    return True, ""


leftovers.send_to_recycle_bin = borrar_en_prueba
restore.protection_enabled = lambda d="C": True
restore.create_point = lambda description="": (True, "ok", "ok", {"seq": 7, "desc": "PRUEBA", "date": None}, "")

setup()
i18n.LANG, i18n.THEME = "es", "dark"
appmod.apply_appearance()
app = appmod.App(admin=True)
app.geometry("1280x800+40+20")
page = None


def dialogo(nombre):
    return lambda: next((t for t in ventanas(app) if type(t).__name__ == nombre and hasattr(t, "btn")), None)


def titulado(texto):
    return lambda: next((t for t in ventanas(app) if texto in t.title()), None)


def p1():
    global page
    app.show("apps")
    page = app.pages["apps"]
    cuando(app, lambda: any("Zebrafoo" in a.name for a in page.apps), p2, etiqueta="lista")


def p2(_r):
    idx = next(i for i, a in enumerate(page.apps) if "Zebrafoo" in a.name)
    page.tree.selection_set(str(idx))
    cuando(app, titulado(_("¿Desinstalar?")), lambda d: presionar(d, _("Abrir desinstalador")))
    page.uninstall()
    cuando(app, dialogo("LeftoversDialog"), p3, etiqueta="residuos")


def p3(dlg):
    i = next(i for i, it in enumerate(dlg.items) if it.path == C["appdata"])
    dlg.toggle(i)  # se desmarca el de AppData: no debe borrarse
    cuando(app, titulado(_("¿Eliminar los residuos?")), lambda d: presionar(d, _("Eliminar")))
    presionar(dlg, _("Eliminar seleccionados"))
    cuando(app, titulado(_("Residuos eliminados")), p4, etiqueta="resultado")


def p4(w):
    presionar(w, _("Aceptar"))
    ex = {k: os.path.exists(v) for k, v in C.items()}
    ok = (not ex["pf_app"] and ex["appdata"] and not ex["local_pub"] and not ex["pd"] and not ex["start_dir"]
          and not ex["desk_orphan"] and all(ex[k] for k in C if k.startswith("decoy")))
    print("  RESULTADO A (desinstalar + desmarcar 1):", "OK" if ok else f"FALLA {ex}", flush=True)
    import pcmc.ui_pages as up
    up.ask_app_name = lambda parent: "Zebrafoo Tester"
    app.after(600, page.find_leftovers)
    cuando(app, dialogo("LeftoversDialog"), p5, etiqueta="residuos B")


def p5(dlg):
    cuando(app, titulado(_("¿Eliminar los residuos?")), lambda d: presionar(d, _("Eliminar")))
    presionar(dlg, _("Eliminar seleccionados"))
    cuando(app, titulado(_("Residuos eliminados")), p6, etiqueta="resultado B")


def p6(w):
    presionar(w, _("Aceptar"))
    print("  RESULTADO B (Buscar residuos):", "OK" if not os.path.exists(C["appdata"]) else "FALLA", flush=True)
    import pcmc.ui_pages as up
    up.ask_app_name = lambda parent: "Qwertyzx Demo"
    app.after(600, page.find_leftovers)
    cuando(app, titulado(_("Sin residuos")), p7, etiqueta="sin residuos")


def p7(w):
    presionar(w, _("Aceptar"))
    print("  RESULTADO C (sin residuos): OK", flush=True)
    print("MISSING:", sorted(i18n.MISSING), flush=True)
    app.after(300, app.destroy)


app.after(1200, p1)
app.mainloop()
cleanup()
