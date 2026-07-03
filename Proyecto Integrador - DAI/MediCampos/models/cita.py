from datetime import date, time

from models.constantes import EstadoCita, TipoConsulta

# RN-13: a que estados puede pasar una cita segun el estado en el que esta.
TRANSICIONES_VALIDAS = {
    EstadoCita.PENDIENTE: [EstadoCita.CONFIRMADA, EstadoCita.CANCELADA],
    EstadoCita.CONFIRMADA: [EstadoCita.ATENDIDA, EstadoCita.CANCELADA],
    EstadoCita.ATENDIDA: [],
    EstadoCita.CANCELADA: [],
}


class Cita:
    """RN-11 a RN-15: unicidad por medico/fecha/hora y flujo de estados."""

    def __init__(self, paciente_id: int, doctor_id: int, fecha: date, hora: time,
                 tipo_consulta: str, motivo: str, id: int = None):
        if tipo_consulta not in TipoConsulta.OPCIONES:
            raise ValueError(f"tipo_consulta invalido: {tipo_consulta}")
        if not motivo:
            raise ValueError("La cita requiere un motivo.")
        self.id = id
        self.paciente_id = paciente_id
        self.doctor_id = doctor_id
        self.fecha = fecha
        self.hora = hora
        self.tipo_consulta = tipo_consulta
        self.motivo = motivo
        self.estado = EstadoCita.PENDIENTE  # RN-12

    def _cambiar_estado(self, nuevo_estado: str) -> None:
        estados_permitidos = TRANSICIONES_VALIDAS[self.estado]
        if nuevo_estado not in estados_permitidos:
            raise ValueError(f"No se puede pasar una cita de {self.estado} a {nuevo_estado}.")
        self.estado = nuevo_estado

    def confirmar(self) -> None:
        self._cambiar_estado(EstadoCita.CONFIRMADA)

    def cancelar(self) -> None:
        # RN-14: una cita cancelada no podra atenderse ni generar consulta (queda cubierto
        # porque desde CANCELADA no hay transiciones posibles en TRANSICIONES_VALIDAS).
        self._cambiar_estado(EstadoCita.CANCELADA)

    def marcar_atendida(self) -> None:
        # RN-15: una cita atendida no puede modificarse ni reprogramarse (tampoco tiene
        # transiciones de salida en TRANSICIONES_VALIDAS).
        self._cambiar_estado(EstadoCita.ATENDIDA)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "paciente_id": self.paciente_id,
            "doctor_id": self.doctor_id,
            "fecha": self.fecha.isoformat(),
            "hora": self.hora.isoformat(),
            "tipo_consulta": self.tipo_consulta,
            "motivo": self.motivo,
            "estado": self.estado,
        }
