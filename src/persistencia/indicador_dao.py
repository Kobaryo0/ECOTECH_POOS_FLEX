from dominio.indicador import Indicador
from persistencia.conexion import abrir_conexion, obtener_motor


class IndicadorDAO:
    @staticmethod
    def guardar(indicador: Indicador) -> Indicador:
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        motor = obtener_motor()

        if motor == "sqlite":
            sql = """
            INSERT OR REPLACE INTO indicador (codigo, fecha, valor)
            VALUES (?, ?, ?)
            """
        else:
            sql = """
            INSERT INTO indicador (codigo, fecha, valor)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE valor = VALUES(valor)
            """

        cursor.execute(sql, (indicador.codigo, indicador.fecha, indicador.valor))
        conexion.commit()
        conexion.close()
        return indicador

    @staticmethod
    def ultimo(codigo: str = "uf") -> Indicador | None:
        codigo_limpio = Indicador.validar_codigo(codigo)
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        sql = f"""
        SELECT codigo, fecha, valor
        FROM indicador
        WHERE codigo = {marcador}
        ORDER BY fecha DESC
        LIMIT 1
        """
        cursor.execute(sql, (codigo_limpio,))
        fila = cursor.fetchone()
        conexion.close()

        if fila is None:
            return None

        return Indicador(codigo=fila[0], fecha=fila[1], valor=float(fila[2]))

    @staticmethod
    def contar_por_clave(codigo: str, fecha: str) -> int:
        """Útil para demostrar en la evaluación que no se duplican filas por (codigo, fecha)."""
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        sql = f"""
        SELECT COUNT(*)
        FROM indicador
        WHERE codigo = {marcador} AND fecha = {marcador}
        """
        cursor.execute(sql, (codigo.lower(), fecha[:10]))
        total = cursor.fetchone()[0]
        conexion.close()
        return int(total)