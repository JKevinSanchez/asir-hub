# Autenticación: registro, login, logout y perfil.
import mysql.connector
from flask import (Blueprint, render_template, request, redirect, url_for, flash, session)
from werkzeug.security import generate_password_hash, check_password_hash

from app.db import get_db
from app.decoradores import login_required

bp = Blueprint("auth", __name__)

@bp.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        # Recogemos los datos del formulario (strip quita espacios sobrantes)
        nombre = request.form.get("nombre_usuario", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        password2 = request.form.get("password2", "")

        # --- Validaciones antes de tocar la BD ---
        if not nombre or not email or not password:
            flash("Todos los campos son obligatorios.", "danger")
            return render_template("auth/registro.html")
        if password != password2:
            flash("Las contraseñas no coinciden.", "danger")
            return render_template("auth/registro.html")
        if len(password) < 6:
            flash("La contraseña debe tener al menos 6 caracteres.", "danger")
            return render_template("auth/registro.html")

        conexion = None
        try:
            conexion = get_db()
            cursor = conexion.cursor()
            # Consulta parametrizada: la contraseña se guarda SIEMPRE hasheada
            cursor.execute(
                "INSERT INTO usuarios (nombre_usuario, email, password_hash) "
                "VALUES (%s, %s, %s)",
                (nombre, email, generate_password_hash(password)),
            )
            conexion.commit()
            flash("Registro correcto. Ya puedes iniciar sesión.", "success")
            return redirect(url_for("auth.login"))
        except mysql.connector.IntegrityError:
            # Salta por las restricciones UNIQUE de nombre_usuario y email
            flash("El nombre de usuario o el email ya están registrados.", "danger")
        except mysql.connector.Error:
            flash("Error con la base de datos. Inténtalo más tarde.", "danger")
        finally:
            # Cerramos la conexión pase lo que pase
            if conexion is not None and conexion.is_connected():
                conexion.close()

    return render_template("auth/registro.html")

@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Introduce email y contraseña.", "danger")
            return render_template("auth/login.html")

        conexion = None
        try:
            conexion = get_db()
            cursor = conexion.cursor(dictionary=True)
            # Buscamos al usuario por email (consulta parametrizada)
            cursor.execute(
                "SELECT id, nombre_usuario, password_hash FROM usuarios WHERE email = %s",
                (email,),
            )
            usuario = cursor.fetchone()

            # Comparamos la contraseña escrita con el hash guardado
            if usuario and check_password_hash(usuario["password_hash"], password):
                session.clear()
                session["usuario_id"] = usuario["id"]
                session["nombre_usuario"] = usuario["nombre_usuario"]
                flash(f"Bienvenido, {usuario['nombre_usuario']}.", "success")
                return redirect(url_for("posts.feed"))

            # Mismo mensaje si falla el email o la contraseña (no damos pistas)
            flash("Email o contraseña incorrectos.", "danger")
        except mysql.connector.Error:
            flash("Error con la base de datos. Inténtalo más tarde.", "danger")
        finally:
            if conexion is not None and conexion.is_connected():
                conexion.close()

    return render_template("auth/login.html")

@bp.route("/logout")
def logout():
    # Vaciamos la sesión y volvemos al login
    session.clear()
    flash("Has cerrado sesión.", "info")
    return redirect(url_for("auth.login"))

@bp.route("/perfil", methods=["GET", "POST"])
@login_required
def perfil():
    usuario_id = session["usuario_id"]
    usuario = None
    conexion = None

    try:
        conexion = get_db()
        cursor = conexion.cursor(dictionary=True)

        if request.method == "POST":
            actual = request.form.get("password_actual", "")
            nueva = request.form.get("password_nueva", "")
            nueva2 = request.form.get("password_nueva2", "")

            # --- Validaciones del formulario ---
            if not actual or not nueva or not nueva2:
                flash("Rellena todos los campos.", "danger")
            elif nueva != nueva2:
                flash("Las contraseñas nuevas no coinciden.", "danger")
            elif len(nueva) < 6:
                flash("La nueva contraseña debe tener al menos 6 caracteres.", "danger")
            else:
                # Obtenemos el hash actual para verificar la contraseña antigua
                cursor.execute(
                    "SELECT password_hash FROM usuarios WHERE id = %s", (usuario_id,)
                )
                fila = cursor.fetchone()

                if fila is None or not check_password_hash(fila["password_hash"], actual):
                    flash("La contraseña actual no es correcta.", "danger")
                else:
                    # UPDATE con la nueva contraseña hasheada
                    cursor.execute(
                        "UPDATE usuarios SET password_hash = %s WHERE id = %s",
                        (generate_password_hash(nueva), usuario_id),
                    )
                    conexion.commit()
                    flash("Contraseña actualizada correctamente.", "success")

        # Cargamos los datos del usuario para mostrarlos en el perfil
        cursor.execute(
            "SELECT nombre_usuario, email, fecha_registro FROM usuarios WHERE id = %s",
            (usuario_id,),
        )
        usuario = cursor.fetchone()
    except mysql.connector.Error:
        flash("Error con la base de datos. Inténtalo más tarde.", "danger")
    finally:
        if conexion is not None and conexion.is_connected():
            conexion.close()

    return render_template("auth/perfil.html", usuario=usuario)