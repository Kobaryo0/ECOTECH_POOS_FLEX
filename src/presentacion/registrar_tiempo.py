from datetime import date
from dominio.registro_tiempo import RegistroTiempo
from persistencia.empleado_dao import EmpleadoDAO
from persistencia.proyecto_dao import ProyectoDAO
from persistencia.registro_tiempo_dao import RegistroTiempoDAO
from servicios.permisos import exigir_admin, exigir_sesion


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


def _seleccionar_proyecto(empleado_id: int) -> tuple[int | None, str | None]:
    proyectos = ProyectoDAO.listar_proyectos_por_empleado(empleado_id)

    if not proyectos:
        print("No puedes registrar tiempo: el empleado no está asignado a ningún proyecto.")
        return None, None

    print("\nProyectos asignados al empleado:")
    ids_abiertos = {}
    for p in proyectos:
        estado_p = getattr(p, "estado", "ABIERTO")
        etiqueta = f" [{estado_p}]" if estado_p == "CERRADO" else " [ABIERTO]"
        print(f"  - ID: {p.id} | {p.nombre}{etiqueta}")
        if estado_p != "CERRADO":
            ids_abiertos[p.id] = p.nombre

    if not ids_abiertos:
        print("No puedes registrar tiempo: todos tus proyectos asignados están CERRADOS.")
        return None, None

    while True:
        opcion = input("ID del proyecto en el que trabajó (0 para cancelar): ").strip()
        if opcion == "0":
            return None, None
        if opcion.isdigit():
            pid = int(opcion)
            if pid in ids_abiertos:
                return pid, ids_abiertos[pid]
            if any(p.id == pid for p in proyectos):
                print("Ese proyecto está CERRADO y no admite nuevos registros.")
                continue
        print("ID inválido. Elige uno de los proyectos ABIERTOS listados o 0 para cancelar.")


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
    if proyecto_id is None:
        return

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

    try:
        nuevo_registro = RegistroTiempo(
            empleado_id=empleado.id,
            proyecto_id=proyecto_id,
            fecha=fecha_val,
            horario_cursado=horario_val,
            horas_trabajadas=horas_val,
            descripcion=desc_val
        )
        RegistroTiempoDAO.insertar(nuevo_registro)
    except (ValueError, PermissionError) as error:
        print(f"No se pudo guardar el registro: {error}")
        return

    print("\n--- REGISTRO GUARDADO (ESTADO: PENDIENTE) ---")
    print(f"ID Registro  : {nuevo_registro.id}")
    print(f"Empleado ID  : {nuevo_registro.empleado_id} ({empleado.nombre})")
    print(f"Proyecto     : ID {proyecto_id} - {nombre_proyecto}")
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
            else "Sin proyecto asociado"
        )
        print(
            f"#{r['id']} | Estado: {r['estado']} | Fecha: {r['fecha']} | "
            f"Horario: {r['horario_cursado']} | Horas: {r['horas_trabajadas']}h | "
            f"Proyecto: {proy_txt} | {r['descripcion']}"
        )
        if r["estado"] == "RECHAZADO" and r["motivo_rechazo"]:
            print(f"   -> Motivo de rechazo: {r['motivo_rechazo']}")


def corregir_y_reenviar_menu(usuario_actual: dict):
    exigir_sesion(usuario_actual)
    empleado_id = usuario_actual.get("empleado_id")
    if not empleado_id:
        print("Tu usuario no tiene un empleado asociado.")
        return

    registros = RegistroTiempoDAO.listar_por_empleado(empleado_id)
    rechazados = [r for r in registros if r["estado"] == "RECHAZADO"]

    if not rechazados:
        print("\nNo tienes registros rechazados pendientes de corrección.")
        return

    print("\n=== REGISTROS RECHAZADOS ===")
    for r in rechazados:
        print(
            f"#{r['id']} | Fecha: {r['fecha']} | Horas: {r['horas_trabajadas']}h | "
            f"Proyecto: {r['proyecto_nombre']} ({r['proyecto_estado']})\n"
            f"   Descripción actual : {r['descripcion']}\n"
            f"   Motivo de rechazo  : {r['motivo_rechazo']}"
        )

    texto_id = input("\nID del registro a corregir (0 para cancelar): ").strip()
    if texto_id == "0":
        return
    if not texto_id.isdigit():
        print("ID inválido.")
        return

    reg_id = int(texto_id)
    registro = RegistroTiempoDAO.buscar_por_id(reg_id)
    if registro is None or registro.empleado_id != empleado_id:
        print("No se encontró ese registro en tu historial.")
        return

    if registro.estado == "APROBADO":
        print("Operación denegada: no puedes editar un registro APROBADO.")
        return

    if registro.estado != "RECHAZADO":
        print("Solo puedes corregir y reenviar registros en estado RECHAZADO.")
        return

    print(f"\nCorrigiendo registro #{registro.id} (Motivo de rechazo: {registro.motivo_rechazo})")
    proyecto_id, _ = _seleccionar_proyecto(empleado_id)
    if proyecto_id is None:
        return

    while True:
        fecha_txt = input(f"Nueva fecha (YYYY-MM-DD) [{registro.fecha.isoformat()}]: ").strip()
        if fecha_txt == "":
            fecha_txt = registro.fecha.isoformat()
        try:
            fecha_val = RegistroTiempo.validar_fecha(fecha_txt)
            break
        except ValueError as error:
            print(f"Fecha inválida: {error}")

    while True:
        horario = input(f"Nuevo horario [{registro.horario_cursado}]: ").strip()
        if horario == "":
            horario = registro.horario_cursado
        try:
            horario_val = RegistroTiempo.validar_texto(horario, "horario cursado")
            break
        except ValueError as error:
            print(f"Horario inválido: {error}")

    while True:
        horas_txt = input(f"Nuevas horas [{registro.horas_trabajadas}]: ").strip()
        if horas_txt == "":
            horas_txt = str(registro.horas_trabajadas)
        try:
            horas_val = RegistroTiempo.validar_horas(horas_txt)
            break
        except ValueError as error:
            print(f"Horas inválidas: {error}")

    while True:
        descripcion = input(f"Nueva descripción [{registro.descripcion}]: ").strip()
        if descripcion == "":
            descripcion = registro.descripcion
        try:
            desc_val = RegistroTiempo.validar_texto(descripcion, "descripción")
            break
        except ValueError as error:
            print(f"Descripción inválida: {error}")

    try:
        registro.corregir_y_reenviar(
            proyecto_id=proyecto_id,
            fecha=fecha_val,
            horario_cursado=horario_val,
            horas_trabajadas=horas_val,
            descripcion=desc_val
        )
        RegistroTiempoDAO.reenviar_corregido(registro)
        print(f"\nRegistro #{registro.id} corregido y reenviado a revisión (ESTADO: PENDIENTE).")
    except (ValueError, PermissionError) as error:
        print(f"No se pudo reenviar el registro: {error}")


def revisar_tiempos_admin(usuario_actual: dict):
    exigir_admin(usuario_actual)

    while True:
        pendientes = RegistroTiempoDAO.listar_pendientes()
        if not pendientes:
            print("\nNo hay registros de tiempo pendientes de revisión.")
            return

        print("\n=== REVISIÓN DE REGISTROS PENDIENTES (ADMIN) ===")
        for r in pendientes:
            print(
                f"#{r['id']} | Empleado: {r['empleado_nombre']} (ID {r['empleado_id']}) | "
                f"Proyecto: {r['proyecto_nombre']} [{r['proyecto_estado']}] | "
                f"Fecha: {r['fecha']} | Horario: {r['horario_cursado']} | "
                f"Horas: {r['horas_trabajadas']}h | Desc: {r['descripcion']}"
            )

        texto_id = input("\nID del registro a revisar (0 para volver): ").strip()
        if texto_id == "0":
            return
        if not texto_id.isdigit():
            print("ID inválido.")
            continue

        reg_id = int(texto_id)
        seleccionado = next((r for r in pendientes if r["id"] == reg_id), None)
        if seleccionado is None:
            print("El ID no corresponde a un registro pendiente.")
            continue

        decision = input("Acción (1: Aprobar | 2: Rechazar | 3: Eliminar | 0: Cancelar): ").strip()
        if decision == "0":
            continue

        try:
            if decision == "1":
                RegistroTiempoDAO.aprobar(reg_id)
                print(f"Registro #{reg_id} APROBADO.")
            elif decision == "2":
                motivo = input("Motivo obligatorio del rechazo: ").strip()
                RegistroTiempoDAO.rechazar(reg_id, motivo)
                print(f"Registro #{reg_id} RECHAZADO.")
            elif decision == "3":
                confirmar = input(f"¿Confirmar eliminación definitiva del registro #{reg_id}? 1-Sí  2-No: ").strip()
                if confirmar == "1":
                    if seleccionado["proyecto_id"] is not None:
                        registro_obj = RegistroTiempoDAO.buscar_por_id(reg_id)
                        if registro_obj is not None:
                            registro_obj.validar_eliminacion(usuario_actual.get("rol", ""))
                    RegistroTiempoDAO.eliminar(reg_id)
                    print(f"Registro #{reg_id} ELIMINADO.")
                else:
                    print("Eliminación cancelada.")
            else:
                print("Opción no válida.")
        except (ValueError, PermissionError) as error:
            print(f"Error al procesar acción: {error}")


def menu_tiempo(usuario_actual: dict):
    exigir_sesion(usuario_actual)
    es_admin = usuario_actual.get("rol") == "admin"

    while True:
        print("\n=== GESTIÓN DE TIEMPO TRABAJADO ===")
        print("1. Registrar tiempo trabajado")
        print("2. Consultar historial de tiempo")
        print("3. Corregir y reenviar registro rechazado")
        if es_admin:
            print("4. Revisar registros pendientes (Aprobar / Rechazar / Eliminar)")
        print("0. Volver")

        opcion = input("Opción: ").strip()
        if opcion == "1":
            registrar_tiempo_menu(usuario_actual)
        elif opcion == "2":
            listar_mis_tiempos(usuario_actual)
        elif opcion == "3":
            corregir_y_reenviar_menu(usuario_actual)
        elif opcion == "4" and es_admin:
            revisar_tiempos_admin(usuario_actual)
        elif opcion == "0":
            break
        else:
            print("Opción no válida.")