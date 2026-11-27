from dominio.proyecto import Proyecto
from persistencia.conexion import abrir_conexion, obtener_motor


class ProyectoDAO:

    @staticmethod
    def insertar(proyecto: Proyecto) -> Proyecto:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        dep_id = proyecto.departamento.id if getattr(proyecto, "departamento", None) else getattr(proyecto, "departamento_id", None)

        sql = f"""
        INSERT INTO proyecto (nombre, departamento_id)
        VALUES ({marcador}, {marcador})
        """
        cursor.execute(sql, (proyecto.nombre, dep_id))
        proyecto.id = cursor.lastrowid
        conexion.commit()
        conexion.close()
        return proyecto

    @staticmethod
    def listar() -> list[Proyecto]:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        sql = "SELECT id, nombre, departamento_id FROM proyecto"
        cursor.execute(sql)
        proyectos = []
        for fila in cursor.fetchall():
            proy = Proyecto(id=fila[0], nombre=fila[1])
            proy.departamento_id = fila[2]
            proyectos.append(proy)
        conexion.close()
        return proyectos

    @staticmethod
    def modificar(proyecto: Proyecto):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        dep_id = proyecto.departamento.id if getattr(proyecto, "departamento", None) else getattr(proyecto, "departamento_id", None)

        sql = f"""
        UPDATE proyecto
        SET nombre = {marcador},
            departamento_id = {marcador}
        WHERE id = {marcador}
        """
        cursor.execute(sql, (proyecto.nombre, dep_id, proyecto.id))
        conexion.commit()
        conexion.close()

    @staticmethod
    def eliminar(id_proyecto: int):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"DELETE FROM proyecto WHERE id = {marcador}"
        cursor.execute(sql, (id_proyecto,))
        conexion.commit()
        conexion.close()

    # --- MÉTODOS PARA LA TABLA INTERMEDIA (N:M) ---

    @staticmethod
    def asignar_empleado(empleado_id: int, proyecto_id: int):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        if obtener_motor() == "sqlite":
            sql = "INSERT OR IGNORE INTO empleado_proyecto (empleado_id, proyecto_id) VALUES (?, ?)"
        else:
            sql = "INSERT IGNORE INTO empleado_proyecto (empleado_id, proyecto_id) VALUES (%s, %s)"
        cursor.execute(sql, (empleado_id, proyecto_id))
        conexion.commit()
        conexion.close()

    @staticmethod
    def quitar_empleado(empleado_id: int, proyecto_id: int):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"DELETE FROM empleado_proyecto WHERE empleado_id = {marcador} AND proyecto_id = {marcador}"
        cursor.execute(sql, (empleado_id, proyecto_id))
        conexion.commit()
        conexion.close()

    @staticmethod
    def listar_proyectos_por_empleado(empleado_id: int) -> list[Proyecto]:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"""
        SELECT p.id, p.nombre, p.departamento_id
        FROM proyecto p
        INNER JOIN empleado_proyecto ep ON p.id = ep.proyecto_id
        WHERE ep.empleado_id = {marcador}
        """
        cursor.execute(sql, (empleado_id,))
        proyectos = []
        for fila in cursor.fetchall():
            proy = Proyecto(id=fila[0], nombre=fila[1])
            proy.departamento_id = fila[2]
            proyectos.append(proy)
        conexion.close()
        return proyectos

    @staticmethod
    def listar_empleados_por_proyecto(proyecto_id: int) -> list[tuple]:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"""
        SELECT e.id, e.nombre, e.correo
        FROM empleado e
        INNER JOIN empleado_proyecto ep ON e.id = ep.empleado_id
        WHERE ep.proyecto_id = {marcador}
        """
        cursor.execute(sql, (proyecto_id,))
        filas = cursor.fetchall()
        conexion.close()
        return filas