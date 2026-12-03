"""Modelo de la promoción y de los cupos por día."""
from collections import Counter
from . import insforge


def _dia(valor):
    # InsForge devuelve las fechas como "2026-12-03T00:00:00.000Z": nos quedamos con "2026-12-03"
    return str(valor)[:10]


def cupos():
    """Lista de días con su total y cuántos cupos libres quedan."""
    filas = insforge.select("cupos", order="fecha.asc")
    leads = insforge.select("leads", select="dia_visita")
    usados = Counter(_dia(l["dia_visita"]) for l in leads if l.get("dia_visita"))
    out = []
    for f in filas:
        dia = _dia(f["fecha"])
        out.append({"dia": dia, "total": f["total"],
                    "libres": max(f["total"] - usados.get(dia, 0), 0)})
    return out


def estado():
    """Todo lo que el chatbot necesita saber de la promoción."""
    promo = insforge.select("promocion", limit=1)[0]
    dias = cupos()
    return {
        "nombre": promo["nombre"],
        "precio_regular": promo["precio_regular"],
        "precio_oferta": promo["precio_oferta"],
        "fecha_limite": _dia(promo["fecha_limite"]),
        "incluye": promo["incluye"],
        "cupos_libres": sum(d["libres"] for d in dias),
        "cupos_totales": sum(d["total"] for d in dias),
        "dias": dias,
    }
