from datetime import date


class RegistroTiempo:
    def __init__(
        self,
        empleado_id: int,
        fecha: date | str,
        horario_cursado: str,
        horas_trabajadas: float,
        descripcion: str,
        proyecto_id: int | None = None,
        id: int | None = None
    ):
        self.id = id
        self.empleado_id = self.validar_empleado_id(empleado_id)
        self.proyecto_id = self.validar_proyecto_id(proyecto_id)
        self.fecha = self.validar_fecha(fecha)
        self.horario_cursado = self.validar_texto(horario_cursado, "horario cursado")
        self.horas_trabajadas = self.validar_horas(horas_trabajadas)
        self.descripcion = self.validar_texto(descripcion, "descripción")

    @staticmethod
    def validar_empleado_id(valor) -> int:
        if not isinstance(valor, int) or valor <= 0:
            raise ValueError("El ID del empleado debe ser un entero positivo.")
        return valor

    @staticmethod
    def validar_proyecto_id(valor) -> int | None:
        if valor is None:
            return None
        if not isinstance(valor, int) or valor <= 0:
            raise ValueError("El ID del proyecto debe ser un entero positivo o nulo.")
        return valor

    @staticmethod
    def validar_fecha(valor) -> date:
        if isinstance(valor, date):
            return valor
        if isinstance(valor, str):
            try:
                return date.fromisoformat(valor.strip())
            except ValueError:
                raise ValueError("La fecha debe tener formato YYYY-MM-DD.")
        raise ValueError("Fecha inválida.")

    @staticmethod
    def validar_horas(valor) -> float:
        try:
            horas = float(valor)
        except (TypeError, ValueError):
            raise ValueError("Las horas trabajadas deben ser un número válido.")
        if horas <= 0 or horas > 24:
            raise ValueError("Las horas trabajadas deben ser mayores a 0 y máximo 24.")
        return horas

    @staticmethod
    def validar_texto(valor: str, campo: str) -> str:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError(f"El campo '{campo}' no puede estar vacío.")
        return valor.strip()