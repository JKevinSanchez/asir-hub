from flask import Blueprint, render_template, request, flash
import mysql.connector

from app.db import get_db
from app.decoradores import login_required

bp = Blueprint("posts", __name__)

CATEGORIAS = [
    "Redes",
    "Bases de Datos",
    "Linux",
    "Web",
    "Seguridad"
]

@bp.route("/")
@login_required
def feed():

    categoria = request.args.get("categoria", "")
    publicaciones = []
    conexion = None

    try:
        conexion = get_db()
        cursor = conexion.cursor(dictionary=True)

        if categoria in CATEGORIAS:
            consulta = """
                SELECT p.id, p.titulo, p.contenido,
                       p.categoria, p.fecha_creacion,
                       u.nombre_usuario AS autor
                FROM publicaciones p
                INNER JOIN usuarios u
                    ON p.usuario_id = u.id
                WHERE p.categoria = %s
                ORDER BY p.fecha_creacion DESC, p.id DESC
            """

            cursor.execute(consulta, (categoria,))

        else:
            consulta = """
                SELECT p.id, p.titulo, p.contenido,
                       p.categoria, p.fecha_creacion,
                       u.nombre_usuario AS autor
                FROM publicaciones p
                INNER JOIN usuarios u
                    ON p.usuario_id = u.id
                ORDER BY p.fecha_creacion DESC, p.id DESC
            """

            cursor.execute(consulta)

        publicaciones = cursor.fetchall()
        cursor.close()

    except mysql.connector.Error:
        flash("No se pudieron cargar las publicaciones.", "danger")

    finally:
        if conexion is not None and conexion.is_connected():
            conexion.close()

    return render_template(
        "posts/feed.html",
        publicaciones=publicaciones,
        categorias=CATEGORIAS,
        categoria_actual=categoria
    )