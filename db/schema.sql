-- =====================================================
-- ASIR Hub - Esquema de base de datos (MariaDB / MySQL)
-- =====================================================

-- Creamos la base de datos con soporte completo de acentos y emojis
DROP DATABASE IF EXISTS asir_hub;
CREATE DATABASE asir_hub CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE asir_hub;

-- Tabla USUARIOS: la contraseña se almacena siempre hasheada
CREATE TABLE usuarios (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    nombre_usuario  VARCHAR(30)  NOT NULL UNIQUE,   -- No se repiten nombres
    email           VARCHAR(100) NOT NULL UNIQUE,   -- No se repiten emails
    password_hash   VARCHAR(255) NOT NULL,          -- Hash de werkzeug (es largo)
    fecha_registro  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- Tabla PUBLICACIONES: si se borra el usuario, se borran sus posts (CASCADE)
CREATE TABLE publicaciones (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    usuario_id      INT          NOT NULL,
    titulo          VARCHAR(150) NOT NULL,
    contenido       TEXT         NOT NULL,
    -- ENUM limita los valores posibles: sirve para el filtro por categoría
    categoria       ENUM('Redes', 'Bases de Datos', 'Linux', 'Web', 'Seguridad') NOT NULL,
    fecha_creacion  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_post_usuario FOREIGN KEY (usuario_id)
        REFERENCES usuarios(id) ON DELETE CASCADE,
    -- Índice para que el filtro WHERE categoria = ... sea rápido
    INDEX idx_categoria (categoria)
) ENGINE=InnoDB;

-- Tabla COMENTARIOS: si se borra el post o el usuario, se borra el comentario
CREATE TABLE comentarios (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    publicacion_id  INT      NOT NULL,
    usuario_id      INT      NOT NULL,
    contenido       TEXT     NOT NULL,
    fecha_creacion  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_com_publicacion FOREIGN KEY (publicacion_id)
        REFERENCES publicaciones(id) ON DELETE CASCADE,
    CONSTRAINT fk_com_usuario FOREIGN KEY (usuario_id)
        REFERENCES usuarios(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- =====================================================
-- DATOS SEMILLA PARA LA DEMO
-- =====================================================

-- 'HASH_PENDIENTE' es un marcador. Tras ejecutar este script, lanzad
-- `python db/hashes_demo.py` para asignar la contraseña real (demo1234).
INSERT INTO usuarios (nombre_usuario, email, password_hash) VALUES
('ana_redes',   'ana@asirhub.test',   'HASH_PENDIENTE'),
('luis_linux',  'luis@asirhub.test',  'HASH_PENDIENTE'),
('marta_bbdd',  'marta@asirhub.test', 'HASH_PENDIENTE');

INSERT INTO publicaciones (usuario_id, titulo, contenido, categoria) VALUES
(1, 'Diferencia entre un switch y un router',
 'Un switch trabaja en la capa 2 (enlace de datos) y reenvía tramas según la dirección MAC. Un router trabaja en la capa 3 (red) y encamina paquetes según la dirección IP entre redes distintas. En una LAN doméstica el router suele integrar también funciones de switch y punto de acceso.',
 'Redes'),
(2, 'Comandos básicos de permisos en Linux',
 'chmod cambia permisos, chown cambia propietario y grupo. Ejemplo: chmod 755 script.sh da lectura, escritura y ejecución al dueño, y lectura y ejecución a grupo y otros. Para ver los permisos actuales usad ls -l.',
 'Linux'),
(3, 'INNER JOIN vs LEFT JOIN con ejemplos',
 'INNER JOIN devuelve solo las filas que tienen coincidencia en ambas tablas. LEFT JOIN devuelve todas las filas de la tabla izquierda, y NULL en las columnas de la derecha cuando no hay coincidencia. Es muy útil para encontrar registros huérfanos.',
 'Bases de Datos'),
(1, 'Cómo evitar la inyección SQL en Flask',
 'Nunca concatenéis variables dentro de la consulta. Usad consultas parametrizadas: cursor.execute("SELECT * FROM usuarios WHERE email = %s", (email,)). El conector se encarga de escapar los valores correctamente.',
 'Seguridad'),
(2, 'Diferencia entre GET y POST en formularios',
 'GET envía los datos en la URL y se usa para consultas (por ejemplo, un filtro). POST envía los datos en el cuerpo de la petición y se usa para crear o modificar información, como un registro o un login.',
 'Web');

INSERT INTO comentarios (publicacion_id, usuario_id, contenido) VALUES
(1, 2, 'Muy clara la explicación. Añadiría que un switch capa 3 hace de ambos.'),
(1, 3, 'Gracias, esto cae seguro en el examen de redes.'),
(2, 3, '¿Y chmod con notación simbólica, tipo u+x?'),
(3, 1, 'El LEFT JOIN con WHERE ... IS NULL es un truco que no conocía.'),
(4, 3, 'Imprescindible. Esto lo vamos a aplicar en todas las consultas del proyecto.'),
(4, 2, 'Confirmo, el mysql-connector usa %s como marcador, no ? como SQLite.');