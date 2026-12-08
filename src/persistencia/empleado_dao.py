from dominio.empleado import Empleado
from dominio.departamento import Departamento
from persistencia.conexion import abrir_conexion, obtener_motor


class EmpleadoDAO:

    @staticmethod
    def existe_run(run: str) -> bool:
        run_normalizado = Empleado.validar_run(run)
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"SELECT 1 FROM empleado WHERE run = {marcador} LIMIT 1"
        cursor.execute(sql, (run_normalizado,))
        existe = cursor.fetchone() is not None
        conexion.close()
        return existe

    @staticmethod
    def insertar(empleado: Empleado) -> Empleado:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        dep_id = empleado.departamento.id if empleado.departamento else None

        sql = f"""
        INSERT INTO empleado (
            run, nombre, correo, telefono, direccion, fecha_inicio_contrato, salario, departamento_id
        )
        VALUES ({marcador}, {marcador}, {marcador}, {marcador}, {marcador}, {marcador}, {marcador}, {marcador})
        """
        cursor.execute(sql, (
            empleado.run,
            empleado.nombre,
            empleado.correo,
            empleado.telefono,
            empleado.direccion,
            empleado.fecha_inicio_contrato.isoformat(),
            empleado.salario,
            dep_id
        ))
        empleado.id = cursor.lastrowid
        conexion.commit()
        conexion.close()
        return empleado

    @staticmethod
    def listar() -> list[Empleado]:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        sql = """
        SELECT e.id, e.run, e.nombre, e.correo, e.telefono,
               e.direccion, e.fecha_inicio_contrato, e.salario,
               d.id, d.nombre
        FROM empleado e
        LEFT JOIN departamento d ON e.departamento_id = d.id
        """
        cursor.execute(sql)
        empleados = []
        for fila in cursor.fetchall():
            departamento = None
            if fila[8] is not None:
                departamento = Departamento(id=fila[8], nombre=fila[9])

            emp = Empleado(
                id=fila[0],
                run=fila[1],
                nombre=fila[2],
                correo=fila[3],
                telefono=fila[4],
                direccion=fila[5],
                fecha_inicio_contrato=fila[6],
                salario=float(fila[7]),
                departamento=departamento
            )
            empleados.append(emp)
        conexion.close()
        return empleados

    @staticmethod
    def modificar(empleado: Empleado):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        dep_id = empleado.departamento.id if empleado.departamento else None

        sql = f"""
        UPDATE empleado
        SET run = {marcador},
            nombre = {marcador},
            correo = {marcador},
            telefono = {marcador},
            direccion = {marcador},
            fecha_inicio_contrato = {marcador},
            salario = {marcador},
            departamento_id = {marcador}
        WHERE id = {marcador}
        """
        cursor.execute(sql, (
            empleado.run,
            empleado.nombre,
            empleado.correo,
            empleado.telefono,
            empleado.direccion,
            str(empleado.fecha_inicio_contrato),
            empleado.salario,
            dep_id,
            empleado.id
        ))
        conexion.commit()
        conexion.close()

    @staticmethod
    def buscar_por_id(empleado_id: int) -> Empleado | None:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"""
        SELECT e.id, e.run, e.nombre, e.correo, e.telefono,
               e.direccion, e.fecha_inicio_contrato, e.salario,
               d.id, d.nombre
        FROM empleado e
        LEFT JOIN departamento d ON e.departamento_id = d.id
        WHERE e.id = {marcador}
        LIMIT 1
        """
        cursor.execute(sql, (empleado_id,))
        fila = cursor.fetchone()
        conexion.close()

        if fila is None:
            return None

        departamento = Departamento(id=fila[8], nombre=fila[9]) if fila[8] is not None else None
        return Empleado(
            id=fila[0],
            run=fila[1],
            nombre=fila[2],
            correo=fila[3],
            telefono=fila[4],
            direccion=fila[5],
            fecha_inicio_contrato=fila[6],
            salario=float(fila[7]),
            departamento=departamento
        )

    @staticmethod
    def buscar_por_run(run: str) -> Empleado | None:
        run_normalizado = Empleado.validar_run(run)
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"""
        SELECT e.id, e.run, e.nombre, e.correo, e.telefono,
               e.direccion, e.fecha_inicio_contrato, e.salario,
               d.id, d.nombre
        FROM empleado e
        LEFT JOIN departamento d ON e.departamento_id = d.id
        WHERE e.run = {marcador}
        LIMIT 1
        """
        cursor.execute(sql, (run_normalizado,))
        fila = cursor.fetchone()
        conexion.close()

        if fila is None:
            return None

        departamento = Departamento(id=fila[8], nombre=fila[9]) if fila[8] is not None else None
        return Empleado(
            id=fila[0],
            run=fila[1],
            nombre=fila[2],
            correo=fila[3],
            telefono=fila[4],
            direccion=fila[5],
            fecha_inicio_contrato=fila[6],
            salario=float(fila[7]),
            departamento=departamento
        )

    @staticmethod
    def eliminar(empleado_id: int) -> bool:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        sql = f"DELETE FROM empleado WHERE id = {marcador}"
        cursor.execute(sql, (empleado_id,))
        eliminado = cursor.rowcount > 0
        conexion.commit()
        conexion.close()
        return eliminado