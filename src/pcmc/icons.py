"""Iconos de PC Master Clear: un solo estilo de línea moderno (trazo 2 px en una cuadrícula de 24,
puntas redondeadas), dibujados aquí mismo para que todos sean de la misma familia.

Se dibujan 8 veces más grandes y se reducen con suavizado, así se ven nítidos en cualquier tamaño.
Cada icono tiene versión para modo claro y para modo oscuro (CTkImage cambia sola con el tema).
"""
import math

import customtkinter as ctk
from PIL import Image, ImageDraw

K = 8          # sobremuestreo
GRID = 24      # cuadrícula de diseño
STROKE = 2.0   # grosor del trazo en unidades de la cuadrícula

# Colores (modo claro, modo oscuro)
COLORS = {
    "text": ("#1b1d26", "#e8e9f0"),
    "muted": ("#5b6075", "#9a9db0"),
    "accent": ("#6246ea", "#9b82ff"),
    "white": ("#ffffff", "#ffffff"),
    "on_green": ("#ffffff", "#0d0e12"),
    "warn": ("#a86b00", "#ffc857"),
    "danger": ("#d93650", "#ff7a8c"),
    "safe": ("#0f9f6e", "#2fd39b"),
}
_COLORS_ORIGINAL = dict(COLORS)


def set_palette(single=None):
    """v1.0.32: colores de los iconos del tema activo. single = {nombre: color} (un color para los dos modos), o
    None para los de siempre (Oscuro y Claro). Vacía la caché: los iconos nuevos se dibujan con estos colores."""
    COLORS.clear()
    COLORS.update(_COLORS_ORIGINAL)
    if single:
        COLORS.update({k: (v, v) for k, v in single.items()})
    _cache.clear()


class Pen:
    def __init__(self, color, scale):
        self.s = scale
        self.img = Image.new("RGBA", (GRID * scale, GRID * scale), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)
        self.c = color
        self.w = max(1, int(STROKE * scale))

    def p(self, x, y):
        return (x * self.s, y * self.s)

    def _cap(self, x, y):
        r = self.w / 2
        cx, cy = self.p(x, y)
        self.d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=self.c)

    def line(self, *pts, closed=False):
        pts = list(pts)
        if closed:
            pts.append(pts[0])
        self.d.line([self.p(*q) for q in pts], fill=self.c, width=self.w, joint="curve")
        for q in pts:
            self._cap(*q)

    def circle(self, cx, cy, r, fill=False):
        box = [*self.p(cx - r, cy - r), *self.p(cx + r, cy + r)]
        if fill:
            self.d.ellipse(box, fill=self.c)
        else:
            self.d.ellipse(box, outline=self.c, width=self.w)

    def arc(self, cx, cy, r, a0, a1):
        """Arco en grados (0 = derecha, sentido horario como en pantalla)."""
        pts = []
        steps = max(8, int(abs(a1 - a0) / 6))
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        self.line(*pts)
        return pts

    def rrect(self, x0, y0, x1, y1, r=2.5, fill=False):
        box = [*self.p(x0, y0), *self.p(x1, y1)]
        if fill:
            self.d.rounded_rectangle(box, radius=r * self.s, fill=self.c)
        else:
            self.d.rounded_rectangle(box, radius=r * self.s, outline=self.c, width=self.w)

    def poly_fill(self, *pts):
        self.d.polygon([self.p(*q) for q in pts], fill=self.c)


def _star(cx, cy, R, r, n=4):
    pts = []
    for i in range(n * 2):
        a = -math.pi / 2 + i * math.pi / n
        rad = R if i % 2 == 0 else r
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    return pts


def _arrowhead(pen, tip, angle_deg, length=4.2):
    """Punta de flecha en V que apunta en la dirección `angle_deg`."""
    a = math.radians(angle_deg)
    for side in (-1, 1):
        b = a + math.pi + side * math.radians(42)
        pen.line(tip, (tip[0] + length * math.cos(b), tip[1] + length * math.sin(b)))


# --------------------------------------------------------------------------- dibujos
def d_sparkles(p):           # Limpieza
    p.line(*_star(10, 13, 8.5, 2.6), closed=True)
    p.line(*_star(18.5, 5.5, 3.6, 1.2), closed=True)


def d_broom(p):              # Limpiar (botón)
    p.line((19, 3), (11.5, 10.5))
    p.line((8, 10), (14, 16), (11, 21), (3, 13), closed=True)
    p.line((6.5, 16.5), (9, 14))


def d_disk(p):               # Disco duro
    p.rrect(2.5, 5, 21.5, 19, 3)
    p.line((2.5, 13), (21.5, 13))
    p.circle(6.5, 16, 0.9, fill=True)
    p.circle(10, 16, 0.9, fill=True)


def d_copies(p):             # Duplicados
    p.rrect(8.5, 8.5, 20.5, 20.5, 2.5)
    p.line((15.5, 4.5), (6.5, 4.5))
    p.arc(6.5, 6.5, 2, 180, 270)
    p.line((4.5, 6.5), (4.5, 15.5))


def d_power(p):              # Inicio (programas que arrancan con Windows)
    p.arc(12, 13, 8, -45, 225)
    p.line((12, 3), (12, 11))


def d_grid(p):               # Apps
    for x, y in ((3.5, 3.5), (13.5, 3.5), (3.5, 13.5), (13.5, 13.5)):
        p.rrect(x, y, x + 7, y + 7, 2)


def d_window(p):             # Apps de Windows
    p.rrect(2.5, 4, 21.5, 20, 2.5)
    p.line((2.5, 9), (21.5, 9))
    p.circle(5.8, 6.5, 0.8, fill=True)
    p.circle(8.6, 6.5, 0.8, fill=True)
    p.line((12, 12.5), (12, 17))
    p.line((7, 14.7), (17, 14.7))


def d_restore(p):            # Restauración: reloj con flecha hacia atrás
    p.arc(12, 12, 8.5, 200, 520)
    start = (12 + 8.5 * math.cos(math.radians(200)), 12 + 8.5 * math.sin(math.radians(200)))
    _arrowhead(p, start, 200 - 90 + 180)
    p.line((12, 7.5), (12, 12), (15, 14))


def d_history(p):            # Historial: lista
    for y in (6, 12, 18):
        p.circle(4.5, y, 1.1, fill=True)
        p.line((8.5, y), (20.5, y))


def d_book(p):               # Manual de usuario
    p.line((12, 7), (12, 20.5))
    p.line((12, 7), (9.5, 5), (2.5, 5), (2.5, 18), (9.5, 18), (12, 20.5))
    p.line((12, 7), (14.5, 5), (21.5, 5), (21.5, 18), (14.5, 18), (12, 20.5))


def d_gear(p):               # Configuración
    pts = []
    teeth = 8
    for i in range(teeth * 4):
        a = 2 * math.pi * i / (teeth * 4) - math.pi / 2
        r = 9 if (i % 4) in (1, 2) else 7
        pts.append((12 + r * math.cos(a), 12 + r * math.sin(a)))
    p.line(*pts, closed=True)
    p.circle(12, 12, 3)


def d_refresh(p):            # Actualizar: flecha en círculo (estilo "rotate-cw")
    pts = p.arc(12, 12, 8.5, 0, 268)
    p.line(pts[-1], (15.2, 3.6), (18.1, 5.2), (20.5, 7.8))
    p.line((20.5, 3), (20.5, 7.8), (15.7, 7.8))


def d_search(p):
    p.circle(10.5, 10.5, 6.5)
    p.line((15.5, 15.5), (20.5, 20.5))


def d_trash(p):
    p.line((3.5, 6.5), (20.5, 6.5))
    p.line((9, 6.5), (9.5, 3.5), (14.5, 3.5), (15, 6.5))
    p.line((5.5, 6.5), (6.5, 20.5), (17.5, 20.5), (18.5, 6.5))
    p.line((10, 10.5), (10, 16.5))
    p.line((14, 10.5), (14, 16.5))


def d_folder(p):
    p.line((2.5, 18.5), (2.5, 5.5), (9, 5.5), (11, 8), (21.5, 8), (21.5, 18.5), closed=True)


def d_plus(p):
    p.line((12, 5), (12, 19))
    p.line((5, 12), (19, 12))


def d_check(p):
    p.line((4.5, 12.5), (9.5, 17.5), (19.5, 6.5))


def d_x(p):
    p.line((6, 6), (18, 18))
    p.line((18, 6), (6, 18))


def d_warning(p):
    p.line((12, 3.5), (21.5, 20), (2.5, 20), closed=True)
    p.line((12, 9.5), (12, 14))
    p.circle(12, 17, 1.1, fill=True)


def d_shield(p):
    p.line((12, 2.5), (20, 5.5), (20, 11.5), (17.5, 16.5), (12, 21), (6.5, 16.5), (4, 11.5), (4, 5.5),
           closed=True)
    p.line((8.5, 12), (11, 14.5), (15.5, 9.5))


def d_globe(p):
    p.circle(12, 12, 9)
    p.line((3, 12), (21, 12))
    for side in (-1, 1):
        pts = [(12 + side * 4.2 * math.sin(math.radians(a)), 12 - 9 * math.cos(math.radians(a)))
               for a in range(0, 181, 10)]
        p.line(*pts)


def d_palette(p):            # Tema: medio círculo relleno (contraste)
    p.circle(12, 12, 9)
    pts = [(12 + 9 * math.cos(math.radians(a)), 12 + 9 * math.sin(math.radians(a))) for a in range(-90, 91, 6)]
    p.poly_fill(*pts)


def d_moon(p):               # luna creciente: círculo A menos círculo B
    ax, ay, ra = 12.0, 12.5, 8.5
    bx, by, rb = 17.5, 6.5, 7.0
    d = math.hypot(bx - ax, by - ay)
    th = math.atan2(by - ay, bx - ax)
    al = math.acos((ra * ra + d * d - rb * rb) / (2 * ra * d))
    ph = math.atan2(ay - by, ax - bx)
    be = math.acos((rb * rb + d * d - ra * ra) / (2 * rb * d))
    outer = [(ax + ra * math.cos(t), ay + ra * math.sin(t))
             for t in [th + al + (2 * math.pi - 2 * al) * i / 40 for i in range(41)]]
    inner = [(bx + rb * math.cos(t), by + rb * math.sin(t))
             for t in [ph - be + 2 * be * i / 20 for i in range(21)]]
    # unir por el extremo más cercano
    if math.dist(outer[-1], inner[0]) > math.dist(outer[-1], inner[-1]):
        inner = inner[::-1]
    p.line(*(outer + inner), closed=True)


def d_sun(p):
    p.circle(12, 12, 4)
    for i in range(8):
        a = math.radians(i * 45)
        p.line((12 + 7 * math.cos(a), 12 + 7 * math.sin(a)), (12 + 9.5 * math.cos(a), 12 + 9.5 * math.sin(a)))


def d_bulb(p):
    p.arc(12, 9.5, 6.5, 145, 395)
    p.line((8.5, 14.5), (9, 17), (15, 17), (15.5, 14.5))
    p.line((9.5, 20.5), (14.5, 20.5))


def d_save(p):
    p.line((12, 3.5), (12, 14.5))
    p.line((7.5, 10), (12, 14.5), (16.5, 10))
    p.line((4, 15.5), (4, 20), (20, 20), (20, 15.5))


# ------------------------------------------------- v1.0.10: dibujos literales (se entienden sin texto)
def d_broom(p):              # Limpieza / Limpiar: escoba (palo + cabezal de cerdas)
    p.line((20.5, 3.5), (13.2, 10.8))                       # palo
    p.line((10.6, 9.2), (14.8, 13.4))                       # atadura del cabezal
    p.line((10.6, 9.2), (3.2, 14.6), (9.4, 20.8), (14.8, 13.4))   # cerdas en abanico
    p.line((6.2, 15.6), (8.8, 13.0))                        # líneas de cerdas
    p.line((8.4, 17.8), (11.2, 15.2))


def d_hdd(p):                # Disco: disco duro con su plato y el brazo lector
    p.rrect(3.5, 2.5, 20.5, 21.5, 2.5)                      # carcasa
    p.circle(12, 10.5, 5.5)                                 # plato
    p.circle(12, 10.5, 1.2, fill=True)                      # eje
    p.line((17.5, 19), (14.2, 12.6))                        # brazo lector
    p.circle(17.5, 19, 1.0, fill=True)
    p.circle(6.5, 19, 0.8, fill=True)                       # tornillos
    p.circle(6.5, 5.5, 0.8, fill=True)
    p.circle(17.5, 5.5, 0.8, fill=True)


def d_docs(p):               # Duplicados: dos documentos iguales, uno sobre otro
    # documento de atrás (solo lo que se ve)
    p.line((6, 16.5), (4.5, 16.5), (4.5, 2.5), (12, 2.5), (14.5, 5), (14.5, 6.5))
    # documento de adelante con la esquina doblada
    p.line((9.5, 7), (16.5, 7), (19.5, 10), (19.5, 21.5), (9.5, 21.5), closed=True)
    p.line((16.5, 7), (16.5, 10), (19.5, 10))
    p.line((12, 14), (17, 14))
    p.line((12, 17.5), (17, 17.5))


def d_power(p):              # Inicio: botón de encendido
    p.arc(12, 13, 8, -50, 230)
    p.line((12, 2.5), (12, 11.5))


def d_grid(p):               # Apps: cuadrícula de aplicaciones
    for x, y in ((3.5, 3.5), (13.5, 3.5), (3.5, 13.5), (13.5, 13.5)):
        p.rrect(x, y, x + 7, y + 7, 2)


def d_window(p):             # Apps de Windows: ventana con el logo de 4 cuadros
    p.rrect(2.5, 3.5, 21.5, 20.5, 2.5)
    p.line((2.5, 8), (21.5, 8))
    p.circle(5.6, 5.8, 0.75, fill=True)
    p.circle(8.2, 5.8, 0.75, fill=True)
    for x, y in ((7.2, 10.4), (13.2, 10.4), (7.2, 15.4), (13.2, 15.4)):
        p.rrect(x, y, x + 3.6, y + 3.0, 0.3, fill=True)


def d_restore(p):            # Restauración: reloj con flecha hacia atrás
    pts = p.arc(12, 12.5, 8.5, 205, 520)
    p.line((3.2, 4.5), (3.6, 9.4), (8.4, 9))                # flecha (punta en L)
    p.line(pts[0], (3.6, 9.4))
    p.line((12, 7.8), (12, 12.5), (15.3, 14.5))             # agujas


def d_history(p):            # Historial: lista + reloj
    p.line((3, 5.5), (14, 5.5))
    p.line((3, 10.5), (10.5, 10.5))
    p.line((3, 15.5), (7.5, 15.5))
    p.circle(16, 16, 5.5)
    p.line((16, 13.2), (16, 16), (18, 17.4))


def d_book(p):               # Manual: libro abierto con renglones
    p.line((12, 6.5), (12, 20.5))
    p.line((12, 6.5), (9.5, 4.5), (2.5, 4.5), (2.5, 17.5), (9.5, 17.5), (12, 20.5))
    p.line((12, 6.5), (14.5, 4.5), (21.5, 4.5), (21.5, 17.5), (14.5, 17.5), (12, 20.5))
    p.line((5.2, 8.5), (9.2, 8.5))
    p.line((5.2, 12), (9.2, 12))
    p.line((14.8, 8.5), (18.8, 8.5))
    p.line((14.8, 12), (18.8, 12))


def d_folder_open(p):        # Abrir ubicación: carpeta abierta
    p.line((2.5, 19.5), (2.5, 4.5), (8.5, 4.5), (10.5, 7), (18.5, 7), (18.5, 10))
    p.line((2.5, 19.5), (6, 10), (21.5, 10), (18, 19.5), closed=True)


def d_folder_plus(p):        # Agregar carpeta
    p.line((2.5, 19), (2.5, 5), (9, 5), (11, 7.5), (21.5, 7.5), (21.5, 19), closed=True)
    p.line((12, 10.5), (12, 16.5))
    p.line((9, 13.5), (15, 13.5))


def d_clock_plus(p):         # Crear punto de restauración: reloj con +
    p.circle(10, 13.5, 7.5)
    p.line((10, 9.8), (10, 13.5), (12.8, 15.2))
    p.line((18.5, 2.5), (18.5, 9.5))
    p.line((15, 6), (22, 6))


def d_uninstall(p):          # Desinstalar: caja (programa) con flecha hacia afuera / tacho
    p.line((3.5, 6.5), (20.5, 6.5))
    p.line((9, 6.5), (9.5, 3.5), (14.5, 3.5), (15, 6.5))
    p.line((5.5, 6.5), (6.5, 20.5), (17.5, 20.5), (18.5, 6.5))
    p.line((10, 10.5), (10, 16.5))
    p.line((14, 10.5), (14, 16.5))


def d_search_file(p):        # Buscar residuos: documento con lupa
    p.line((13, 20.5), (4.5, 20.5), (4.5, 2.5), (12.5, 2.5), (16.5, 6.5), (16.5, 9))
    p.line((12.5, 2.5), (12.5, 6.5), (16.5, 6.5))
    p.circle(15, 15, 3.8)
    p.line((17.8, 17.8), (21, 21))


def d_heart(p):              # Donar: corazón
    pts = []
    for i in range(48):
        t = 2 * math.pi * i / 48
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((12 + x * 0.56, 11.2 - y * 0.56))
    p.line(*pts, closed=True)


DRAW = {
    "clean": d_sparkles, "sparkles": d_sparkles, "broom": d_broom, "disk": d_disk, "dup": d_copies,
    "startup": d_power, "apps": d_grid, "winapps": d_window, "restore": d_restore, "history": d_history,
    "manual": d_book, "settings": d_gear, "refresh": d_refresh, "search": d_search, "trash": d_trash,
    "folder": d_folder, "plus": d_plus, "check": d_check, "x": d_x, "warning": d_warning, "shield": d_shield,
    "globe": d_globe, "palette": d_palette, "moon": d_moon, "sun": d_sun, "bulb": d_bulb, "save": d_save,
}

# v1.0.10: cada opción con un dibujo literal de su función
DRAW.update({
    "clean": d_broom, "broom": d_broom, "disk": d_hdd, "dup": d_docs, "startup": d_power, "apps": d_grid,
    "winapps": d_window, "restore": d_restore, "history": d_history, "manual": d_book, "settings": d_gear,
    "folder": d_folder_open, "folder_plus": d_folder_plus, "clock_plus": d_clock_plus,
    "search_file": d_search_file, "trash": d_uninstall, "heart": d_heart,
})

_cache = {}


def render(name, size, color_hex):
    pen = Pen(color_hex, K)
    DRAW[name](pen)
    return pen.img.resize((size, size), Image.LANCZOS)


def icon(name, size=18, color="text"):
    """CTkImage con versión para modo claro y oscuro."""
    key = (name, size, color)
    if key not in _cache:
        light, dark = COLORS[color] if isinstance(color, str) else color
        _cache[key] = ctk.CTkImage(light_image=render(name, size, light), dark_image=render(name, size, dark),
                                   size=(size, size))
    return _cache[key]
