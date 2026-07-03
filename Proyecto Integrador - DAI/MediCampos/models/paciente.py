from datetime import date


class Paciente:
    """
    RN-4: DUI unico (se valida en app.py antes de crear el paciente).
    RN-5: campos minimos obligatorios.
    RN-6: no se elimina fisicamente si tiene historial -> se usa 'activo'.
    """

    def __init__(self, dui: str, nombre: str, apellido: str, fecha_nacimiento: date,
                 telefono: str, direccion: str, antecedentes_alergicos: str = None,
                 id: int = None):
        campos_obligatorios = [dui, nombre, apellido, fecha_nacimiento, telefono, direccion]
        if not all(campos_obligatorios):
            raise ValueError(
                "El paciente requiere como minimo: DUI, nombre, apellido, "
                "fecha de nacimiento, telefono y direccion."
            )
        self.id = id
        self.dui = dui.strip()
        self.nombre = nombre.strip()
        self.apellido = apellido.strip()
        self.fecha_nacimiento = fecha_nacimiento
        self.telefono = telefono.strip()
        self.direccion = direccion.strip()
        self.antecedentes_alergicos = antecedentes_alergicos
        self.activo = True

    def desactivar(self) -> None:
        self.activo = False

    def nombre_completo(self) -> str:
        return f"{self.nombre} {self.apellido}"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "dui": self.dui,
            "nombre": self.nombre,
            "apellido": self.apellido,
            "fecha_nacimiento": self.fecha_nacimiento.isoformat(),
            "telefono": self.telefono,
            "direccion": self.direccion,
            "antecedentes_alergicos": self.antecedentes_alergicos,
            "activo": self.activo,
        }
