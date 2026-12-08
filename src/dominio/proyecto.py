class Proyecto:
    MIN_NOMBRE = 1
    MAX_NOMBRE = 100
    ESTADOS_VALIDOS = ("ABIERTO", "CERRADO")

    def __init__(
        self,
        nombre: str,
        id: int | None = None,
        departamento_id: int | None = None,
        estado: str = "ABIERTO",
        fecha_cierre: str | None = None,
        cerrado_por: int | None = None
    ):
        self.nombre = nombre
        self.id = id
        self.departamento_id = departamento_id
        self.estado = self.validar_estado(estado)
        self.fecha_cierre = fecha_cierre
        self.cerrado_por = cerrado_por
        self._empleados = []

    @property
    def esta_cerrado(self) -> bool:
        return self.estado == "CERRADO"

    @classmethod
    def validar_estado(cls, estado: str) -> str:
        estado_norm = (estado or "ABIERTO").strip().upper()
        if estado_norm not in cls.ESTADOS_VALIDOS:
            raise ValueError(f"Estado de proyecto inválido. Debe ser: {', '.join(cls.ESTADOS_VALIDOS)}.")
        return estado_norm

    def verificar_abierto(self):
        if self.esta_cerrado:
            raise PermissionError(f"El proyecto '{self.nombre}' está CERRADO y no admite cambios.")

    def agregar_empleado(self, empleado):
        self.verificar_abierto()
        empleado.proyecto = self
        if empleado not in self._empleados:
            self._empleados.append(empleado)

    @staticmethod
    def validar_nombre(nombre: str) -> str:
        if not isinstance(nombre, str):
            raise ValueError("El nombre del proyecto debe ser texto.")
        nombre = nombre.strip()
        if not (Proyecto.MIN_NOMBRE <= len(nombre) <= Proyecto.MAX_NOMBRE):
            raise ValueError(
                f"El nombre debe tener entre {Proyecto.MIN_NOMBRE} y {Proyecto.MAX_NOMBRE} caracteres."
            )
        return nombre

    def mostrar_datos_proyecto(self) -> str:
        detalle_cierre = f" | Cerrado: {self.fecha_cierre}" if self.esta_cerrado and self.fecha_cierre else ""
        return f"ID: {self.id} | Nombre: {self.nombre} | Estado: {self.estado}{detalle_cierre}"

    @property
    def proyecto(self):
        return self._proyecto

    @proyecto.setter
    def proyecto(self, valor):
        if valor is not None and not isinstance(valor, Proyecto):
            raise ValueError("Asigna un Proyecto o None.")
        self._proyecto = valor

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        self._nombre = self.validar_nombre(valor)

    @property
    def empleados(self):
        return tuple(self._empleados)