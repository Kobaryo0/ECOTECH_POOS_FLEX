

class Proyecto:
    MIN_NOMBRE = 1
    MAX_NOMBRE = 100

    def __init__(self, nombre:str, id:int | None = None):
        self.nombre = nombre
        self.id = id
        self._empleados =[]

    def agregar_empleado(self, empleado):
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
        return f"nombre proyecto: {self.nombre}, id: {self.id}"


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
        return list(self._empleados)

    @property 
    def empleados(self): 
        return tuple(self._empleados) 

    