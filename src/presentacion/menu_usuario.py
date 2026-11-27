from servicios.autenticacion import autenticar, registrar_usuario, cambiar_clave_obligatoria
from persistencia.empleado_dao import EmpleadoDAO
from persistencia.usuario_dao import UsuarioDAO
from dominio.usuario import Usuario
from getpass import getpass


def solicitar_login():
    nombre_usuario = input("Usuario: ").strip()
    clave = getpass("Contraseña: ").strip()

    try:
        sesion = autenticar(nombre_usuario, clave)
    except ValueError as error:
        print(f"Error de validación: {error}")
        return None

    if sesion is None:
        print("Credenciales incorrectas.")
        return None

    if sesion.get("debe_cambiar_clave"):
        print("\nDebes cambiar tu contraseña temporal antes de continuar.")
        while True:
            nueva_clave = getpass("Nueva contraseña: ").strip()
            confirmacion = getpass("Confirmar nueva contraseña: ").strip()
            if nueva_clave != confirmacion:
                print("Las contraseñas no coinciden. Intenta nuevamente.")
                continue
            try:
                cambiar_clave_obligatoria(sesion["id"], clave, nueva_clave)
                sesion["debe_cambiar_clave"] = False
                print("Contraseña actualizada correctamente.")
                break
            except ValueError as error:
                print(f"Contraseña inválida: {error}")

    return sesion


def registrar_cuenta_menu():
    print("\n=== REGISTRAR CUENTA DE USUARIO ===")

    while True:
        texto_id = input("ID del empleado a vincular (0 para cancelar): ").strip()
        if texto_id == "0":
            return
        if not texto_id.isdigit() or int(texto_id) <= 0:
            print("Ingresa un ID numérico positivo.")
            continue

        empleado_id = int(texto_id)
        empleado = EmpleadoDAO.buscar_por_id(empleado_id)
        if empleado is None:
            print(f"No existe ningún empleado con ID {empleado_id}.")
            continue
        if UsuarioDAO.buscar_por_empleado_id(empleado_id) is not None:
            print(f"El empleado {empleado.nombre} ya tiene una cuenta asociada.")
            continue
        print(f"Empleado seleccionado: {empleado.nombre} ({empleado.run})")
        break

    while True:
        nombre_usuario = input("Nombre de usuario: ").strip()
        try:
            nombre_limpio = Usuario.normalizar_usuario(nombre_usuario)
            if UsuarioDAO.buscar_por_nombre(nombre_limpio) is not None:
                print("Ese nombre de usuario ya está en uso.")
                continue
            break
        except ValueError as error:
            print(f"Usuario inválido: {error}")

    while True:
        clave_plana = getpass("Contraseña temporal: ").strip()
        try:
            Usuario.validar_clave(clave_plana)
            break
        except ValueError as error:
            print(f"Contraseña inválida: {error}")

    while True:
        opcion_rol = input("Tipo de cuenta (1: Empleado | 2: Administrador): ").strip()
        if opcion_rol == "1":
            rol = "empleado"
            break
        if opcion_rol == "2":
            rol = "admin"
            break
        print("Opción no válida. Elige 1 o 2.")

    try:
        usuario = registrar_usuario(
            nombre_usuario=nombre_limpio,
            clave=clave_plana,
            empleado_id=empleado_id,
            debe_cambiar_clave=True,
            rol=rol
        )
        print(f"Cuenta '{usuario.nombre_usuario}' creada correctamente con rol '{usuario.rol}'.")
    except ValueError as error:
        print(f"No se pudo registrar la cuenta: {error}")