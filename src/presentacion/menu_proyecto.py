from dominio.proyecto import Proyecto
from persistencia.proyecto_dao import ProyectoDAO
from persistencia.registro_tiempo_dao import RegistroTiempoDAO
from servicios.permisos import exigir_admin, exigir_sesion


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


def _imprimir_resumen_horas(proyecto: Proyecto, resumen: dict):
    print("\n==========================================")
    print(f"RESUMEN DE HORAS APROBADAS - PROYECTO #{proyecto.id}")
    print(f"Proyecto : {proyecto.nombre}")
    print(f"Estado   : {proyecto.estado}")
    if proyecto.fecha_cierre:
        print(f"Cierre   : {proyecto.fecha_cierre}")
    print("------------------------------------------")

    detalle = resumen["detalle"]
    if not detalle:
        print("Sin horas aprobadas registradas en este proyecto.")
    else:
        for item in detalle:
            print(
                f"Empleado ID {item['empleado_id']} - {item['empleado_nombre']}: "
                f"{item['horas_aprobadas']:.2f} hrs"
            )

    print("------------------------------------------")
    print(f"TOTAL HORAS APROBADAS: {resumen['total_horas']:.2f} hrs")
    print("==========================================")


def crear_proyecto(usuario_actual: dict):
    exigir_admin(usuario_actual)
    nombre = solicitar_datos("Nombre del proyecto", Proyecto.validar_nombre)
    proyecto = Proyecto(nombre=nombre)
    ProyectoDAO.insertar(proyecto)
    print(f"Proyecto '{proyecto.nombre}' registrado con ID {proyecto.id} (Estado: {proyecto.estado}).")


def listar_proyectos(usuario_actual: dict):
    exigir_sesion(usuario_actual)
    proyectos = ProyectoDAO.listar()
    if not proyectos:
        print("No hay proyectos registrados.")
    else:
        print("\n=== LISTA DE PROYECTOS ===")
        for proyecto in proyectos:
            empleados = ProyectoDAO.listar_empleados_por_proyecto(proyecto.id)
            if empleados:
                empleados_txt = "\n  - " + "\n  - ".join(
                    f"{emp['nombre']} (ID {emp['id']})" for emp in empleados
                )
            else:
                empleados_txt = " Sin empleados asignados"
            print(f"{proyecto.mostrar_datos_proyecto()} |\nEmpleados:{empleados_txt}\n")


def modificar_proyecto(usuario_actual: dict):
    exigir_admin(usuario_actual)
    id_proyecto = solicitar_id()
    proyecto_a_modificar = ProyectoDAO.buscar_por_id(id_proyecto)
    if proyecto_a_modificar is None:
        print(f"No se encontró un proyecto con ID {id_proyecto}.")
        return

    if proyecto_a_modificar.esta_cerrado:
        print(f"Operación bloqueada: el proyecto '{proyecto_a_modificar.nombre}' está CERRADO y no admite cambios.")
        return

    print(f"Modificando: {proyecto_a_modificar.mostrar_datos_proyecto()}")
    proyecto_a_modificar.nombre = solicitar_datos("Nuevo nombre", Proyecto.validar_nombre)

    try:
        ProyectoDAO.modificar(proyecto_a_modificar)
        print("Proyecto modificado exitosamente.")
    except (ValueError, PermissionError) as error:
        print(f"Error al modificar: {error}")


def eliminar_proyecto(usuario_actual: dict):
    exigir_admin(usuario_actual)
    id_proyecto = solicitar_id()
    proyecto_a_eliminar = ProyectoDAO.buscar_por_id(id_proyecto)
    if proyecto_a_eliminar is None:
        print(f"No se encontró un proyecto con ID {id_proyecto}.")
        return

    if proyecto_a_eliminar.esta_cerrado:
        print(f"Operación bloqueada: el proyecto '{proyecto_a_eliminar.nombre}' está CERRADO y conserva sus datos.")
        return

    confirmacion = input("¿Desea eliminar? 1-Sí  2-No: ").strip()
    if confirmacion != "1":
        print("Eliminación cancelada.")
        return

    try:
        ProyectoDAO.eliminar(id_proyecto)
        print("Proyecto eliminado exitosamente.")
    except (ValueError, PermissionError) as error:
        print(f"No se pudo eliminar el proyecto: {error}")


def cerrar_proyecto_menu(usuario_actual: dict):
    exigir_admin(usuario_actual)
    id_proyecto = solicitar_id()
    proyecto = ProyectoDAO.buscar_por_id(id_proyecto)
    if proyecto is None:
        print(f"No se encontró un proyecto con ID {id_proyecto}.")
        return

    if proyecto.esta_cerrado:
        print(f"El proyecto '{proyecto.nombre}' ya se encuentra CERRADO.")
        resumen_existente = RegistroTiempoDAO.resumen_horas_aprobadas_por_proyecto(id_proyecto)
        _imprimir_resumen_horas(proyecto, resumen_existente)
        return

    pendientes = RegistroTiempoDAO.contar_pendientes_por_proyecto(id_proyecto)
    if pendientes > 0:
        print(
            f"No se puede cerrar el proyecto '{proyecto.nombre}': "
            f"tiene {pendientes} registro(s) de tiempo PENDIENTE(S) de revisión."
        )
        return

    resumen_previo = RegistroTiempoDAO.resumen_horas_aprobadas_por_proyecto(id_proyecto)
    _imprimir_resumen_horas(proyecto, resumen_previo)

    print(f"\nVas a cerrar el proyecto: {proyecto.mostrar_datos_proyecto()}")
    print("Advertencia: un proyecto cerrado conserva sus datos pero bloquea nuevos registros y modificaciones.")
    confirmacion = input("¿Desea cerrar el proyecto? 1-Sí  2-No: ").strip()
    if confirmacion != "1":
        print("Cierre cancelado.")
        return

    try:
        admin_id = usuario_actual.get("id")
        ProyectoDAO.cerrar_proyecto(id_proyecto, admin_id)
        proyecto_cerrado = ProyectoDAO.buscar_por_id(id_proyecto)
        print(
            f"\nProyecto '{proyecto_cerrado.nombre}' CERRADO exitosamente "
            f"(Fecha de cierre: {proyecto_cerrado.fecha_cierre})."
        )
    except (ValueError, PermissionError) as error:
        print(f"No se pudo cerrar el proyecto: {error}")


def ver_resumen_proyecto_menu(usuario_actual: dict):
    exigir_sesion(usuario_actual)
    id_proyecto = solicitar_id()
    proyecto = ProyectoDAO.buscar_por_id(id_proyecto)
    if proyecto is None:
        print(f"No se encontró un proyecto con ID {id_proyecto}.")
        return

    resumen = RegistroTiempoDAO.resumen_horas_aprobadas_por_proyecto(id_proyecto)
    _imprimir_resumen_horas(proyecto, resumen)


def menu_proyectos(usuario_actual: dict):
    exigir_sesion(usuario_actual)
    es_admin = usuario_actual.get("rol") == "admin"

    while True:
        print("\n--- GESTIÓN DE PROYECTOS ---")
        print("1. Listar proyectos")
        print("2. Ver resumen de horas aprobadas de un proyecto")
        if es_admin:
            print("3. Registrar proyecto")
            print("4. Modificar proyecto")
            print("5. Cerrar proyecto")
            print("6. Eliminar proyecto")
        print("0. Volver")

        opcion = input("Opción: ").strip()
        if opcion == "1":
            listar_proyectos(usuario_actual)
        elif opcion == "2":
            ver_resumen_proyecto_menu(usuario_actual)
        elif opcion == "3" and es_admin:
            crear_proyecto(usuario_actual)
        elif opcion == "4" and es_admin:
            modificar_proyecto(usuario_actual)
        elif opcion == "5" and es_admin:
            cerrar_proyecto_menu(usuario_actual)
        elif opcion == "6" and es_admin:
            eliminar_proyecto(usuario_actual)
        elif opcion == "0":
            break
        else:
            print("Opción no válida.")