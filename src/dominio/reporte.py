from dominio.empleado import Empleado
from dominio.departamento import Departamento


class ReporteEmpleados: 
    def __init__(self, empleados): 
        self.empleados = list(empleados) 
 
    def _formatear(self, empleados, titulo): 
        lineas = [titulo] 
        for empleado in empleados: 
            lineas.append(empleado.nombre) 
        return "\n".join(lineas) 
 
    def generar(self): 
        return self._formatear(self.empleados, "Reporte general") 
 
class ReportePorDepartamento(ReporteEmpleados): 
    def __init__(self, departamento): 
        super().__init__(departamento.empleados) 
        self.departamento = departamento 
 
    def generar(self): 
        return self._formatear( 
            self.empleados, self.departamento.nombre 
        ) 

