"""Aviso de administrador (v1.0.14): sin «Abrir solo para ver», «Continuar» lanza el aviso de Windows y
«No mostrar de nuevo» se guarda. El aviso UAC real se SIMULA (no aparece en pantalla).

v1.0.30: importar este módulo no hace nada. Las pruebas cambian ProgramData/LOCALAPPDATA solo mientras corren.

Ejecutar:  python -m unittest discover -s tests -p "test_aviso_admin.py"   (desde la carpeta del proyecto)
Como script (una combinación, con capturas en tests/_capturas):
           python tests/test_aviso_admin.py <es|en> <dark|light> <acepta|rechaza> <marca|no>
"""
import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

AQUI = os.path.dirname(os.path.abspath(__file__))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)

from comun import captura  # noqa: E402  (comun añade src/ a sys.path)
from ventana import preparar_raiz, saltar_sin_pantalla  # noqa: E402


def _buscar(w, tipo):
    out = []

    def walk(x):
        for ch in x.winfo_children():
            if isinstance(ch, tipo):
                out.append(ch)
            walk(ch)
    walk(w)
    return out


def probar_aviso(lang, theme, uac, marca, capturas=False):
    """Abre el aviso de permisos, lo revisa y pulsa «Continuar». Devuelve lo que se vio (un dict).
    Ajustes en una carpeta temporal: no toca tu configuración real (y la restaura al terminar)."""
    import customtkinter as ctk

    from pcmc import app as appmod
    from pcmc import i18n

    cfg = tempfile.mkdtemp(prefix="pcmc_aviso_")
    visto = {"llamadas": 0}
    estado_antes = (i18n.LANG, i18n.THEME, i18n.SHOW_ADMIN_NOTICE)
    orig = ctk.CTk.mainloop

    def relanzar(extra_args=None):
        visto["llamadas"] += 1
        return uac == "acepta"

    def mainloop(self, *a, **k):
        def revisar():
            visto["botones"] = [b.cget("text") for b in _buscar(self, ctk.CTkButton)]
            visto["casillas"] = [c.cget("text") for c in _buscar(self, ctk.CTkCheckBox)]
            visto["textos"] = [lbl.cget("text") for lbl in _buscar(self, ctk.CTkLabel)]
            if capturas:
                self.attributes("-topmost", True)
                captura(self, f"aviso_{lang}_{theme}")
            if marca == "marca":
                _buscar(self, ctk.CTkCheckBox)[0].select()
            boton = [b for b in _buscar(self, ctk.CTkButton) if b.cget("text") == i18n._("Continuar")][0]
            boton.invoke()
            try:
                sigue = bool(self.winfo_exists())
            except Exception:  # noqa: BLE001
                sigue = False  # «Continuar» ya cerró el aviso (el programa se reabre como administrador)
            visto["sigue_abierta"] = sigue
            if sigue:
                self.update()
                visto["mensaje"] = [lbl.cget("text") for lbl in _buscar(self, ctk.CTkLabel)
                                    if lbl.cget("text") and "permis" in lbl.cget("text").lower()
                                    and "\n" not in lbl.cget("text")]
                if capturas:
                    captura(self, f"aviso_{lang}_{theme}_rechazado")
                self.destroy()
        self.after(1200, revisar)
        return orig(self, *a, **k)

    try:
        with mock.patch.dict(os.environ, {"ProgramData": os.path.join(cfg, "pd"),
                                          "LOCALAPPDATA": os.path.join(cfg, "la")}), \
                mock.patch.object(appmod, "relaunch_as_admin", relanzar), \
                mock.patch.object(ctk.CTk, "mainloop", mainloop):
            i18n.LANG, i18n.THEME = lang, theme
            appmod.apply_appearance()
            preparar_raiz()
            visto["resultado"] = appmod.admin_gate()
            visto["guardado"] = []
            for p in i18n._paths():
                if os.path.exists(p):
                    with open(p, encoding="utf-8") as f:
                        visto["guardado"].append(json.load(f))
    finally:
        i18n.LANG, i18n.THEME, i18n.SHOW_ADMIN_NOTICE = estado_antes
        shutil.rmtree(cfg, ignore_errors=True)
    return visto


class TestAvisoAdmin(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        saltar_sin_pantalla()

    def _comunes(self, v, continuar, no_mostrar):
        self.assertIn(continuar, v["botones"])
        self.assertEqual(len(v["botones"]), 1, "un solo botón (sin «Abrir solo para ver»)")
        self.assertEqual(v["casillas"], [no_mostrar])
        self.assertEqual(v["llamadas"], 1, "«Continuar» pide el permiso de Windows una vez")
        self.assertIsNone(v["resultado"])

    def test_rechaza_el_permiso_la_ventana_sigue_y_lo_explica(self):
        v = probar_aviso("es", "dark", "rechaza", "no")
        self._comunes(v, "Continuar", "No mostrar de nuevo")
        self.assertTrue(v["sigue_abierta"])
        self.assertEqual(v["mensaje"][-1:], ["No se dieron los permisos. Puedes intentarlo otra vez."])
        self.assertEqual(v["guardado"], [], "sin marcar la casilla no se guarda nada")

    def test_acepta_y_marca_no_mostrar_se_cierra_y_se_guarda(self):
        v = probar_aviso("en", "light", "acepta", "marca")
        self._comunes(v, "Continue", "Don't show this again")
        self.assertFalse(v["sigue_abierta"])
        self.assertTrue(v["guardado"])
        self.assertTrue(all(g.get("aviso_admin") is False for g in v["guardado"]))


if __name__ == "__main__":
    if len(sys.argv) == 5:
        v = probar_aviso(*sys.argv[1:5], capturas=True)
        print(f"  botones: {v['botones']} | casillas: {v['casillas']}", flush=True)
        print("  la ventana sigue abierta; mensaje:" if v.get("sigue_abierta") else "  el aviso se cerró al aceptar",
              v.get("mensaje"), flush=True)
        print(f"  aviso de Windows solicitado: {v['llamadas']} vez | resultado: {v['resultado']}", flush=True)
        for g in v["guardado"]:
            print("  guardado:", g, flush=True)
    else:
        unittest.main()
