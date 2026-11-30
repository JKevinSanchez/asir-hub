# Configuración de la aplicación.
# Los valores se leen de variables de entorno; si no existen, se usan los de desarrollo.
import os


class Config:
    # Clave para firmar las sesiones de Flask
    SECRET_KEY = os.environ.get("SECRET_KEY", "clave-de-desarrollo-cambiar")

    # Datos de conexión a MariaDB/MySQL
    DB_HOST = os.environ.get("DB_HOST", "localhost")
    DB_USER = os.environ.get("DB_USER", "root")
    DB_PASSWORD = os.environ.get("DB_PASSWORD", "")
    DB_NAME = os.environ.get("DB_NAME", "asir_hub")