"""
Clinica MediCampos

No hay base de datos: cada lista de abajo (pacientes, citas, etc.) hace de
"tabla" mientras el programa esta corriendo. Al reiniciar el servidor se
pierde todo lo guardado.

Las reglas de negocio NO estan aqui: estan dentro de los metodos de las
clases en la carpeta models/ (por ejemplo Cita.confirmar() o Medicamento.
descontar_stock()). Aqui solo leemos el JSON del request, buscamos los
objetos en las listas y llamamos a esos metodos.
"""

from datetime import date, time

from flask import Flask, jsonify, request

from models.cita import Cita
from models.consulta import Consulta, ConsultaAdjunta, SignosVitales
from models.constantes import EstadoCita, Rol, TipoConsulta
from models.horario_doctor import HorarioDoctor
from models.medicamento import Medicamento
from models.paciente import Paciente
from models.receta import DetalleReceta, Receta
from models.reporte import Reporte
from models.usuario import Administrador, Medico, Recepcionista, Usuario

app = Flask(__name__)

# "Base de datos" en memoria: una lista por cada entidad.
usuarios: list[Usuario] = []
pacientes: list[Paciente] = []
horarios: list[HorarioDoctor] = []
citas: list[Cita] = []
consultas: list[Consulta] = []
medicamentos: list[Medicamento] = []
recetas: list[Receta] = []
reportes: list[Reporte] = []


def nuevo_id(lista: list) -> int:
    if not lista:
        return 1
    return max(obj.id for obj in lista) + 1


def buscar(lista: list, id_buscado: int):
    for obj in lista:
        if obj.id == id_buscado:
            return obj
    return None


@app.errorhandler(ValueError)
def manejar_error(error):
    return jsonify({"error": str(error)}), 400


# ---------------- Usuarios (RN-1 a RN-3) ----------------

@app.post("/usuarios")
def crear_usuario():
    datos = request.get_json()
    if any(u.correo == datos.get("correo", "").strip().lower() for u in usuarios):
        raise ValueError("Ya existe un usuario con ese correo.")

    tipo = datos.get("tipo", "").upper()
    if tipo == Rol.ADMINISTRADOR:
        usuario = Administrador(datos["nombre"], datos["correo"], datos["password"])
    elif tipo == Rol.MEDICO:
        usuario = Medico(datos["nombre"], datos["correo"], datos["password"],
                          datos.get("especialidad"), datos.get("jvpm"))
    elif tipo == Rol.RECEPCIONISTA:
        usuario = Recepcionista(datos["nombre"], datos["correo"], datos["password"])
    else:
        raise ValueError("tipo debe ser ADMINISTRADOR, MEDICO o RECEPCIONISTA.")

    usuario.id = nuevo_id(usuarios)
    usuarios.append(usuario)
    return jsonify(usuario.to_dict()), 201


@app.get("/usuarios")
def listar_usuarios():
    return jsonify([u.to_dict() for u in usuarios]), 200


@app.post("/login")
def login():
    """RN-1: autenticacion por correo y password (version simple, sin token)."""
    datos = request.get_json()
    usuario = next((u for u in usuarios if u.correo == datos.get("correo", "").strip().lower()), None)
    if usuario is None or not usuario.verificar_password(datos.get("password", "")):
        raise ValueError("Credenciales invalidas.")
    return jsonify(usuario.to_dict()), 200


# ---------------- Pacientes (RN-4 a RN-7) ----------------

@app.post("/pacientes")
def crear_paciente():
    datos = request.get_json()

    if any(p.dui == datos.get("dui") for p in pacientes):  # RN-4: DUI unico
        raise ValueError(f"Ya existe un paciente con el DUI {datos.get('dui')}.")

    paciente = Paciente(  # RN-5: campos obligatorios validados dentro de Paciente
        dui=datos["dui"], nombre=datos["nombre"], apellido=datos["apellido"],
        fecha_nacimiento=date.fromisoformat(datos["fecha_nacimiento"]),
        telefono=datos["telefono"], direccion=datos["direccion"],
        antecedentes_alergicos=datos.get("antecedentes_alergicos"),
    )
    paciente.id = nuevo_id(pacientes)
    pacientes.append(paciente)
    return jsonify(paciente.to_dict()), 201


@app.get("/pacientes")
def listar_pacientes():
    return jsonify([p.to_dict() for p in pacientes]), 200


@app.get("/pacientes/<int:paciente_id>")
def obtener_paciente(paciente_id):
    paciente = buscar(pacientes, paciente_id)
    if paciente is None:
        raise ValueError(f"Paciente con id={paciente_id} no existe.")
    return jsonify(paciente.to_dict()), 200


@app.put("/pacientes/<int:paciente_id>")
def actualizar_paciente(paciente_id):
    paciente = buscar(pacientes, paciente_id)
    if paciente is None:
        raise ValueError(f"Paciente con id={paciente_id} no existe.")
    datos = request.get_json()
    for campo in ("nombre", "apellido", "telefono", "direccion", "antecedentes_alergicos"):
        if datos.get(campo) is not None:
            setattr(paciente, campo, datos[campo])
    return jsonify(paciente.to_dict()), 200


@app.delete("/pacientes/<int:paciente_id>")
def eliminar_paciente(paciente_id):
    """RN-6: si el paciente tiene citas registradas solo se inactiva; si no, se elimina."""
    paciente = buscar(pacientes, paciente_id)
    if paciente is None:
        raise ValueError(f"Paciente con id={paciente_id} no existe.")
    tiene_historial = any(c.paciente_id == paciente_id for c in citas)
    if tiene_historial:
        paciente.desactivar()
        return jsonify({"resultado": "inactivado", "paciente": paciente.to_dict()}), 200
    pacientes.remove(paciente)
    return jsonify({"resultado": "eliminado"}), 200


@app.get("/pacientes/<int:paciente_id>/expediente")
def obtener_expediente(paciente_id):
    """RN-7: expediente = historial de citas y consultas del paciente."""
    paciente = buscar(pacientes, paciente_id)
    if paciente is None:
        raise ValueError(f"Paciente con id={paciente_id} no existe.")
    citas_paciente = [c for c in citas if c.paciente_id == paciente_id]
    ids_citas = [c.id for c in citas_paciente]
    consultas_paciente = [c for c in consultas if c.cita_id in ids_citas]
    return jsonify({
        "paciente": paciente.to_dict(),
        "citas": [c.to_dict() for c in citas_paciente],
        "consultas": [c.to_dict() for c in consultas_paciente],
    }), 200


# Medicos y horarios (RN-8, RN-9, RN-10)

@app.get("/medicos")
def listar_medicos():
    return jsonify([u.to_dict() for u in usuarios if u.rol == Rol.MEDICO]), 200


@app.post("/medicos/<int:doctor_id>/horarios")
def registrar_horario(doctor_id):
    medico = buscar([u for u in usuarios if u.rol == Rol.MEDICO], doctor_id)
    if medico is None:
        raise ValueError(f"Medico con id={doctor_id} no existe.")

    datos = request.get_json()
    nuevo_horario = HorarioDoctor(
        doctor_id=doctor_id, dia=datos["dia"].upper(),
        hora_inicio=time.fromisoformat(datos["hora_inicio"]),
        hora_fin=time.fromisoformat(datos["hora_fin"]),
    )

    horarios_doctor = [h for h in horarios if h.doctor_id == doctor_id]
    if any(nuevo_horario.se_solapa_con(h) for h in horarios_doctor):  # RN-9
        raise ValueError("El horario se superpone con uno ya registrado para este medico.")

    nuevo_horario.id = nuevo_id(horarios)
    horarios.append(nuevo_horario)
    return jsonify(nuevo_horario.to_dict()), 201


@app.get("/medicos/<int:doctor_id>/horarios")
def listar_horarios(doctor_id):
    return jsonify([h.to_dict() for h in horarios if h.doctor_id == doctor_id]), 200


# Citas (RN-11 a RN-15) 
@app.post("/citas")
def agendar_cita():
    datos = request.get_json()
    paciente_id = datos["paciente_id"]
    doctor_id = datos["doctor_id"]
    fecha = date.fromisoformat(datos["fecha"])
    hora = time.fromisoformat(datos["hora"])

    if buscar(pacientes, paciente_id) is None:
        raise ValueError(f"Paciente con id={paciente_id} no existe.")
    if buscar([u for u in usuarios if u.rol == Rol.MEDICO], doctor_id) is None:
        raise ValueError(f"Medico con id={doctor_id} no existe.")

    horarios_doctor = [h for h in horarios if h.doctor_id == doctor_id]
    if not horarios_doctor:  # RN-8
        raise ValueError("El medico no tiene horarios de atencion registrados.")
    if not any(h.esta_disponible(fecha, hora) for h in horarios_doctor):  # RN-10
        raise ValueError("La fecha/hora esta fuera del horario de atencion del medico.")
    if any(c.doctor_id == doctor_id and c.fecha == fecha and c.hora == hora for c in citas):  # RN-11
        raise ValueError("El medico ya tiene una cita agendada en esa fecha y hora.")

    cita = Cita(paciente_id, doctor_id, fecha, hora,
                datos["tipo_consulta"].upper(), datos["motivo"])  # nace PENDIENTE (RN-12)
    cita.id = nuevo_id(citas)
    citas.append(cita)
    return jsonify(cita.to_dict()), 201


@app.get("/citas")
def listar_citas():
    paciente_id = request.args.get("paciente_id", type=int)
    doctor_id = request.args.get("doctor_id", type=int)
    resultado = citas
    if paciente_id:
        resultado = [c for c in resultado if c.paciente_id == paciente_id]
    if doctor_id:
        resultado = [c for c in resultado if c.doctor_id == doctor_id]
    return jsonify([c.to_dict() for c in resultado]), 200


@app.get("/citas/<int:cita_id>")
def obtener_cita(cita_id):
    cita = buscar(citas, cita_id)
    if cita is None:
        raise ValueError(f"Cita con id={cita_id} no existe.")
    return jsonify(cita.to_dict()), 200


@app.patch("/citas/<int:cita_id>/confirmar")
def confirmar_cita(cita_id):
    cita = buscar(citas, cita_id)
    if cita is None:
        raise ValueError(f"Cita con id={cita_id} no existe.")
    cita.confirmar()  # RN-13
    return jsonify(cita.to_dict()), 200


@app.patch("/citas/<int:cita_id>/cancelar")
def cancelar_cita(cita_id):
    cita = buscar(citas, cita_id)
    if cita is None:
        raise ValueError(f"Cita con id={cita_id} no existe.")
    cita.cancelar()  # RN-13/RN-14
    return jsonify(cita.to_dict()), 200


@app.patch("/citas/<int:cita_id>/atender")
def marcar_atendida(cita_id):
    cita = buscar(citas, cita_id)
    if cita is None:
        raise ValueError(f"Cita con id={cita_id} no existe.")
    cita.marcar_atendida()  # RN-13/RN-14/RN-15
    return jsonify(cita.to_dict()), 200


 #Consultas (RN-16 a RN-19) 
@app.post("/consultas")
def registrar_consulta():
    datos = request.get_json()
    cita_id = datos["cita_id"]
    cita = buscar(citas, cita_id)
    if cita is None:
        raise ValueError(f"Cita con id={cita_id} no existe.")
    if cita.estado != EstadoCita.ATENDIDA:  # RN-16
        raise ValueError("Solo se puede registrar una consulta para una cita en estado ATENDIDA.")
    if any(c.cita_id == cita_id for c in consultas):  # RN-19
        raise ValueError(f"La cita #{cita_id} ya tiene una consulta registrada.")

    signos = SignosVitales(**datos["signos_vitales"])  # RN-17

    consulta = Consulta(
        cita_id=cita_id, tipo_consulta=datos["tipo_consulta"].upper(),
        diagnostico_cie10=datos["diagnostico_cie10"], observaciones=datos["observaciones"],
        signos_vitales=signos, tratamiento=datos.get("tratamiento"),
    )
    consulta.id = nuevo_id(consultas)
    signos.consulta_id = consulta.id
    consultas.append(consulta)
    return jsonify(consulta.to_dict()), 201


@app.get("/consultas/<int:consulta_id>")
def obtener_consulta(consulta_id):
    consulta = buscar(consultas, consulta_id)
    if consulta is None:
        raise ValueError(f"Consulta con id={consulta_id} no existe.")
    return jsonify(consulta.to_dict()), 200


@app.post("/consultas/<int:consulta_id>/adjuntos")
def adjuntar_archivo(consulta_id):
    """RN-18: archivos adjuntos asociados a la consulta."""
    consulta = buscar(consultas, consulta_id)
    if consulta is None:
        raise ValueError(f"Consulta con id={consulta_id} no existe.")
    datos = request.get_json()
    adjunto = ConsultaAdjunta(datos["nombre_archivo"], datos["ruta_archivo"], datos["tipo_adjunto"])
    consulta.adjuntar_archivo(adjunto)
    return jsonify(adjunto.to_dict()), 201


#Medicamentos / Inventario (RN-23 a RN-26)

@app.post("/medicamentos")
def crear_medicamento():
    datos = request.get_json()
    medicamento = Medicamento(
        nombre_comercial=datos["nombre_comercial"], nombre_generico=datos["nombre_generico"],
        presentacion=datos["presentacion"], stock=int(datos["stock"]),
        stock_minimo=int(datos["stock_minimo"]), precio_compra=float(datos["precio_compra"]),
        precio_venta=float(datos["precio_venta"]),
    )
    medicamento.id = nuevo_id(medicamentos)
    medicamentos.append(medicamento)
    return jsonify(medicamento.to_dict()), 201


@app.get("/medicamentos")
def listar_medicamentos():
    return jsonify([m.to_dict() for m in medicamentos]), 200


@app.get("/medicamentos/alertas")
def listar_alertas_stock():
    """RN-26: medicamentos en o por debajo del stock minimo."""
    return jsonify([m.to_dict() for m in medicamentos if m.requiere_alerta_abastecimiento()]), 200


@app.patch("/medicamentos/<int:medicamento_id>/reponer")
def reponer_stock(medicamento_id):
    medicamento = buscar(medicamentos, medicamento_id)
    if medicamento is None:
        raise ValueError(f"Medicamento con id={medicamento_id} no existe.")
    datos = request.get_json()
    medicamento.reponer_stock(int(datos["cantidad"]))
    return jsonify(medicamento.to_dict()), 200


# Recetas (RN-20 a RN-24)

@app.post("/recetas")
def emitir_receta():
    datos = request.get_json()
    consulta_id = datos["consulta_id"]
    items = datos["medicamentos"]

    if buscar(consultas, consulta_id) is None:  # RN-20
        raise ValueError(f"Consulta con id={consulta_id} no existe.")
    if not items:  # RN-21
        raise ValueError("La receta debe incluir al menos un medicamento.")

    # RN-24: se valida el stock de TODOS los medicamentos antes de descontar nada.
    medicamentos_solicitados = []
    for item in items:
        medicamento = buscar(medicamentos, item["medicamento_id"])
        if medicamento is None:
            raise ValueError(f"Medicamento con id={item['medicamento_id']} no existe.")
        if not medicamento.hay_stock_suficiente(item["cantidad"]):
            raise ValueError(
                f"Stock insuficiente de {medicamento.nombre_comercial}: "
                f"disponible {medicamento.stock}, solicitado {item['cantidad']}."
            )
        medicamentos_solicitados.append(medicamento)

    receta = Receta(consulta_id)
    receta.id = nuevo_id(recetas)

    for item, medicamento in zip(items, medicamentos_solicitados):
        detalle = DetalleReceta(
            medicamento_id=medicamento.id, dosis=item["dosis"], frecuencia=item["frecuencia"],
            duracion=item["duracion"], cantidad=item["cantidad"],
            indicaciones_especiales=item.get("indicaciones_especiales"),
        )
        receta.agregar_medicamento(detalle)
        medicamento.descontar_stock(item["cantidad"])  

    receta.validar_para_emision()
    recetas.append(receta)
    return jsonify(receta.to_dict()), 201


@app.get("/recetas/<int:receta_id>")
def obtener_receta(receta_id):
    receta = buscar(recetas, receta_id)
    if receta is None:
        raise ValueError(f"Receta con id={receta_id} no existe.")
    return jsonify(receta.to_dict()), 200


# Reportes (RN-27, RN-28)

@app.post("/reportes")
def generar_reporte():
    datos = request.get_json()
    tipo = datos["tipo"]
    fecha_inicio = date.fromisoformat(datos["fecha_inicio"])
    fecha_fin = date.fromisoformat(datos["fecha_fin"]) 

    reporte = Reporte(tipo, fecha_inicio, fecha_fin, datos.get("generado_por"))
    reporte.id = nuevo_id(reportes)

    if tipo == "citas":
        datos_filtrados = [c.to_dict() for c in citas if fecha_inicio <= c.fecha <= fecha_fin]
    elif tipo == "consultas":
        datos_filtrados = [c.to_dict() for c in consultas if fecha_inicio <= c.fecha.date() <= fecha_fin]
    elif tipo == "recetas":
        datos_filtrados = [r.to_dict() for r in recetas if fecha_inicio <= r.fecha_emision.date() <= fecha_fin]
    elif tipo == "inventario":
        datos_filtrados = [m.to_dict() for m in medicamentos if m.requiere_alerta_abastecimiento()]
    else:
        raise ValueError("tipo debe ser citas, consultas, recetas o inventario.")

    reporte.cargar_datos(datos_filtrados)
    reportes.append(reporte)
    return jsonify(reporte.to_dict()), 201


@app.get("/reportes/<int:reporte_id>")
def obtener_reporte(reporte_id):
    reporte = buscar(reportes, reporte_id)
    if reporte is None:
        raise ValueError(f"Reporte con id={reporte_id} no existe.")
    return jsonify(reporte.to_dict()), 200


if __name__ == "__main__":
    app.run(debug=True, port=5000)
