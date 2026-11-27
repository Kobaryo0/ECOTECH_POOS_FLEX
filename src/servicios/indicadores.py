import requests
from persistencia.indicador_dao import IndicadorDAO
from servicios.api_indicadores import obtener_indicador_externo
from servicios.permisos import exigir_admin, exigir_sesion


def actualizar_indicador(sesion: dict, codigo: str = "uf", url_override: str | None = None):
    exigir_admin(sesion)
    try:
        if url_override:
            indicador = obtener_indicador_externo(codigo=codigo, url=url_override)
        else:
            indicador = obtener_indicador_externo(codigo=codigo)
    except (requests.RequestException, ValueError):
        respaldo = IndicadorDAO.ultimo(codigo)
        return respaldo, "respaldo"

    IndicadorDAO.guardar(indicador)
    return indicador, "api"


def consultar_indicador_local(sesion: dict, codigo: str = "uf"):
    exigir_sesion(sesion)
    return IndicadorDAO.ultimo(codigo)