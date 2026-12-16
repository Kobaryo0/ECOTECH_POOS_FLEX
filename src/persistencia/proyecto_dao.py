from datetime import datetime
from dominio.proyecto import Proyecto
from persistencia.conexion import abrir_conexion, obtener_motor


class ProyectoDAO:

    @staticmethod
    def _verificar_abierto(cursor, marcador: str, proyecto_id: int):
        cursor.execute(f"SELECT estado FROM proyecto WHERE id = {marcador}", (proyecto_id,))
        fila = cursor.fetchone()
        if fila is None:
            raise ValueError(f"No existe ningún proyecto con ID {proyecto_id}.")
        if (fila[0] or "ABIERTO").upper() == "CERRADO":
            raise PermissionError("Operación bloqueada: el proyecto está CERRADO y no admite modificaciones.")

    @staticmethod
    def insertar(proyecto: Proyecto) -> Proyecto:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        dep_id = proyecto.departamento.id if getattr(proyecto, "departamento", None) else getattr(proyecto, "departamento_id", None)

        sql = f"""
        INSERT INTO proyecto (nombre, departamento_id, estado)
        VALUES ({marcador}, {marcador}, 'ABIERTO')
        """
        cursor.execute(sql, (proyecto.nombre, dep_id))
        proyecto.id = cursor.lastrowid
        conexion.commit()
        conexion.close()
        return proyecto

    @staticmethod
    def buscar_por_id(proyecto_id: int) -> Proyecto | None:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        sql = f"""
        SELECT id, nombre, departamento_id, estado, fecha_cierre, cerrado_por
        FROM proyecto
        WHERE id = {marcador}
        """
        cursor.execute(sql, (proyecto_id,))
        fila = cursor.fetchone()
        conexion.close()

        if fila is None:
            return None

        return Proyecto(
            id=fila[0],
            nombre=fila[1],
            departamento_id=fila[2],
            estado=fila[3] or "ABIERTO",
            fecha_cierre=str(fila[4]) if fila[4] is not None else None,
            cerrado_por=fila[5]
        )

    @staticmethod
    def listar() -> list[Proyecto]:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        sql = "SELECT id, nombre, departamento_id, estado, fecha_cierre, cerrado_por FROM proyecto ORDER BY id ASC"
        cursor.execute(sql)
        proyectos = []
        for fila in cursor.fetchall():
            proy = Proyecto(
                id=fila[0],
                nombre=fila[1],
                departamento_id=fila[2],
                estado=fila[3] or "ABIERTO",
                fecha_cierre=str(fila[4]) if fila[4] is not None else None,
                cerrado_por=fila[5]
            )
            proyectos.append(proy)
        conexion.close()
        return proyectos

    @staticmethod
    def modificar(proyecto: Proyecto):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        dep_id = proyecto.departamento.id if getattr(proyecto, "departamento", None) else getattr(proyecto, "departamento_id", None)

        try:
            ProyectoDAO._verificar_abierto(cursor, marcador, proyecto.id)

            sql = f"""
            UPDATE proyecto
            SET nombre = {marcador},
                departamento_id = {marcador}
            WHERE id = {marcador}
            """
            cursor.execute(sql, (proyecto.nombre, dep_id, proyecto.id))
            conexion.commit()
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    @staticmethod
    def eliminar(id_proyecto: int):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        try:
            ProyectoDAO._verificar_abierto(cursor, marcador, id_proyecto)

            cursor.execute(
                f"SELECT COUNT(*) FROM registro_tiempo WHERE proyecto_id = {marcador}",
                (id_proyecto,)
            )
            total_registros = int(cursor.fetchone()[0])
            if total_registros > 0:
                raise ValueError(
                    f"No se puede eliminar: el proyecto tiene {total_registros} registro(s) de tiempo asociado(s). "
                    "Revisa las horas pendientes y usa la opción de Cerrar proyecto."
                )

            sql = f"DELETE FROM proyecto WHERE id = {marcador}"
            cursor.execute(sql, (id_proyecto,))
            conexion.commit()
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    @staticmethod
    def cerrar_proyecto(proyecto_id: int, admin_usuario_id: int) -> dict:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        try:
            cursor.execute(
                f"SELECT nombre, estado FROM proyecto WHERE id = {marcador}",
                (proyecto_id,)
            )
            fila = cursor.fetchone()
            if fila is None:
                raise ValueError(f"No existe ningún proyecto con ID {proyecto_id}.")

            nombre_proyecto, estado_actual = fila[0], (fila[1] or "ABIERTO").upper()
            if estado_actual == "CERRADO":
                raise ValueError(f"El proyecto '{nombre_proyecto}' ya se encuentra CERRADO.")

            # Regla: El cierre exige cero registros pendientes
            cursor.execute(
                f"SELECT COUNT(*) FROM registro_tiempo WHERE proyecto_id = {marcador} AND estado = 'PENDIENTE'",
                (proyecto_id,)
            )
            pendientes = int(cursor.fetchone()[0])
            if pendientes > 0:
                raise ValueError(
                    f"No se puede cerrar el proyecto: aún existen {pendientes} registro(s) de tiempo en estado PENDIENTE."
                )

            # Resumen: suma horas aprobadas por empleado y total general
            sql_resumen = f"""
            SELECT e.id, e.nombre, COALESCE(SUM(r.horas_trabajadas), 0)
            FROM registro_tiempo r
            INNER JOIN empleado e ON r.empleado_id = e.id
            WHERE r.proyecto_id = {marcador} AND r.estado = 'APROBADO'
            GROUP BY e.id, e.nombre
            ORDER BY e.nombre ASC
            """
            cursor.execute(sql_resumen, (proyecto_id,))
            filas_resumen = cursor.fetchall()

            detalle = []
            total_horas = 0.0
            for f in filas_resumen:
                horas = float(f[2])
                total_horas += horas
                detalle.append({
                    "empleado_id": f[0],
                    "empleado_nombre": f[1],
                    "horas_aprobadas": horas
                })

            fecha_cierre = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            sql_cierre = f"""
            UPDATE proyecto
            SET estado = 'CERRADO',
                fecha_cierre = {marcador},
                cerrado_por = {marcador}
            WHERE id = {marcador}
            """
            cursor.execute(sql_cierre, (fecha_cierre, admin_usuario_id, proyecto_id))
            conexion.commit()

            return {
                "proyecto_id": proyecto_id,
                "proyecto_nombre": nombre_proyecto,
                "fecha_cierre": fecha_cierre,
                "detalle": detalle,
                "total_horas": total_horas
            }
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    #MÉTODOS PARA LA TABLA INTERMEDIA 

    @staticmethod
    def asignar_empleado(empleado_id: int, proyecto_id: int):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        try:
            ProyectoDAO._verificar_abierto(cursor, marcador, proyecto_id)

            if obtener_motor() == "sqlite":
                sql = "INSERT OR IGNORE INTO empleado_proyecto (empleado_id, proyecto_id) VALUES (?, ?)"
            else:
                sql = "INSERT IGNORE INTO empleado_proyecto (empleado_id, proyecto_id) VALUES (%s, %s)"
            cursor.execute(sql, (empleado_id, proyecto_id))
            conexion.commit()
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    @staticmethod
    def quitar_empleado(empleado_id: int, proyecto_id: int):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        try:
            ProyectoDAO._verificar_abierto(cursor, marcador, proyecto_id)

            sql = f"DELETE FROM empleado_proyecto WHERE empleado_id = {marcador} AND proyecto_id = {marcador}"
            cursor.execute(sql, (empleado_id, proyecto_id))
            conexion.commit()
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    @staticmethod
    def listar_proyectos_por_empleado(empleado_id: int) -> list[Proyecto]:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"""
        SELECT p.id, p.nombre, p.departamento_id, p.estado, p.fecha_cierre, p.cerrado_por
        FROM proyecto p
        INNER JOIN empleado_proyecto ep ON p.id = ep.proyecto_id
        WHERE ep.empleado_id = {marcador}
        ORDER BY p.id ASC
        """
        cursor.execute(sql, (empleado_id,))
        proyectos = []
        for fila in cursor.fetchall():
            proy = Proyecto(
                id=fila[0],
                nombre=fila[1],
                departamento_id=fila[2],
                estado=fila[3] or "ABIERTO",
                fecha_cierre=str(fila[4]) if fila[4] is not None else None,
                cerrado_por=fila[5]
            )
            proyectos.append(proy)
        conexion.close()
        return proyectos

    @staticmethod
    def listar_empleados_por_proyecto(proyecto_id: int) -> list[dict]:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        sql = f"""
        SELECT e.id, e.nombre
        FROM empleado e
        INNER JOIN empleado_proyecto ep ON e.id = ep.empleado_id
        WHERE ep.proyecto_id = {marcador}
        ORDER BY e.nombre ASC
        """
        cursor.execute(sql, (proyecto_id,))
        filas = cursor.fetchall()
        conexion.close()

        return [{"id": f[0], "nombre": f[1]} for f in filas]