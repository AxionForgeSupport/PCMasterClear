"""Rendimiento y scroll: carga de listas, ruedita (filas, borde, barra), caché y congelamientos de la ventana."""
import time

T0 = time.perf_counter()
import customtkinter as ctk  # noqa: E402

from comun import cuando  # noqa: E402

from pcmc import app as appmod  # noqa: E402
from pcmc import i18n  # noqa: E402

i18n.LANG, i18n.THEME = "es", "dark"
appmod.apply_appearance()
app = appmod.App(admin=True)
app.geometry("1280x800+40+20")
app.update()
print(f"ventana lista en {time.perf_counter() - T0:.2f}s", flush=True)
ultimo = [time.perf_counter()]
congelamientos = []
etapa = ["inicio"]


def latido():
    ahora = time.perf_counter()
    if ahora - ultimo[0] > 0.15:
        congelamientos.append((round(ahora - ultimo[0], 2), etapa[0]))
    ultimo[0] = ahora
    app.after(20, latido)


app.after(20, latido)


def ruedita(w, clics):
    for _i in range(abs(clics)):
        w.event_generate("<MouseWheel>", delta=-120 if clics > 0 else 120, x=10, y=10)
        app.update()


def probar_lista(page, nombre, luego):
    t = page.tree
    sb = [w for w in t.master.winfo_children() if isinstance(w, ctk.CTkScrollbar)][0]
    t.yview_moveto(0)
    app.update()
    ruedita(t, 5)
    a = t.yview()[0]
    ruedita(t.master._canvas, 3)
    b = t.yview()[0]
    ruedita(sb._canvas, 3)
    c = t.yview()[0]
    print(f"  {nombre}: ruedita filas→{a:.2f}, borde→{b:.2f}, barra→{c:.2f}", flush=True)
    st, n = time.perf_counter(), 0
    while t.yview()[1] < 1.0 and n < 300:
        ruedita(t, 1)
        n += 1
    print(f"  {nombre}: hasta el final en {n} clics, {(time.perf_counter() - st) / max(n, 1) * 1000:.0f} ms por clic",
          flush=True)
    sb._command("moveto", 0.5)
    app.update()
    print(f"  {nombre}: barra a la mitad → {t.yview()[0]:.2f}", flush=True)
    luego()


def apps():
    etapa[0] = "Apps"
    app.show("apps")
    p = app.pages["apps"]
    t1 = time.perf_counter()
    cuando(app, lambda: p.apps and not p._spinner.winfo_ismapped(),
           lambda _r: (print(f"  Apps visible tras {time.perf_counter() - t1:.2f}s ({len(p.apps)})", flush=True),
                       app.after(2500, lambda: probar_lista(p, "Apps", win))))


def win():
    etapa[0] = "Apps de Windows"
    app.show("winapps")
    p = app.pages["winapps"]
    cuando(app, lambda: p.apps and not p._spinner.winfo_ismapped(),
           lambda _r: app.after(2000, lambda: probar_lista(p, "Apps de Windows", resto)))


def resto():
    for k in ("clean", "disk", "dup", "startup", "restore", "history", "manual", "settings", "apps", "winapps"):
        etapa[0] = "abrir " + k
        t = time.perf_counter()
        app.show(k)
        app.update()
        print(f"  abrir {k}: {time.perf_counter() - t:.2f}s", flush=True)
    etapa[0] = "analizar"
    app.show("clean")
    app.pages["clean"].on_scan()
    cuando(app, lambda: not app.pages["clean"].busy,
           lambda _r: (print("  Analizar en Limpieza: terminó sin congelar la ventana", flush=True),
                       print("congelamientos (>150 ms):", congelamientos, flush=True), app.destroy()))


app.after(600, apps)
app.mainloop()
