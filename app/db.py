# Conexión a la base de datos MariaDB/MySQL.
import mysql.connector
from flask import current_app


def get_db():
    """Devuelve una conexión NUEVA a la BD.
    Si falla lanza mysql.connector.Error: quien la llame debe capturarlo
    con try/except y cerrar la conexión en el bloque finally.
    """
    return mysql.connector.connect(
        host=current_app.config["DB_HOST"],
        user=current_app.config["DB_USER"],
        password=current_app.config["DB_PASSWORD"],
        database=current_app.config["DB_NAME"],
        charset="utf8mb4",
    )