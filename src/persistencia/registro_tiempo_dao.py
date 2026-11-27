from dominio.registro_tiempo import RegistroTiempo
from persistencia.conexion import abrir_conexion, obtener_motor


class RegistroTiempoDAO:

    @staticmethod
    def insertar(registro: RegistroTiempo) -> RegistroTiempo:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        sql = f"""
        INSERT INTO registro_tiempo (
            empleado_id, proyecto_id, fecha, horario_cursado, horas_trabajadas, descripcion
        )
        VALUES ({marcador}, {marcador}, {marcador}, {marcador}, {marcador}, {marcador})
        """
        cursor.execute(sql, (
            registro.empleado_id,
            registro.proyecto_id,
            registro.fecha.isoformat(),
            registro.horario_cursado,
            registro.horas_trabajadas,
            registro.descripcion
        ))
        registro.id = cursor.lastrowid
        conexion.commit()
        conexion.close()
        return registro

    @staticmethod
    def listar_por_empleado(empleado_id: int) -> list[dict]:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        sql = f"""
        SELECT r.id, r.empleado_id, r.proyecto_id, p.nombre,
               r.fecha, r.horario_cursado, r.horas_trabajadas, r.descripcion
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
                "fecha": f[4],
                "horario_cursado": f[5],
                "horas_trabajadas": float(f[6]),
                "descripcion": f[7]
            })
        return resultados