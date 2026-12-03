"""Extensiones compartidas. El limitador evita que alguien abuse del chatbot y gaste tu saldo."""
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(key_func=get_remote_address, storage_uri="memory://")
