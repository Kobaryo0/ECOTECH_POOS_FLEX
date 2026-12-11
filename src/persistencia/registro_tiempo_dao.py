from dominio.registro_tiempo import RegistroTiempo
from persistencia.conexion import abrir_conexion, obtener_motor


class RegistroTiempoDAO:

    @staticmethod
    def _verificar_proyecto_abierto(cursor, marcador: str, proyecto_id: int | None):
        if proyecto_id is None:
            raise ValueError("Todo registro de tiempo debe estar asociado a un proyecto abierto.")
        cursor.execute(f"SELECT estado FROM proyecto WHERE id = {marcador}", (proyecto_id,))
        fila = cursor.fetchone()
        if fila is None:
            raise ValueError(f"El proyecto con ID {proyecto_id} no existe.")
        if (fila[0] or "ABIERTO").upper() == "CERRADO":
            raise PermissionError("Operación bloqueada: el proyecto está CERRADO y no admite nuevos registros ni cambios.")

    @staticmethod
    def insertar(registro: RegistroTiempo) -> RegistroTiempo:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        try:
            RegistroTiempoDAO._verificar_proyecto_abierto(cursor, marcador, registro.proyecto_id)

            sql = f"""
            INSERT INTO registro_tiempo (
                empleado_id, proyecto_id, fecha, horario_cursado,
                horas_trabajadas, descripcion, estado, motivo_rechazo
            )
            VALUES ({marcador}, {marcador}, {marcador}, {marcador}, {marcador}, {marcador}, {marcador}, {marcador})
            """
            cursor.execute(sql, (
                registro.empleado_id,
                registro.proyecto_id,
                registro.fecha.isoformat(),
                registro.horario_cursado,
                registro.horas_trabajadas,
                registro.descripcion,
                registro.estado,
                registro.motivo_rechazo
            ))
            registro.id = cursor.lastrowid
            conexion.commit()
            return registro
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    @staticmethod
    def buscar_por_id(registro_id: int) -> RegistroTiempo | None:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        sql = f"""
        SELECT id, empleado_id, proyecto_id, fecha, horario_cursado,
               horas_trabajadas, descripcion, estado, motivo_rechazo
        FROM registro_tiempo
        WHERE id = {marcador}
        """
        cursor.execute(sql, (registro_id,))
        f = cursor.fetchone()
        conexion.close()

        if f is None:
            return None

        return RegistroTiempo(
            id=f[0],
            empleado_id=f[1],
            proyecto_id=f[2],
            fecha=str(f[3]),
            horario_cursado=f[4],
            horas_trabajadas=float(f[5]),
            descripcion=f[6],
            estado=f[7] or "PENDIENTE",
            motivo_rechazo=f[8]
        )

    @staticmethod
    def listar_por_empleado(empleado_id: int) -> list[dict]:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        sql = f"""
        SELECT r.id, r.empleado_id, r.proyecto_id, p.nombre, p.estado,
               r.fecha, r.horario_cursado, r.horas_trabajadas, r.descripcion,
               r.estado, r.motivo_rechazo
        FROM registro_tiempo r
        LEFT JOIN proyecto p ON r.proyecto_id = p.id
        WHERE r.empleado_id = {marcador}
        ORDER BY r.fecha DESC, r.id DESC
        """
        cursor.execute(sql, (empleado_id,))
        filas = cursor.fetchall()
        conexion.close()

        resultados = []
        for f in filas:
            resultados.append({
                "id": f[0],
                "empleado_id": f[1],
                "proyecto_id": f[2],
                "proyecto_nombre": f[3] if f[3] is not None else "No está asignado a ningún proyecto",
                "proyecto_estado": (f[4] or "ABIERTO") if f[2] is not None else "SIN_PROYECTO",
                "fecha": str(f[5]),
                "horario_cursado": f[6],
                "horas_trabajadas": float(f[7]),
                "descripcion": f[8],
                "estado": f[9] or "PENDIENTE",
                "motivo_rechazo": f[10]
            })
        return resultados

    @staticmethod
    def listar_pendientes() -> list[dict]:
        conexion = abrir_conexion()
        cursor = conexion.cursor()

        sql = """
        SELECT r.id, r.empleado_id, e.nombre, r.proyecto_id, p.nombre, p.estado,
               r.fecha, r.horario_cursado, r.horas_trabajadas, r.descripcion
        FROM registro_tiempo r
        INNER JOIN empleado e ON r.empleado_id = e.id
        LEFT JOIN proyecto p ON r.proyecto_id = p.id
        WHERE r.estado = 'PENDIENTE'
        ORDER BY r.fecha ASC, r.id ASC
        """
        cursor.execute(sql)
        filas = cursor.fetchall()
        conexion.close()

        resultados = []
        for f in filas:
            resultados.append({
                "id": f[0],
                "empleado_id": f[1],
                "empleado_nombre": f[2],
                "proyecto_id": f[3],
                "proyecto_nombre": f[4] if f[4] is not None else "Sin proyecto",
                "proyecto_estado": (f[5] or "ABIERTO") if f[3] is not None else "SIN_PROYECTO",
                "fecha": str(f[6]),
                "horario_cursado": f[7],
                "horas_trabajadas": float(f[8]),
                "descripcion": f[9]
            })
        return resultados

    @staticmethod
    def aprobar(registro_id: int):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        try:
            cursor.execute(
                f"SELECT estado, proyecto_id FROM registro_tiempo WHERE id = {marcador}",
                (registro_id,)
            )
            fila = cursor.fetchone()
            if fila is None:
                raise ValueError(f"No existe el registro de tiempo ID {registro_id}.")

            estado_actual, proyecto_id = fila[0], fila[1]
            RegistroTiempoDAO._verificar_proyecto_abierto(cursor, marcador, proyecto_id)

            if (estado_actual or "PENDIENTE").upper() != "PENDIENTE":
                raise ValueError("Solo se pueden aprobar registros que estén en estado PENDIENTE.")

            cursor.execute(
                f"UPDATE registro_tiempo SET estado = 'APROBADO', motivo_rechazo = NULL WHERE id = {marcador}",
                (registro_id,)
            )
            conexion.commit()
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    @staticmethod
    def rechazar(registro_id: int, motivo: str):
        motivo_limpio = RegistroTiempo.validar_texto(motivo, "motivo de rechazo")
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        try:
            cursor.execute(
                f"SELECT estado, proyecto_id FROM registro_tiempo WHERE id = {marcador}",
                (registro_id,)
            )
            fila = cursor.fetchone()
            if fila is None:
                raise ValueError(f"No existe el registro de tiempo ID {registro_id}.")

            estado_actual, proyecto_id = fila[0], fila[1]
            RegistroTiempoDAO._verificar_proyecto_abierto(cursor, marcador, proyecto_id)

            if (estado_actual or "PENDIENTE").upper() != "PENDIENTE":
                raise ValueError("Solo se pueden rechazar registros que estén en estado PENDIENTE.")

            cursor.execute(
                f"UPDATE registro_tiempo SET estado = 'RECHAZADO', motivo_rechazo = {marcador} WHERE id = {marcador}",
                (motivo_limpio, registro_id)
            )
            conexion.commit()
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    @staticmethod
    def eliminar(registro_id: int):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        try:
            cursor.execute(
                f"SELECT estado, proyecto_id FROM registro_tiempo WHERE id = {marcador}",
                (registro_id,)
            )
            fila = cursor.fetchone()
            if fila is None:
                raise ValueError(f"No existe el registro de tiempo ID {registro_id}.")

            estado_actual, proyecto_id = fila[0], fila[1]
            if proyecto_id is not None:
                RegistroTiempoDAO._verificar_proyecto_abierto(cursor, marcador, proyecto_id)

            if (estado_actual or "PENDIENTE").upper() != "PENDIENTE":
                raise ValueError("Solo se pueden eliminar registros que estén en estado PENDIENTE.")

            cursor.execute(
                f"DELETE FROM registro_tiempo WHERE id = {marcador}",
                (registro_id,)
            )
            conexion.commit()
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    @staticmethod
    def reenviar_corregido(registro: RegistroTiempo):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        try:
            cursor.execute(
                f"SELECT estado, proyecto_id FROM registro_tiempo WHERE id = {marcador}",
                (registro.id,)
            )
            fila = cursor.fetchone()
            if fila is None:
                raise ValueError(f"No existe el registro de tiempo ID {registro.id}.")

            estado_bd, proyecto_anterior_id = (fila[0] or "PENDIENTE").upper(), fila[1]

            if estado_bd == "APROBADO":
                raise PermissionError("Un registro APROBADO no puede ser editado.")
            if estado_bd != "RECHAZADO":
                raise ValueError("Solo los registros RECHAZADOS pueden corregirse y reenviarse.")

            # Verificar que ni el proyecto anterior ni el nuevo estén cerrados
            RegistroTiempoDAO._verificar_proyecto_abierto(cursor, marcador, proyecto_anterior_id)
            RegistroTiempoDAO._verificar_proyecto_abierto(cursor, marcador, registro.proyecto_id)

            sql = f"""
            UPDATE registro_tiempo
            SET proyecto_id = {marcador},
                fecha = {marcador},
                horario_cursado = {marcador},
                horas_trabajadas = {marcador},
                descripcion = {marcador},
                estado = 'PENDIENTE',
                motivo_rechazo = NULL
            WHERE id = {marcador}
            """
            cursor.execute(sql, (
                registro.proyecto_id,
                registro.fecha.isoformat(),
                registro.horario_cursado,
                registro.horas_trabajadas,
                registro.descripcion,
                registro.id
            ))
            conexion.commit()
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    @staticmethod
    def contar_pendientes_por_proyecto(proyecto_id: int) -> int:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        cursor.execute(
            f"SELECT COUNT(*) FROM registro_tiempo WHERE proyecto_id = {marcador} AND estado = 'PENDIENTE'",
            (proyecto_id,)
        )
        total = cursor.fetchone()[0]
        conexion.close()
        return int(total)

    @staticmethod
    def resumen_horas_aprobadas_por_proyecto(proyecto_id: int) -> dict:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        sql = f"""
        SELECT e.id, e.nombre, COALESCE(SUM(r.horas_trabajadas), 0)
        FROM registro_tiempo r
        INNER JOIN empleado e ON r.empleado_id = e.id
        WHERE r.proyecto_id = {marcador} AND r.estado = 'APROBADO'
        GROUP BY e.id, e.nombre
        ORDER BY e.nombre ASC
        """
        cursor.execute(sql, (proyecto_id,))
        filas = cursor.fetchall()
        conexion.close()

        detalle = []
        total_general = 0.0
        for f in filas:
            horas = float(f[2])
            total_general += horas
            detalle.append({
                "empleado_id": f[0],
                "empleado_nombre": f[1],
                "horas_aprobadas": horas
            })

        return {
            "detalle": detalle,
            "total_horas": total_general
        }