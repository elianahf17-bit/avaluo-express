"""Cliente mínimo para la API REST de InsForge. Es la única pieza que habla con la base."""
import os
import requests
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())  # en tu PC lee el archivo .env; en Railway usa las Variables

TIMEOUT = 10


def _base():
    return os.environ["INSFORGE_BASE_URL"].rstrip("/")


def _headers(extra=None):
    h = {"x-api-key": os.environ["INSFORGE_API_KEY"], "Content-Type": "application/json"}
    if extra:
        h.update(extra)
    return h


def select(tabla, **params):
    """Lee filas. Ejemplo: select("leads", estado="eq.nuevo", order="created_at.desc", limit=20)"""
    r = requests.get(f"{_base()}/api/database/records/{tabla}",
                     headers=_headers(), params=params, timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()


def insert(tabla, fila):
    """Crea una fila (InsForge exige enviar una lista, aunque sea una sola fila)."""
    r = requests.post(f"{_base()}/api/database/records/{tabla}",
                      headers=_headers({"Prefer": "return=representation"}),
                      json=[fila], timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()[0]
