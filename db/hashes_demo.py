from werkzeug.security import generate_password_hash
import mysql.connector, os

conn = mysql.connector.connect(
    host=os.getenv("DB_HOST", "localhost"),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", ""),
    database=os.getenv("DB_NAME", "asir_hub"),
)
cur = conn.cursor()
h = generate_password_hash("demo1234")
for email in ("ana@asirhub.test", "luis@asirhub.test", "marta@asirhub.test"):
    cur.execute("UPDATE usuarios SET password_hash = %s WHERE email = %s", (h, email))
conn.commit()
cur.close(); conn.close()
print("✔ Contraseñas demo asignadas")