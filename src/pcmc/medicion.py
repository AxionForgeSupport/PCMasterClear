"""Cuánto liberó de verdad una limpieza (v1.0.24).

El «liberado» es la diferencia de espacio libre en el disco. La suma de los tamaños borrados es solo informativa:
cuenta varias veces los enlaces duros y no descuenta la compresión NTFS ni lo que Windows vuelve a crear.
"""
from dataclasses import dataclass

from .i18n import _
from .util import fmt_size


@dataclass(frozen=True)
class Medicion:
    liberado: int   # medido en el disco; nunca negativo
    suma: int       # suma de tamaños de lo borrado (informativa)
    se_lleno: bool  # quedó MENOS espacio libre que al empezar


def medir(free_before, free_after, summary) -> Medicion:
    return Medicion(max(0, free_after - free_before), sum(s["liberado"] for s in summary), free_after < free_before)


def nota_lleno(m: Medicion) -> str:
    if not m.se_lleno:
        return ""
    return _("El disco se llenó durante la limpieza (Windows escribió archivos), por eso el liberado medido es 0 "
             "aunque se borraron archivos")


def texto_suma(m: Medicion) -> str:
    return _("Suma de tamaños de archivos borrados: {size}", size=fmt_size(m.suma))


def texto_liberado(m: Medicion) -> str:
    return _("Liberado real (medido en el disco): {size}", size=fmt_size(m.liberado))
