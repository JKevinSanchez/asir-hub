# Comentarios: listado (obtener_comentarios) y alta de un nuevo comentario.
import mysql.connector
from flask import Blueprint, flash, redirect, request, session, url_for

from app.db import get_db
from app.decoradores import login_required

bp = Blueprint("comentarios", __name__)

LONGITUD_MAXIMA = 1000


def obtener_comentarios(post_id):
    """Devuelve los comentarios de una publicación, del más antiguo al más reciente.

    Cada elemento es un dict con: id, contenido, fecha_creacion y nombre_usuario.
    Si falla la BD, devuelve una lista vacía y muestra un flash.
    """
    conexion = None
    try:
        conexion = get_db()
        cursor = conexion.cursor(dictionary=True)
        cursor.execute(
            """SELECT c.id, c.contenido, c.fecha_creacion, u.nombre_usuario
               FROM comentarios AS c
               JOIN usuarios AS u ON u.id = c.usuario_id
               WHERE c.publicacion_id = %s
               ORDER BY c.fecha_creacion ASC, c.id ASC""",
            (post_id,),
        )
        return cursor.fetchall()
    except mysql.connector.Error:
        flash("No se pudieron cargar los comentarios.", "danger")
        return []
    finally:
        if conexion is not None and conexion.is_connected():
            conexion.close()


@bp.route("/nuevo", methods=["POST"])
@login_required
def nuevo():
    publicacion_id = request.form.get("publicacion_id", type=int)
    contenido = request.form.get("contenido", "").strip()

    if publicacion_id is None:
        flash("Publicación no válida.", "warning")
        return redirect(url_for("posts.feed"))

    destino = url_for("posts.detalle", id=publicacion_id)

    if not contenido:
        flash("El comentario no puede estar vacío.", "warning")
        return redirect(destino)

    if len(contenido) > LONGITUD_MAXIMA:
        flash(f"El comentario no puede superar los {LONGITUD_MAXIMA} caracteres.", "warning")
        return redirect(destino)

    conexion = None
    try:
        conexion = get_db()
        cursor = conexion.cursor(dictionary=True)

        cursor.execute("SELECT id FROM publicaciones WHERE id = %s", (publicacion_id,))
        if cursor.fetchone() is None:
            flash("La publicación no existe.", "warning")
            return redirect(url_for("posts.feed"))

        cursor.execute(
            "INSERT INTO comentarios (publicacion_id, usuario_id, contenido) VALUES (%s, %s, %s)",
            (publicacion_id, session["usuario_id"], contenido),
        )
        conexion.commit()  # mysql-connector no confirma sin commit
        flash("Comentario publicado.", "success")
    except mysql.connector.Error:
        flash("Error con la base de datos. Inténtalo de nuevo.", "danger")
    finally:
        if conexion is not None and conexion.is_connected():
            conexion.close()

    return redirect(destino)
