"""Pantalla CONFIGURACIÓN: idioma y tema (claro/oscuro)."""
import customtkinter as ctk

from . import i18n
from .i18n import _
from .ui_common import CARD, CARD2, MUTED, TEXT, PageHeader, font, info


def _segmented(parent, values, current, command):
    seg = ctk.CTkSegmentedButton(parent, values=values, command=command, font=font(14, "bold"), height=40,
                                 fg_color=CARD2, selected_color=("#d9cfff", "#7c5cff"), selected_hover_color=("#cbbefc", "#6a4ae6"),
                                 unselected_color=CARD2, unselected_hover_color=("#d3d6e2", "#2e3140"),
                                 text_color=TEXT)
    seg.set(current)
    return seg


class SettingsPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        PageHeader(self, _("Configuración"), _("Elige el idioma y los colores del programa. Los cambios se aplican "
                                               "al instante y se guardan para la próxima vez.")).pack(fill="x",
                                                                                                    pady=(0, 14))
        # --- Idioma
        self.lang_names = {"es": "Español", "en": "English"}
        card = self._card("🌐  " + _("Idioma"), _("Idioma de todos los textos del programa."))
        self.lang_seg = _segmented(card, list(self.lang_names.values()), self.lang_names[i18n.LANG], self.on_lang)
        self.lang_seg.pack(anchor="w", padx=20, pady=(4, 18))

        # --- Tema
        self.theme_names = {"dark": _("Modo oscuro"), "light": _("Modo claro")}
        card = self._card("🎨  " + _("Tema"), _("Colores de la ventana: oscuros o claros."))
        self.theme_seg = _segmented(card, ["🌙  " + self.theme_names["dark"], "☀  " + self.theme_names["light"]],
                                    ("🌙  " if i18n.THEME == "dark" else "☀  ") + self.theme_names[i18n.THEME],
                                    self.on_theme)
        self.theme_seg.pack(anchor="w", padx=20, pady=(4, 18))

        ctk.CTkLabel(self, text=_("Los ajustes se guardan en: {path}", path=i18n._paths()[0]) + "\n" +
                     _("(o en {path} si no hay permiso)", path=i18n._paths()[1]),
                     font=font(11), text_color=MUTED, justify="left", wraplength=900, anchor="w").pack(anchor="w", fill="x", pady=(8, 0))

    def _card(self, title, subtitle):
        card = ctk.CTkFrame(self, fg_color=CARD, corner_radius=14)
        card.pack(fill="x", pady=6)
        ctk.CTkLabel(card, text=title, font=font(18, "bold"), text_color=TEXT).pack(anchor="w", padx=20, pady=(16, 2))
        ctk.CTkLabel(card, text=subtitle, font=font(12), text_color=MUTED).pack(anchor="w", padx=20, pady=(0, 8))
        return card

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
        theme = "light" if value.endswith(self.theme_names["light"]) else "dark"
        if theme == i18n.THEME:
            return
        if self._blocked():
            self.theme_seg.set(("🌙  " if i18n.THEME == "dark" else "☀  ") + self.theme_names[i18n.THEME])
            return
        i18n.save_settings(theme=theme)
        self.app.apply_theme()
