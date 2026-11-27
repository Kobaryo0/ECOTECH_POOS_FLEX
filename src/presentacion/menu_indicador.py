from servicios.indicadores import actualizar_indicador, consultar_indicador_local


def mostrar_indicador(indicador, origen: str):
    if indicador is None:
        print("\nNo hay información disponible ni respaldo guardado en la base de datos.")
        return

    etiqueta_origen = "API externa (guardado en BD)" if origen == "api" else "Respaldo local (BD)"
    print("\n=== INDICADOR ECONÓMICO ===")
    print(f"Código : {indicador.codigo.upper()}")
    print(f"Fecha  : {indicador.fecha}")
    print(f"Valor  : ${indicador.valor:,.2f}")
    print(f"Origen : {etiqueta_origen}")


def menu_indicadores(usuario_actual: dict):
    rol = usuario_actual.get("rol", "empleado")

    while True:
        print("\n=== INDICADORES ECONÓMICOS (UF / DÓLAR) ===")
        print("1. Consultar UF guardada (local)")
        print("2. Consultar Dólar guardado (local)")
        if rol == "admin":
            print("3. Actualizar UF desde API externa (Admin)")
            print("4. Actualizar Dólar desde API externa (Admin)")
            print("5. Simular falla de API externa en UF (Admin)")
        print("0. Volver al menú principal")

        opcion = input("Opción: ").strip()

        try:
            if opcion == "1":
                ind = consultar_indicador_local(usuario_actual, "uf")
                mostrar_indicador(ind, "respaldo")
            elif opcion == "2":
                ind = consultar_indicador_local(usuario_actual, "dolar")
                mostrar_indicador(ind, "respaldo")
            elif opcion == "3":
                ind, origen = actualizar_indicador(usuario_actual, "uf")
                mostrar_indicador(ind, origen)
            elif opcion == "4":
                ind, origen = actualizar_indicador(usuario_actual, "dolar")
                mostrar_indicador(ind, origen)
            elif opcion == "5":
                ind, origen = actualizar_indicador(
                    usuario_actual,
                    "uf",
                    url_override="https://api.boostr.cl/economy/url_inexistente_prueba.json"
                )
                print("\n[AVISO] Falló la conexión con el proveedor externo. Usando respaldo local:")
                mostrar_indicador(ind, origen)
            elif opcion == "0":
                break
            else:
                print("Opción no válida.")
        except PermissionError as error:
            print(f"\n[BLOQUEADO] {error}")
        except Exception as error:
            print(f"\n[ERROR] No se pudo completar la operación en la BD: {error}")