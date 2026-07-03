"""
Valores fijos que pueden tener ciertos campos del sistema (roles, estados, etc.).
Se agrupan en clases solo para tenerlos ordenados, por ejemplo Rol.MEDICO en vez
de escribir el texto "MEDICO" suelto por todo el codigo.
"""


class Rol:
    ADMINISTRADOR = "ADMINISTRADOR"
    MEDICO = "MEDICO"
    RECEPCIONISTA = "RECEPCIONISTA"
    OPCIONES = [ADMINISTRADOR, MEDICO, RECEPCIONISTA]


class EstadoCita:
    PENDIENTE = "PENDIENTE"
    CONFIRMADA = "CONFIRMADA"
    ATENDIDA = "ATENDIDA"
    CANCELADA = "CANCELADA"


class TipoConsulta:
    PRIMERA_VEZ = "PRIMERA_VEZ"
    SEGUIMIENTO = "SEGUIMIENTO"
    URGENCIA = "URGENCIA"
    EMERGENCIA = "EMERGENCIA"
    OTRO = "OTRO"
    OPCIONES = [PRIMERA_VEZ, SEGUIMIENTO, URGENCIA, EMERGENCIA, OTRO]


class DiaSemana:
    LUNES = "LUNES"
    MARTES = "MARTES"
    MIERCOLES = "MIERCOLES"
    JUEVES = "JUEVES"
    VIERNES = "VIERNES"
    SABADO = "SABADO"
    DOMINGO = "DOMINGO"
    OPCIONES = [LUNES, MARTES, MIERCOLES, JUEVES, VIERNES, SABADO, DOMINGO]


def dia_de_la_semana(fecha):
    """Convierte una fecha (date) en el nombre del dia, ej. 2026-07-06 -> 'LUNES'."""
    dias = DiaSemana.OPCIONES  # en orden: lunes=0 ... domingo=6, igual que fecha.weekday()
    return dias[fecha.weekday()]
