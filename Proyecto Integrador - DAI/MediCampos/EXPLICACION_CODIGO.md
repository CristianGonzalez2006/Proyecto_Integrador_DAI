# Explicación del código - Clínica MediCampos

Este documento explica **qué hace cada archivo, cada clase y cada función**
del proyecto, y por qué está escrita así. La idea es que puedas leer el
código fuente al lado de este documento y entender cada línea, incluyendo
funciones de Python que capaz no habías usado antes (como las de `datetime`).

Orden de lectura recomendado: primero `models/constantes.py`, luego el resto
de `models/` (cada archivo depende de los anteriores), y al final `app.py`,
que es el que junta todo.

---

## 0. Conceptos de Python que se repiten en todo el código

Antes de entrar archivo por archivo, esto te ahorra tener que repetir la
misma pregunta en cada clase.

### `class`, `__init__` y `self`

```python
class Paciente:
    def __init__(self, dui, nombre):
        self.dui = dui
        self.nombre = nombre
```

- `class Paciente:` crea un **molde** para construir objetos. Cada vez que
  hacés `Paciente("12345678-9", "Juan")` se crea un objeto nuevo siguiendo
  ese molde.
- `__init__` es el método que Python llama automáticamente **al momento de
  crear** el objeto (el "constructor"). Ahí es donde se valida que los datos
  vengan bien y se guardan como atributos.
- `self` es "este objeto en particular". Cuando escribís `self.dui = dui`
  estás diciendo "guarda este dui dentro de este paciente en concreto"
  (no en otro). Siempre es el primer parámetro de cualquier método de una
  clase, y Python lo pasa solo — vos nunca lo escribís al llamar al método
  (por ejemplo, llamás `paciente.desactivar()`, no
  `paciente.desactivar(paciente)`).

### Anotaciones de tipo (`nombre: str`, `-> bool`)

```python
def crear(self, nombre: str, edad: int = None) -> bool:
```

Esto es **solo documentación para quien lee el código**, Python no obliga a
que `nombre` sea realmente un `str`. `nombre: str` dice "se espera un texto
aquí", `-> bool` dice "esta función devuelve verdadero o falso". Ayuda a
leer el código, pero si le pasás otra cosa Python no te va a impedir
ejecutar el programa (a diferencia de Java o C#).

### Herencia (`class Hijo(Padre)`) y `super()`

```python
class Medico(Usuario):
    def __init__(self, nombre, correo, password, especialidad, jvpm, id=None):
        super().__init__(nombre, correo, password, Rol.MEDICO, id)
        self.especialidad = especialidad
```

`class Medico(Usuario)` dice "Medico ES un Usuario, con algunas cosas
extra". `super().__init__(...)` llama al `__init__` de la clase padre
(`Usuario`) para que haga su parte del trabajo (guardar nombre, correo,
password, rol), y después `Medico` agrega lo suyo (`especialidad`, `jvpm`).
Así no hay que repetir código.

### `raise ValueError("mensaje")`

Es la forma de decir "esto que me pidieron rompe una regla de negocio, no
sigo". Cuando una clase hace `raise ValueError(...)`, el programa se detiene
en ese punto y busca quién lo atrape. En este proyecto, quien lo atrapa
siempre es `app.py` (lo vemos más abajo, en `@app.errorhandler`).

### Comprensión de listas (`[x for x in lista if condición]`)

```python
[c.to_dict() for c in citas if c.paciente_id == paciente_id]
```

Es una forma corta de escribir un `for` que arma una lista nueva. Es
equivalente a:

```python
resultado = []
for c in citas:
    if c.paciente_id == paciente_id:
        resultado.append(c.to_dict())
```

Se usa muchísimo en este proyecto para "filtrar" listas (por ejemplo, todas
las citas de un paciente) o para "convertir" cada objeto a diccionario antes
de mandarlo como JSON.

### `any(...)` y `all(...)`

- `any(condición for x in lista)` devuelve `True` si **al menos uno** de los
  elementos cumple la condición. Ejemplo:
  `any(c.dui == "123" for c in pacientes)` → ¿existe algún paciente con ese
  DUI?
- `all(lista)` devuelve `True` si **todos** los elementos son "verdaderos"
  (no vacíos, no `None`, no cero). Se usa en `Paciente` para chequear que
  ningún campo obligatorio venga vacío de una sola vez.

### `None`

`None` es el "no hay nada" de Python (equivalente a `null` en otros
lenguajes). Se usa como valor por defecto de `id` (`id: int = None`) porque
cuando creamos un objeto todavía no sabemos qué id le va a tocar — eso lo
decide `app.py` recién cuando lo guarda en la lista.

---

## 1. `models/constantes.py`

```python
class Rol:
    ADMINISTRADOR = "ADMINISTRADOR"
    MEDICO = "MEDICO"
    RECEPCIONISTA = "RECEPCIONISTA"
    OPCIONES = [ADMINISTRADOR, MEDICO, RECEPCIONISTA]
```

**Para qué sirve este archivo:** varios campos del sistema (el rol de un
usuario, el estado de una cita, el tipo de consulta, el día de la semana)
solo pueden valer **un texto de una lista cerrada** — un rol no puede ser
"programador", una cita no puede estar "en el limbo". En vez de escribir el
texto `"MEDICO"` suelto por todo el código (con riesgo de escribir mal
`"MEDCIO"` en algún lado y que el error pase desapercibido), se define **una
sola vez** en esta clase y en el resto del código se usa `Rol.MEDICO`.

- `class Rol:` no representa un objeto (nunca hacés `Rol()`), es solo una
  "caja" para agrupar constantes relacionadas. Es la versión simple de lo
  que en otros lenguajes se llama "enumeración".
- `OPCIONES = [ADMINISTRADOR, MEDICO, RECEPCIONISTA]` arma una lista con los
  tres valores válidos. Sirve para validar: `if tipo not in Rol.OPCIONES:
  raise ValueError(...)` — "si lo que me mandaron no está en la lista de
  roles válidos, es un error".

Las clases `EstadoCita`, `TipoConsulta` y `DiaSemana` funcionan exactamente
igual, cada una con su propia lista de valores válidos.

### La función `dia_de_la_semana(fecha)`

```python
def dia_de_la_semana(fecha):
    """Convierte una fecha (date) en el nombre del dia, ej. 2026-07-06 -> 'LUNES'."""
    dias = DiaSemana.OPCIONES  # en orden: lunes=0 ... domingo=6, igual que fecha.weekday()
    return dias[fecha.weekday()]
```

Esta es la parte "nueva" que preguntaste. La necesitamos porque la regla
**RN-10** dice que una cita solo se puede agendar dentro del horario de
atención del médico, y los horarios se guardan por día de la semana (ej.
"el Dr. Ramírez atiende los LUNES de 8 a 12"). Pero cuando alguien agenda
una cita, lo que nos manda es una **fecha concreta** (`2026-07-06`), no la
palabra "lunes". Esta función hace la conversión de una cosa a la otra.

Paso a paso:

1. `fecha` es un objeto `date` de Python (del módulo `datetime`, lo
   explicamos abajo). Todo objeto `date` tiene un método `.weekday()` que
   ya viene integrado en Python y devuelve un número: **0 = lunes, 1 =
   martes, 2 = miércoles, 3 = jueves, 4 = viernes, 5 = sábado, 6 =
   domingo**. Por ejemplo, `date(2026, 7, 6).weekday()` devuelve `0` porque
   el 6 de julio de 2026 es lunes.
2. `dias = DiaSemana.OPCIONES` es la lista
   `["LUNES", "MARTES", "MIERCOLES", "JUEVES", "VIERNES", "SABADO",
   "DOMINGO"]`. Fíjate que está en el **mismo orden** que devuelve
   `.weekday()` (el índice 0 de la lista es `"LUNES"`, igual que
   `.weekday()` devuelve 0 para los lunes). Eso no es casualidad, es a
   propósito para que el siguiente paso funcione.
3. `dias[fecha.weekday()]` usa ese número como índice de la lista. Si
   `fecha.weekday()` da `0`, entonces `dias[0]` es `"LUNES"`. Si da `2`,
   `dias[2]` es `"MIERCOLES"`. Así conseguimos el nombre del día a partir de
   la fecha.

En resumen: **le das una fecha, te devuelve el nombre del día en mayúsculas
como texto**, para poder compararlo con el `dia` que se guardó en cada
`HorarioDoctor`.

---

## 2. `models/usuario.py`

Contiene `Usuario` (la clase base) y tres subclases: `Administrador`,
`Medico`, `Recepcionista` — tal cual el diagrama UML que armaste, donde los
tres "heredan" de `Usuario` (RN-2: cada usuario tiene un único rol).

```python
from werkzeug.security import check_password_hash, generate_password_hash
```

`werkzeug` es una librería que Flask usa por dentro; `generate_password_hash`
y `check_password_hash` son dos funciones para **no guardar la contraseña
en texto plano**. Si alguien pudiera ver la lista `usuarios` directamente,
no vería `"admin123"`, vería algo como
`"scrypt:32768:8:1$...$b2f1..."` (un hash, un texto irreversible calculado a
partir del password). Esto es una buena práctica de seguridad, no algo
exclusivo de proyectos grandes.

```python
def __init__(self, nombre: str, correo: str, password: str, rol: str, id: int = None):
    if not nombre or not correo or not password:
        raise ValueError("nombre, correo y password son obligatorios.")
    self.id = id
    self.nombre = nombre
    self.correo = correo.strip().lower()
    self._password_hash = generate_password_hash(password)
    self.rol = rol
    self.activo = True
```

- `if not nombre or not correo or not password:` — en Python, un texto
  vacío `""` se considera "falso" (`not ""` es `True`). Esto valida que
  ninguno de los tres campos venga vacío o ausente.
- `correo.strip().lower()`: `.strip()` quita espacios en blanco al
  principio/final (por si alguien escribe `" admin@x.com "` sin querer),
  `.lower()` pasa todo a minúsculas. Esto es importante para que
  `"Admin@X.com"` y `"admin@x.com"` se traten como el **mismo** correo al
  buscarlo después en `login()`.
- `self._password_hash = generate_password_hash(password)`: nunca se guarda
  `password` tal cual, se guarda el resultado de esta función. El guión bajo
  al inicio (`_password_hash`) es una convención de Python para decir "esto
  es un detalle interno de la clase, no lo uses directo desde afuera".
- `self.activo = True`: todo usuario nace activo.

```python
def verificar_password(self, password: str) -> bool:
    return check_password_hash(self._password_hash, password)
```

Cuando alguien intenta hacer login, no se puede "des-hashear" el password
guardado para compararlo — los hashes no se pueden revertir. En cambio,
`check_password_hash` toma el password que **escribieron ahora** en el
login, le aplica el mismo cálculo, y compara los resultados. Si coinciden,
es la contraseña correcta.

```python
def to_dict(self) -> dict:
    return {
        "id": self.id,
        "nombre": self.nombre,
        "correo": self.correo,
        "rol": self.rol,
        "activo": self.activo,
    }
```

`to_dict()` convierte el objeto en un diccionario de Python (clave-valor).
**Todas** las clases del proyecto tienen un método así. Se necesita porque
Flask no puede devolver un objeto `Usuario` directamente en una respuesta
HTTP — necesita algo que se pueda convertir a JSON (texto), y un
diccionario sí se puede convertir con `jsonify()`. Fíjate que
`_password_hash` **no aparece** en el diccionario — es a propósito, para
que el hash de la contraseña nunca se mande por la API.

### Las subclases

```python
class Administrador(Usuario):
    def __init__(self, nombre: str, correo: str, password: str, id: int = None):
        super().__init__(nombre, correo, password, Rol.ADMINISTRADOR, id)
```

`Administrador` no agrega ningún atributo nuevo, solo le "fija" el rol como
`Rol.ADMINISTRADOR` automáticamente al crearlo (quien crea un Administrador
no tiene que escribir el rol a mano).

```python
class Medico(Usuario):
    def __init__(self, nombre, correo, password, especialidad, jvpm, id=None):
        super().__init__(nombre, correo, password, Rol.MEDICO, id)
        if not especialidad or not jvpm:
            raise ValueError("especialidad y jvpm (numero de colegiatura) son obligatorios para un medico.")
        self.especialidad = especialidad
        self.jvpm = jvpm
```

`Medico` sí agrega dos atributos propios (`especialidad`, `jvpm`), y valida
que también vengan llenos. Nota que primero llama a `super().__init__()`
(para que se validen y guarden nombre/correo/password) y **después** valida
lo propio.

`Medico.to_dict()` está sobrescrito (se llama "override"): llama al
`to_dict()` del padre con `super().to_dict()` para no repetir código, y le
agrega `especialidad` y `jvpm` al diccionario con `.update(...)`.

`Recepcionista` es igual a `Administrador`: no agrega nada, solo fija el rol.

---

## 3. `models/paciente.py`

```python
def __init__(self, dui, nombre, apellido, fecha_nacimiento, telefono, direccion,
             antecedentes_alergicos=None, id=None):
    campos_obligatorios = [dui, nombre, apellido, fecha_nacimiento, telefono, direccion]
    if not all(campos_obligatorios):
        raise ValueError(
            "El paciente requiere como minimo: DUI, nombre, apellido, "
            "fecha de nacimiento, telefono y direccion."
        )
```

Esto es **RN-5** ("Ningún paciente podrá registrarse si no posee como
mínimo su nombre completo, DUI, fecha de nacimiento, teléfono y
dirección"). En vez de escribir seis `if` seguidos, se meten los seis
valores en una lista y se usa `all(...)` (explicado en la sección 0): si
**cualquiera** de esos seis viene vacío o `None`, `all()` da `False` y se
lanza el error.

`antecedentes_alergicos=None` es el único campo opcional — por eso tiene un
valor por defecto y no está en la lista de `campos_obligatorios`.

```python
self.dui = dui.strip()
self.nombre = nombre.strip()
```

De nuevo `.strip()` para limpiar espacios accidentales al escribir el DUI o
el nombre.

```python
def desactivar(self) -> None:
    self.activo = False
```

Este método es el que usa **RN-6**: cuando un paciente tiene historial (ya
tiene citas registradas) y alguien intenta "eliminarlo", en vez de borrarlo
de la lista `pacientes` (lo que perdería el historial), `app.py` llama a
este método para marcarlo como inactivo. El paciente sigue existiendo, solo
que `activo` pasa a `False`.

```python
def nombre_completo(self) -> str:
    return f"{self.nombre} {self.apellido}"
```

Un `f"..."` es un **f-string**: el texto dentro de `{}` se reemplaza por el
valor de esa variable. Si `nombre = "Juan"` y `apellido = "Perez"`, esto
devuelve `"Juan Perez"`.

---

## 4. `models/horario_doctor.py`

Esta clase representa un bloque de horario de atención de un médico (ej.
"Dr. Ramírez, LUNES, de 08:00 a 12:00"). Cubre las reglas **RN-8, RN-9 y
RN-10**.

```python
def __init__(self, doctor_id, dia, hora_inicio, hora_fin, disponible=True, id=None):
    if dia not in DiaSemana.OPCIONES:
        raise ValueError(f"dia invalido: {dia}")
    if hora_inicio >= hora_fin:
        raise ValueError("hora_inicio debe ser anterior a hora_fin.")
```

Dos validaciones básicas: que el día sea uno de los siete válidos (usando
la lista `OPCIONES` que vimos en `constantes.py`), y que la hora de inicio
sea realmente **antes** que la de fin (si alguien manda inicio=14:00 y
fin=10:00, no tiene sentido). `hora_inicio` y `hora_fin` son objetos `time`
de Python, y se pueden comparar directamente con `>=`, `<`, etc. — Python
sabe que `time(14, 0) >= time(10, 0)` es `True`.

### `se_solapa_con` (RN-9: horarios que no se pueden superponer)

```python
def se_solapa_con(self, otro: "HorarioDoctor") -> bool:
    if self.dia != otro.dia:
        return False
    return self.hora_inicio < otro.hora_fin and otro.hora_inicio < self.hora_fin
```

`"HorarioDoctor"` entre comillas en la anotación de tipo es solo para poder
referirse a la propia clase dentro de su propia definición (Python todavía
no terminó de crear la clase en ese punto, por eso va entre comillas).

La lógica: si son de **días distintos**, es imposible que se superpongan
(un horario de lunes nunca choca con uno de martes), así que devuelve
`False` de una.

Si son del mismo día, se compara así: **dos rangos de horas se superponen
si el inicio de uno es antes del fin del otro, Y el inicio del otro es
antes del fin del uno.** Ejemplo concreto:

- Horario A: 08:00–12:00
- Horario B: 11:00–14:00
- `A.hora_inicio (08:00) < B.hora_fin (14:00)` → `True`
- `B.hora_inicio (11:00) < A.hora_fin (12:00)` → `True`
- Las dos son `True` → **sí se superponen** (comparten el rango 11:00–12:00).

Otro ejemplo, sin choque:
- Horario A: 08:00–12:00
- Horario C: 12:00–16:00
- `A.hora_inicio (08:00) < C.hora_fin (16:00)` → `True`
- `C.hora_inicio (12:00) < A.hora_fin (12:00)` → `False` (12:00 no es menor
  que 12:00)
- Como una de las dos es `False`, el resultado es `False` → **no se
  superponen** (uno termina justo cuando empieza el otro, están pegados
  pero no se pisan).

`app.py` usa este método así: antes de guardar un horario nuevo, lo compara
contra todos los horarios que ya tiene ese médico; si `se_solapa_con`
devuelve `True` con alguno, se rechaza.

### `esta_disponible` (RN-10: la cita debe caer dentro de un horario)

```python
def esta_disponible(self, fecha: date, hora: time) -> bool:
    if not self.disponible:
        return False
    if dia_de_la_semana(fecha) != self.dia:
        return False
    return self.hora_inicio <= hora < self.hora_fin
```

- Primero chequea el "interruptor" `disponible` (por si en el futuro se
  quiere desactivar un horario sin borrarlo).
- Después usa la función `dia_de_la_semana(fecha)` que explicamos en la
  sección 1, para saber qué día de la semana es esa fecha, y lo compara
  contra el día de este horario. Si alguien agenda una cita para un martes
  pero este horario es de lunes, devuelve `False`.
- `self.hora_inicio <= hora < self.hora_fin` es una **comparación
  encadenada** de Python (podés escribir `a <= b < c` en vez de
  `a <= b and b < c`, es lo mismo pero más corto). Dice: la hora pedida
  tiene que ser mayor o igual a la hora de inicio, **y** menor que la hora
  de fin (una cita a las 12:00 en un horario que termina a las 12:00 **no**
  entra, porque a esa hora ya cerró).

`app.py` recorre todos los horarios de un médico y si **alguno** devuelve
`True` en `esta_disponible(fecha, hora)`, la cita se puede agendar.

---

## 5. `models/cita.py`

Esta es la clase más importante para las reglas **RN-11 a RN-15**, sobre
todo el "flujo de estados" (una cita nace pendiente, se puede confirmar,
atender o cancelar, pero no en cualquier orden).

```python
TRANSICIONES_VALIDAS = {
    EstadoCita.PENDIENTE: [EstadoCita.CONFIRMADA, EstadoCita.CANCELADA],
    EstadoCita.CONFIRMADA: [EstadoCita.ATENDIDA, EstadoCita.CANCELADA],
    EstadoCita.ATENDIDA: [],
    EstadoCita.CANCELADA: [],
}
```

Esto es un **diccionario** (clave → valor) que funciona como un mapa de "a
dónde puedo ir desde acá". Se lee así: *"si estoy en estado PENDIENTE,
puedo pasar a CONFIRMADA o a CANCELADA. Si estoy en CONFIRMADA, puedo pasar
a ATENDIDA o CANCELADA. Si estoy en ATENDIDA o en CANCELADA, no puedo pasar
a ningún lado (lista vacía)"*. Está definido **fuera** de la clase (a nivel
de archivo) porque es una regla fija que no cambia por cada cita — todas
las citas comparten el mismo mapa de transiciones.

Con esto se cubren varias reglas a la vez:
- **RN-13** (una cita solo puede pasar por los estados permitidos): lo
  garantiza el diccionario en sí.
- **RN-14** (una cita cancelada no puede atenderse): como
  `EstadoCita.CANCELADA` apunta a una lista vacía `[]`, no hay forma de
  salir de ahí, ni siquiera hacia ATENDIDA.
- **RN-15** (una cita atendida no se puede modificar ni reprogramar): igual
  razonamiento, `EstadoCita.ATENDIDA` también apunta a `[]`.

```python
def __init__(self, paciente_id, doctor_id, fecha, hora, tipo_consulta, motivo, id=None):
    if tipo_consulta not in TipoConsulta.OPCIONES:
        raise ValueError(f"tipo_consulta invalido: {tipo_consulta}")
    if not motivo:
        raise ValueError("La cita requiere un motivo.")
    ...
    self.estado = EstadoCita.PENDIENTE  # RN-12
```

**RN-12** dice que toda cita debe registrarse inicialmente en estado
pendiente — por eso el constructor **siempre** pone
`self.estado = EstadoCita.PENDIENTE`, no se recibe como parámetro. No hay
forma de crear una cita que nazca ya "confirmada" o "atendida".

```python
def _cambiar_estado(self, nuevo_estado: str) -> None:
    estados_permitidos = TRANSICIONES_VALIDAS[self.estado]
    if nuevo_estado not in estados_permitidos:
        raise ValueError(f"No se puede pasar una cita de {self.estado} a {nuevo_estado}.")
    self.estado = nuevo_estado
```

El guión bajo al inicio (`_cambiar_estado`) es la misma convención que
vimos en `_password_hash`: es un método "interno" que no está pensado para
usarse desde afuera de la clase directamente (desde `app.py` no se llama
`cita._cambiar_estado(...)`, se llaman los tres métodos públicos de abajo).

- `TRANSICIONES_VALIDAS[self.estado]` busca en el diccionario la lista de
  estados permitidos **desde el estado actual de esta cita**.
- Si el estado al que se quiere pasar no está en esa lista, se rechaza con
  un error.
- Si sí está permitido, recién ahí se actualiza `self.estado`.

```python
def confirmar(self) -> None:
    self._cambiar_estado(EstadoCita.CONFIRMADA)

def cancelar(self) -> None:
    self._cambiar_estado(EstadoCita.CANCELADA)

def marcar_atendida(self) -> None:
    self._cambiar_estado(EstadoCita.ATENDIDA)
```

Estos tres son los métodos públicos que usa `app.py`. Cada uno simplemente
le dice a `_cambiar_estado` a qué estado quiere ir; toda la validación real
pasa adentro de `_cambiar_estado`.

---

## 6. `models/consulta.py`

Tiene tres clases relacionadas: `SignosVitales`, `ConsultaAdjunta` y
`Consulta` (la principal). Cubre **RN-16 a RN-19**.

### `SignosVitales`

```python
def __init__(self, peso_kg, presion_mmhg, temperatura_c, frecuencia_cardiaca_bpm,
             consulta_id=None, id=None):
    if peso_kg is None or not presion_mmhg or temperatura_c is None or frecuencia_cardiaca_bpm is None:
        raise ValueError(...)
```

Nota que acá se usa `peso_kg is None` en vez de `not peso_kg`. La razón:
`not peso_kg` sería `True` también cuando `peso_kg` vale `0`, y un peso de
`0` técnicamente "existe" como dato (aunque no tenga sentido médico, no es
lo mismo que "no me mandaron el dato"). Con `is None` solo se rechaza
cuando el campo directamente no vino, no cuando vino con el número 0. Esta
es una diferencia sutil pero importante entre "vacío" y "cero".

### `ConsultaAdjunta`

Representa un archivo adjunto (examen, imagen, etc.) asociado a una
consulta — **RN-18**. Es una clase simple: valida que tenga nombre y ruta
de archivo, y se guarda.

### `Consulta`

```python
def __init__(self, cita_id, tipo_consulta, diagnostico_cie10, observaciones,
             signos_vitales, tratamiento=None, id=None):
    if tipo_consulta not in TipoConsulta.OPCIONES:
        raise ValueError(...)
    if not diagnostico_cie10 or not observaciones:
        raise ValueError("La consulta requiere diagnostico y observaciones.")
    if signos_vitales is None:
        raise ValueError("La consulta requiere signos vitales.")
    ...
    self.fecha = datetime.now()
    self.adjuntos: list[ConsultaAdjunta] = []
```

Esto es **RN-17**: toda consulta debe tener obligatoriamente tipo de
consulta, diagnóstico, observaciones y signos vitales — las cuatro cosas se
validan acá antes de dejar crear el objeto.

- `self.fecha = datetime.now()`: `datetime.now()` es una función del
  módulo `datetime` que devuelve la fecha **y hora actual** del sistema en
  el momento en que se ejecuta esa línea (no la fecha de la cita, sino "en
  qué momento se registró esta consulta"). Se calcula sola, no se recibe
  como parámetro — así no hay forma de inventar una fecha de consulta falsa.
- `self.adjuntos: list[ConsultaAdjunta] = []`: la consulta arranca **sin**
  adjuntos, con una lista vacía. Los adjuntos se van agregando después, uno
  por uno, con el siguiente método.

```python
def adjuntar_archivo(self, adjunto: ConsultaAdjunta) -> None:
    adjunto.consulta_id = self.id
    self.adjuntos.append(adjunto)
```

`adjunto.consulta_id = self.id` conecta el adjunto con esta consulta
(guarda "este adjunto pertenece a la consulta número X"). `.append(...)` es
el método de las listas de Python para agregar un elemento al final.

**¿Por qué `Consulta` no valida ella misma la RN-16** (que la cita esté
ATENDIDA) **ni la RN-19** (que la cita no tenga ya otra consulta)? Porque
`Consulta` no tiene forma de "ver" la lista completa de citas ni de
consultas que existen en el sistema — solo conoce sus propios datos. Esas
dos validaciones necesitan mirar **otras** listas, así que quedaron en
`app.py`, que es quien sí tiene acceso a todas las listas a la vez.

---

## 7. `models/medicamento.py`

Cubre **RN-23 a RN-26** (inventario).

```python
def hay_stock_suficiente(self, cantidad: int) -> bool:
    return cantidad <= self.stock
```

Pregunta simple: ¿la cantidad que quiero sacar cabe en lo que hay
disponible?

```python
def descontar_stock(self, cantidad: int) -> None:
    if cantidad <= 0:
        raise ValueError("La cantidad a descontar debe ser mayor a cero.")
    if not self.hay_stock_suficiente(cantidad):
        raise ValueError(
            f"Stock insuficiente de {self.nombre_comercial}: disponible {self.stock}, solicitado {cantidad}."
        )
    self.stock -= cantidad
    self.fecha_actualizacion = datetime.now()
```

Esto es lo que se usa cuando se emite una receta (**RN-23**: se descuenta
del inventario). Antes de restar, valida dos cosas: que la cantidad pedida
tenga sentido (no puede ser 0 ni negativa), y que haya stock suficiente
(**RN-24**). `self.stock -= cantidad` es lo mismo que
`self.stock = self.stock - cantidad`. Como esta función **nunca** deja
restar más de lo que hay, el stock **nunca puede quedar negativo**
(**RN-25**) — no porque se revise después, sino porque la resta nunca se
llega a hacer si no alcanza.

```python
def requiere_alerta_abastecimiento(self) -> bool:
    return self.stock <= self.stock_minimo
```

**RN-26**: si el stock llegó al mínimo o está por debajo, hay que avisar.
Este método no "avisa" nada por sí solo (no manda ningún correo ni nada
parecido en esta versión simple) — simplemente responde `True` o `False`,
y es `app.py` quien usa esa respuesta para armar la lista de
`/medicamentos/alertas`.

---

## 8. `models/receta.py`

Cubre **RN-20 a RN-24** desde el lado de la receta.

### `DetalleReceta`

Representa **un medicamento dentro de una receta** (una receta puede tener
varios). Guarda dosis, frecuencia, duración, cantidad e indicaciones.

### `Receta`

```python
def __init__(self, consulta_id: int, id: int = None):
    self.id = id
    self.consulta_id = consulta_id
    self.fecha_emision = datetime.now()
    self.detalles: list[DetalleReceta] = []
```

Una receta nace **vacía** (sin medicamentos todavía), asociada a una sola
consulta (`consulta_id`) — eso es **RN-20**. El campo `fecha_emision` se
calcula solo con `datetime.now()`, igual que vimos en `Consulta`.

```python
def agregar_medicamento(self, detalle: DetalleReceta) -> None:
    detalle.receta_id = self.id
    self.detalles.append(detalle)
```

Igual patrón que `adjuntar_archivo` en `Consulta`: conecta el detalle con
esta receta y lo agrega a la lista.

```python
def validar_para_emision(self) -> None:
    if not self.detalles:
        raise ValueError("No se puede emitir una receta sin al menos un medicamento.")
```

**RN-21**: no se puede emitir una receta sin medicamentos. `not
self.detalles` es `True` cuando la lista está vacía (una lista vacía `[]`
se considera "falsa" en Python, igual que un texto vacío `""`). `app.py`
llama a este método **después** de intentar agregar todos los medicamentos
pedidos, como último chequeo antes de guardar la receta.

---

## 9. `models/reporte.py`

```python
def __init__(self, tipo, fecha_inicio, fecha_fin, generado_por, id=None):
    if fecha_inicio > fecha_fin:
        raise ValueError("fecha_inicio no puede ser posterior a fecha_fin.")
```

**RN-28**: el reporte debe filtrarse con un rango de fechas válido. Como
`fecha_inicio` y `fecha_fin` son objetos `date`, se pueden comparar
directamente con `>` (Python sabe comparar fechas: una fecha "mayor" es
simplemente una fecha más adelante en el calendario).

```python
def cargar_datos(self, filas: list[dict]) -> None:
    self.datos = filas
```

El `Reporte` no sabe buscar datos por sí solo (no tiene acceso a las listas
de citas, consultas, etc.), por eso **RN-27** (quién puede generar
reportes) y la búsqueda de datos quedan del lado de `app.py`. Este método
solo **recibe** una lista de diccionarios ya armada y la guarda dentro del
reporte.

---

## 10. `app.py` — explicado por partes

Este archivo es el único que arranca el servidor. No tiene reglas de
negocio propias: su trabajo es (1) recibir el JSON que llega por HTTP, (2)
buscar los objetos correspondientes en las listas, (3) llamar a los
métodos de las clases de `models/` que ya vimos, y (4) devolver el
resultado como JSON.

### Imports

```python
from datetime import date, time

from flask import Flask, jsonify, request

from models.cita import Cita
...
```

- `from datetime import date, time`: trae **dos clases** del módulo
  `datetime` de Python. `date` representa una fecha (año-mes-día, sin
  hora), `time` representa una hora (hora:minuto:segundo, sin fecha). Se
  usan para convertir el texto que llega en el JSON (por ejemplo
  `"2026-07-06"`) en un objeto real de fecha que las clases de `models/`
  puedan comparar y validar.
- `from flask import Flask, jsonify, request`: `Flask` es la clase para
  crear la aplicación web en sí. `request` es el objeto que representa "la
  petición HTTP que acaba de llegar" (con el JSON que mandó Postman,
  parámetros de la URL, etc.). `jsonify` convierte un diccionario o lista
  de Python en una respuesta HTTP con formato JSON.
- El resto de líneas (`from models.cita import Cita`, etc.) importan cada
  clase que ya vimos, para poder usarlas acá.

### Creación de la app y "base de datos" en memoria

```python
app = Flask(__name__)
```

`__name__` es una variable especial que Python define sola en cada archivo
— vale el nombre del archivo/módulo actual (acá sería `"app"` o
`"__main__"` según cómo se ejecute). Flask la usa internamente para saber
dónde está ubicado el proyecto. Es una línea que casi siempre se escribe
igual en cualquier proyecto Flask, no hay que pensarla mucho.

```python
usuarios: list[Usuario] = []
pacientes: list[Paciente] = []
horarios: list[HorarioDoctor] = []
citas: list[Cita] = []
consultas: list[Consulta] = []
medicamentos: list[Medicamento] = []
recetas: list[Receta] = []
reportes: list[Reporte] = []
```

Estas ocho listas **son la base de datos** de este proyecto (en memoria,
osea que viven mientras el proceso de Python está corriendo, y se vacían si
reiniciás el servidor). `list[Usuario] = []` dice "esta variable es una
lista que va a contener objetos `Usuario`, y arranca vacía". Cada vez que
se crea un paciente, una cita, etc., el objeto se mete dentro de la lista
correspondiente con `.append(...)`.

### Funciones auxiliares

```python
def nuevo_id(lista: list) -> int:
    if not lista:
        return 1
    return max(obj.id for obj in lista) + 1
```

Como no hay una base de datos real que asigne IDs automáticamente, esta
función lo hace a mano: si la lista está vacía, el primer id es `1`. Si ya
hay elementos, `obj.id for obj in lista` es un generador que recorre todos
los ids existentes, `max(...)` agarra el más grande, y se le suma `1`. Por
ejemplo, si ya existen pacientes con id 1, 2 y 3, el próximo va a ser 4 —
aunque en el medio se haya borrado alguno, siempre se calcula en base al
máximo actual (nunca se repiten ids, aunque si borrás el paciente 3 y creás
uno nuevo, no vuelve a usarse el 3).

```python
def buscar(lista: list, id_buscado: int):
    for obj in lista:
        if obj.id == id_buscado:
            return obj
    return None
```

Recorre la lista objeto por objeto; si encuentra uno cuyo `id` coincide, lo
devuelve **inmediatamente** (el `return` corta el `for` ahí mismo, no sigue
recorriendo el resto). Si termina de recorrer toda la lista y no encontró
nada, devuelve `None`. Cada ruta que busca "por id" (un paciente, una cita,
etc.) usa esta función y después chequea `if resultado is None:` para
decidir si devolver un error 400 ("no existe") o seguir trabajando con el
objeto encontrado.

### El manejador de errores

```python
@app.errorhandler(ValueError)
def manejar_error(error):
    return jsonify({"error": str(error)}), 400
```

`@app.errorhandler(ValueError)` es un **decorador** — una línea que empieza
con `@` puesta justo arriba de una función, que le agrega un
comportamiento especial a esa función sin tener que llamarla directamente
en ningún lado. En este caso le dice a Flask: *"cada vez que en cualquier
parte del código (en cualquier ruta, o dentro de cualquier método de
`models/`) se produzca un `raise ValueError(...)` y nadie más lo atrape
antes, pará todo y ejecutá esta función `manejar_error` en su lugar"*.

Adentro, `str(error)` convierte el objeto de error a su mensaje de texto
(el que se escribió dentro del `ValueError("...")` donde sea que se haya
lanzado), lo mete en un diccionario `{"error": "..."}`, lo convierte a JSON
con `jsonify`, y responde con código HTTP **400** (que en el protocolo HTTP
significa "pedido incorrecto/inválido"). Gracias a esto, **ninguna ruta
necesita su propio `try/except`** — si algo falla adentro de una clase de
`models/`, automáticamente termina acá y el usuario de Postman recibe un
JSON con el motivo del error, en vez de que el servidor se caiga.

### Los decoradores de rutas: `@app.get`, `@app.post`, `@app.patch`, `@app.delete`, `@app.put`

```python
@app.post("/pacientes")
def crear_paciente():
    ...
```

Cada uno de estos decoradores conecta **una URL + un verbo HTTP** con la
función de Python que se ejecuta cuando llega ese pedido:

- `@app.get("/pacientes")` → cuando Postman hace un `GET` a
  `http://localhost:5000/pacientes` (pedir datos, "dame la lista de
  pacientes").
- `@app.post("/pacientes")` → cuando hace un `POST` a la misma URL (crear
  algo nuevo, "acá te mando los datos de un paciente para que lo guardes").
- `@app.put("/pacientes/<int:paciente_id>")` → actualizar un paciente que
  ya existe.
- `@app.patch("/citas/<int:cita_id>/confirmar")` → una actualización
  parcial (cambiar solo el estado, no todo el objeto).
- `@app.delete("/pacientes/<int:paciente_id>")` → eliminar (o, en este
  caso, a veces "desactivar" en vez de eliminar de verdad, por RN-6).

`<int:paciente_id>` dentro de la URL es un **parámetro de ruta**: significa
"acá va a venir un número, y Flask te lo va a pasar directo como argumento
a la función con el nombre `paciente_id`, ya convertido a `int`". Por eso
la función de abajo se define como `def obtener_paciente(paciente_id):` —
el nombre tiene que coincidir exactamente con lo que está entre `< >` en la
URL.

### `request.get_json()`

```python
datos = request.get_json()
```

Lee el **cuerpo** (body) de la petición HTTP que mandó Postman —el JSON
que escribiste en la pestaña "Body" de Postman— y lo convierte en un
diccionario de Python. Por ejemplo, si en Postman mandaste:

```json
{"dui": "12345678-9", "nombre": "Juan"}
```

Entonces `datos` va a ser el diccionario `{"dui": "12345678-9", "nombre":
"Juan"}`, y podés leer `datos["dui"]` o `datos.get("nombre")`.

**Diferencia entre `datos["campo"]` y `datos.get("campo")`:** con
corchetes, si el campo no existe en el diccionario, Python lanza un error
(`KeyError`) — se usa cuando el campo es obligatorio y directamente no
tiene sentido seguir sin él. Con `.get("campo")`, si no existe, devuelve
`None` en vez de romper — se usa para campos opcionales, y muchas veces se
le agrega un valor por defecto: `datos.get("password", "")` devuelve
`""` si no vino `"password"`, en vez de `None`.

### `request.args.get(...)`

```python
paciente_id = request.args.get("paciente_id", type=int)
```

`request.args` son los parámetros que van **en la URL**, después del `?`
(por ejemplo `/citas?paciente_id=3`), no en el body. `type=int` le dice a
Flask que convierta ese texto a número automáticamente; si no vino ese
parámetro en la URL, devuelve `None`.

### `jsonify(...)` y los códigos de estado (200, 201)

```python
return jsonify(paciente.to_dict()), 201
```

`jsonify(...)` arma la respuesta en formato JSON a partir del diccionario
(por eso siempre se llama primero a `.to_dict()` sobre el objeto). El
número que va después (`201`) es el **código de estado HTTP** de la
respuesta:

- `200` = "todo salió bien" (se usa en operaciones que consultan o
  actualizan algo que ya existía: `GET`, `PUT`, `PATCH`, `DELETE`).
- `201` = "se creó algo nuevo" (se usa después de un `POST` que agrega un
  objeto nuevo a alguna lista, como crear un paciente o agendar una cita).
- `400` = "pedido inválido" (lo devuelve automáticamente
  `manejar_error` cuando se lanza un `ValueError`).

### Ejemplo completo explicado: `agendar_cita`

```python
@app.post("/citas")
def agendar_cita():
    datos = request.get_json()
    paciente_id = datos["paciente_id"]
    doctor_id = datos["doctor_id"]
    fecha = date.fromisoformat(datos["fecha"])
    hora = time.fromisoformat(datos["hora"])
```

Primero lee el JSON, y saca `paciente_id`/`doctor_id` tal cual (son
números). `date.fromisoformat("2026-07-06")` convierte ese **texto** en un
objeto `date` de verdad (esto es necesario porque JSON no tiene un tipo de
dato "fecha" — todo llega como texto, y hay que convertirlo a mano en
Python antes de poder comparar fechas). Lo mismo con
`time.fromisoformat("09:00")` para la hora.

```python
    if buscar(pacientes, paciente_id) is None:
        raise ValueError(f"Paciente con id={paciente_id} no existe.")
    if buscar([u for u in usuarios if u.rol == Rol.MEDICO], doctor_id) is None:
        raise ValueError(f"Medico con id={doctor_id} no existe.")
```

Usa la función `buscar` que vimos antes. Fíjate en
`[u for u in usuarios if u.rol == Rol.MEDICO]`: como los médicos están
mezclados con administradores y recepcionistas en la misma lista
`usuarios`, primero se arma una lista filtrada solo con los que tienen
`rol == Rol.MEDICO`, y **sobre esa lista filtrada** se busca el id.

```python
    horarios_doctor = [h for h in horarios if h.doctor_id == doctor_id]
    if not horarios_doctor:  # RN-8
        raise ValueError("El medico no tiene horarios de atencion registrados.")
    if not any(h.esta_disponible(fecha, hora) for h in horarios_doctor):  # RN-10
        raise ValueError("La fecha/hora esta fuera del horario de atencion del medico.")
    if any(c.doctor_id == doctor_id and c.fecha == fecha and c.hora == hora for c in citas):  # RN-11
        raise ValueError("El medico ya tiene una cita agendada en esa fecha y hora.")
```

Tres validaciones seguidas, cada una con su regla de negocio:

- **RN-8**: se filtran los horarios de ese médico en particular; si la
  lista queda vacía (`not horarios_doctor` es `True` cuando está vacía), no
  tiene horarios registrados todavía → error.
- **RN-10**: usa `any(...)` junto con el método `esta_disponible(fecha,
  hora)` de `HorarioDoctor` que ya vimos en la sección 4 — si **ninguno**
  de los horarios de ese médico cubre esa fecha/hora, error.
- **RN-11**: recorre **todas** las citas del sistema buscando si ya hay
  alguna con el mismo médico, misma fecha y misma hora — si existe, error
  (no se puede duplicar una cita).

```python
    cita = Cita(paciente_id, doctor_id, fecha, hora,
                datos["tipo_consulta"].upper(), datos["motivo"])  # nace PENDIENTE (RN-12)
    cita.id = nuevo_id(citas)
    citas.append(cita)
    return jsonify(cita.to_dict()), 201
```

Si pasó las tres validaciones, recién ahí se crea el objeto `Cita` de
verdad (el constructor de `Cita`, que vimos en la sección 5, hace sus
propias validaciones también — tipo de consulta válido y que tenga
motivo). `.upper()` convierte el texto a mayúsculas, para que da igual si
en Postman escribiste `"primera_vez"` o `"PRIMERA_VEZ"`, siempre se compara
en mayúsculas contra `TipoConsulta.OPCIONES`. Después se le asigna un id
nuevo con `nuevo_id(citas)`, se agrega a la lista `citas` con `.append`, y
se devuelve como JSON con código `201` (se creó algo nuevo).

Todas las demás rutas de `app.py` siguen exactamente este mismo patrón:
**leer JSON → buscar objetos relacionados → validar reglas que necesitan
ver varias listas a la vez → crear/modificar el objeto (que valida sus
propias reglas internas) → guardarlo en la lista → devolver JSON.**

---

## Resumen de qué regla de negocio vive dónde

| Regla | Dónde se aplica |
|---|---|
| RN-1 (login) | `app.py` → `/login`, usando `Usuario.verificar_password` |
| RN-2 (un rol por usuario) | `models/usuario.py`, fijado por cada subclase |
| RN-4 (DUI único) | `app.py` → `crear_paciente` |
| RN-5 (campos obligatorios) | `models/paciente.py` → `Paciente.__init__` |
| RN-6 (baja lógica) | `app.py` → `eliminar_paciente` + `Paciente.desactivar` |
| RN-8, RN-9 (horarios) | `models/horario_doctor.py` + `app.py` → `registrar_horario` |
| RN-10 (cita dentro de horario) | `models/horario_doctor.py` → `esta_disponible` |
| RN-11 (cita duplicada) | `app.py` → `agendar_cita` |
| RN-12 a RN-15 (estados de cita) | `models/cita.py` (`TRANSICIONES_VALIDAS`) |
| RN-16, RN-19 (consulta válida) | `app.py` → `registrar_consulta` |
| RN-17 (datos obligatorios de consulta) | `models/consulta.py` |
| RN-18 (adjuntos) | `models/consulta.py` → `adjuntar_archivo` |
| RN-20, RN-21 (receta) | `models/receta.py` |
| RN-23 a RN-25 (stock) | `models/medicamento.py` → `descontar_stock` |
| RN-26 (alerta de stock) | `models/medicamento.py` → `requiere_alerta_abastecimiento` |
| RN-27, RN-28 (reportes) | `app.py` → `generar_reporte` + `models/reporte.py` |
