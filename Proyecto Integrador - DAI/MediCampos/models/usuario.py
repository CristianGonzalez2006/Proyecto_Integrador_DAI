from werkzeug.security import check_password_hash, generate_password_hash

from models.constantes import Rol


class Usuario:
    """
    Clase base del diagrama UML. Administrador, Medico y Recepcionista heredan
    de aqui (RN-2: cada usuario tiene un unico rol).
    """

    def __init__(self, nombre: str, correo: str, password: str, rol: str, id: int = None):
        if not nombre or not correo or not password:
            raise ValueError("nombre, correo y password son obligatorios.")
        self.id = id
        self.nombre = nombre
        self.correo = correo.strip().lower()
        self._password_hash = generate_password_hash(password)
        self.rol = rol
        self.activo = True

    def verificar_password(self, password: str) -> bool:
        return check_password_hash(self._password_hash, password)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "nombre": self.nombre,
            "correo": self.correo,
            "rol": self.rol,
            "activo": self.activo,
        }


class Administrador(Usuario):
    def __init__(self, nombre: str, correo: str, password: str, id: int = None):
        super().__init__(nombre, correo, password, Rol.ADMINISTRADOR, id)


class Medico(Usuario):
    def __init__(self, nombre: str, correo: str, password: str, especialidad: str,
                 jvpm: str, id: int = None):
        super().__init__(nombre, correo, password, Rol.MEDICO, id)
        if not especialidad or not jvpm:
            raise ValueError("especialidad y jvpm (numero de colegiatura) son obligatorios para un medico.")
        self.especialidad = especialidad
        self.jvpm = jvpm

    def to_dict(self) -> dict:
        data = super().to_dict()
        data.update({"especialidad": self.especialidad, "jvpm": self.jvpm})
        return data


class Recepcionista(Usuario):
    def __init__(self, nombre: str, correo: str, password: str, id: int = None):
        super().__init__(nombre, correo, password, Rol.RECEPCIONISTA, id)
