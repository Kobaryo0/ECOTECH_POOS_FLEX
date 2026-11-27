class Departamento:
    MIN_NOMBRE = 1
    MAX_NOMBRE = 100

    def __init__(self, nombre: str, id: int | None = None):
        self.nombre = nombre
        self.id = id
        self._empleados = []

    def agregar_empleado(self, empleado):
        empleado.departamento = self
        if empleado not in self._empleados:
            self._empleados.append(empleado)

    @staticmethod
    def validar_nombre(nombre: str) -> str:
        if not isinstance(nombre, str):
            raise ValueError("El nombre del departamento debe ser texto.")
        nombre = nombre.strip()
        if not (Departamento.MIN_NOMBRE <= len(nombre) <= Departamento.MAX_NOMBRE):
            raise ValueError(
                f"El nombre debe tener entre {Departamento.MIN_NOMBRE} y {Departamento.MAX_NOMBRE} caracteres."
            )
        return nombre

    def mostrar_datos_depart(self) -> str:
        return f"nombre departamento: {self.nombre}, id: {self.id}"

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        self._nombre = self.validar_nombre(valor)

    @property
    def empleados(self):
        return tuple(self._empleados)