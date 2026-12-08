# Manejadores globales de errores HTTP (404 y 500).
# Se registran desde create_app() con registrar_errores(app).
from flask import render_template


def registrar_errores(app):
    @app.errorhandler(404)
    def no_encontrado(error):
        return render_template("errores/404.html"), 404

    @app.errorhandler(500)
    def error_servidor(error):
        return render_template("errores/500.html"), 500
