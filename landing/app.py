"""Avalúo Express · app Flask con patrón MVC.

Modelos      -> models/        (datos en InsForge)
Vistas       -> templates/ y static/
Controladores-> controllers/   (rutas, como Blueprints)
Servicios    -> services/      (el agente del chatbot con Claude Agent SDK)
"""
from flask import Flask
from werkzeug.middleware.proxy_fix import ProxyFix

from controllers import landing, chat
from extensions import limiter


def crear_app():
    app = Flask(__name__)
    # Railway pone un proxy delante: así el limitador ve la IP real del visitante
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1)
    limiter.init_app(app)
    app.register_blueprint(landing.bp)
    app.register_blueprint(chat.bp)
    return app


app = crear_app()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
