from dominio.departamento import Departamento
from persistencia.departamento_dao import DepartamentoDAO
from persistencia.empleado_dao import EmpleadoDAO
from dominio.proyecto import Proyecto
from persistencia.proyecto_dao import ProyectoDAO

def solicitar_datos(txt, validador):
    while True:
        valor = input(f"{txt}: ")
        try:
            return validador(valor)
        except ValueError as error:
            print(f"{txt} inválido: {error}")

def solicitar_id():
    while True:
        texto = input("ID del proyecto: ").strip()
        try:
            id_proyecto = int(texto)
            if id_proyecto <= 0:
                raise ValueError("El ID debe ser positivo.")
            return id_proyecto
        except ValueError:
            print("Ingresa un entero mayor que 0.")

def crear_proyecto():
    nombre = solicitar_datos("Nombre del proyecto", Proyecto.validar_nombre)
    proyecto = Proyecto(nombre=nombre)
    ProyectoDAO.insertar(proyecto)
    print(f"Proyecto '{proyecto.nombre}' registrado con ID {proyecto.id}.")

def listar_proyectos():
    proyectos = ProyectoDAO.listar()
    if not proyectos:
        print("No hay proyectos registrados.")
    else:
        for proyecto in proyectos:
            print(proyecto.mostrar_datos_proyecto())

def modificar_proyecto():
    id_proyecto = solicitar_id()
    proyectos = ProyectoDAO.listar()
    proyecto_a_modificar = next((p for p in proyectos if p.id == id_proyecto), None)
    if proyecto_a_modificar is None:
        print(f"No se encontró un proyecto con ID {id_proyecto}.")
        return

    print(f"Modificando: {proyecto_a_modificar.mostrar_datos_proyecto()}")
    proyecto_a_modificar.nombre = solicitar_datos("Nuevo nombre", Proyecto.validar_nombre)
    ProyectoDAO.modificar(proyecto_a_modificar)
    print("Proyecto modificado exitosamente.")

def eliminar_proyecto():
    id_proyecto = solicitar_id()
    proyectos = ProyectoDAO.listar()
    proyecto_a_eliminar = next((p for p in proyectos if p.id == id_proyecto), None)
    if proyecto_a_eliminar is None:
        print(f"No se encontró un proyecto con ID {id_proyecto}.")
        return

    confirmacion = input("¿Desea eliminar? 1-Sí  2-No: ").strip()
    if confirmacion != "1":
        print("Eliminación cancelada.")
        return

    ProyectoDAO.eliminar(id_proyecto)
    print("Proyecto eliminado exitosamente.")


def menu_proyectos():
    while True:
        print("\n--- GESTIÓN DE PROYECTOS ---")
        print("1. Registrar\n2. Listar\n3. Modificar\n4. Eliminar\n0. Volver")
        opcion = input("Opción: ").strip()
        if opcion == "1":
            crear_proyecto()
        elif opcion == "2":
            listar_proyectos()
        elif opcion == "3":
            modificar_proyecto()
        elif opcion == "4":
            eliminar_proyecto()
        elif opcion == "0":
            break
        else:
            print("Opción no válida. Elige entre 0 y 4.")