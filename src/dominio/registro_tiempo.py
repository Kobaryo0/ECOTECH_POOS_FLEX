from datetime import date, datetime


class RegistroTiempo:
    ESTADOS_VALIDOS = ("PENDIENTE", "APROBADO", "RECHAZADO")

    def __init__(
        self,
        empleado_id: int,
        proyecto_id: int,
        fecha: date | str,
        horas_trabajadas: float,
        descripcion: str,
        estado: str = "PENDIENTE",
        motivo_rechazo: str | None = None,
        id: int | None = None
    ):
        self.id = id
        self.empleado_id = self.validar_empleado_id(empleado_id)
        self.proyecto_id = self.validar_proyecto_id(proyecto_id)
        self.fecha = self.validar_fecha(fecha)
        self.horas_trabajadas = self.validar_horas(horas_trabajadas)
        self.descripcion = self.validar_texto(descripcion, "descripción")
        self.estado = self.validar_estado(estado)
        self.motivo_rechazo = self.validar_motivo_rechazo(self.estado, motivo_rechazo)

    @staticmethod
    def validar_empleado_id(valor) -> int:
        if not isinstance(valor, int) or valor <= 0:
            raise ValueError("El ID del empleado debe ser un entero positivo.")
        return valor

    @staticmethod
    def validar_proyecto_id(valor) -> int:
        if not isinstance(valor, int) or valor <= 0:
            raise ValueError("Debes asociar un proyecto válido y abierto al registro de tiempo.")
        return valor

    @staticmethod
    def validar_fecha(valor) -> date:
        if isinstance(valor, datetime):
            fecha_obj = valor.date()
        elif isinstance(valor, date):
            fecha_obj = valor
        elif isinstance(valor, str):
            try:
                fecha_obj = date.fromisoformat(valor.strip())
            except ValueError:
                raise ValueError("La fecha debe tener formato YYYY-MM-DD.")
        else:
            raise ValueError("Fecha inválida.")

        if fecha_obj > date.today():
            raise ValueError(f"No se permiten fechas futuras (máximo permitido: {date.today().isoformat()}).")

        return fecha_obj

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

    @classmethod
    def validar_estado(cls, estado: str) -> str:
        estado_norm = (estado or "PENDIENTE").strip().upper()
        if estado_norm not in cls.ESTADOS_VALIDOS:
            raise ValueError(f"Estado inválido. Debe ser uno de: {', '.join(cls.ESTADOS_VALIDOS)}.")
        return estado_norm

    @staticmethod
    def validar_motivo_rechazo(estado: str, motivo: str | None) -> str | None:
        if estado == "RECHAZADO":
            if not isinstance(motivo, str) or not motivo.strip():
                raise ValueError("Todo rechazo exige un motivo obligatorio.")
            return motivo.strip()
        return None

    def aprobar(self):
        if self.estado != "PENDIENTE":
            raise ValueError("Solo se pueden aprobar registros en estado PENDIENTE.")
        self.estado = "APROBADO"
        self.motivo_rechazo = None

    def rechazar(self, motivo: str):
        if self.estado != "PENDIENTE":
            raise ValueError("Solo se pueden rechazar registros en estado PENDIENTE.")
        self.motivo_rechazo = self.validar_texto(motivo, "motivo de rechazo")
        self.estado = "RECHAZADO"

    def validar_eliminacion(self, rol: str):
        if (rol or "").strip().lower() != "admin":
            raise PermissionError("Solo un administrador puede eliminar registros de tiempo.")
        if self.estado != "PENDIENTE":
            raise ValueError("Solo se pueden eliminar registros en estado PENDIENTE.")

    def corregir_y_reenviar(
        self,
        proyecto_id: int,
        fecha: date | str,
        horario_cursado: str,
        horas_trabajadas: float,
        descripcion: str
    ):
        if self.estado == "APROBADO":
            raise PermissionError("No se puede editar un registro que ya fue APROBADO.")
        if self.estado != "RECHAZADO":
            raise ValueError("Solo los registros RECHAZADOS pueden corregirse y reenviarse a revisión.")

        self.proyecto_id = self.validar_proyecto_id(proyecto_id)
        self.fecha = self.validar_fecha(fecha)
        self.horario_cursado = self.validar_texto(horario_cursado, "horario cursado")
        self.horas_trabajadas = self.validar_horas(horas_trabajadas)
        self.descripcion = self.validar_texto(descripcion, "descripción")
        self.estado = "PENDIENTE"
        self.motivo_rechazo = None