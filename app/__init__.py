# Fábrica de la aplicación: crea Flask y registra los blueprints.
# IMPORTANTE: este archivo no se vuelve a tocar tras este commit.
from flask import Flask
from config import Config


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Importamos los módulos aquí dentro para evitar importaciones circulares
    from app import auth, posts, comentarios, principal, errores

    # Registramos cada blueprint con su prefijo de URL
    app.register_blueprint(principal.bp)                               # /
    app.register_blueprint(auth.bp, url_prefix="/auth")                # /auth/...
    app.register_blueprint(posts.bp, url_prefix="/posts")              # /posts/...
    app.register_blueprint(comentarios.bp, url_prefix="/comentarios")  # /comentarios/...

    # Manejadores globales de errores (404, 500)
    errores.registrar_errores(app)

    return app