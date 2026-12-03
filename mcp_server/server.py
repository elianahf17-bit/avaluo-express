"""Servidor MCP de Avalúo Express (FastMCP).

Lo usan dos agentes:
- el chatbot público de la landing  -> solo estado_promocion y registrar_lead
- el Claude del dueño (claude.ai)   -> todas las herramientas
"""
import os
from collections import Counter
from datetime import datetime, timezone

import requests
from dotenv import load_dotenv, find_dotenv
from fastmcp import FastMCP

load_dotenv(find_dotenv())

INSFORGE_URL = os.environ["INSFORGE_BASE_URL"].rstrip("/")
INSFORGE_KEY = os.environ["INSFORGE_API_KEY"]
LANDING_URL = os.environ["LANDING_URL"].rstrip("/")  # la landing valida y guarda los leads

mcp = FastMCP("Avaluo Express")


# ---------- acceso a InsForge ----------
def _select(tabla, **params):
    r = requests.get(f"{INSFORGE_URL}/api/database/records/{tabla}",
                     headers={"x-api-key": INSFORGE_KEY}, params=params, timeout=15)
    r.raise_for_status()
    return r.json()


def _dia(v):
    return str(v)[:10]


def _cupos():
    filas = _select("cupos", order="fecha.asc")
    usados = Counter(_dia(l["dia_visita"]) for l in _select("leads", select="dia_visita")
                     if l.get("dia_visita"))
    return [{"dia": _dia(f["fecha"]), "total": f["total"],
             "libres": max(f["total"] - usados.get(_dia(f["fecha"]), 0), 0)} for f in filas]


# ---------- herramientas públicas (las ve el chatbot) ----------
@mcp.tool
def estado_promocion() -> dict:
    """Precio, fecha límite, qué incluye y cupos libres por día de la promoción Avalúo Express."""
    promo = _select("promocion", limit=1)[0]
    dias = _cupos()
    return {
        "nombre": promo["nombre"],
        "precio_regular_colones": promo["precio_regular"],
        "precio_oferta_colones": promo["precio_oferta"],
        "fecha_limite": _dia(promo["fecha_limite"]),
        "incluye": promo["incluye"],
        "cupos_libres": sum(d["libres"] for d in dias),
        "dias": dias,
    }


@mcp.tool
def registrar_lead(nombre: str, whatsapp: str, tipo_bien: str,
                   provincia: str, dia_visita: str) -> dict:
    """Registra un interesado y reserva su cupo.
    tipo_bien: Terreno, Finca, Casa, Local, Ganado o Vehículo.
    provincia: San José, Alajuela, Cartago, Heredia, Guanacaste, Puntarenas o Limón.
    dia_visita: formato AAAA-MM-DD, y debe tener cupo libre."""
    r = requests.post(f"{LANDING_URL}/api/leads", timeout=20, json={
        "nombre": nombre, "whatsapp": whatsapp, "tipo": tipo_bien,
        "provincia": provincia, "dia": dia_visita, "fuente": "chatbot"})
    if r.ok:
        return {"ok": True, "mensaje": "Lead registrado"}
    try:
        return {"ok": False, "error": r.json().get("detail", "Error")}
    except ValueError:
        return {"ok": False, "error": "Error al registrar"}


# ---------- herramientas del dueño (solo Claude en claude.ai) ----------
@mcp.tool
def cupos_por_dia() -> list:
    """Cupos totales y libres de cada día de la campaña Avalúo Express."""
    return _cupos()


@mcp.tool
def listar_leads(limite: int = 20) -> list:
    """Últimos leads (nombre, WhatsApp, tipo de bien, provincia, día reservado, estado)."""
    return _select("leads", order="created_at.desc", limit=limite)


@mcp.tool
def leads_sin_atender(horas: int = 24) -> list:
    """Leads en estado 'nuevo' que llevan más de X horas sin que nadie les escriba."""
    ahora = datetime.now(timezone.utc)
    out = []
    for l in _select("leads", estado="eq.nuevo", order="created_at.asc"):
        creado = datetime.fromisoformat(str(l["created_at"]).replace("Z", "+00:00"))
        espera = (ahora - creado).total_seconds() / 3600
        if espera >= horas:
            out.append({**l, "horas_esperando": round(espera, 1)})
    return out


@mcp.tool
def resumen_campana() -> dict:
    """Resumen: leads, cupos libres, desglose por tipo de bien, provincia, fuente y estado."""
    leads = _select("leads")
    cu = _cupos()
    libres = sum(c["libres"] for c in cu)
    return {
        "leads": len(leads),
        "cupos_totales": sum(c["total"] for c in cu),
        "cupos_libres": libres,
        "por_tipo": dict(Counter(l["tipo_bien"] for l in leads)),
        "por_provincia": dict(Counter(l["provincia"] for l in leads)),
        "por_fuente": dict(Counter(l["fuente"] for l in leads)),
        "por_estado": dict(Counter(l["estado"] for l in leads)),
    }


if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=int(os.getenv("PORT", "8001")))
