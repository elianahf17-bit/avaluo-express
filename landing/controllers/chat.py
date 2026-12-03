"""Controlador del chatbot: recibe la conversación y la pasa al servicio del agente."""
from flask import Blueprint, jsonify, request
from extensions import limiter
from services import agente

bp = Blueprint("chat", __name__)

MAX_MENSAJES = 10   # solo se envían los últimos mensajes
MAX_CARACTERES = 500


@bp.post("/api/chat")
@limiter.limit("20 per minute; 200 per day")
def chat():
    datos = request.get_json(silent=True) or {}
    crudos = datos.get("mensajes")
    if not isinstance(crudos, list) or not crudos:
        return jsonify(error="Escribe un mensaje"), 400

    mensajes = []
    for m in crudos[-MAX_MENSAJES:]:
        if not isinstance(m, dict):
            continue
        rol = "asistente" if m.get("rol") == "asistente" else "usuario"
        texto = str(m.get("texto", "")).strip()[:MAX_CARACTERES]
        if texto:
            mensajes.append({"rol": rol, "texto": texto})
    if not mensajes or mensajes[-1]["rol"] != "usuario":
        return jsonify(error="Escribe un mensaje"), 400

    try:
        return jsonify(respuesta=agente.responder(mensajes))
    except Exception:
        return jsonify(respuesta="Tuve un problema técnico. Escríbenos directo por WhatsApp: "
                                 "https://wa.me/50688443381"), 200
