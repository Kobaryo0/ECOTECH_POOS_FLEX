from datetime import date
from decimal import Decimal


class Indicador:
    CODIGOS_PERMITIDOS = ("uf", "dolar")

    def __init__(self, codigo: str, fecha: str, valor: float):
        self.codigo = self.validar_codigo(codigo)
        self.fecha = self.validar_fecha(fecha)
        self.valor = self.validar_valor(valor)

    @classmethod
    def validar_codigo(cls, codigo: str) -> str:
        if not isinstance(codigo, str):
            raise ValueError("El código del indicador debe ser texto.")
        codigo_limpio = codigo.strip().lower()
        if codigo_limpio not in cls.CODIGOS_PERMITIDOS:
            raise ValueError(f"Código no permitido: '{codigo}'. Use 'uf' o 'dolar'.")
        return codigo_limpio

    @classmethod
    def validar_fecha(cls, fecha: str) -> str:
        if not isinstance(fecha, str) or len(fecha.strip()) < 10:
            raise ValueError("La fecha del indicador es inválida.")
        fecha_iso = fecha.strip()[:10]
        try:
            date.fromisoformat(fecha_iso)
        except ValueError as error:
            raise ValueError(f"Formato de fecha inválido ({fecha_iso}). Se espera YYYY-MM-DD.") from error
        return fecha_iso

    @classmethod
    def validar_valor(cls, valor) -> float:
        if isinstance(valor, bool) or not isinstance(valor, (int, float, Decimal)):
            raise ValueError("El valor del indicador debe ser numérico.")
        valor_float = float(valor)
        if valor_float <= 0:
            raise ValueError("El valor del indicador debe ser mayor que cero.")
        return valor_float

    def __str__(self) -> str:
        return f"[{self.codigo.upper()}] Fecha: {self.fecha} | Valor: ${self.valor:,.2f}"