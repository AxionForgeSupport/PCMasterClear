"""v1.0.28: el instalador AVISA (no bloquea) si se instala una versión anterior a la que ya está instalada.

La lógica vive en la sección [Code] de «PC Master Clear.iss» (Pascal de Inno Setup), que aquí no se puede
compilar ni ejecutar. Por eso esta prueba:
- fija el texto exacto de las dos funciones de comparación del .iss (si alguien las cambia, la prueba avisa) y
  prueba con casos su copia línea por línea en Python: instalada más nueva, igual o más vieja;
- lee del .iss el mensaje real del aviso (con sus códigos de acento) y comprueba el texto pedido;
- revisa que el aviso solo sea una confirmación Sí/No: la instalación se cancela solo si se elige «No», y no
  aparece si no hay versión instalada o si la instalada es igual o más vieja.
La compilación del .iss (sintaxis de Pascal) se comprueba en la PC con build.ps1.

Ejecutar:  python -m unittest tests/test_aviso_version_anterior.py   (desde la carpeta del proyecto)
"""
import os
import re
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "src"))

from pcmc import updates  # noqa: E402


def _leer_iss():
    with open(os.path.join(RAIZ, "PC Master Clear.iss"), encoding="utf-8") as f:
        return f.read()


def _seccion(iss, nombre):
    m = re.search(r"^\[" + re.escape(nombre) + r"\]\s*$(.*?)(?=^\[[A-Za-z]+\]\s*$|\Z)", iss, re.M | re.S)
    return m.group(1) if m else ""


def _funcion(code, nombre):
    """Texto de una función de Pascal, desde 'function Nombre' hasta su 'end;' final (sin comentarios)."""
    m = re.search(r"^function " + re.escape(nombre) + r"\b.*?^end;", code, re.M | re.S)
    assert m, f"no encontré la función {nombre} en [Code]"
    return m.group(0)


def _normal(texto):
    sin_comentarios = re.sub(r"//[^\n]*", "", texto)
    return " ".join(sin_comentarios.split())


# Copia exacta (línea por línea) de NextVersionPart y CompareVersions del .iss
def _str_to_int_def(s, default):
    s = s.strip()
    return int(s) if re.fullmatch(r"[+-]?\d+", s) else default


def _next_version_part(s):
    p = s.find(".") + 1  # Pos() de Pascal: 1 = primer carácter, 0 = no está
    if p == 0:
        return _str_to_int_def(s, 0), ""
    return _str_to_int_def(s[:p - 1], 0), s[p:]


def comparar_como_el_instalador(a, b):
    for _ in range(4):
        x, a = _next_version_part(a)
        y, b = _next_version_part(b)
        if x > y:
            return 1
        if x < y:
            return -1
    return 0


PASCAL_ESPERADO = {
    "NextVersionPart": """function NextVersionPart(var S: String): Integer; var P: Integer; begin P := Pos('.', S);
        if P = 0 then begin Result := StrToIntDef(Trim(S), 0); S := ''; end else begin
        Result := StrToIntDef(Trim(Copy(S, 1, P - 1)), 0); S := Copy(S, P + 1, Length(S)); end; end;""",
    "CompareVersions": """function CompareVersions(A, B: String): Integer; var I, X, Y: Integer; begin Result := 0;
        for I := 1 to 4 do begin X := NextVersionPart(A); Y := NextVersionPart(B); if X > Y then begin
        Result := 1; Exit; end; if X < Y then begin Result := -1; Exit; end; end; end;""",
}


def _evaluar_texto_pascal(expr, variables):
    """Evalúa una concatenación de Pascal: 'texto' + Variable + 'más'#243'texto' ... (como lo haría Inno)."""
    out, i = [], 0
    while i < len(expr):
        c = expr[i]
        if c.isspace() or c == "+":
            i += 1
        elif c == "'":
            j, buf = i + 1, []
            while True:
                if expr[j] == "'" and j + 1 < len(expr) and expr[j + 1] == "'":
                    buf.append("'")
                    j += 2
                elif expr[j] == "'":
                    break
                else:
                    buf.append(expr[j])
                    j += 1
            out.append("".join(buf))
            i = j + 1
        elif c == "#":
            m = re.match(r"#(\d+)", expr[i:])
            out.append(chr(int(m.group(1))))
            i += len(m.group(0))
        else:
            m = re.match(r"[A-Za-z_]\w*", expr[i:])
            assert m, f"no entiendo: {expr[i:i + 30]!r}"
            out.append(variables[m.group(0)])
            i += len(m.group(0))
    return "".join(out)


class TestComparacion(unittest.TestCase):
    def test_instalada_mas_nueva_igual_o_mas_vieja(self):
        casos = [
            ("1.0.28", "1.0.27", 1),    # instalada más nueva que el instalador → aviso
            ("1.0.27", "1.0.27", 0),    # igual → sin aviso
            ("1.0.26", "1.0.27", -1),   # más vieja → sin aviso (actualización normal)
            ("1.0.10", "1.0.9", 1),     # por números, no como texto
            ("1.0.9", "1.0.10", -1),
            ("2.0.0", "1.9.99", 1),
            ("1.1", "1.0.99", 1),
            ("1.0", "1.0.0", 0),        # partes que faltan cuentan como 0
            ("1.0.27.0", "1.0.27", 0),
            (" 1.0.28 ", "1.0.28", 0),  # espacios alrededor
        ]
        for inst, nuevo, esperado in casos:
            with self.subTest(instalada=inst, instalador=nuevo):
                self.assertEqual(comparar_como_el_instalador(inst, nuevo), esperado)

    def test_coincide_con_la_comparacion_de_la_app(self):
        """El instalador y el aviso de actualizaciones de la app ordenan las versiones igual."""
        versiones = ["1.0.0", "1.0.9", "1.0.10", "1.0.27", "1.0.28", "1.1", "1.1.0", "2.0", "0.9.99"]
        for a in versiones:
            for b in versiones:
                with self.subTest(a=a, b=b):
                    self.assertEqual(comparar_como_el_instalador(a, b) > 0, updates.is_newer(a, b))
                    self.assertEqual(comparar_como_el_instalador(a, b) < 0, updates.is_newer(b, a))

    def test_texto_raro_no_rompe(self):
        self.assertEqual(comparar_como_el_instalador("", "1.0.27"), -1)   # sin versión legible: no avisa
        self.assertEqual(comparar_como_el_instalador("abc", "0"), 0)
        self.assertEqual(comparar_como_el_instalador("1.x.5", "1.0.5"), 0)


class TestInstalador(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.iss = _leer_iss()
        cls.code = _seccion(cls.iss, "Code")

    def test_el_pascal_es_el_que_copia_esta_prueba(self):
        for nombre, esperado in PASCAL_ESPERADO.items():
            with self.subTest(funcion=nombre):
                self.assertEqual(_normal(_funcion(self.code, nombre)), _normal(esperado),
                                 "si cambias la comparación del .iss, actualiza también su copia en esta prueba")

    def test_lee_la_version_instalada_del_registro_de_desinstalacion(self):
        appid = re.search(r"^AppId=\{(\{[0-9A-F-]+\})", self.iss, re.M).group(1)
        clave = re.search(r"UninstKey = '([^']+)';", self.code).group(1)
        self.assertEqual(clave, r"Software\Microsoft\Windows\CurrentVersion\Uninstall" + "\\" + appid + "_is1")
        f = _funcion(self.code, "InstalledVersion")
        for raiz in ("HKLM", "HKLM64", "HKCU"):
            self.assertIn(f"RegQueryStringValue({raiz}, UninstKey, 'DisplayVersion', Result)", f)
        self.assertIn("if IsWin64 then", f, "HKLM64 solo existe en Windows de 64 bits")

    def test_solo_avisa_y_nunca_bloquea(self):
        f = _normal(_funcion(self.code, "InitializeSetup"))
        self.assertIn("Result := True;", f)
        self.assertIn("if (Installed <> '') and (CompareVersions(Installed, '{#MyAppVersion}') > 0) then", f,
                      "solo con una versión instalada MÁS NUEVA que la del instalador")
        self.assertIn("Result := SuppressibleMsgBox(DowngradeMessage(Installed, '{#MyAppVersion}'), "
                      "mbConfirmation, MB_YESNO, IDYES) = IDYES;", f,
                      "una confirmación Sí/No: «No» cancela, «Sí» instala; si se suprimen los avisos, instala")
        self.assertNotIn("Result := False", f, "no se bloquea nunca: la decisión es del usuario")
        self.assertEqual(len(re.findall(r"Result :=", f)), 2)

    def test_mensaje_del_aviso(self):
        f = _funcion(self.code, "DowngradeMessage")
        es = re.search(r"else\s+Result := (.*?);\s*end;", f, re.S).group(1)
        en = re.search(r"then\s+Result := (.*?)\s+else", f, re.S).group(1)
        variables = {"Installed": "1.0.28", "NewVer": "1.0.27"}
        self.assertEqual(_evaluar_texto_pascal(es, variables),
                         "Tienes instalada la versión 1.0.28, que es más reciente que la versión 1.0.27 que vas a "
                         "instalar. ¿Seguro que quieres instalar una versión anterior?")
        self.assertEqual(_evaluar_texto_pascal(en, variables),
                         "You have version 1.0.28 installed, which is newer than version 1.0.27 that you are about "
                         "to install. Are you sure you want to install an older version?")
        self.assertIn("if ActiveLanguage() = 'english' then", f)

    def test_el_iss_sigue_siendo_ascii(self):
        """Los acentos van como #243, #225, #191: se ven bien aunque Inno lea el archivo como ANSI o UTF-8."""
        self.iss.encode("ascii")

    def test_code_va_al_final_y_no_toca_lo_demas(self):
        self.assertTrue(self.iss.rstrip().endswith("end;"))
        for seccion in ("Setup", "Languages", "Tasks", "Files", "Icons", "Run"):
            self.assertTrue(_seccion(self.iss, seccion).strip(), seccion)
        self.assertIn("PrivilegesRequired=admin", self.iss)


if __name__ == "__main__":
    unittest.main()
