from dominio import departamento
from dominio import empleado
from dominio.departamento import Departamento
from dominio.empleado import Empleado
from persistencia.conexion import abrir_conexion, obtener_motor

class DepartamentoDAO:

    @staticmethod
    def insertar(departamento: Departamento) -> Departamento:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"INSERT INTO departamento (nombre) VALUES ({marcador})"
        cursor.execute(sql, (departamento.nombre,))
        departamento.id = cursor.lastrowid
        conexion.commit()
        conexion.close()
        return departamento

    @staticmethod
    def listar() -> list[Departamento]:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        sql = "SELECT id, nombre FROM departamento"
        cursor.execute(sql)
        departamentos = [
            Departamento(id=fila[0], nombre=fila[1])
            for fila in cursor.fetchall()
        ]
        conexion.close()
        return departamentos

    @staticmethod
    def modificar(departamento: Departamento):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"UPDATE departamento SET nombre = {marcador} WHERE id = {marcador}"
        cursor.execute(sql, (departamento.nombre, departamento.id))
        conexion.commit()
        conexion.close()

    @staticmethod
    def eliminar(id_departamento: int):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"DELETE FROM departamento WHERE id = {marcador}"
        cursor.execute(sql, (id_departamento,))
        conexion.commit()
        conexion.close()

    