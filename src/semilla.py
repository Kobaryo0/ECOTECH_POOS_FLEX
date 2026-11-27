from datetime import date
from dominio.empleado import Empleado
from persistencia.crear_bd import crear_tablas  # <-- crear_bd (no crear_db)
from persistencia.empleado_dao import EmpleadoDAO
from persistencia.usuario_dao import UsuarioDAO
from servicios.autenticacion import registrar_usuario

def construir_run(numero: int) -> str:
    """Calcula el dígito verificador módulo 11 exacto para cualquier número base."""
    suma = 0
    multiplicador = 2
    for digito in reversed(str(numero)):
        suma += int(digito) * multiplicador
        multiplicador = 2 if multiplicador == 7 else multiplicador + 1
    resto = 11 - (suma % 11)
    dv = "0" if resto == 11 else ("K" if resto == 10 else str(resto))
    return f"{numero}-{dv}"


DATOS_EMPLEADOS = [
    (12345678, "Camila Rojas", "camila.rojas@ecotech.cl", "912345671", "2024-01-15"),
    (13456789, "Matías Soto", "matias.soto@ecotech.cl", "912345672", "2024-02-01"),
    (14567890, "Valentina Muñoz", "valentina.munoz@ecotech.cl", "912345673", "2024-02-19"),
    (15678901, "Sebastián Díaz", "sebastian.diaz@ecotech.cl", "912345674", "2024-03-04"),
    (16789012, "Francisca Pérez", "francisca.perez@ecotech.cl", "912345675", "2024-03-18"),
    (17890123, "Nicolás González", "nicolas.gonzalez@ecotech.cl", "912345676", "2024-04-02"),
    (18901234, "Constanza Silva", "constanza.silva@ecotech.cl", "912345677", "2024-04-15"),
    (19012345, "Diego Contreras", "diego.contreras@ecotech.cl", "912345678", "2024-05-06"),
    (20123456, "Javiera Morales", "javiera.morales@ecotech.cl", "912345679", "2024-05-20"),
    (21234567, "Benjamín Herrera", "benjamin.herrera@ecotech.cl", "923456780", "2024-06-03"),
    (11223344, "Catalina Vargas", "catalina.vargas@ecotech.cl", "923456781", "2024-06-17"),
    (12233445, "Joaquín Castro", "joaquin.castro@ecotech.cl", "923456782", "2024-07-01"),
    (13344556, "Isidora Araya", "isidora.araya@ecotech.cl", "923456783", "2024-07-15"),
    (14455667, "Vicente Fuentes", "vicente.fuentes@ecotech.cl", "923456784", "2024-08-05"),
    (15566778, "Fernanda Núñez", "fernanda.nunez@ecotech.cl", "923456785", "2024-08-19"),
    (16677889, "Tomás Espinoza", "tomas.espinoza@ecotech.cl", "923456786", "2024-09-02"),
    (17788990, "Antonia Reyes", "antonia.reyes@ecotech.cl", "923456787", "2024-09-16"),
    (18899001, "Martín Gutiérrez", "martin.gutierrez@ecotech.cl", "923456788", "2024-10-07"),
    (19900112, "Sofía Navarro", "sofia.navarro@ecotech.cl", "923456789", "2024-10-21"),
    (20998877, "Lucas Carrasco", "lucas.carrasco@ecotech.cl", "934567890", "2024-11-04"),
]


def cargar_semilla():
    crear_tablas()
    creados = 0
    omitidos = 0
    primer_empleado = None

    for num_run, nombre, correo, telefono, fecha_str in DATOS_EMPLEADOS:
        run = construir_run(num_run)
        existente = EmpleadoDAO.buscar_por_run(run)
        if existente is not None:
            omitidos += 1
            if primer_empleado is None:
                primer_empleado = existente
            continue

        empleado = Empleado(
            run=run,
            nombre=nombre,
            correo=correo,
            telefono=telefono,
            fecha_inicio_contrato=date.fromisoformat(fecha_str),
            salario=500000
        )
        insertado = EmpleadoDAO.insertar(empleado)
        if primer_empleado is None:
            primer_empleado = insertado
        creados += 1

    if UsuarioDAO.buscar_por_nombre("admin") is None and primer_empleado is not None:
        registrar_usuario("admin", "admin1", primer_empleado.id, debe_cambiar_clave=False, rol="admin")
        estado_admin = "Creado (admin / admin1)"
    else:
        estado_admin = "Ya existente"

    segundo_empleado = EmpleadoDAO.buscar_por_run(construir_run(13456789))
    if UsuarioDAO.buscar_por_nombre("ana") is None and segundo_empleado is not None:
        registrar_usuario("ana", "ana123", segundo_empleado.id, debe_cambiar_clave=False, rol="empleado")
        estado_empleado = "Creado (ana / ana123)"
    else:
        estado_empleado = "Ya existente"

    print(
        f"Semilla finalizada -> Empleados creados: {creados} | "
        f"Ya existentes: {omitidos} | Admin: {estado_admin} | Empleado: {estado_empleado}"
    )


if __name__ == "__main__":
    cargar_semilla()