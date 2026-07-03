from datetime import datetime

from models.constantes import TipoConsulta


class SignosVitales:
    """RN-17: toda consulta debe registrar los signos vitales del paciente."""

    def __init__(self, peso_kg: float, presion_mmhg: str, temperatura_c: float,
                 frecuencia_cardiaca_bpm: int, consulta_id: int = None, id: int = None):
        if peso_kg is None or not presion_mmhg or temperatura_c is None or frecuencia_cardiaca_bpm is None:
            raise ValueError(
                "Los signos vitales requieren peso, presion, temperatura y frecuencia cardiaca."
            )
        self.id = id
        self.consulta_id = consulta_id
        self.peso_kg = peso_kg
        self.presion_mmhg = presion_mmhg
        self.temperatura_c = temperatura_c
        self.frecuencia_cardiaca_bpm = frecuencia_cardiaca_bpm

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "consulta_id": self.consulta_id,
            "peso_kg": self.peso_kg,
            "presion_mmhg": self.presion_mmhg,
            "temperatura_c": self.temperatura_c,
            "frecuencia_cardiaca_bpm": self.frecuencia_cardiaca_bpm,
        }


class ConsultaAdjunta:
    """RN-18: archivos adjuntos asociados a una consulta (examenes, imagenes, etc.)."""

    def __init__(self, nombre_archivo: str, ruta_archivo: str, tipo_adjunto: str,
                 consulta_id: int = None, id: int = None):
        if not nombre_archivo or not ruta_archivo:
            raise ValueError("El adjunto requiere nombre_archivo y ruta_archivo.")
        self.id = id
        self.consulta_id = consulta_id
        self.nombre_archivo = nombre_archivo
        self.ruta_archivo = ruta_archivo
        self.tipo_adjunto = tipo_adjunto

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "consulta_id": self.consulta_id,
            "nombre_archivo": self.nombre_archivo,
            "ruta_archivo": self.ruta_archivo,
            "tipo_adjunto": self.tipo_adjunto,
        }


class Consulta:
    """
    RN-16: solo se crea si la cita esta ATENDIDA (se valida en app.py antes de crearla).
    RN-17: tipo_consulta, diagnostico, observaciones y signos vitales son obligatorios.
    RN-19: cada consulta pertenece a una unica cita.
    """

    def __init__(self, cita_id: int, tipo_consulta: str, diagnostico_cie10: str,
                 observaciones: str, signos_vitales: SignosVitales, tratamiento: str = None,
                 id: int = None):
        if tipo_consulta not in TipoConsulta.OPCIONES:
            raise ValueError(f"tipo_consulta invalido: {tipo_consulta}")
        if not diagnostico_cie10 or not observaciones:
            raise ValueError("La consulta requiere diagnostico y observaciones.")
        if signos_vitales is None:
            raise ValueError("La consulta requiere signos vitales.")
        self.id = id
        self.cita_id = cita_id
        self.tipo_consulta = tipo_consulta
        self.diagnostico_cie10 = diagnostico_cie10
        self.observaciones = observaciones
        self.tratamiento = tratamiento
        self.fecha = datetime.now()
        self.signos_vitales = signos_vitales
        self.adjuntos: list[ConsultaAdjunta] = []

    def adjuntar_archivo(self, adjunto: ConsultaAdjunta) -> None:
        adjunto.consulta_id = self.id
        self.adjuntos.append(adjunto)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "cita_id": self.cita_id,
            "tipo_consulta": self.tipo_consulta,
            "diagnostico_cie10": self.diagnostico_cie10,
            "observaciones": self.observaciones,
            "tratamiento": self.tratamiento,
            "fecha": self.fecha.isoformat(),
            "signos_vitales": self.signos_vitales.to_dict(),
            "adjuntos": [a.to_dict() for a in self.adjuntos],
        }
