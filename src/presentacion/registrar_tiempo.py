from datetime import date
from dominio.registro_tiempo import RegistroTiempo
from persistencia.empleado_dao import EmpleadoDAO
from persistencia.proyecto_dao import ProyectoDAO
from persistencia.registro_tiempo_dao import RegistroTiempoDAO
from servicios.permisos import exigir_sesion


def _seleccionar_empleado(usuario_actual: dict) -> int | None:
    rol = usuario_actual.get("rol", "empleado")
    if rol != "admin":
        return usuario_actual.get("empleado_id")

    while True:
        texto = input("ID del empleado (Enter para usar tu propio ID, 0 para cancelar): ").strip()
        if texto == "0":
            return None
        if texto == "":
            return usuario_actual.get("empleado_id")
        if texto.isdigit() and int(texto) > 0:
            emp_id = int(texto)
            if EmpleadoDAO.buscar_por_id(emp_id) is not None:
                return emp_id
            print(f"No existe ningún empleado con ID {emp_id}.")
        else:
            print("Ingresa un ID numérico válido.")


def _seleccionar_proyecto(empleado_id: int) -> tuple[int | None, str]:
    proyectos = ProyectoDAO.listar_proyectos_por_empleado(empleado_id)

    if not proyectos:
        print("Proyecto asociado: No está asignado a ningún proyecto.")
        return None, "No está asignado a ningún proyecto"

    print("\nProyectos asignados al empleado:")
    for p in proyectos:
        print(f"  - ID: {p.id} | {p.nombre}")
    print("  - ID: 0 | Sin proyecto asociado")

    ids_validos = {p.id: p.nombre for p in proyectos}

    while True:
        opcion = input("ID del proyecto en el que trabajó (0 si no aplica): ").strip()
        if opcion == "0":
            return None, "No está asignado a ningún proyecto"
        if opcion.isdigit() and int(opcion) in ids_validos:
            pid = int(opcion)
            return pid, ids_validos[pid]
        print("ID inválido. Elige uno de los proyectos asignados o 0.")


def registrar_tiempo_menu(usuario_actual: dict):
    exigir_sesion(usuario_actual)
    print("\n=== REGISTRAR TIEMPO TRABAJADO ===")

    empleado_id = _seleccionar_empleado(usuario_actual)
    if empleado_id is None:
        return

    empleado = EmpleadoDAO.buscar_por_id(empleado_id)
    if empleado is None:
        print("No se encontró la ficha del empleado asociado.")
        return

    print(f"Empleado: {empleado.nombre} (ID: {empleado.id})")

    proyecto_id, nombre_proyecto = _seleccionar_proyecto(empleado.id)

    while True:
        fecha_txt = input(f"Fecha (YYYY-MM-DD) [Enter para hoy {date.today().isoformat()}]: ").strip()
        if fecha_txt == "":
            fecha_txt = date.today().isoformat()
        try:
            fecha_val = RegistroTiempo.validar_fecha(fecha_txt)
            break
        except ValueError as error:
            print(f"Fecha inválida: {error}")

    while True:
        horario = input("Horario cursado (ej: 09:00 - 13:00): ").strip()
        try:
            horario_val = RegistroTiempo.validar_texto(horario, "horario cursado")
            break
        except ValueError as error:
            print(f"Horario inválido: {error}")

    while True:
        horas_txt = input("Horas trabajadas (ej: 4 o 4.5): ").strip()
        try:
            horas_val = RegistroTiempo.validar_horas(horas_txt)
            break
        except ValueError as error:
            print(f"Horas inválidas: {error}")

    while True:
        descripcion = input("Descripción de lo trabajado: ").strip()
        try:
            desc_val = RegistroTiempo.validar_texto(descripcion, "descripción")
            break
        except ValueError as error:
            print(f"Descripción inválida: {error}")

    nuevo_registro = RegistroTiempo(
        empleado_id=empleado.id,
        proyecto_id=proyecto_id,
        fecha=fecha_val,
        horario_cursado=horario_val,
        horas_trabajadas=horas_val,
        descripcion=desc_val
    )
    RegistroTiempoDAO.insertar(nuevo_registro)

    print("\n--- REGISTRO GUARDADO ---")
    print(f"ID Registro  : {nuevo_registro.id}")
    print(f"Empleado ID  : {nuevo_registro.empleado_id} ({empleado.nombre})")
    print(f"Proyecto     : {nombre_proyecto if proyecto_id is None else f'ID {proyecto_id} - {nombre_proyecto}'}")
    print(f"Fecha        : {nuevo_registro.fecha.isoformat()}")
    print(f"Horario      : {nuevo_registro.horario_cursado}")
    print(f"Horas        : {nuevo_registro.horas_trabajadas} hrs")
    print(f"Descripción  : {nuevo_registro.descripcion}")


def listar_mis_tiempos(usuario_actual: dict):
    exigir_sesion(usuario_actual)
    empleado_id = _seleccionar_empleado(usuario_actual)
    if empleado_id is None:
        return

    registros = RegistroTiempoDAO.listar_por_empleado(empleado_id)
    if not registros:
        print("\nNo hay registros de tiempo para este empleado.")
        return

    print(f"\n=== HISTORIAL DE TIEMPO (Empleado ID: {empleado_id}) ===")
    for r in registros:
        proy_txt = (
            f"ID {r['proyecto_id']} ({r['proyecto_nombre']})"
            if r["proyecto_id"] is not None
            else "No está asignado a ningún proyecto"
        )
        print(
            f"#{r['id']} | Fecha: {r['fecha']} | Horario: {r['horario_cursado']} | "
            f"Horas: {r['horas_trabajadas']}h | Proyecto: {proy_txt} | {r['descripcion']}"
        )


def menu_tiempo(usuario_actual: dict):
    while True:
        print("\n=== GESTIÓN DE TIEMPO TRABAJADO ===")
        print("1. Registrar tiempo trabajado")
        print("2. Consultar historial de tiempo")
        print("0. Volver")

        opcion = input("Opción: ").strip()
        if opcion == "1":
            registrar_tiempo_menu(usuario_actual)
        elif opcion == "2":
            listar_mis_tiempos(usuario_actual)
        elif opcion == "0":
            break
        else:
            print("Opción no válida.")