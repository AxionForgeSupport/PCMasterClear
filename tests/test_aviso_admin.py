"""Aviso de administrador (v1.0.14): sin «Abrir solo para ver», «Continuar» lanza el aviso de Windows y
«No mostrar de nuevo» se guarda. El aviso UAC real se SIMULA (no aparece en pantalla).
Uso: python test_aviso_admin.py <es|en> <dark|light> <acepta|rechaza> <marca|no>"""
import json
import os
import sys

from comun import SANDBOX, captura

# Ajustes en una carpeta de prueba (no se toca tu configuración real)
cfg = os.path.join(SANDBOX, "cfg_aviso")
os.makedirs(cfg, exist_ok=True)
os.environ["ProgramData"] = os.path.join(cfg, "pd")
os.environ["LOCALAPPDATA"] = os.path.join(cfg, "la")

import customtkinter as ctk  # noqa: E402

from pcmc import app as appmod  # noqa: E402
from pcmc import i18n  # noqa: E402

lang, theme, uac, marca = sys.argv[1:5]
i18n.LANG, i18n.THEME = lang, theme
llamadas = []
appmod.relaunch_as_admin = lambda extra_args=None: (llamadas.append(1) or uac == "acepta")
appmod.apply_appearance()


def buscar(w, tipo):
    out = []

    def walk(x):
        for ch in x.winfo_children():
            if isinstance(ch, tipo):
                out.append(ch)
            walk(ch)
    walk(w)
    return out


orig = ctk.CTk.mainloop


def mainloop(self, *a, **k):
    def revisar():
        botones = [b.cget("text") for b in buscar(self, ctk.CTkButton)]
        casillas = [c.cget("text") for c in buscar(self, ctk.CTkCheckBox)]
        textos = [lbl.cget("text") for lbl in buscar(self, ctk.CTkLabel)]
        print(f"  botones: {botones} | casillas: {casillas}", flush=True)
        print("  tiene 'Abrir solo para ver':", any(i18n._("Abrir solo para ver") in b for b in botones), flush=True)
        print("  título/subtítulo:", [t for t in textos if "PC Master Clear" in t or "admin" in t.lower()][:2],
              flush=True)
        self.attributes("-topmost", True)
        captura(self, f"aviso_{lang}_{theme}")
        if marca == "marca":
            buscar(self, ctk.CTkCheckBox)[0].select()
        boton = [b for b in buscar(self, ctk.CTkButton) if b.cget("text") == i18n._("Continuar")][0]
        boton.invoke()
        try:
            sigue = bool(self.winfo_exists())
        except Exception:
            sigue = False  # «Continuar» ya cerró el aviso (el programa se reabre como administrador)
        if not sigue:
            print("  el aviso se cerró al aceptar el permiso", flush=True)
        if sigue:
            self.update()
            msg = [lbl.cget("text") for lbl in buscar(self, ctk.CTkLabel) if lbl.cget("text_color") and
                   lbl.cget("text") and "permis" in lbl.cget("text").lower() and "\n" not in lbl.cget("text")]
            print("  la ventana sigue abierta; mensaje:", msg[-1:] if msg else None, flush=True)
            captura(self, f"aviso_{lang}_{theme}_rechazado")
            self.destroy()
    self.after(1200, revisar)
    return orig(self, *a, **k)


ctk.CTk.mainloop = mainloop
r = appmod.admin_gate()
print(f"  aviso de Windows solicitado: {len(llamadas)} vez | resultado: {r}", flush=True)
for p in i18n._paths():
    if os.path.exists(p):
        print("  guardado:", json.load(open(p, encoding="utf-8")), flush=True)
