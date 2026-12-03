"""Modelo de los leads (interesados que reservan un cupo)."""
import re
from . import insforge, promocion

TIPOS = {"Terreno", "Finca", "Casa", "Local", "Ganado", "Vehículo"}
PROVINCIAS = {"San José", "Alajuela", "Cartago", "Heredia", "Guanacaste", "Puntarenas", "Limón"}


class DatosInvalidos(ValueError):
    pass


class CupoAgotado(Exception):
    pass


def crear(nombre, whatsapp, tipo, provincia, dia, fuente="landing"):
    nombre = (nombre or "").strip()
    whatsapp = (whatsapp or "").strip()
    if not 2 <= len(nombre) <= 80:
        raise DatosInvalidos("El nombre debe tener entre 2 y 80 caracteres")
    if not re.fullmatch(r"\+?[\d\s\-]{8,20}", whatsapp):
        raise DatosInvalidos("WhatsApp inválido")
    if tipo not in TIPOS or provincia not in PROVINCIAS:
        raise DatosInvalidos("Tipo de bien o provincia inválidos")

    dia_info = next((d for d in promocion.cupos() if d["dia"] == dia), None)
    if dia_info is None:
        raise DatosInvalidos("Ese día no es parte de la campaña")
    if dia_info["libres"] <= 0:
        raise CupoAgotado("Ese día ya no tiene cupos. Elige otro.")

    return insforge.insert("leads", {
        "nombre": nombre, "whatsapp": whatsapp, "tipo_bien": tipo,
        "provincia": provincia, "dia_visita": dia, "fuente": fuente,
    })
