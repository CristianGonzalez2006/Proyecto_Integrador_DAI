    Reglas de Negocios
Gestión de usuarios
1.	Todo usuario deberá autenticarse mediante su correo electronico y contraseña antes de acceder al sistema.
2.	Cada usuario tendrá asignado un único rol (administrador, médico o recepcionista), el cual determinará a las funciones que podrá acceder.
3.	Solo los usuarios con el rol de Administrador podrán gestionar usuarios, generar reportes generales y modificar información administrativa del sistema.

    Gestión de pacientes
4.	El DUI de cada paciente deberá ser único dentro del sistema para evitar registros duplicados.
5.	Ningún paciente podrá registrase si no posee como mínimo su nombre completo, DUI, fecha de nacimiento, teléfono y dirección.
6.	Un paciente que posee historial clínico, consultas o citas registradas no podrá ser eliminado físicamente del sistema; únicamente podrá cambiarse a su estado inactivo.
7.	Todo paciente deberá contar con un expediente médico único, el cual almacenará el historial de todas son consultas.

    Gestión de médicos y horarios
8.	Todo medico deberá tener al menos un horario de atención registrado antes de poder recibir citas.
9.	No se permitirá registrar horarios que superpongan para un mismo médico. 
10.	 Las citas únicamente podrán asignarse dentro del horario de atención correspondiente al médico seleccionado.

    Gestión de citas
11.	No podrán existir dos citas programadas para un mismo médico en la misma fecha y hora.
12.	 Toda cita deberá registrase inicialmente con el estado pendiente.
13.	Una cita únicamente podrá cambiar al estado de confirmada, atendida o cancelada, siguiendo el flujo establecido por el sistema.
14.	 Una cita cancelada no podrá ser atendida ni generar una consulta médica.
15.	 Una cita atendida no podrá modificarse no volver a programarse.

    Gestión de consultas médicas
16.	 Solo podrá registrase una consulta médica cuando la cita correspondiente haya sido atendida.
17.	 Cada consulta deberá contener obligatoriamente el tipo de consulta, diagnóstico, observaciones médicas y signos vitales del paciente.
18.	 Cada consulta podrá tener archivos adjuntos asociados, como resultados de exámenes o imágenes médicas.
19.	 Cada consulta pertenecerá únicamente a una cita médica. 

    Gestión de recetas
20.	Cada receta médica deberá estar asociada a una única consulta.
21.	 No podrá emitirse una receta si no contiene al menos un medicamento registrado.
22.	Al emitir una receta, el sistema generara automáticamente un documento en formato PDF con la prescripción médica.

    Gestión de inventario
23.	Cada vez que un medicamento sea incluido en una receta, el sistema deberá descontar automáticamente la cantidad correspondiente del inventario.
24.	No se permitirá registrar una receta cuando la cantidad solicitada de un medicamento sea mayor al stock disponible.
25.	El stock de un medicamento nunca podrá ser negativo.
26.	Cuando el stock de un medicamento alcance o sea inferior al stock mínimo definido, el sistema deberá generar una altera de abastecimiento.

    Gestión de reportes
27.	Solo los usuarios con rol Administrativo podrán generar reportes del sistema.
28.	Todo reporte deberá filtrarse mediante un rango de fechas válido.
29.	El sistema permitirá exportar los reportes generados en formato pdf.

    Seguridad del sistema
30.	El sistema registrará las acciones críticas realizadas por los usuarios, como el inicio de la sesión, la creación de pacientes, el registro de consultas y emisión de recetas.








