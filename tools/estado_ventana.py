"""Comprueba DESDE FUERA si la ventana de PC Master Clear está armada, vacía o colgada (v1.0.44).

No toca el programa: lee `estado.json` (que el vigilante reescribe cada segundo), comprueba que el proceso vive, mira
si los latidos están frescos, captura la ventana de la pantalla y mide cuánto detalle tiene. Una ventana con menú,
texto y tarjetas tiene mucho detalle; una ventana «vacía» (solo el fondo desenfocado de Windows) casi nada.

Uso (desde la carpeta del proyecto):
    python tools\\estado_ventana.py             informe en texto
    python tools\\estado_ventana.py --json      lo mismo en JSON
    python tools\\estado_ventana.py --guardar   además deja la captura en tools\\estado_ventana.png
    python tools\\estado_ventana.py --eventos 20   muestra también los últimos eventos de ventana.log

Código de salida: 0 armada · 1 vacía · 2 colgada · 3 no está abierta · 4 minimizada.
"""
import json
import os
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "src"))

from pcmc import vigilante  # noqa: E402

CODIGOS = {"armada": 0, "vacia": 1, "colgada": 2, "no_abierta": 3, "minimizada": 4}


def ultimos_eventos(n):
    out = []
    for d in vigilante._carpetas():
        ruta = os.path.join(d, "ventana.log")
        try:
            with open(ruta, encoding="utf-8") as f:
                lineas = f.readlines()[-n:]
            for linea in lineas:
                try:
                    out.append(json.loads(linea))
                except ValueError:
                    pass
            break
        except OSError:
            continue
    return out


def comprobar(guardar=False):
    est = vigilante.leer_estado()
    detalle = None
    img = None
    if est and vigilante.pid_vivo(est.get("pid")) and est.get("rect") and not est.get("minimizada"):
        try:
            img = vigilante.capturar_pantalla(tuple(est["rect"]))
            detalle = vigilante.detalle_de(vigilante.recortar_cliente(img))
        except Exception as e:  # noqa: BLE001
            print("no se pudo capturar la ventana:", e, file=sys.stderr)
    veredicto, motivo = vigilante.diagnosticar(est, time.time(), detalle)
    if guardar and img is not None:
        img.save(os.path.join(AQUI, "estado_ventana.png"))
    return est, detalle, veredicto, motivo


def main(argv):
    est, detalle, veredicto, motivo = comprobar("--guardar" in argv)
    n = 0
    if "--eventos" in argv:
        i = argv.index("--eventos")
        n = int(argv[i + 1]) if i + 1 < len(argv) and argv[i + 1].isdigit() else 10
    if "--json" in argv:
        print(json.dumps({"veredicto": veredicto, "motivo": motivo, "detalle": detalle, "estado": est,
                          "eventos": ultimos_eventos(n) if n else []}, ensure_ascii=False, indent=1, default=str))
        return CODIGOS[veredicto]
    print(f"Veredicto: {veredicto.upper()}  ({motivo})")
    if detalle is not None:
        print(f"Detalle en pantalla: {detalle:.2f}  (vacía por debajo de {vigilante.UMBRAL_VACIA})")
    if est:
        ahora = time.time()
        print(f"Proceso {est.get('pid')}  versión {est.get('version')}  tema {est.get('tema')}  "
              f"vidrio puesto: {est.get('vidrio_puesto')}")
        if "hdr" in est:  # v1.0.48
            print(f"HDR del monitor de la ventana: {'SÍ' if est.get('hdr') else 'no'}  "
                  f"({est.get('hdr_monitor')})  desenfoque apagado por el HDR: {est.get('vidrio_auto_apagado')}")
        print(f"Latido del proceso hace {ahora - float(est.get('latido_hilo', 0)):.1f} s, "
              f"de la interfaz hace {ahora - float(est.get('latido_tk', 0)):.1f} s")
        print(f"Ventana {est.get('tam')} en {est.get('rect')}  monitor {est.get('monitor')}  "
              f"mapeada={est.get('mapeada')} armada={est.get('armada')} pantalla={est.get('pantalla')} "
              f"widgets={est.get('widgets')}  recuperaciones={est.get('recuperaciones')} "
              f"nivel={est.get('nivel_recuperacion')}")
    for e in ultimos_eventos(n) if n else []:
        est_e = e.get("estado") or {}
        print(f"  {e.get('t')}  {e.get('evento'):<20} monitor={est_e.get('monitor')} tam={est_e.get('tam')} "
              f"armada={est_e.get('armada')} " + " ".join(f"{k}={v}" for k, v in e.items()
                                                          if k in ("antes", "ahora", "nivel", "motivo", "detalle")))
    return CODIGOS[veredicto]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
