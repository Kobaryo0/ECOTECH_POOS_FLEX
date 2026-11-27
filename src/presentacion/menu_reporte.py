from dominio.reporte import ReporteEmpleados, ReportePorDepartamento
from persistencia.empleado_dao import EmpleadoDAO
from persistencia.departamento_dao import DepartamentoDAO


def imprimir_reportes(empleados, departamento):
    reportes = [
        ReporteEmpleados(empleados),
        ReportePorDepartamento(departamento),
    ]
    for reporte in reportes:
        print(reporte.generar())


def menu_reportes():
    while True:
        print("\n=== MENÚ DE INFORMES ===")
        print("1. Generar reporte general y por departamento")
        print("0. Volver")
        opcion = input("Opción: ").strip()

        if opcion == "0":
            break
        elif opcion == "1":
            empleados = EmpleadoDAO.listar()
            departamentos = DepartamentoDAO.listar()
            if not departamentos:
                print("No hay departamentos registrados.")
                continue

            for dep in departamentos:
                print(f"ID: {dep.id} | {dep.nombre}")

            id_dep = input("ID del departamento para el reporte: ").strip()
            if not id_dep.isdigit():
                print("ID inválido.")
                continue

            dep_elegido = next((d for d in departamentos if d.id == int(id_dep)), None)
            if dep_elegido is None:
                print("Departamento no encontrado.")
                continue

            # Carga los empleados pertenecientes a ese departamento
            for emp in empleados:
                if emp.departamento and emp.departamento.id == dep_elegido.id:
                    dep_elegido.agregar_empleado(emp)

            imprimir_reportes(empleados, dep_elegido)
        else:
            print("Opción no válida.")