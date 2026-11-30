# ASIR Hub

Foro de dudas técnicas para estudiantes de ASIR: comandos, redes, bases de datos, Linux, web y apuntes.
Proyecto grupal de 3 personas para la asignatura **Implantación de Aplicaciones Web (IAW)**, 2º ASIR.

## Stack tecnológico
| Capa | Tecnología |
|---|---|
| Backend | Python 3 + Flask (con Blueprints) |
| Base de datos | MariaDB / MySQL con `mysql-connector-python` |
| Acceso a datos | SQL directo y parametrizado (**sin ORM**) |
| Frontend | Plantillas Jinja2 + Bootstrap 5 (CDN) |
| Seguridad | Hash de contraseñas con `werkzeug.security` y sesiones de Flask |

## Funcionalidades
1. **Portada pública** con enlaces a registro e inicio de sesión.
2. **Registro y login** validados contra la tabla `usuarios`.
3. **Perfil** (requiere login): datos del usuario y cambio de contraseña (`UPDATE`).
4. **Feed de publicaciones** (requiere login): título, autor, categoría, fecha y extracto.
   - Filtro por categoría con `SELECT ... WHERE`.
   - Crear nueva publicación.
   - Vista de detalle con el contenido completo.
5. **Comentarios** (requiere login): listado y formulario dentro del detalle de cada post.
6. **Manejo de excepciones**: `try...except` específicos y mensajes `flash`; la app no se cae.

## Puesta en marcha
```bash
git clone https://github.com/TU_USUARIO/asir_hub.git
cd asir_hub

python -m venv venv
source venv/bin/activate          # Windows PowerShell: venv\Scripts\Activate.ps1
pip install -r requirements.txt

mysql -u root -p < db/schema.sql  # Crea la BD con datos de prueba
python db/hashes_demo.py          # Asigna la contraseña a los usuarios demo
python run.py                     # http://127.0.0.1:5000
```

### Usuarios de demostración
| Email | Contraseña |
|---|---|
| ana@asirhub.test | demo1234 |
| luis@asirhub.test | demo1234 |
| marta@asirhub.test | demo1234 |

### Configuración
`config.py` lee estas variables de entorno (con valores por defecto de desarrollo):
`SECRET_KEY`, `DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`.

## Estructura del proyecto
```
asir_hub/
├── run.py                 # Arranque
├── config.py              # Configuración
├── requirements.txt
├── db/
│   ├── schema.sql         # Tablas + datos semilla
│   └── hashes_demo.py     # Contraseña de los usuarios demo
└── app/
    ├── __init__.py        # create_app() y blueprints
    ├── db.py              # get_db()
    ├── decoradores.py     # @login_required
    ├── auth.py            # Registro, login, logout, perfil
    ├── posts.py           # Feed, filtro, crear, detalle
    ├── comentarios.py     # Comentarios
    ├── principal.py       # Portada
    ├── errores.py         # Errores 404 / 500
    ├── static/css/
    └── templates/
        ├── base.html, _mensajes.html, index.html
        ├── auth/        (registro, login, perfil)
        ├── posts/       (feed, nuevo, detalle)
        ├── comentarios/ (_lista)
        └── errores/     (404, 500)
```

## Modelo de datos
- **usuarios** (`id`, `nombre_usuario` UNIQUE, `email` UNIQUE, `password_hash`, `fecha_registro`)
- **publicaciones** (`id`, `usuario_id` FK, `titulo`, `contenido`, `categoria` ENUM, `fecha_creacion`)
- **comentarios** (`id`, `publicacion_id` FK, `usuario_id` FK, `contenido`, `fecha_creacion`)

Un usuario tiene muchas publicaciones y comentarios; una publicación tiene muchos comentarios.
Todas las claves foráneas usan `ON DELETE CASCADE`.

## Rutas principales
| Ruta | Método | Descripción | Login |
|---|---|---|---|
| `/` | GET | Portada | No |
| `/auth/registro` | GET, POST | Registro | No |
| `/auth/login` | GET, POST | Inicio de sesión | No |
| `/auth/logout` | GET | Cerrar sesión | No |
| `/auth/perfil` | GET, POST | Perfil y cambio de contraseña | Sí |
| `/posts/` | GET | Feed (`?categoria=Redes` para filtrar) | Sí |
| `/posts/nuevo` | GET, POST | Crear publicación | Sí |
| `/posts/<id>` | GET | Detalle y comentarios | Sí |
| `/comentarios/nuevo` | POST | Añadir comentario | Sí |

## Reparto del equipo
| Miembro | Módulo | Archivos |
|---|---|---|
| 1 | BD y Auth | `config.py`, `run.py`, `db/`, `app/__init__.py`, `app/db.py`, `app/decoradores.py`, `app/auth.py`, plantillas `auth/` |
| 2 | Posts y Feed | `app/posts.py`, plantillas `posts/` |
| 3 | Comentarios y UI | `app/comentarios.py`, `app/principal.py`, `app/errores.py`, `base.html`, `_mensajes.html`, `index.html`, `comentarios/`, `errores/`, `static/css/` |

## Acuerdos entre módulos
- Cada módulo exporta un blueprint llamado `bp`.
- `from app.db import get_db` y `from app.decoradores import login_required`.
- La sesión guarda `session["usuario_id"]` y `session["nombre_usuario"]`.
- Plantillas: bloques `{% block titulo %}` y `{% block contenido %}`.
- `obtener_comentarios(post_id)` vive en `comentarios.py` y la llama `posts.detalle()`.
- **Solo consultas parametrizadas** (`%s`); nunca concatenar variables en el SQL.
- Mensajes `flash` con categorías Bootstrap: `success`, `danger`, `warning`, `info`.

### Patrón obligatorio para rutas con BD
```python
conexion = None
try:
    conexion = get_db()
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("SELECT ... WHERE x = %s", (valor,))
except mysql.connector.Error:
    flash("Error con la base de datos.", "danger")
finally:
    if conexion is not None and conexion.is_connected():
        conexion.close()
```

## Flujo de trabajo en Git
- `main`: código estable.
- Una rama por tarea: `feature/auth`, `feature/posts`, `feature/ui`.
- Commits pequeños con mensaje descriptivo en español.
- Se une a `main` mediante **Pull Request** revisado por otro miembro.
- Rutina diaria: `git checkout main && git pull`, luego `git checkout feature/x && git merge main`.

## Checklist de pruebas
- [ ] Registro: campos vacíos, contraseñas distintas, duplicados
- [ ] Login correcto/incorrecto y logout
- [ ] Rutas protegidas redirigen al login sin sesión
- [ ] Cambio de contraseña: actual incorrecta, nuevas distintas, éxito
- [ ] Feed, filtro por categoría, crear post, detalle
- [ ] Comentarios vinculados al post y al usuario
- [ ] Con la BD parada, la app muestra un flash y no se cae
- [ ] URL inexistente muestra la página 404

## Autores
Jacques Kevin Sanchez Guerra · Natasha Yasmin Morales Sanchez· Renzo Steven Sancehz Ojeda