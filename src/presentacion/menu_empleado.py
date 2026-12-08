from dominio.empleado import Empleado
from persistencia.empleado_dao import EmpleadoDAO
from persistencia.departamento_dao import DepartamentoDAO
from persistencia.proyecto_dao import ProyectoDAO


def solicitar_datos(txt, value):
    while True:
        valor = input(f"{txt}: ")
        try:
            return value(valor)
        except ValueError as error:
            print(f"{txt} inválido: {error}")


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


def crear_empleado():
    while True:
        run = solicitar_datos("RUN (ej: 12345678-9)", Empleado.validar_run)
        if EmpleadoDAO.existe_run(run):
            print(f"Ya existe un empleado registrado con el RUN {run}.")
            if input("¿Intentar con otro RUN? (1: Sí / 0: Cancelar): ").strip() == "0":
                return
        else:
            break

    nombre = solicitar_datos("Nombre", Empleado.validar_nombre)
    correo = solicitar_datos("Correo", Empleado.validar_correo)
    telefono = solicitar_datos("Teléfono", Empleado.validar_telefono)
    direccion = solicitar_datos("Dirección", Empleado.validar_direccion)
    fecha_inicio_contrato = solicitar_datos("Fecha de inicio de contrato (YYYY-MM-DD)", Empleado.validar_fecha_inicio_contrato)
    salario = solicitar_datos("Salario", Empleado.validar_salario)

    empleado = Empleado(
        run=run,
        nombre=nombre,
        correo=correo,
        telefono=telefono,
        direccion=direccion,
        fecha_inicio_contrato=fecha_inicio_contrato,
        salario=salario
    )
    EmpleadoDAO.insertar(empleado)
    print(f"Empleado registrado. ID: {empleado.id} | RUN: {empleado.run}")


def listar_empleados():
    opcion = input("\n1. Listar todos los empleados\n2. Buscar empleado (ID) por RUN\n0. Volver\nOpción: ").strip()

    if opcion == "0":
        return

    if opcion == "2":
        run = solicitar_datos("Ingresa el RUN a buscar", Empleado.validar_run)
        empleado = EmpleadoDAO.buscar_por_run(run)
        if empleado is None:
            print(f"No se encontró ningún empleado con RUN {run}.")
            return

        dep = empleado.departamento.nombre if empleado.departamento else "Sin asignar"
        proyectos = ProyectoDAO.listar_proyectos_por_empleado(empleado.id)
        proys_txt = ", ".join(p.nombre for p in proyectos) if proyectos else "Sin proyectos"
        print(
            f"\nEmpleado encontrado -> ID: {empleado.id} | RUN: {empleado.run} | "
            f"Nombre: {empleado.nombre} | Correo: {empleado.correo} | "
            f"Dirección: {empleado.direccion} | Departamento: {dep} | Proyectos: {proys_txt}"
        )
        return

    if opcion == "1":
        empleados = EmpleadoDAO.listar()
        if not empleados:
            print("No hay empleados registrados.")
            return

        print("\n--- LISTA DE EMPLEADOS ---")
        for empleado in empleados:
            dep = empleado.departamento.nombre if empleado.departamento else "Sin asignar"
            proyectos = ProyectoDAO.listar_proyectos_por_empleado(empleado.id)
            proys_txt = ", ".join(p.nombre for p in proyectos) if proyectos else "Sin proyectos"
            print(
                f"ID: {empleado.id} | RUN: {empleado.run} | Nombre: {empleado.nombre} | "
                f"Correo: {empleado.correo} | Dirección: {empleado.direccion} | "
                f"Departamento: {dep} | Proyectos: {proys_txt}"
            )
        return

    print("Opción no válida.")


def modificar_empleado():
    id_empleado = solicitar_id()
    empleado_a_modificar = EmpleadoDAO.buscar_por_id(id_empleado)
    if empleado_a_modificar is None:
        print(f"No se encontró un empleado con ID {id_empleado}.")
        return

    print(
        f"Modificando empleado -> ID: {empleado_a_modificar.id} | Nombre: {empleado_a_modificar.nombre} | "
        f"Correo: {empleado_a_modificar.correo} | Teléfono: {empleado_a_modificar.telefono} | "
        f"Dirección: {empleado_a_modificar.direccion} | Salario: {empleado_a_modificar.salario}"
    )
    nuevo_nombre = solicitar_datos("Nuevo nombre", Empleado.validar_nombre)
    nuevo_correo = solicitar_datos("Nuevo correo", Empleado.validar_correo)
    nuevo_telefono = solicitar_datos("Nuevo teléfono", Empleado.validar_telefono)
    nueva_direccion = solicitar_datos("Nueva dirección", Empleado.validar_direccion)
    nuevo_salario = solicitar_datos("Nuevo salario", Empleado.validar_salario)

    empleado_a_modificar.nombre = nuevo_nombre
    empleado_a_modificar.correo = nuevo_correo
    empleado_a_modificar.telefono = nuevo_telefono
    empleado_a_modificar.direccion = nueva_direccion
    empleado_a_modificar.salario = nuevo_salario

    EmpleadoDAO.modificar(empleado_a_modificar)
    print("Empleado modificado exitosamente.")


def eliminar_empleado():
    id_empleado = solicitar_id()
    empleado_a_eliminar = EmpleadoDAO.buscar_por_id(id_empleado)
    if empleado_a_eliminar is None:
        print(f"No se encontró un empleado con ID {id_empleado}.")
        return

    confirmacion = input("¿Desea eliminar? 1-Sí  2-No: ").strip()
    if confirmacion != "1":
        print("Eliminación cancelada.")
        return

    if EmpleadoDAO.eliminar(id_empleado):
        print("Empleado eliminado exitosamente.")
    else:
        print(f"No se pudo eliminar el empleado con ID {id_empleado}.")


def asignar_departamento():
    empleados = EmpleadoDAO.listar()
    if not empleados:
        print("No hay empleados registrados.")
        return

    departamentos = DepartamentoDAO.listar()
    if not departamentos:
        print("No hay departamentos registrados. Crea uno primero.")
        return

    print("\n--- EMPLEADOS ---")
    for emp in empleados:
        dep_actual = emp.departamento.nombre if emp.departamento else "Sin asignar"
        print(f"ID: {emp.id} | {emp.nombre} (Departamento: {dep_actual})")

    while True:
        texto_id = input("ID del empleado: ").strip()
        if texto_id.isdigit() and int(texto_id) > 0:
            id_emp = int(texto_id)
            break
        print("Ingresa un ID numérico válido mayor que 0.")

    empleado = next((e for e in empleados if e.id == id_emp), None)
    if empleado is None:
        print(f"No se encontró un empleado con ID {id_emp}.")
        return

    print("\n--- DEPARTAMENTOS DISPONIBLES ---")
    for dep in departamentos:
        print(f"ID: {dep.id} | {dep.nombre}")
    print("ID: 0 | Quitar departamento (Sin asignar)")

    while True:
        opcion = input("ID del departamento a asignar: ").strip()
        if opcion == "0":
            empleado.departamento = None
            break
        if opcion.isdigit():
            dep_elegido = next((d for d in departamentos if d.id == int(opcion)), None)
            if dep_elegido is not None:
                empleado.departamento = dep_elegido
                dep_elegido.agregar_empleado(empleado)
                break
        print("ID inválido. Elige un número de la lista o 0.")

    EmpleadoDAO.modificar(empleado)
    nombre_dep = empleado.departamento.nombre if empleado.departamento else "Sin asignar"
    print(f"Departamento '{nombre_dep}' asignado correctamente a {empleado.nombre}.")


def asignar_proyecto():
    empleados = EmpleadoDAO.listar()
    if not empleados:
        print("No hay empleados registrados.")
        return

    proyectos = ProyectoDAO.listar()
    if not proyectos:
        print("No hay proyectos registrados. Crea uno primero.")
        return

    print("\n--- EMPLEADOS ---")
    for emp in empleados:
        proyectos_emp = ProyectoDAO.listar_proyectos_por_empleado(emp.id)
        nombres_proy = ", ".join(p.nombre for p in proyectos_emp) if proyectos_emp else "Sin proyectos"
        print(f"ID: {emp.id} | {emp.nombre} (Proyectos: {nombres_proy})")

    while True:
        texto_id = input("ID del empleado: ").strip()
        if texto_id.isdigit() and int(texto_id) > 0:
            id_emp = int(texto_id)
            break
        print("Ingresa un ID numérico válido mayor que 0.")

    empleado = next((e for e in empleados if e.id == id_emp), None)
    if empleado is None:
        print(f"No se encontró un empleado con ID {id_emp}.")
        return

    proyectos_actuales = ProyectoDAO.listar_proyectos_por_empleado(empleado.id)
    ids_actuales = {p.id for p in proyectos_actuales}

    print(f"\nProyectos actuales de {empleado.nombre}:")
    if proyectos_actuales:
        for p in proyectos_actuales:
            print(f"  - ID: {p.id} | {p.nombre}")
    else:
        print("  (Ninguno)")

    print("\n--- TODOS LOS PROYECTOS ---")
    for proy in proyectos:
        marca = " [Ya asignado]" if proy.id in ids_actuales else ""
        print(f"ID: {proy.id} | {proy.nombre}{marca}")

    accion = input("\n¿Qué deseas hacer? (1: Asignar proyecto | 2: Quitar proyecto | 0: Cancelar): ").strip()
    if accion == "0":
        return

    if accion == "1":
        opcion = input("ID del proyecto a asignar: ").strip()
        if opcion.isdigit():
            proy_elegido = next((p for p in proyectos if p.id == int(opcion)), None)
            if proy_elegido is not None:
                ProyectoDAO.asignar_empleado(empleado.id, proy_elegido.id)

                # Si el proyecto aún no tiene departamento y el empleado sí, lo vincula
                if proy_elegido.departamento_id is None and empleado.departamento is not None:
                    proy_elegido.departamento_id = empleado.departamento.id
                    ProyectoDAO.modificar(proy_elegido)

                print(f"Proyecto '{proy_elegido.nombre}' asignado a {empleado.nombre}.")
                return
        print("ID de proyecto inválido.")

    elif accion == "2":
        if not proyectos_actuales:
            print("Este empleado no tiene proyectos para quitar.")
            return
        opcion = input("ID del proyecto a quitar: ").strip()
        if opcion.isdigit() and int(opcion) in ids_actuales:
            ProyectoDAO.quitar_empleado(empleado.id, int(opcion))
            print("Proyecto desvinculado correctamente.")
            return
        print("ID inválido o el empleado no pertenece a ese proyecto.")
    else:
        print("Opción no válida.")


def menu_empleados():
    while True:
        print("\n1. Registrar\n2. Listar\n3. Modificar\n4. Eliminar\n5. Asignar Departamento\n6. Asignar Proyecto\n0. Salir")
        opcion = input("Opción: ").strip()
        if opcion == "1":
            crear_empleado()
        elif opcion == "2":
            listar_empleados()
        elif opcion == "3":
            modificar_empleado()
        elif opcion == "4":
            eliminar_empleado()
        elif opcion == "5":
            asignar_departamento()
        elif opcion == "6":
            asignar_proyecto()
        elif opcion == "0":
            break
        else:
            print("Presione un número válido o 0 para salir.")