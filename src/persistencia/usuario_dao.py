from dominio.usuario import Usuario
from persistencia.conexion import abrir_conexion, obtener_motor


class UsuarioDAO:
    @staticmethod
    def insertar(usuario: Usuario) -> Usuario:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        sql = f"""
        INSERT INTO usuario (nombre_usuario, password_hash, empleado_id, debe_cambiar_clave, rol)
        VALUES ({marcador}, {marcador}, {marcador}, {marcador}, {marcador})
        """
        cursor.execute(sql, (
            usuario.nombre_usuario,
            usuario.password_hash,
            usuario.empleado_id,
            int(usuario.debe_cambiar_clave),
            usuario.rol
        ))
        usuario.id = cursor.lastrowid
        conexion.commit()
        conexion.close()
        return usuario

    @staticmethod
    def buscar_por_nombre(nombre_usuario: str) -> Usuario | None:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        sql = f"""
        SELECT id, nombre_usuario, password_hash, empleado_id, debe_cambiar_clave, rol
        FROM usuario
        WHERE nombre_usuario = {marcador}
        LIMIT 1
        """
        cursor.execute(sql, (nombre_usuario,))
        fila = cursor.fetchone()
        conexion.close()

        if fila is None:
            return None

        return Usuario(
            id=fila[0],
            nombre_usuario=fila[1],
            password_hash=fila[2],
            empleado_id=fila[3],
            debe_cambiar_clave=bool(fila[4]),
            rol=fila[5]
        )

    @staticmethod
    def buscar_por_empleado_id(empleado_id: int) -> Usuario | None:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        sql = f"""
        SELECT id, nombre_usuario, password_hash, empleado_id, debe_cambiar_clave, rol
        FROM usuario
        WHERE empleado_id = {marcador}
        LIMIT 1
        """
        cursor.execute(sql, (empleado_id,))
        fila = cursor.fetchone()
        conexion.close()

        if fila is None:
            return None

        return Usuario(
            id=fila[0],
            nombre_usuario=fila[1],
            password_hash=fila[2],
            empleado_id=fila[3],
            debe_cambiar_clave=bool(fila[4]),
            rol=fila[5]
        )

    @staticmethod
    def actualizar_clave(usuario_id: int, nuevo_hash: str) -> None:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        sql = f"""
        UPDATE usuario
        SET password_hash = {marcador},
            debe_cambiar_clave = 0
        WHERE id = {marcador}
        """
        cursor.execute(sql, (nuevo_hash, usuario_id))
        conexion.commit()
        conexion.close()