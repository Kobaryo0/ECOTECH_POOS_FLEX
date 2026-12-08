from persistencia.crear_bd import crear_tablas
from presentacion.menu_departamento import menu_departamentos
from presentacion.menu_empleado import menu_empleados
from presentacion.menu_proyecto import menu_proyectos
from presentacion.menu_reporte import menu_reportes
from presentacion.menu_usuario import solicitar_login, registrar_cuenta_menu
from servicios.permisos import exigir_admin, consultar_mi_ficha
from presentacion.menu_indicador import menu_indicadores
from presentacion.registrar_tiempo import menu_tiempo


def mostrar_mi_ficha(usuario_actual):
    try:
        empleado = consultar_mi_ficha(usuario_actual)
        print("\n=== MI FICHA DE EMPLEADO ===")
        print(f"ID Empleado : {empleado.id}")
        print(f"RUN         : {empleado.run}")
        print(f"Nombre      : {empleado.nombre}")
        print(f"Correo      : {empleado.correo}")
        print(f"Teléfono    : {empleado.telefono}")
        if hasattr(empleado, "direccion"):
            print(f"Dirección   : {empleado.direccion}")
        print(f"Contrato    : {empleado.fecha_inicio_contrato}")
    except (PermissionError, LookupError) as error:
        print(f"Acceso denegado: {error}")


def menu_principal(usuario_actual):
    while True:
        rol = usuario_actual.get("rol", "empleado")
        print(f"\n=== MENÚ PRINCIPAL ({usuario_actual['nombre_usuario']} | Rol: {rol}) ===")

        if rol == "admin":
            print("1. Gestión de Empleados")
            print("2. Gestión de Departamentos")
            print("3. Gestión de Proyectos")
            print("4. Generar informes")
            print("5. Registrar cuenta de usuario")
        else:
            print("3. Proyectos (Listar / Resumen de horas)")

        print("6. Consultar mi ficha")
        print("7. Indicadores económicos (UF / Dólar)")
        print("8. Registro de tiempo trabajado")
        print("0. Cerrar sesión")

        opcion = input("Opción: ").strip()

        try:
            if opcion == "1":
                exigir_admin(usuario_actual)
                menu_empleados()
            elif opcion == "2":
                exigir_admin(usuario_actual)
                menu_departamentos()
            elif opcion == "3":
                menu_proyectos(usuario_actual)
            elif opcion == "4":
                exigir_admin(usuario_actual)
                menu_reportes()
            elif opcion == "5":
                exigir_admin(usuario_actual)
                registrar_cuenta_menu()
            elif opcion == "6":
                mostrar_mi_ficha(usuario_actual)
            elif opcion == "7":
                menu_indicadores(usuario_actual)
            elif opcion == "8":
                menu_tiempo(usuario_actual)
            elif opcion == "0":
                print("Cerrando sesión...")
                break
            else:
                print("Opción no válida.")
        except PermissionError as error:
            print(f"\n[BLOQUEADO] {error}")


def main():
    crear_tablas()

    while True:
        print("\n=== BIENVENIDO A ECOTECH ===")
        print("1. Iniciar sesión (Login)")
        print("2. Salir")

        opcion = input("Opción: ").strip()

        if opcion == "1":
            usuario_actual = solicitar_login()
            if usuario_actual is not None:
                print(f"\nSesión activa: {usuario_actual['nombre_usuario']} (Rol: {usuario_actual['rol']})")
                menu_principal(usuario_actual)
                usuario_actual = None
        elif opcion == "2":
            print("Saliendo del sistema...")
            break
        else:
            print("Opción no válida. Elige 1 o 2.")


if __name__ == "__main__":
    main()