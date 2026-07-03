from datetime import date, datetime


class Reporte:
    """
    RN-27: solo lo genera un Administrador (se valida en app.py).
    RN-28: rango de fechas valido.
    """

    def __init__(self, tipo: str, fecha_inicio: date, fecha_fin: date, generado_por: int, id: int = None):
        if fecha_inicio > fecha_fin:
            raise ValueError("fecha_inicio no puede ser posterior a fecha_fin.")
        self.id = id
        self.tipo = tipo
        self.fecha_inicio = fecha_inicio
        self.fecha_fin = fecha_fin
        self.generado_por = generado_por
        self.fecha_generacion = datetime.now()
        self.datos: list[dict] = []

    def cargar_datos(self, filas: list[dict]) -> None:
        self.datos = filas

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "tipo": self.tipo,
            "fecha_inicio": self.fecha_inicio.isoformat(),
            "fecha_fin": self.fecha_fin.isoformat(),
            "generado_por": self.generado_por,
            "fecha_generacion": self.fecha_generacion.isoformat(),
            "datos": self.datos,
        }
