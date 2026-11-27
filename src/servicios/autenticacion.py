import bcrypt
from dominio.usuario import Usuario
from persistencia.usuario_dao import UsuarioDAO

MAX_BYTES_BCRYPT = 72


def crear_hash(clave):
    clave = Usuario.validar_clave(clave)
    clave_bytes = clave.encode("utf-8")
    if len(clave_bytes) > MAX_BYTES_BCRYPT:
        raise ValueError("Máximo 72 bytes UTF-8 para bcrypt.")
    return bcrypt.hashpw(
        clave_bytes, bcrypt.gensalt()
    ).decode("utf-8")


def registrar_usuario(nombre_usuario, clave, empleado_id, debe_cambiar_clave=True, rol="empleado"):
    nombre_limpio = Usuario.normalizar_usuario(nombre_usuario)

    if UsuarioDAO.buscar_por_nombre(nombre_limpio) is not None:
        raise ValueError("El nombre de usuario ya está en uso.")
    if UsuarioDAO.buscar_por_empleado_id(empleado_id) is not None:
        raise ValueError("Este empleado ya tiene una cuenta asociada.")

    password_hash = crear_hash(clave)
    nuevo_usuario = Usuario(
        nombre_usuario=nombre_limpio,
        password_hash=password_hash,
        empleado_id=empleado_id,
        debe_cambiar_clave=debe_cambiar_clave,
        rol=rol
    )
    return UsuarioDAO.insertar(nuevo_usuario)


def autenticar(nombre, clave):
    nombre = Usuario.normalizar_usuario(nombre)
    if not isinstance(clave, str):
        return None
    datos = clave.encode("utf-8")
    if not 0 < len(datos) <= MAX_BYTES_BCRYPT:
        return None
    cuenta = UsuarioDAO.buscar_por_nombre(nombre)
    if cuenta is None:
        return None
    if not bcrypt.checkpw(datos, cuenta.password_hash.encode("utf-8")):
        return None
    return {
        "id": cuenta.id,
        "empleado_id": cuenta.empleado_id,
        "nombre_usuario": cuenta.nombre_usuario,
        "debe_cambiar_clave": cuenta.debe_cambiar_clave,
        "rol": cuenta.rol
    }


def cambiar_clave_obligatoria(usuario_id: int, clave_actual: str, nueva_clave: str) -> None:
    if clave_actual == nueva_clave:
        raise ValueError("La nueva contraseña debe ser diferente a la temporal.")
    nuevo_hash = crear_hash(nueva_clave)
    UsuarioDAO.actualizar_clave(usuario_id, nuevo_hash)