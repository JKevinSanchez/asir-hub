from flask import Blueprint, render_template, request, flash, redirect, url_for, session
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


@bp.route("/nuevo", methods=["GET", "POST"])
@login_required
def nuevo():

    if request.method == "POST":

        titulo = request.form.get("titulo", "").strip()
        contenido = request.form.get("contenido", "").strip()
        categoria = request.form.get("categoria", "")

        if not titulo or not contenido:
            flash("El título y el contenido son obligatorios.", "danger")

        elif len(titulo) > 150:
            flash("El título no puede superar los 150 caracteres.", "danger")

        elif categoria not in CATEGORIAS:
            flash("Selecciona una categoría válida.", "danger")

        else:
            conexion = None

            try:
                conexion = get_db()
                cursor = conexion.cursor()

                consulta = """
                    INSERT INTO publicaciones
                    (usuario_id, titulo, contenido, categoria)
                    VALUES (%s, %s, %s, %s)
                """

                cursor.execute(
                    consulta,
                    (session["usuario_id"], titulo, contenido, categoria)
                )

                conexion.commit()
                cursor.close()

                flash("Publicación creada correctamente.", "success")
                return redirect(url_for("posts.feed"))

            except mysql.connector.Error:
                if conexion is not None:
                    conexion.rollback()

                flash("Error al guardar la publicación.", "danger")

            finally:
                if conexion is not None and conexion.is_connected():
                    conexion.close()

    return render_template("posts/nuevo.html", categorias=CATEGORIAS)



@bp.route("/<int:id>")
@login_required
def detalle(id):

    conexion = None
    cursor = None
    publicacion = None

    try:
        conexion = get_db()
        cursor = conexion.cursor(dictionary=True)

        consulta = """
            SELECT p.id, p.titulo, p.contenido,
                   p.categoria, p.fecha_creacion,
                   u.nombre_usuario AS autor
            FROM publicaciones p
            INNER JOIN usuarios u
                ON p.usuario_id = u.id
            WHERE p.id = %s
        """

        cursor.execute(consulta, (id,))
        publicacion = cursor.fetchone()

    except mysql.connector.Error:
        flash("Error al consultar la publicación.", "danger")
        return redirect(url_for("posts.feed"))

    finally:
        if cursor is not None:
            cursor.close()

        if conexion is not None and conexion.is_connected():
            conexion.close()

    if publicacion is None:
        flash("La publicación no existe.", "warning")
        return redirect(url_for("posts.feed"))

    from app.comentarios import obtener_comentarios

    comentarios = obtener_comentarios(id)

    return render_template(
        "posts/detalle.html",
        post=publicacion,
        comentarios=comentarios
    )