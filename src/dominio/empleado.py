from dominio.departamento import Departamento
from datetime import date
from decimal import Decimal
import re 



class Empleado:
    MIN_NOMBRE=2
    MAX_NOMBRE=80
    MIN_CORREO=1
    MAX_CORREO=150
    MIN_SALARIO=1
    MAX_SALARIO=10000000
    MIN_DIRECCION=1
    MAX_DIRECCION=150
    MIN_TELEFONO=7
    MAX_TELEFONO=15


        
    def __init__(self, run: str, nombre: str, correo: str, telefono: str,
                 fecha_inicio_contrato: date, salario: float, direccion: str = "sin direccion registrada",
                 id: int | None = None, departamento: Departamento | None = None):
        self.run = run
        self.nombre = nombre
        self.correo = correo
        self.telefono = telefono
        self.direccion = direccion
        self.fecha_inicio_contrato = fecha_inicio_contrato
        self.salario = salario
        self.id = id
        self.departamento = departamento

    @staticmethod
    def validar_run(run: str) -> str:
        if not isinstance(run, str):
            raise ValueError("El RUN debe ser texto.")
        limpio = run.strip().replace(".", "").replace("-", "").upper()
        if len(limpio) < 8 or len(limpio) > 9:
            raise ValueError("Formato de RUN inválido (ej: 12345678-9 o 12.345.678-K).")

        cuerpo, dv = limpio[:-1], limpio[-1]
        if not cuerpo.isdigit() or dv not in "0123456789K":
            raise ValueError("El RUN contiene caracteres no válidos.")

        # Cálculo Módulo 11
        suma = 0
        multiplo = 2
        for digito in reversed(cuerpo):
            suma += int(digito) * multiplo
            multiplo = 2 if multiplo == 7 else multiplo + 1

        resto = 11 - (suma % 11)
        dv_esperado = "0" if resto == 11 else ("K" if resto == 10 else str(resto))

        if dv != dv_esperado:
            raise ValueError("El dígito verificador del RUN no es válido.")

        # Normaliza siempre al formato estándar XXXXXXXX-Y (sin puntos, con guion)
        return f"{int(cuerpo)}-{dv}"

    @property
    def run(self):
        return self._run

    @run.setter
    def run(self, valor):
        self._run = self.validar_run(valor)


    def mostrar_datos(self) -> str:
        return f"""nombre: {self.nombre} 
        \n correo: {self.correo}
        \n telefono: {self.telefono}
        \n fecha de inicio de contrato: {self.fecha_inicio_contrato}
        \n direccion: {self.direccion}
        \n salario: {self.salario}
        \n id: {self.id}"""

    @staticmethod
    def validar_nombre(nombre):
        if not isinstance (nombre,str):
            raise ValueError ("El nombre debe ser texto.")
        nombre = nombre.strip()
        if not (Empleado.MIN_NOMBRE<= len(nombre)
                <= Empleado.MAX_NOMBRE):
            raise ValueError(
                "El nombre debe tener entre 2 y 80 caracteres."
            )
        return nombre


    @staticmethod
    def solicitar_id():
        while True:
            texto = input("ID del empleado: ").strip()
            try:
                id_empleado = int(texto)
                if id_empleado <= 0:
                    raise ValueError("El ID debe ser positivo.")
            except ValueError:
                print("Ingresa un entero mayor que 0.")
            else:
                return id_empleado

    @staticmethod
    def validar_correo(correo: str) -> str:
        if not isinstance(correo, str):
            raise ValueError("El correo debe ser texto.")
        correo = correo.strip()
        if not (Empleado.MIN_CORREO <= len(correo) <= Empleado.MAX_CORREO):
            raise ValueError(
                f"El correo debe tener entre {Empleado.MIN_CORREO} y {Empleado.MAX_CORREO} caracteres."
            )
        if "@" not in correo:
            raise ValueError("El correo debe contener '@'.")
        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", correo):
            raise ValueError(
                "El formato del correo no es válido (ej: usuario@dominio.com)."
            )
        return correo


    @staticmethod
    def validar_telefono(telefono: str) -> str:
        if not isinstance(telefono, str):
            raise ValueError("El teléfono debe ser un número entero.")
        if not (Empleado.MIN_TELEFONO <= len(str(telefono)) <= Empleado.MAX_TELEFONO):
            raise ValueError(
                f"El teléfono debe tener entre {Empleado.MIN_TELEFONO} y {Empleado.MAX_TELEFONO} dígitos."
            )
        return telefono

    
    @staticmethod #se solicita a la IA que mejore el codigo legible para el usuario comun en los raise ValueError
    def validar_fecha_inicio_contrato(fecha_inicio_contrato: date | str) -> date:
        if isinstance(fecha_inicio_contrato, str):
            try:
                fecha_inicio_contrato = date.fromisoformat(fecha_inicio_contrato.strip())
            except ValueError:
                raise ValueError(
                    "La fecha ingresada no es válida. Asegúrate de usar el formato AAAA-MM-DD (por ejemplo: 2026-11-17)."
                )
        elif type(fecha_inicio_contrato) is not date:
            raise ValueError(
                "La fecha ingresada no es válida. Asegúrate de usar el formato AAAA-MM-DD (por ejemplo: 2026-11-17)."
            )

        if fecha_inicio_contrato > date.today():
            raise ValueError(
                "La fecha de inicio no puede ser posterior a hoy. Ingresa una fecha actual o pasada."
            )
        return fecha_inicio_contrato

    # @staticmethod #se le pidio a la IA corregir salario debido que lo ingresaba como texto 
    # def validar_salario(salario: int | float | str) -> float:
    #     if isinstance(salario, bool):
    #         raise ValueError("El salario debe ser un número.")
    #     if isinstance(salario, str):
    #         try:
    #             salario = float(salario.strip())
    #         except ValueError:
    #             raise ValueError("El salario debe ser un número válido.")
    #     elif not isinstance(salario, (int, float)):
    #         raise ValueError("El salario debe ser un número.")

    #     if not (Empleado.MIN_SALARIO <= salario <= Empleado.MAX_SALARIO):
    #         raise ValueError(
    #             f"El salario debe estar entre {Empleado.MIN_SALARIO} y {Empleado.MAX_SALARIO}."
    #         )
    #     return float(salario)

    @staticmethod
    def validar_direccion(direccion: str) -> str:
        if not isinstance(direccion, str):
            raise ValueError("La dirección debe ser texto.")
        direccion = direccion.strip()
        if not (Empleado.MIN_DIRECCION <= len(direccion) <= Empleado.MAX_DIRECCION):
            raise ValueError(
                f"La dirección debe tener entre {Empleado.MIN_DIRECCION} y {Empleado.MAX_DIRECCION} caracteres."
            )
        return direccion

    @classmethod
    def validar_salario(cls, salario):
        if isinstance(salario, bool):
            raise ValueError("El salario debe ser un número.")
        if isinstance(salario, str):
            salario = salario.strip()
        try:
            salario = float(salario)
        except (TypeError, ValueError):
            raise ValueError("El salario debe ser un número.")
        if salario <= 0:
            raise ValueError("El salario debe ser mayor a cero.")
        return salario
    

    #@staticmethod
    #def validar_id(id: int | None) -> int | None:
        if id is None:
            return None
        if isinstance(id, bool) or not isinstance(id, int):
            raise ValueError("El ID debe ser un número entero.")
        if id <= 0:
            raise ValueError("El ID debe ser un número entero positivo.")
        return id
    
#nombre
    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        self._nombre = self.validar_nombre(valor)

#correo
    @property
    def correo(self):
        return self._correo

    @correo.setter
    def correo(self, valor):
        self._correo = self.validar_correo(valor)

#telefono
    @property
    def telefono(self):
        return self._telefono

    @telefono.setter
    def telefono(self, valor):
        self._telefono = self.validar_telefono(valor)

#fecha_inicio_contrato
    @property
    def fecha_inicio_contrato(self):
        return self._fecha_inicio_contrato

    @fecha_inicio_contrato.setter
    def fecha_inicio_contrato(self, valor):
        self._fecha_inicio_contrato = self.validar_fecha_inicio_contrato(valor)

#salario
    @property
    def salario(self):
        return self._salario

    @salario.setter
    def salario(self, valor):
        self._salario = self.validar_salario(valor)

#departamento
    @property
    def departamento(self):
        return self._departamento

    @departamento.setter
    def departamento(self, valor):
        if valor is not None and not isinstance(valor, Departamento):
            raise ValueError("El departamento debe ser existir.")
        self._departamento = valor

#direccion
    @property
    def direccion(self):
        return self._direccion

    @direccion.setter
    def direccion(self, valor):
        self._direccion = self.validar_direccion(valor)

#id
   # @property
    #def id(self):
        #return self._id

    #@id.setter
    #def id(self, valor):
        #self._id = self.validar_id(valor)
