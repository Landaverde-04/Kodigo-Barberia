# Matriz de revisión según el cambio

Selecciona lo que afecta la entrega; no ejecutes todos los casos por rutina.

| Área | Caso permitido | Caso adverso o límite |
|---|---|---|
| Listado del cliente | Muestra citas propias y filtro válido | Parámetros de otro cliente no amplían el queryset; estado desconocido no produce 500 |
| Reservas | Horario futuro libre, precio tomado del servidor | Superposición, domingo, fuera del horario o precio manipulado; concurrencia en PostgreSQL |
| Cancelación | Cliente propietario antes del inicio o barbero asignado/admin | Cita ajena, cliente después del inicio, transición terminal, GET o POST sin CSRF |
| Finalización | Barbero asignado/admin desde la hora de fin | Antes del fin, barbero ajeno o cita ya cancelada/completada |
| Registro | Cuenta Cliente y contraseña válida | Nombre duplicado, contraseña débil, privilegios enviados por el navegador |
| Catálogo/perfiles | Datos activos y campos públicos | Acceso al CRUD sin rol, carga inválida o exposición de correo/historial |
| Agenda/panel | Fecha local correcta, resumen derivado de la base | Fecha inválida/extrema, acceso de otro rol o mezcla de agendas |
| Navegación | Enlace resuelve y conserva selección | Acceso sin permiso o redirección externa manipulada |

Para un filtro de estado, comprueba los tres estados del enum existente, opción sin filtro, citas futuras e históricas, ausencia de coincidencias y ausencia de escrituras. Comprueba propiedad para cada estado, no solo en el listado general.

Un resultado de ejemplo no es evidencia: anota el comando y salida reales de tu ejecución. Para revisión visual móvil hace falta observar el navegador; una prueba del cliente Django no la sustituye.
