from datetime import datetime


class DetalleReceta:
    """
    Un medicamento dentro de una receta. 'cantidad' es la cantidad que se
    descuenta del inventario (RN-23/RN-24).
    """

    def __init__(self, medicamento_id: int, dosis: str, frecuencia: str, duracion: str,
                 cantidad: int, indicaciones_especiales: str = None,
                 receta_id: int = None, id: int = None):
        if not medicamento_id or not dosis or not frecuencia or not duracion:
            raise ValueError("El detalle de receta requiere medicamento, dosis, frecuencia y duracion.")
        if not cantidad or cantidad <= 0:
            raise ValueError("La cantidad del medicamento debe ser mayor a cero.")
        self.id = id
        self.receta_id = receta_id
        self.medicamento_id = medicamento_id
        self.dosis = dosis
        self.frecuencia = frecuencia
        self.duracion = duracion
        self.cantidad = cantidad
        self.indicaciones_especiales = indicaciones_especiales

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "receta_id": self.receta_id,
            "medicamento_id": self.medicamento_id,
            "dosis": self.dosis,
            "frecuencia": self.frecuencia,
            "duracion": self.duracion,
            "cantidad": self.cantidad,
            "indicaciones_especiales": self.indicaciones_especiales,
        }


class Receta:
    """
    RN-20: cada receta pertenece a una unica consulta (consulta_id).
    RN-21: no puede emitirse sin al menos un medicamento -> agregar_medicamento().
    """

    def __init__(self, consulta_id: int, id: int = None):
        self.id = id
        self.consulta_id = consulta_id
        self.fecha_emision = datetime.now()
        self.detalles: list[DetalleReceta] = []

    def agregar_medicamento(self, detalle: DetalleReceta) -> None:
        detalle.receta_id = self.id
        self.detalles.append(detalle)

    def validar_para_emision(self) -> None:
        # RN-21
        if not self.detalles:
            raise ValueError("No se puede emitir una receta sin al menos un medicamento.")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "consulta_id": self.consulta_id,
            "fecha_emision": self.fecha_emision.isoformat(),
            "detalles": [d.to_dict() for d in self.detalles],
        }
