from datetime import date, time

from models.constantes import DiaSemana, dia_de_la_semana


class HorarioDoctor:
    """RN-8/RN-9/RN-10: horario de atencion de un medico, sin solapamientos."""

    def __init__(self, doctor_id: int, dia: str, hora_inicio: time, hora_fin: time,
                 disponible: bool = True, id: int = None):
        if dia not in DiaSemana.OPCIONES:
            raise ValueError(f"dia invalido: {dia}")
        if hora_inicio >= hora_fin:
            raise ValueError("hora_inicio debe ser anterior a hora_fin.")
        self.id = id
        self.doctor_id = doctor_id
        self.dia = dia
        self.hora_inicio = hora_inicio
        self.hora_fin = hora_fin
        self.disponible = disponible

    def se_solapa_con(self, otro: "HorarioDoctor") -> bool:
        """RN-9: dos horarios del mismo medico y dia no pueden superponerse."""
        if self.dia != otro.dia:
            return False
        return self.hora_inicio < otro.hora_fin and otro.hora_inicio < self.hora_fin

    def esta_disponible(self, fecha: date, hora: time) -> bool:
        """RN-10: una cita solo puede agendarse dentro del horario del medico."""
        if not self.disponible:
            return False
        if dia_de_la_semana(fecha) != self.dia:
            return False
        return self.hora_inicio <= hora < self.hora_fin

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "doctor_id": self.doctor_id,
            "dia": self.dia,
            "hora_inicio": self.hora_inicio.isoformat(),
            "hora_fin": self.hora_fin.isoformat(),
            "disponible": self.disponible,
        }
