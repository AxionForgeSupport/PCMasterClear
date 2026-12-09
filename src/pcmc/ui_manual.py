"""Pantalla MANUAL DE USUARIO: explica cada módulo en palabras simples."""
import customtkinter as ctk

from .i18n import _
from .ui_common import (ACCENT, CARD, GREEN, MUTED, SAFE_BG, TEXT, PageHeader, construir_por_trozos, fit_wrap, font,
                        icon_label)

SECTIONS = [
    ("clean", "Limpieza", [
        "Es la pantalla principal. Encuentra y borra archivos que no sirven y ocupan espacio:",
        "• Archivos temporales de Windows y de las aplicaciones\n"
        "• Prefetch (datos de arranque rápido de programas)\n"
        "• Papelera de reciclaje\n"
        "• Caché de navegadores (Chrome, Edge y Firefox)\n"
        "• Restos de Windows Update\n"
        "• Archivos de registro (logs) de Windows\n"
        "• Volcados de memoria y minidumps (los que deja una pantalla azul)\n"
        "• Caché de miniaturas e iconos\n"
        "• Caché de sombreadores DirectX (gráficos de juegos)\n"
        "• Optimización de entrega (archivos de actualizaciones compartidas)\n"
        "• Informes de errores y bloqueos de programas",
        "Cómo se usa:",
        "1. Presiona «Analizar». Verás cuánto ocupa cada categoría y, arriba, el tamaño total encontrado (es una estimación).\n"
        "2. Marca o desmarca las casillas. Con «Ver lista» ves cada archivo de una categoría.\n"
        "3. Presiona «Limpiar». Aparece la lista EXACTA de lo que se va a borrar.\n"
        "4. Si estás de acuerdo, confirma con «Limpiar ahora».",
        "Nada se borra sin que veas antes la lista. Antes de limpiar se crea un punto de restauración, "
        "por si quieres regresar la PC a como estaba. Al terminar verás un resumen con el espacio liberado.",
    ]),
    ("disk", "Disco", [
        "Muestra qué carpetas y archivos ocupan más espacio en tu disco, de mayor a menor, y los 100 archivos "
        "más grandes. Así sabes dónde se te está yendo el espacio.",
        "Puedes abrir la ubicación de un archivo o borrarlo, de uno en uno. Lo que borras se envía a la Papelera. "
        "Los archivos de Windows y de los programas instalados están bloqueados.",
    ]),
    ("dup", "Duplicados", [
        "Busca archivos repetidos comparando su contenido (con un código llamado hash), no solo el nombre. "
        "Dos fotos con distinto nombre pero idénticas se detectan como duplicadas.",
        "Tú eliges cuáles borrar. El programa NUNCA borra todas las copias: siempre deja al menos una. "
        "«Marcar copias extra» deja la copia más antigua de cada grupo. Lo borrado va a la Papelera.",
    ]),
    ("startup", "Inicio", [
        "Lista los programas que se abren solos al encender la PC, con su impacto en el arranque (alto, medio o "
        "bajo) y una línea que explica qué hace cada uno.",
        "Desactivar los que no usas hace que Windows arranque más rápido. No se borra nada: puedes volver a "
        "activarlos cuando quieras.",
    ]),
    ("apps", "Apps", [
        "Muestra las aplicaciones instaladas, de la que más ocupa a la que menos, con un buscador.",
        "Marca la casilla de uno o varios programas y presiona «Desinstalar seleccionados (n)». El número cuenta "
        "cuántos llevas marcados. «Seleccionar todo» y «Quitar selección» ayudan. También puedes hacer clic en una "
        "fila y usar Ctrl o Mayús para elegir varias: las casillas se marcan igual.",
        "Se abre el desinstalador normal de cada programa, uno por uno. Si el programa está abierto, PC Master Clear "
        "te pregunta si lo cierra. Si el desinstalador falla, te dice el motivo y puedes reintentar (hasta 3 intentos "
        "en total). Después de 2 fallos aparece «Forzar desinstalación»: borra solo la entrada de ese programa en el "
        "registro de Windows y su carpeta de instalación (la carpeta va a la Papelera). Te advierte antes, y no "
        "ejecuta el desinstalador del programa.",
        "Cuando el desinstalador termina, el programa busca los residuos que quedaron (carpetas en Archivos de "
        "programa, AppData y ProgramData, y accesos directos huérfanos) y te muestra la lista para que elijas qué "
        "eliminar. Con «Buscar residuos» puedes hacer lo mismo con una app que desinstalaste antes.",
        "Los residuos también pueden incluir claves del registro de Windows de esa app (en su propia sección de la lista). "
        "Esas NO van a la Papelera: antes de borrar cada clave se guarda un respaldo .reg, y también cuenta el punto de "
        "restauración. Si ejecutas el programa sin permisos de administrador, solo se buscan las claves de tu usuario.",
    ]),
    ("winapps", "Apps de Windows", [
        "Muestra las aplicaciones de la Microsoft Store instaladas para tu usuario, ordenadas por nombre, con un "
        "buscador. Las apps importantes del sistema (como la Microsoft Store o la Seguridad de Windows) no aparecen.",
        "Marca con la casilla una o varias apps y presiona «Desinstalar seleccionados (n)»: se quitan todas con una "
        "sola confirmación. «Desinstalar» la quita solo para tu usuario: la puedes volver a instalar desde la "
        "Microsoft Store. Después se buscan sus residuos, igual que con los programas clásicos.",
    ]),
    ("restore", "Restauración", [
        "Muestra los puntos de restauración del sistema. Con un punto puedes regresar la PC a como estaba ese día. "
        "Puedes crear uno nuevo o borrar los viejos (el más reciente siempre se conserva).",
        "Antes de cada limpieza el programa crea uno automáticamente. Si la «Protección del sistema» está apagada, "
        "te ofrece activarla con un clic.",
    ]),
    ("history", "Historial", [
        "Registro de cada limpieza: la fecha, lo que se borró y cuánto espacio se liberó.",
        "Con «Ver registro» abres la lista detallada de cada archivo borrado o saltado.",
    ]),
    ("clock_plus", "Limpieza programada", [
        "Hace la limpieza sola, en el horario que elijas, sin abrir el programa. Se activa en "
        "Configuración → «Limpieza programada»: enciende el interruptor, elige la frecuencia y presiona «Guardar».",
        "• Frecuencia: Diaria, Semanal (eliges el día de la semana) o Mensual (eliges el día del mes, del 1 al 28). "
        "En todos los casos eliges la hora y los minutos.\n"
        "• Categorías: solo aparecen las 18 seguras, para limpiar sin nadie delante. Marca las que quieras. "
        "Nunca se limpian solas las cookies, el archivo de hibernación, las instalaciones antiguas de Windows "
        "ni DISM.",
        "A la hora programada el programa se abre solo, en silencio y sin ventana. Antes de borrar crea un punto "
        "de restauración, igual que la limpieza normal. Si no puede crearlo, no borra nada. Limpia solo lo que "
        "marcaste y guarda el resultado en el Historial para que lo revises después.",
        "Si el navegador está abierto, se salta su caché para no tocar archivos en uso.",
        "La tarea solo corre con tu sesión abierta: si cierras sesión o la PC está apagada a esa hora, no se limpia. "
        "Para desactivarla, apaga el interruptor y presiona «Guardar»: la tarea de Windows se borra.",
    ]),
    ("globe", "Donar", [
        "PC Master Clear es gratis y todas sus funciones están disponibles sin pagar.",
        "Si quieres apoyar el proyecto, puedes invitarme un cafecito por PayPal. El botón «Donar para el cafecito» está en el menú lateral, siempre visible, y también en Configuración → «Apoyar el proyecto». Solo abre la página de PayPal en tu navegador.",
        "La donación es voluntaria: el programa funciona igual si no donas.",
    ]),
]

SAFETY = [
    "Nunca borra nada sin mostrarte antes la lista exacta y sin que tú lo confirmes.",
    "Nunca toca Documentos, Escritorio, Imágenes (fotos), Videos, Música ni Descargas.",
    "No toca el registro de Windows, salvo claves huérfanas de apps ya desinstaladas (con respaldo .reg).",
    "Si un archivo está en uso, lo salta y lo anota. Nunca cierra tus programas.",
    "Las opciones delicadas (DISM, Windows.old y cookies) vienen desmarcadas y piden confirmación.",
    "Antes de limpiar crea un punto de restauración. Solo limpia sin él si tú lo confirmas expresamente.",
    "Funciona 100% en local. Solo se conecta a internet para buscar actualizaciones en GitHub, sin enviar datos personales.",
    "No recopila datos personales. Su política de privacidad está en Configuración → Privacidad.",
]


class ManualPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        PageHeader(self, _("Manual de usuario"), _("Qué hace cada parte de PC Master Clear y cómo usarla.")).pack(
            fill="x", pady=(0, 10))
        body = ctk.CTkScrollableFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True)
        self.body = body
        # v1.0.49: la pantalla aparece al instante y las tarjetas se arman una por una (ver construir_por_trozos):
        # armarlas todas de golpe congelaba la ventana (cientos de widgets)
        pasos = []
        for sec in SECTIONS:
            pasos += self._pasos_seccion(*sec)
        construir_por_trozos(self, pasos + [self._seguridad, self._consejo])

    def _pasos_seccion(self, icon, title, paras):
        """Una tarjeta = un paso para el marco y el título + un paso por párrafo: ningún trozo es largo."""
        caja = {}

        def marco():
            card = caja["card"] = ctk.CTkFrame(self.body, fg_color=CARD, corner_radius=14)
            card.pack(fill="x", pady=6, padx=(0, 8))
            icon_label(card, _(title), icon, 24, "accent", font=font(19, "bold"), text_color=TEXT).pack(
                anchor="w", padx=20, pady=(14, 4))

        def parrafo(p, ultimo):
            p = _(p)
            card = caja["card"]
            is_sub = p.endswith(":") and len(p) < 40
            lbl = ctk.CTkLabel(card, text=p, font=font(14 if is_sub else 13, "bold" if is_sub else "normal"),
                               text_color=ACCENT if is_sub else MUTED, justify="left", anchor="w",
                               wraplength=860)
            lbl.pack(anchor="w", fill="x", padx=20, pady=(2, 4))
            fit_wrap(lbl, card, pad=44, maxw=860)
            if ultimo:
                ctk.CTkFrame(card, height=8, fg_color="transparent").pack()
        return [marco] + [lambda p=p, u=(i == len(paras) - 1): parrafo(p, u) for i, p in enumerate(paras)]

    def _seguridad(self):
        body = self.body
        card = ctk.CTkFrame(body, fg_color=SAFE_BG, corner_radius=14, border_width=1, border_color=GREEN)
        card.pack(fill="x", pady=(10, 6), padx=(0, 8))
        icon_label(card, _("Tu seguridad"), "shield", 24, "safe", font=font(19, "bold"), text_color=GREEN).pack(
            anchor="w", padx=20, pady=(14, 6))
        for rule in SAFETY:
            lbl = icon_label(card, _(rule), "check", 18, "safe", font=font(13), text_color=TEXT, justify="left",
                             anchor="w", wraplength=860)
            lbl.pack(anchor="w", fill="x", padx=20, pady=3)
            fit_wrap(lbl, card, pad=44, maxw=860)
        ctk.CTkFrame(card, height=10, fg_color="transparent").pack()

    def _consejo(self):
        body = self.body
        tip = ctk.CTkFrame(body, fg_color=CARD, corner_radius=14)
        tip.pack(fill="x", pady=6, padx=(0, 8))
        tip_lbl = icon_label(tip, _("Consejo: si una opción tiene el símbolo ⚠, lee bien el aviso antes de marcarla."),
                             "bulb", 20, "warn", font=font(13), text_color=MUTED, wraplength=860, justify="left")
        tip_lbl.pack(anchor="w", padx=20, pady=14)
        fit_wrap(tip_lbl, tip, pad=44, maxw=860)

    def on_show(self):
        try:
            self.body._parent_canvas.yview_moveto(0)
        except Exception:
            pass



