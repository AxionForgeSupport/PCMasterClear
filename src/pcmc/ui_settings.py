"""Pantalla CONFIGURACIÓN: idioma, tema, aviso de administrador, limpieza programada y actualizaciones.

v1.0.50: las opciones están repartidas en 5 pestañas arriba (Apariencia, Limpieza automática, Actualizaciones,
Privacidad y datos, Apoyo). Cada pestaña es un panel; solo se ve el de la pestaña activa."""
import webbrowser

import customtkinter as ctk

from . import cleaner, i18n, programada
from .i18n import _
from .ui_common import (ACCENT, ACCENT_HOVER, ACTIVE, BG, BORDER, CARD, CARD2, LIQUID, MUTED, SEPARATOR,
                        TAB_SELECTED, TAB_SELECTED_HOVER, TEXT, InterruptorAnimado, PageHeader, Toolbar, _show_modal,
                        button, construir_por_trozos, fit_wrap, font, icon_label, info)


DONATE_URL = "https://paypal.me/ErickTavares"

# v1.0.50: pestañas de Configuración, en orden. La pestaña activa se recuerda mientras el programa está abierto
# (al salir de Configuración y volver, o al rearmar la ventana por un cambio de tema o idioma, sigue en la misma).
PESTANAS = (("apariencia", "Apariencia"), ("limpieza", "Limpieza automática"), ("actualizaciones", "Actualizaciones"),
            ("privacidad", "Privacidad y datos"), ("apoyo", "Apoyo"))
PESTANA_ACTUAL = {"id": "apariencia"}

# Texto de la política de privacidad (el mismo de PRIVACY.md, sin formato). Va incrustado en el programa
# para que se vea también dentro del .exe.
PRIVACY_ES = """Última actualización: 3 de diciembre de 2026.

PC Master Clear es una aplicación gratuita y de código abierto para limpiar Windows. Esta política explica qué datos maneja la aplicación.

1. No recopilamos ningún dato personal

PC Master Clear no recopila, no almacena ni transmite ningún dato personal. La aplicación funciona 100% en local: la única conexión a internet es para buscar actualizaciones (punto 3). No tiene anuncios, no tiene rastreadores y no envía telemetría. No crea cuentas ni pide nombre, correo, ni ningún dato personal.

2. Qué hace la aplicación en tu equipo

La aplicación solo lee y elimina los archivos que tú seleccionas en tu propio equipo (archivos temporales, caché, duplicados, programas a desinstalar y demás categorías que tú marcas). Nada de eso sale de tu computadora: ningún archivo, nombre, ruta ni resultado se envía a ningún servidor.

El historial de limpiezas y los registros se guardan solo en tu equipo (en la carpeta de datos del programa, C:\\ProgramData\\PCMasterClear). Puedes borrarlos cuando quieras: el botón «Carpeta de registros», en la pantalla Historial, abre la carpeta donde están los registros, y el historial (historial.json) está en la carpeta de datos, junto a ella.

3. Búsqueda de actualizaciones

Al abrirse, y cuando pulsas «Buscar actualizaciones» en Configuración, la aplicación consulta en GitHub (api.github.com) cuál es la última versión publicada. Si eliges actualizar, descarga el instalador desde GitHub. Estas conexiones no envían ningún dato personal ni información de tu equipo, archivos o limpiezas; como cualquier sitio web, GitHub recibe tu dirección IP y tiene su propia política de privacidad. Si no hay internet, la aplicación funciona igual.

4. Enlaces externos

El botón «Donar para el cafecito» abre la página de PayPal en tu navegador. PayPal es un servicio externo con su propia política de privacidad; PC Master Clear no recibe ningún dato de esa visita.

5. Cambios a esta política

Si esta política cambia, la nueva versión se publicará en este repositorio junto con la versión de la aplicación que la incluye.

6. Contacto

Si tienes preguntas sobre esta política, escríbenos a axionforge.support@gmail.com.
"""

PRIVACY_EN = ("PC Master Clear collects no personal data. It works 100% locally, with no ads, no trackers and no "
              "telemetry. Its only internet connection is to check GitHub for updates when it opens or when you press "
              "\"Check for updates\" (and to download the installer if you choose to update). No personal data or "
              "information about your computer is sent; like any website, GitHub sees your IP address. Without "
              "internet the app works the same.")


def _segmented(parent, values, current, command):
    seg = ctk.CTkSegmentedButton(parent, values=values, command=command, font=font(14, "bold"), height=40,
                                 fg_color=CARD2, selected_color=TAB_SELECTED, selected_hover_color=TAB_SELECTED_HOVER,
                                 unselected_color=CARD2, unselected_hover_color=BORDER,
                                 text_color=TEXT)
    seg.set(current)
    return seg


def _texto_sobre(color):
    """Color de texto legible sobre `color` (#rrggbb): blanco, o casi negro si el fondo es muy claro."""
    def luz(h):
        canales = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        canales = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in canales]
        return 0.2126 * canales[0] + 0.7152 * canales[1] + 0.0722 * canales[2]
    return "#ffffff" if 1.05 / (luz(color) + 0.05) >= 3.5 else "#111318"


class _Barra(ctk.CTkFrame):
    """v1.0.59: selector de opciones en UNA barra: los botones uno al lado del otro, dentro de una cápsula. La
    opción elegida se marca con el color de acento del tema. Se usa como antes: set(valor), get() y command(valor)."""

    def __init__(self, parent, values, current, command):
        super().__init__(parent, fg_color=CARD2, corner_radius=10)
        self._command = command
        self._valor = current
        self._botones = {}
        for i, v in enumerate(values):
            self.grid_columnconfigure(i, weight=1, uniform="barra")
            b = ctk.CTkButton(self, text=v, height=38, width=150, font=font(14, "bold"), corner_radius=8,
                              text_color=TEXT, fg_color=CARD2, hover_color=BORDER,
                              command=lambda v=v: self._tocar(v))
            b.grid(row=0, column=i, sticky="ew", padx=4, pady=4)
            self._botones[v] = b
        self.set(current)

    def _tocar(self, valor):
        self.set(valor)
        if self._command:
            self._command(valor)

    def set(self, valor):
        self._valor = valor
        for v, b in self._botones.items():
            if v == valor:
                b.configure(fg_color=ACCENT, hover_color=ACCENT_HOVER,
                            text_color=[_texto_sobre(ACCENT[0]), _texto_sobre(ACCENT[1])])
            else:
                b.configure(fg_color=CARD2, hover_color=BORDER, text_color=TEXT)

    def get(self):
        return self._valor


# Muestra de cada tema (fondo, tarjeta y acento): los mismos colores de ui_common.PALETTES (y los de modo oscuro y
# claro). Solo sirven para dibujar la tarjetita; el tema real lo pone ui_common.apply_palette.
MUESTRAS = {
    "dark": ("#121318", "#1e2029", "#7c5cff"),
    "light": ("#f3f4f8", "#ffffff", "#6246ea"),
    "glass": ("#e4ecf6", "#fbfdff", "#2f7cf6"),
    "medianoche": ("#0b1224", "#14213d", "#4c8dff"),
    "atardecer": ("#1f1612", "#2f221b", "#e8803f"),
}


class _Temas(ctk.CTkFrame):
    """v1.0.59: los temas como tarjetitas en cuadrícula: arriba una muestra del color del tema y abajo su nombre.
    La tarjeta elegida lleva borde del color de acento. Se acomoda al ancho: cuantas quepan por fila. Se usa como
    antes: set(valor), get() y command(valor) al tocar una tarjeta (valor = nombre del tema)."""
    ANCHO = 150
    ESPACIO = 8

    def __init__(self, parent, nombres, actual, command):
        """nombres: {clave del tema: nombre mostrado}, en el orden en que se ven."""
        super().__init__(parent, fg_color="transparent")
        self._command = command
        self._valor = actual
        self._botones = {}
        self._tarjetas = []
        self._cols = 0
        for clave, nombre in nombres.items():
            fondo, tarjeta, acento = MUESTRAS[clave]
            t = ctk.CTkFrame(self, width=self.ANCHO, corner_radius=12, fg_color=CARD2, border_width=1,
                             border_color=BORDER)
            muestra = ctk.CTkFrame(t, width=self.ANCHO - 16, height=52, corner_radius=8, fg_color=fondo)
            muestra.pack(fill="x", padx=8, pady=(8, 0))
            muestra.pack_propagate(False)
            bloque = ctk.CTkFrame(muestra, fg_color=tarjeta, corner_radius=5)
            bloque.place(relx=0.12, rely=0.2, relwidth=0.5, relheight=0.6)
            punto = ctk.CTkFrame(muestra, fg_color=acento, corner_radius=5)
            punto.place(relx=0.68, rely=0.2, relwidth=0.2, relheight=0.6)
            etiqueta = ctk.CTkLabel(t, text=nombre, font=font(13, "bold"), text_color=TEXT)
            etiqueta.pack(pady=(6, 9))
            for w in (t, muestra, bloque, punto, etiqueta):
                w.bind("<Button-1>", lambda _e, v=nombre: self._tocar(v), add="+")
            self._botones[nombre] = t
            self._tarjetas.append(t)
        self.bind("<Configure>", self._reacomodar, add="+")
        self._reacomodar()
        self.set(actual)

    def _reacomodar(self, _e=None):
        """Cuántas tarjetas caben por fila según el ancho disponible."""
        cols = max(1, (self.winfo_width() + self.ESPACIO) // (self.ANCHO + self.ESPACIO))
        if cols == self._cols:
            return
        self._cols = cols
        for i, t in enumerate(self._tarjetas):
            t.grid(row=i // cols, column=i % cols, padx=4, pady=4, sticky="w")

    def _tocar(self, valor):
        self.set(valor)
        if self._command:
            self._command(valor)

    def set(self, valor):
        self._valor = valor
        for nombre, t in self._botones.items():
            sel = nombre == valor
            t.configure(border_color=ACCENT if sel else BORDER, border_width=2 if sel else 1)

    def get(self):
        return self._valor


def _menu(parent, values, current, width):
    menu = ctk.CTkOptionMenu(parent, values=values, width=width, height=36, font=font(13), dropdown_font=font(13),
                             fg_color=CARD2, button_color=ACCENT, button_hover_color=ACCENT_HOVER,
                             text_color=TEXT, dropdown_fg_color=CARD, dropdown_text_color=TEXT,
                             dropdown_hover_color=CARD2)
    menu.set(current)
    return menu


class SettingsPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        PageHeader(self, _("Configuración"), _("Elige el idioma y los colores del programa. Los cambios se aplican "
                                               "al instante y se guardan para la próxima vez.")).pack(fill="x",
                                                                                                    pady=(0, 14))
        # v1.0.50: pestañas arriba (siempre a la vista); debajo, un marco con barra de desplazamiento con el panel
        # de la pestaña activa, para que quepa en pantallas chicas.
        self.tab_names = {k: _(n) for k, n in PESTANAS}
        actual = PESTANA_ACTUAL["id"] if PESTANA_ACTUAL["id"] in self.tab_names else "apariencia"
        self.tab_seg = ctk.CTkSegmentedButton(
            self, values=list(self.tab_names.values()), command=self._on_tab, font=font(13, "bold"), height=38,
            fg_color=CARD2, selected_color=TAB_SELECTED, selected_hover_color=TAB_SELECTED_HOVER,
            unselected_color=CARD2, unselected_hover_color=BORDER, text_color=TEXT)
        self.tab_seg.pack(fill="x", pady=(0, 10))
        self.body = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.body.pack(fill="both", expand=True)
        self.paneles = {k: ctk.CTkFrame(self.body, fg_color="transparent") for k, _n in PESTANAS}
        self._mostrar_pestana(actual)

        # --- Idioma y Tema (pestaña Apariencia: se arman ya, es lo que se ve primero). Una tarjeta encima de la otra,
        # a lo ancho, cada una del alto de su contenido.
        # v1.0.59: Español e English en UNA barra, uno al lado del otro; la elegida con el color de acento.
        self.lang_names = {"es": "Español", "en": "English"}
        card = self._card(_("Idioma"), _("Idioma de todos los textos del programa."), "globe", "apariencia")
        self.card_idioma = card
        self.lang_seg = _Barra(card, list(self.lang_names.values()), self.lang_names[i18n.LANG], self.on_lang)
        self.lang_seg.pack(anchor="w", padx=20, pady=(4, 16))

        # --- Tema
        # v1.0.32: cinco temas, cada uno con sus colores y su propio menú
        self.theme_names = {"dark": _("Modo oscuro"), "light": _("Modo claro"), "glass": _("Glass"),
                            "medianoche": _("Medianoche"), "atardecer": _("Atardecer")}
        card = self._card(_("Tema"), _("Colores y menú de la ventana: cada tema navega distinto."), "palette",
                          "apariencia")
        self.card_tema = card
        # v1.0.59: los 5 temas como tarjetitas en cuadrícula (muestra de color arriba, nombre abajo)
        self.theme_seg = _Temas(card, self.theme_names, self.theme_names.get(i18n.THEME, self.theme_names["dark"]),
                                self.on_theme)
        self.theme_seg.pack(fill="x", padx=20, pady=(4, 14))
        # El interruptor del desenfoque va en su propia fila, al final de Tema, bajo una línea fina
        ctk.CTkFrame(card, height=1, fg_color=LIQUID["rim_soft"] if ACTIVE.get("liquid") else SEPARATOR).pack(
            fill="x", padx=20)  # sobre el vidrio del Glass, la línea clara de los bordes de luz
        # v1.0.42: el desenfoque real de Windows del tema Glass se puede apagar (en algunas pantallas puede fallar)
        # v1.0.58: los interruptores de Configuración son InterruptorAnimado (la bolita se desliza al cambiar)
        fila = ctk.CTkFrame(card, fg_color="transparent")
        fila.pack(fill="x", padx=20, pady=(12, 18))
        textos = ctk.CTkFrame(fila, fg_color="transparent")
        textos.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(textos, text=_("Desenfoque de Windows"), font=font(14, "bold"), text_color=TEXT,
                     anchor="w").pack(anchor="w")
        explica = ctk.CTkLabel(textos, text=_("Solo en el tema Glass: pone el desenfoque real de Windows detrás de "
                                             "la ventana. Apágalo si en tu pantalla la ventana se ve vacía."),
                               font=font(12), text_color=MUTED, justify="left", anchor="w")
        explica.pack(anchor="w", fill="x", pady=(2, 0))
        fit_wrap(explica, fila, pad=160, maxw=640)
        self.vidrio_var = ctk.BooleanVar(value=i18n.VIDRIO)
        self.vidrio_switch = InterruptorAnimado(fila, text=self._vidrio_text(), variable=self.vidrio_var,
                                                command=self.on_vidrio, font=font(13, "bold"), text_color=TEXT,
                                                progress_color=ACCENT, switch_width=46, switch_height=24)
        self.vidrio_switch.pack(side="right", padx=(16, 0))

        # v1.0.49: lo demás se arma por trozos (la pantalla aparece al instante; ver construir_por_trozos).
        # v1.0.50: se arma primero lo de la pestaña que está abierta y luego lo de las otras, en su orden.
        grupos = {"limpieza": [self._build_schedule], "actualizaciones": [self._build_actualizaciones],
                  "privacidad": [self._build_rutas, self._build_privacidad, self._build_aviso],
                  "apoyo": [self._build_apoyo]}
        orden = [actual] + [k for k, _n in PESTANAS if k != actual]
        pasos = [p for k in orden for p in grupos.get(k, [])]
        construir_por_trozos(self, pasos)

    # ------------------------------------------------------------ pestañas (v1.0.50)
    def _on_tab(self, nombre):
        for k, n in self.tab_names.items():
            if n == nombre:
                self._mostrar_pestana(k)
                return

    def _mostrar_pestana(self, clave):
        """Deja visible solo el panel de la pestaña `clave` (los demás se esconden) y la marca como activa."""
        if clave not in self.paneles:
            return
        PESTANA_ACTUAL["id"] = clave
        self.pestana = clave
        for k, panel in self.paneles.items():
            if k != clave:
                panel.pack_forget()
        self.paneles[clave].pack(fill="x")
        self.tab_seg.set(self.tab_names[clave])
        try:
            self.body._parent_canvas.yview_moveto(0)
        except Exception:  # noqa: BLE001
            pass

    def _build_aviso(self):
        # --- Aviso de permisos de administrador
        card = self._card(_("Mostrar aviso de permisos de administrador"),
                          _("Al abrir el programa sin permisos, explica por qué se piden antes del aviso de Windows. "
                            "Ocultarlo no cambia la seguridad: Windows sigue pidiendo el permiso y siempre verás la "
                            "lista antes de borrar."), "shield", "privacidad")
        self.notice_var = ctk.BooleanVar(value=i18n.SHOW_ADMIN_NOTICE)
        self.notice_switch = InterruptorAnimado(card, text=self._notice_text(), variable=self.notice_var,
                                                command=self.on_notice, font=font(13, "bold"), text_color=TEXT,
                                                progress_color=ACCENT, switch_width=46, switch_height=24)
        self.notice_switch.pack(anchor="w", padx=20, pady=(4, 18))

    def _build_rutas(self):
        panel = self.paneles["privacidad"]
        paths_lbl = ctk.CTkLabel(panel, text=_("Los ajustes se guardan en: {path}", path=i18n._paths()[0]) + "\n" +
                                 _("(o en {path} si no hay permiso)", path=i18n._paths()[1]),
                                 font=font(11), text_color=MUTED, justify="left", wraplength=900, anchor="w")
        paths_lbl.pack(anchor="w", fill="x", padx=20, pady=(4, 4))  # alineada con el texto de las tarjetas
        fit_wrap(paths_lbl, panel, pad=40, maxw=900)

    def _build_actualizaciones(self):
        # --- Actualizaciones (v1.0.25): la misma revisión que se hace al abrir, pero a mano
        card = self._card(_("Actualizaciones"), _("Revisa si hay una versión nueva de PC Master Clear."), "refresh",
                          "actualizaciones")
        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(anchor="w", padx=20, pady=(4, 6))
        self.check_btn = button(row, _("Buscar actualizaciones"), self.on_check_updates, "ghost", width=230,
                                height=38, icon="refresh")
        self.check_btn.pack(side="left")
        # «Actualizar a la X.Y.Z»: solo se muestra cuando hay una versión más nueva
        self.update_btn = button(row, "", self.app.start_update, "green", width=230, height=38, icon="refresh")
        self.update_status = ctk.CTkLabel(card, text="", font=font(12), text_color=MUTED, justify="left", anchor="w",
                                          wraplength=900)
        self.update_status.pack(anchor="w", fill="x", padx=20, pady=(0, 18))
        fit_wrap(self.update_status, card, pad=40, maxw=900)
        self.refresh_update()

    def _build_apoyo(self):
        # --- Apoyar el proyecto (donación voluntaria; solo abre el enlace)
        card = self._card(_("Apoyar el proyecto"),
                          _("El programa es gratis. Si quieres apoyar el proyecto, puedes invitarme un cafecito por PayPal."), "globe", "apoyo")
        button(card, _("Donar para el cafecito"), self.on_donate, "primary", width=200, height=38).pack(
            anchor="w", padx=20, pady=(4, 18))

    def _build_privacidad(self):
        # --- Privacidad (la política completa; en inglés se muestra el resumen)
        card = self._card(_("Privacidad"),
                          _("PC Master Clear no recopila datos personales. Aquí puedes leer la política completa."),
                          "shield", "privacidad")
        button(card, _("Ver política de privacidad"), self.on_privacy, "ghost", width=260, height=38).pack(
            anchor="w", padx=20, pady=(4, 18))

    # ------------------------------------------------------------ actualizaciones
    def refresh_update(self):
        """Muestra u oculta «Actualizar a la X.Y.Z» según lo que sepa la ventana principal."""
        if getattr(self, "update_btn", None) is None:  # v1.0.49: esa tarjeta aún se está armando (lo hará ella misma)
            return
        u = self.app.update_info
        if u:
            self.update_btn.configure(text=self.app.update_text(),
                                      state="disabled" if self.app.update_busy else "normal")
            if not self.update_btn.winfo_manager():
                self.update_btn.pack(side="left", padx=(10, 0))
            self.update_status.configure(text=_("Hay una nueva versión {v} disponible.", v=u.version))
        else:
            self.update_btn.pack_forget()

    def on_check_updates(self):
        self.check_btn.configure(state="disabled")
        self.update_status.configure(text=_("Buscando actualizaciones…"))
        self.app.check_updates(on_done=self._update_checked)

    def _update_checked(self, kind, upd):
        try:
            if not self.winfo_exists():
                return
        except Exception:
            return
        if kind == "busy":  # justo se estaba haciendo la revisión automática: probar de nuevo en un momento
            self.after(1000, lambda: self.app.check_updates(on_done=self._update_checked))
            return
        self.check_btn.configure(state="normal")
        self.refresh_update()
        if kind == "new" and upd:
            self.update_status.configure(text=_("Hay una nueva versión {v} disponible.", v=upd.version))
        elif kind == "latest":
            self.update_status.configure(text=_("Estás en la última versión."))
        else:
            self.update_status.configure(text=_("No se pudo comprobar si hay actualizaciones. Revisa tu conexión."))

    def on_donate(self):
        webbrowser.open(DONATE_URL)

    def on_privacy(self):
        dlg = ctk.CTkToplevel(self.app)
        dlg.title(_("Política de privacidad"))
        dlg.configure(fg_color=BG)
        dlg.geometry("720x620")
        dlg.transient(self.app.winfo_toplevel())
        ctk.CTkLabel(dlg, text=_("Política de privacidad"), font=font(20, "bold"), text_color=TEXT).pack(
            anchor="w", padx=24, pady=(20, 8))
        box = ctk.CTkTextbox(dlg, font=font(13), fg_color=CARD, text_color=TEXT, wrap="word")
        box.pack(fill="both", expand=True, padx=24)
        box.insert("1.0", PRIVACY_EN if i18n.LANG == "en" else PRIVACY_ES)
        box.configure(state="disabled")
        button(dlg, _("Cerrar"), dlg.destroy, "primary", width=140).pack(pady=16)
        _show_modal(dlg, self.app, dlg.destroy)

    def _card(self, title, subtitle, icon=None, panel="apariencia"):
        """Tarjeta apilada en el panel de su pestaña: a todo lo ancho y del alto de su contenido (sin estirarse)."""
        card = ctk.CTkFrame(self.paneles[panel], fg_color=CARD, corner_radius=14)
        card.pack(fill="x", pady=6)
        icon_label(card, title, icon, 22, "accent", font=font(18, "bold"), text_color=TEXT).pack(
            anchor="w", padx=20, pady=(16, 2))
        sub = ctk.CTkLabel(card, text=subtitle, font=font(12), text_color=MUTED, justify="left", anchor="w",
                           wraplength=900)
        sub.pack(anchor="w", fill="x", padx=20, pady=(0, 8))
        fit_wrap(sub, card, pad=40, maxw=900)
        return card

    def _vidrio_text(self):
        return _("Encendido") if i18n.VIDRIO else _("Apagado")

    def on_vidrio(self):
        if self._blocked():
            self.vidrio_var.set(i18n.VIDRIO)
            return
        i18n.save_settings(vidrio=self.vidrio_var.get())
        if i18n.VIDRIO:
            from . import liquid
            liquid.ESTADO["fallo"] = False  # se vuelve a intentar
        self.vidrio_switch.configure(text=self._vidrio_text())
        if i18n.THEME == "glass":  # se nota al instante
            self.app.apply_theme()

    def _notice_text(self):
        return _("Encendido") if i18n.SHOW_ADMIN_NOTICE else _("Apagado")

    def on_notice(self):
        i18n.save_settings(show_admin_notice=self.notice_var.get())
        self.notice_switch.configure(text=self._notice_text())

    # ------------------------------------------------------------ limpieza programada
    def _build_schedule(self):
        cfg = programada.normalize(i18n.PROG)
        card = self._card(_("Limpieza programada"),
                          _("Limpia sola, en el horario que elijas, sin abrir el programa. Solo limpia las categorías "
                            "seguras que marques aquí. Funciona si la PC está encendida y tu sesión iniciada a esa hora. "
                            "Para programarla hace falta abrir el programa como administrador."), "clock_plus",
                          "limpieza")

        self.prog_var = ctk.BooleanVar(value=cfg["activa"])
        self.prog_switch = InterruptorAnimado(card, text=self._prog_text(), variable=self.prog_var,
                                              command=lambda: self.prog_switch.configure(text=self._prog_text()),
                                              font=font(13, "bold"), text_color=TEXT,
                                              progress_color=ACCENT, switch_width=46, switch_height=24)
        self.prog_switch.pack(anchor="w", padx=20, pady=(4, 10))

        # Frecuencia, día y hora
        self.freq_names = {"diaria": _("Diaria"), "semanal": _("Semanal"), "mensual": _("Mensual")}
        # Barra que se acomoda al ancho de la tarjeta (en pantallas chicas la hora pasa a la línea siguiente)
        row = self.sched_row = Toolbar(card, pady=(0, 8), padx=20)
        self.freq_seg = _segmented(row, list(self.freq_names.values()), self.freq_names[cfg["frecuencia"]],
                                   self._on_freq)
        row.add(self.freq_seg, side="left")

        self.day_box = ctk.CTkFrame(row, fg_color="transparent")
        ctk.CTkLabel(self.day_box, text=_("Día"), font=font(13, "bold"), text_color=TEXT).pack(side="left", padx=(18, 8))
        self.day_menu = _menu(self.day_box, [""], "", 190)
        self.day_menu.pack(side="left")

        self.hour_box = ctk.CTkFrame(row, fg_color="transparent")
        ctk.CTkLabel(self.hour_box, text=_("Hora"), font=font(13, "bold"), text_color=TEXT).pack(side="left", padx=(18, 8))
        self.hour_menu = _menu(self.hour_box, [f"{h:02d}" for h in range(24)], f"{cfg['hora']:02d}", 90)
        self.hour_menu.pack(side="left")
        ctk.CTkLabel(self.hour_box, text=":", font=font(16, "bold"), text_color=TEXT).pack(side="left", padx=4)
        self.min_menu = _menu(self.hour_box, [f"{m:02d}" for m in programada.MINUTES], f"{cfg['minuto']:02d}", 90)
        self.min_menu.pack(side="left")
        row.add(self.hour_box, side="left")
        self._show_day(cfg["frecuencia"], cfg["dia"])

        # Categorías (solo las seguras)
        ctk.CTkLabel(card, text=_("Categorías que se limpian solas"), font=font(13, "bold"),
                     text_color=TEXT).pack(anchor="w", padx=20, pady=(6, 4))
        names = {c.id: c.name for c in cleaner.all_categories()}
        grid = ctk.CTkScrollableFrame(card, fg_color=CARD2, corner_radius=10, height=170)
        grid.pack(fill="x", padx=20)
        grid.grid_columnconfigure((0, 1), weight=1, uniform="cats")
        self.cat_vars = {}
        for i, cid in enumerate(programada.SAFE_IDS):
            var = ctk.BooleanVar(value=cid in cfg["categorias"])
            self.cat_vars[cid] = var
            ctk.CTkCheckBox(grid, text=_(names[cid]), variable=var, font=font(13), text_color=TEXT,
                            fg_color=ACCENT, hover_color=ACCENT, border_color=BORDER, checkbox_width=20,
                            checkbox_height=20).grid(row=i // 2, column=i % 2, sticky="w", padx=12, pady=5)

        # Guardar y estado
        bottom = ctk.CTkFrame(card, fg_color="transparent")
        bottom.pack(fill="x", padx=20, pady=(12, 16))
        button(bottom, _("Guardar"), self.on_prog_save, "primary", width=170, height=38, icon="save").pack(side="left")
        self.prog_status = ctk.CTkLabel(bottom, text=self._status_text(cfg), font=font(12), text_color=MUTED,
                                        wraplength=600, justify="left")
        self.prog_status.pack(side="left", padx=14)
        fit_wrap(self.prog_status, bottom, pad=200, maxw=600)

    def _prog_text(self):
        return _("Encendida") if self.prog_var.get() else _("Apagada")

    def _freq_key(self):
        for key, label in self.freq_names.items():
            if label == self.freq_seg.get():
                return key
        return "semanal"

    def _day_values(self, freq):
        if freq == "semanal":
            return [_(d) for d in programada.DAY_NAMES]
        if freq == "mensual":
            return [str(d) for d in programada.MONTH_DAYS]
        return []

    def _show_day(self, freq, dia):
        values = self._day_values(freq)
        if not values:
            self.sched_row.remove(self.day_box)
            return
        current = values[dia] if freq == "semanal" else str(dia)
        self.day_menu.configure(values=values)
        self.day_menu.set(current)
        self.sched_row.add(self.day_box, side="left", before=self.hour_box)

    def _on_freq(self, _value):
        freq = self._freq_key()
        self._show_day(freq, 0 if freq == "semanal" else 1)

    def _status_text(self, cfg):
        if not cfg["activa"]:
            return _("Apagada. Presiona «Guardar» para quitar la tarea de Windows.")
        hora = f"{cfg['hora']:02d}:{cfg['minuto']:02d}"
        if cfg["frecuencia"] == "semanal":
            cuando = _("Cada {d} a las {h}", d=_(programada.DAY_NAMES[cfg["dia"]]), h=hora)
        elif cfg["frecuencia"] == "mensual":
            cuando = _("El día {d} de cada mes a las {h}", d=cfg["dia"], h=hora)
        else:
            cuando = _("Todos los días a las {h}", h=hora)
        return _("Programada: {c}.", c=cuando)

    def _read_schedule_form(self):
        freq = self._freq_key()
        values = self._day_values(freq)
        dia = 0
        if freq in ("semanal", "mensual") and self.day_menu.get() in values:
            dia = values.index(self.day_menu.get())
            if freq == "mensual":
                dia = programada.MONTH_DAYS[dia]
        raw = {"activa": bool(self.prog_var.get()), "frecuencia": freq, "dia": dia,
               "hora": int(self.hour_menu.get()), "minuto": int(self.min_menu.get()),
               "categorias": [cid for cid, var in self.cat_vars.items() if var.get()]}
        return programada.normalize(raw)

    def on_prog_save(self):
        cfg = self._read_schedule_form()
        if cfg["activa"] and not cfg["categorias"]:
            info(self, _("Falta una categoría"), _("Marca al menos una categoría para la limpieza programada."))
            return
        if cfg["activa"] and not self.app.admin:
            info(self, _("Se necesita administrador"),
                 _("Para programar la limpieza, abre PC Master Clear como administrador. Al abrirlo, el programa "
                   "te explica cómo."))
            return
        ok, detail = programada.apply(cfg)
        if not ok:
            info(self, _("No se pudo programar la limpieza"),
                 _("Windows no aceptó el cambio.") + ("\n\n" + detail if detail else ""))
            return
        i18n.save_settings(prog=cfg)
        self.prog_status.configure(text=self._status_text(cfg))

    # ------------------------------------------------------------ idioma y tema
    def _blocked(self):
        clean = self.app.pages.get("clean")
        if clean is not None and clean.busy:
            info(self, _("Espera un momento"), _("Hay una limpieza o un análisis en curso. Cambia la configuración "
                                                 "cuando termine."))
            return True
        return False

    def on_lang(self, value):
        lang = "en" if value == "English" else "es"
        if lang == i18n.LANG:
            return
        if self._blocked():
            self.lang_seg.set(self.lang_names[i18n.LANG])
            return
        i18n.save_settings(lang=lang)
        self.app.rebuild("settings")

    def on_theme(self, value):
        theme = next((k for k, v in self.theme_names.items() if v == value), "dark")
        if theme == i18n.THEME:
            return
        if self._blocked():
            self.theme_seg.set(self.theme_names[i18n.THEME])
            return
        i18n.save_settings(theme=theme)
        self.app.apply_theme()
