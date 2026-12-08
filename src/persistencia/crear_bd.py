# persistencia/crear_bd.py
from persistencia.conexion import abrir_conexion, obtener_motor


def _columna_existe(cursor, motor: str, tabla: str, columna: str) -> bool:
    if motor == "sqlite":
        cursor.execute(f"PRAGMA table_info({tabla});")
        return any(fila[1] == columna for fila in cursor.fetchall())
    else:
        cursor.execute(
            """
            SELECT 1 FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = %s
              AND COLUMN_NAME = %s
            """,
            (tabla, columna),
        )
        return cursor.fetchone() is not None


def _asegurar_columnas(cursor, motor: str):
    if motor == "sqlite":
        alteraciones = [
            ("proyecto", "estado", "TEXT NOT NULL DEFAULT 'ABIERTO'"),
            ("proyecto", "fecha_cierre", "TEXT"),
            ("proyecto", "cerrado_por", "INTEGER"),
            ("registro_tiempo", "estado", "TEXT NOT NULL DEFAULT 'PENDIENTE'"),
            ("registro_tiempo", "motivo_rechazo", "TEXT"),
        ]
    else:
        alteraciones = [
            ("proyecto", "estado", "VARCHAR(20) NOT NULL DEFAULT 'ABIERTO'"),
            ("proyecto", "fecha_cierre", "DATETIME NULL"),
            ("proyecto", "cerrado_por", "INT NULL"),
            ("registro_tiempo", "estado", "VARCHAR(20) NOT NULL DEFAULT 'PENDIENTE'"),
            ("registro_tiempo", "motivo_rechazo", "TEXT NULL"),
        ]

    for tabla, columna, definicion in alteraciones:
        if not _columna_existe(cursor, motor, tabla, columna):
            cursor.execute(f"ALTER TABLE {tabla} ADD COLUMN {columna} {definicion};")


def crear_tablas():
    conexion = abrir_conexion()
    cursor = conexion.cursor()
    motor = obtener_motor()

    if motor == "sqlite":
        sql_departamento = '''
        CREATE TABLE IF NOT EXISTS departamento (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL
        );
        '''
        sql_empleado = '''
        CREATE TABLE IF NOT EXISTS empleado (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run TEXT NOT NULL UNIQUE,
            nombre TEXT NOT NULL,
            correo TEXT NOT NULL UNIQUE,
            telefono TEXT NOT NULL,
            direccion TEXT NOT NULL,
            fecha_inicio_contrato TEXT NOT NULL,
            salario REAL NOT NULL,
            departamento_id INTEGER,
            FOREIGN KEY (departamento_id) REFERENCES departamento(id) ON DELETE SET NULL
        );
        '''
        sql_usuario = '''
        CREATE TABLE IF NOT EXISTS usuario (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_usuario TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            rol TEXT NOT NULL DEFAULT 'empleado',
            empleado_id INTEGER NOT NULL UNIQUE,
            debe_cambiar_clave INTEGER NOT NULL DEFAULT 1,
            FOREIGN KEY (empleado_id) REFERENCES empleado(id) ON DELETE CASCADE
        );
        '''
        sql_proyecto = '''
        CREATE TABLE IF NOT EXISTS proyecto (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            departamento_id INTEGER,
            estado TEXT NOT NULL DEFAULT 'ABIERTO',
            fecha_cierre TEXT,
            cerrado_por INTEGER,
            FOREIGN KEY (departamento_id) REFERENCES departamento(id) ON DELETE SET NULL,
            FOREIGN KEY (cerrado_por) REFERENCES usuario(id) ON DELETE SET NULL
        );
        '''
        sql_empleado_proyecto = '''
        CREATE TABLE IF NOT EXISTS empleado_proyecto (
            empleado_id INTEGER NOT NULL,
            proyecto_id INTEGER NOT NULL,
            PRIMARY KEY (empleado_id, proyecto_id),
            FOREIGN KEY (empleado_id) REFERENCES empleado(id) ON DELETE CASCADE,
            FOREIGN KEY (proyecto_id) REFERENCES proyecto(id) ON DELETE CASCADE
        );
        '''
        sql_registro_tiempo = '''
        CREATE TABLE IF NOT EXISTS registro_tiempo (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            empleado_id INTEGER NOT NULL,
            proyecto_id INTEGER,
            fecha TEXT NOT NULL,
            horario_cursado TEXT NOT NULL,
            horas_trabajadas REAL NOT NULL,
            descripcion TEXT NOT NULL,
            estado TEXT NOT NULL DEFAULT 'PENDIENTE',
            motivo_rechazo TEXT,
            FOREIGN KEY (empleado_id) REFERENCES empleado(id) ON DELETE CASCADE,
            FOREIGN KEY (proyecto_id) REFERENCES proyecto(id) ON DELETE SET NULL
        );
        '''
    else:
        sql_departamento = '''
        CREATE TABLE IF NOT EXISTS departamento (
            id INT PRIMARY KEY AUTO_INCREMENT,
            nombre VARCHAR(100) NOT NULL
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        '''
        sql_empleado = '''
        CREATE TABLE IF NOT EXISTS empleado (
            id INT PRIMARY KEY AUTO_INCREMENT,
            run VARCHAR(12) NOT NULL UNIQUE,
            nombre VARCHAR(100) NOT NULL,
            correo VARCHAR(150) NOT NULL UNIQUE,
            telefono VARCHAR(20) NOT NULL,
            fecha_inicio_contrato DATE NOT NULL,
            salario DECIMAL(10, 2) NOT NULL,
            direccion VARCHAR(150) NOT NULL,
            departamento_id INT NULL,
            FOREIGN KEY (departamento_id) REFERENCES departamento(id) ON DELETE SET NULL
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        '''
        sql_usuario = '''
        CREATE TABLE IF NOT EXISTS usuario (
            id INT PRIMARY KEY AUTO_INCREMENT,
            nombre_usuario VARCHAR(40) NOT NULL UNIQUE,
            password_hash VARCHAR(255) NOT NULL,
            rol VARCHAR(20) NOT NULL DEFAULT 'empleado',
            empleado_id INT NOT NULL UNIQUE,
            debe_cambiar_clave TINYINT(1) NOT NULL DEFAULT 1,
            FOREIGN KEY (empleado_id) REFERENCES empleado(id) ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        '''
        sql_proyecto = '''
        CREATE TABLE IF NOT EXISTS proyecto (
            id INT PRIMARY KEY AUTO_INCREMENT,
            nombre VARCHAR(100) NOT NULL,
            departamento_id INT NULL,
            estado VARCHAR(20) NOT NULL DEFAULT 'ABIERTO',
            fecha_cierre DATETIME NULL,
            cerrado_por INT NULL,
            FOREIGN KEY (departamento_id) REFERENCES departamento(id) ON DELETE SET NULL,
            FOREIGN KEY (cerrado_por) REFERENCES usuario(id) ON DELETE SET NULL
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        '''
        sql_empleado_proyecto = '''
        CREATE TABLE IF NOT EXISTS empleado_proyecto (
            empleado_id INT NOT NULL,
            proyecto_id INT NOT NULL,
            PRIMARY KEY (empleado_id, proyecto_id),
            FOREIGN KEY (empleado_id) REFERENCES empleado(id) ON DELETE CASCADE,
            FOREIGN KEY (proyecto_id) REFERENCES proyecto(id) ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        '''
        sql_registro_tiempo = '''
        CREATE TABLE IF NOT EXISTS registro_tiempo (
            id INT PRIMARY KEY AUTO_INCREMENT,
            empleado_id INT NOT NULL,
            proyecto_id INT NULL,
            fecha DATE NOT NULL,
            horario_cursado VARCHAR(50) NOT NULL,
            horas_trabajadas DECIMAL(5, 2) NOT NULL,
            descripcion TEXT NOT NULL,
            estado VARCHAR(20) NOT NULL DEFAULT 'PENDIENTE',
            motivo_rechazo TEXT NULL,
            FOREIGN KEY (empleado_id) REFERENCES empleado(id) ON DELETE CASCADE,
            FOREIGN KEY (proyecto_id) REFERENCES proyecto(id) ON DELETE SET NULL
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        '''

    cursor.execute(sql_departamento)
    cursor.execute(sql_empleado)
    cursor.execute(sql_proyecto)
    cursor.execute(sql_empleado_proyecto)
    cursor.execute(sql_usuario)
    cursor.execute(sql_registro_tiempo)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS indicador (
        codigo VARCHAR(10) NOT NULL,
        fecha CHAR(10) NOT NULL,
        valor DOUBLE NOT NULL,
        PRIMARY KEY (codigo, fecha)
    );
    """)

    _asegurar_columnas(cursor, motor)

    conexion.commit()
    conexion.close()


if __name__ == "__main__":
    crear_tablas()
    print("Base de datos preparada correctamente.")