import requests
from dominio.indicador import Indicador

URL_INDICADORES = "https://api.boostr.cl/economy/indicators.json"


def extraer_indicador(datos: dict, codigo: str = "uf") -> Indicador:
    if not isinstance(datos, dict):
        raise ValueError("La respuesta JSON no tiene el formato esperado.")

    codigo_limpio = Indicador.validar_codigo(codigo)

    # Formato 1: Estructura estándar de api.boostr.cl -> {"status": "success", "data": {"uf": {"date": ..., "value": ...}}}
    data = datos.get("data")
    if isinstance(data, dict) and codigo_limpio in data and isinstance(data[codigo_limpio], dict):
        item = data[codigo_limpio]
        fecha = item.get("date") or item.get("fecha")
        valor = item.get("value") if "value" in item else item.get("valor")
        return Indicador(codigo=codigo_limpio, fecha=fecha, valor=valor)

    # Formato 2: Estructura con serie -> {"codigo": "uf", "serie": [{"fecha": ..., "valor": ...}]}
    serie = datos.get("serie")
    if isinstance(serie, list) and len(serie) > 0 and isinstance(serie[0], dict):
        primero = serie[0]
        cod = datos.get("codigo", codigo_limpio)
        return Indicador(codigo=cod, fecha=primero.get("fecha"), valor=primero.get("valor"))

    raise ValueError(f"No se encontró el indicador '{codigo_limpio}' en la respuesta externa.")


def obtener_indicador_externo(codigo: str = "uf", url: str = URL_INDICADORES) -> Indicador:
    respuesta = requests.get(url, timeout=(3, 5))
    respuesta.raise_for_status()
    datos = respuesta.json()
    return extraer_indicador(datos, codigo=codigo)