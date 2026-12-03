"""Controlador de la landing: la página y la API de cupos y leads."""
import requests
from flask import Blueprint, jsonify, render_template, request
from models import promocion, lead

bp = Blueprint("landing", __name__)


@bp.get("/")
def index():
    return render_template("landing.html")


@bp.get("/api/cupos")
def cupos():
    try:
        return jsonify(promocion.cupos())
    except requests.RequestException:
        return jsonify(detail="No pudimos consultar los cupos"), 502


@bp.post("/api/leads")
def crear_lead():
    d = request.get_json(silent=True) or {}
    try:
        fuente = d.get("fuente") if d.get("fuente") in ("landing", "chatbot") else "landing"
        lead.crear(d.get("nombre"), d.get("whatsapp"), d.get("tipo"),
                   d.get("provincia"), d.get("dia"), fuente)
    except lead.DatosInvalidos as e:
        return jsonify(detail=str(e)), 422
    except lead.CupoAgotado as e:
        return jsonify(detail=str(e)), 409
    except requests.RequestException:
        return jsonify(detail="No pudimos guardar tu reserva. Inténtalo de nuevo."), 502
    return jsonify(ok=True), 201
