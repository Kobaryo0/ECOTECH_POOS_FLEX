from dominio.departamento import Departamento
from persistencia.departamento_dao import DepartamentoDAO
from persistencia.empleado_dao import EmpleadoDAO

def solicitar_datos(txt, validador):
    while True:
        valor = input(f"{txt}: ")
        try:
            return validador(valor)
        except ValueError as error:
            print(f"{txt} inválido: {error}")

def solicitar_id():
    while True:
        texto = input("ID del departamento: ").strip()
        try:
            id_dep = int(texto)
            if id_dep <= 0:
                raise ValueError("El ID debe ser positivo.")
            return id_dep
        except ValueError:
            print("Ingresa un entero mayor que 0.")

def crear_departamento():
    nombre = solicitar_datos("Nombre del departamento", Departamento.validar_nombre)
    departamento = Departamento(nombre=nombre)
    DepartamentoDAO.insertar(departamento)
    print(f"Departamento '{departamento.nombre}' registrado con ID {departamento.id}.")

def listar_departamentos():
    departamentos = DepartamentoDAO.listar()
    if not departamentos:
        print("No hay departamentos registrados.")
    else:
        for dep in departamentos:
            print(dep.mostrar_datos_depart())

def modificar_departamento():
    id_dep = solicitar_id()
    departamentos = DepartamentoDAO.listar()
    dep_a_modificar = next((d for d in departamentos if d.id == id_dep), None)
    if dep_a_modificar is None:
        print(f"No se encontró un departamento con ID {id_dep}.")
        return

    print(f"Modificando: {dep_a_modificar.mostrar_datos_depart()}")
    dep_a_modificar.nombre = solicitar_datos("Nuevo nombre", Departamento.validar_nombre)
    DepartamentoDAO.modificar(dep_a_modificar)
    print("Departamento modificado exitosamente.")

def eliminar_departamento():
    id_dep = solicitar_id()
    departamentos = DepartamentoDAO.listar()
    dep_a_eliminar = next((d for d in departamentos if d.id == id_dep), None)
    if dep_a_eliminar is None:
        print(f"No se encontró un departamento con ID {id_dep}.")
        return

    confirmacion = input("¿Desea eliminar? 1-Sí  2-No: ").strip()
    if confirmacion != "1":
        print("Eliminación cancelada.")
        return

    DepartamentoDAO.eliminar(id_dep)
    print("Departamento eliminado exitosamente.")


def menu_departamentos():
    while True:
        print("\n--- GESTIÓN DE DEPARTAMENTOS ---")
        print("1. Registrar\n2. Listar\n3. Modificar\n4. Eliminar\n0. Volver")
        opcion = input("Opción: ").strip()
        if opcion == "1":
            crear_departamento()
        elif opcion == "2":
            listar_departamentos()
        elif opcion == "3":
            modificar_departamento()
        elif opcion == "4":
            eliminar_departamento()
        elif opcion == "0":
            break
        else:
            print("Opción no válida. Elige entre 0 y 4.")