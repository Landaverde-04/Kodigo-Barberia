# Pruebas de humo con evidencia visual

**Ejecución:** 29 de noviembre de 2026, zona America/El_Salvador. Aplicación local en `http://127.0.0.1:8000`, Django y PostgreSQL. Versión base Git: `315f79044610738ec854900375fcbc6c934f41b8`, con cambios locales de skills, filtro y documentación. Se utilizó el navegador integrado de Codex, con su tamaño de ventana predeterminado estrecho y capturas de página completa.

## Consulta sin ejecutar el proyecto

Este informe y las imágenes se pueden leer desde el repositorio sin iniciar Django. Para una presentación cómoda, descarga/clona el proyecto y abre **[galeria.html](galeria.html)** en el navegador: funciona sin servidor y utiliza solamente imágenes y estilos locales. En GitHub también puedes leer este informe y abrir las imágenes. Los JPEG son capturas originales, sin retoques ni datos reconstruidos.

## Alcance y resultado

Se ejecutaron los pasos descritos a continuación mediante la interfaz real. Los resultados observados coincidieron con lo esperado en estos recorridos: catálogo, autenticación, selección de servicio, disponibilidad, reserva, agenda, cancelación, filtro de historial, restricción de acceso y administración básica de servicios. Las capturas documentan estados concretos; no sustituyen una prueba exhaustiva del sistema ni garantizan todos los casos de seguridad.

Cuentas utilizadas: `demo_cliente1`, `demo_barbero1` y `demo_admin`. Son cuentas ficticias locales. Las capturas no incluyen contraseñas ni contenido de `.env`.

## Cambios de datos durante la prueba

- Se creó la **cita 11**: Corte clásico, cliente demo_cliente1, Alex Demo, **30/11/2026 de 09:00 a 09:30**, 8 USD. Se canceló desde demo_barbero1 y quedó conservada como CANCELLED. El horario volvió a estar disponible.
- Se creó el **servicio 5**, `Humo visual 29-11-2026`, 7 USD, 30 minutos. Quedó inactivo para no alterar la oferta pública.
- No se eliminaron citas, cuentas ni servicios anteriores. La cita cancelada de Corte premium y el texto «prueba humo» del perfil ya existían antes de este recorrido.
- No se crearon usuarios nuevos, se modificaron contraseñas o se alteró el reloj del equipo. Al terminar se cerró la sesión administrativa.

## Límites de esta evidencia

El registro se comprobó visualmente y con envío vacío; **no se ejecutó un alta exitosa de cliente en esta sesión**. El perfil de barbero y la gestión de perfiles se consultaron sin editar. Se comprobó el rechazo de finalización anticipada, **no una finalización exitosa**, porque la cita era futura. No se probaron concurrencia, carga de imágenes, recuperación de contraseña ni otras resoluciones de pantalla en este recorrido. Algunas tablas requieren desplazamiento horizontal en la ventana estrecha; las capturas no muestran necesariamente todas sus columnas a la vez. No se ejecutó una suite automatizada nueva para este informe; las pruebas automatizadas y de skills están documentadas por separado.

## Recorrido y capturas

### 01. Visitante · Portada

**Resultado observado:** Se abrió /web/ sin sesión. La portada muestra identidad y accesos a servicios, barberos, registro y login.

![Visitante · Portada](capturas/01-portada.jpg)

### 02. Visitante · Servicios

**Resultado observado:** Se consultaron servicios públicos con precio y duración; las imágenes ausentes no impiden mostrar el catálogo.

![Visitante · Servicios](capturas/02-catalogo-servicios.jpg)

### 03. Visitante · Barberos

**Resultado observado:** Se consultaron los perfiles públicos Alex, Bruno y Carlos Demo y el perfil de prueba existente.

![Visitante · Barberos](capturas/03-barberos-publicos.jpg)

### 04. Visitante · Protección de la reserva

**Resultado observado:** Al elegir Corte clásico desde el catálogo se solicitó login conservando el destino y el servicio. La captura se tomó antes de introducir credenciales.

![Visitante · Protección de la reserva](capturas/04-login-reserva.jpg)

### 05. Cliente · Continuidad del flujo

**Resultado observado:** Con demo_cliente1 se inició sesión y la pantalla conservó Demo · Corte clásico, 8 USD y 30 minutos.

![Cliente · Continuidad del flujo](capturas/05-servicio-preseleccionado.jpg)

### 06. Cliente · Disponibilidad

**Resultado observado:** Para Alex Demo el 30/11/2026, la cita existente de 08:00 bloquea 08:00 y 08:15; 09:00 está disponible.

![Cliente · Disponibilidad](capturas/06-horarios-disponibles.jpg)

### 07. Cliente · Resumen

**Resultado observado:** Se seleccionó 09:00. El resumen muestra 30/11/2026, 09:00–09:30, Alex Demo, Corte clásico y precio de 8 USD.

![Cliente · Resumen](capturas/07-resumen-reserva.jpg)

### 08. Cliente · Confirmación automática

**Resultado observado:** Se pulsó Confirmar reserva. Se creó la cita 11 como Confirmada y se mostró el mensaje Tu cita quedó confirmada.

![Cliente · Confirmación automática](capturas/08-cita-confirmada.jpg)

### 09. Cliente · Horario bloqueado

**Resultado observado:** Se volvió a consultar la misma combinación. La opción 09:00 ya no aparece; el recuento del control de esa hora fue 0.

![Cliente · Horario bloqueado](capturas/09-horario-ocupado.jpg)

### 10. Barbero · Agenda por fecha

**Resultado observado:** Se inició sesión como demo_barbero1 y se navegó al 30/11/2026. La agenda contiene la nueva cita de Corte clásico a las 09:00, además de datos anteriores.

![Barbero · Agenda por fecha](capturas/10-agenda-barbero.jpg)

### 11. Barbero · Regla de finalización

**Resultado observado:** Se intentó completar la cita 11 antes de su fin. El sistema respondió: La cita se puede completar cuando llegue su hora de fin.

![Barbero · Regla de finalización](capturas/11-finalizacion-anticipada-rechazada.jpg)

### 12. Barbero · Cancelación

**Resultado observado:** Se canceló la cita 11 desde su agenda con un motivo ficticio. Se mostró La cita fue cancelada y el estado pasó a Cancelada sin borrar el registro.

![Barbero · Cancelación](capturas/12-cancelacion-barbero.jpg)

### 13. Barbero · Perfil privado

**Resultado observado:** Se abrió el perfil propio, mostrando nombre, descripción y formulario de foto opcional. No se editó ni subió una foto en esta ejecución.

![Barbero · Perfil privado](capturas/13-perfil-barbero.jpg)

### 14. Cliente · Historial y filtro

**Resultado observado:** Se volvió a iniciar sesión como demo_cliente1. Al filtrar Cancelada, la nueva cita aparece en el historial con ese estado.

![Cliente · Historial y filtro](capturas/14-historial-filtrado.jpg)

### 15. Cliente · Disponibilidad recuperada

**Resultado observado:** Tras cancelar, se consultó la misma fecha y servicio: 09:00 vuelve a aparecer. El recuento del control fue 1.

![Cliente · Disponibilidad recuperada](capturas/15-horario-liberado.jpg)

### 16. Cliente · Acceso administrativo rechazado

**Resultado observado:** Con sesión Cliente se abrió /panel/ directamente. La aplicación mostró Acceso denegado y No tienes permiso para ver esta página.

![Cliente · Acceso administrativo rechazado](capturas/16-cliente-sin-acceso-panel.jpg)

### 17. Administrador · Resumen por fecha

**Resultado observado:** Con demo_admin se consultó 30/11/2026: cinco citas, tres confirmadas y dos canceladas, incluyendo datos anteriores y la cita de esta prueba. Los conteos de cuentas son globales.

![Administrador · Resumen por fecha](capturas/17-dashboard-fecha.jpg)

### 18. Administrador · Catálogo privado

**Resultado observado:** Se abrió la administración del catálogo con accesos de creación, edición y activación/desactivación.

![Administrador · Catálogo privado](capturas/18-administrar-servicios.jpg)

### 19. Administrador · Crear servicio

**Resultado observado:** Desde Nuevo servicio se guardó Humo visual 29-11-2026, precio 7 USD y duración 30 minutos. Se mostró Servicio creado correctamente.

![Administrador · Crear servicio](capturas/19-servicio-creado.jpg)

### 20. Administrador · Baja lógica

**Resultado observado:** Se desactivó solo el nuevo servicio de humo. Se conservó en la lista como Inactivo y se mostró Servicio desactivado.

![Administrador · Baja lógica](capturas/20-servicio-desactivado.jpg)

### 21. Público · Oferta activa

**Resultado observado:** Se abrió el catálogo después de la baja: el servicio de humo ya no aparece. El recuento de su encabezado fue 0.

![Público · Oferta activa](capturas/21-catalogo-sin-inactivos.jpg)

### 22. Administrador · Perfiles registrados

**Resultado observado:** Se consultó el listado de barberos con estado y acceso a editar perfiles; no se cambiaron roles ni perfiles.

![Administrador · Perfiles registrados](capturas/22-administrar-barberos.jpg)

### 23. Visitante · Registro

**Resultado observado:** Después de cerrar sesión se abrió Crear cuenta. La pantalla ofrece identidad y contraseña, sin opciones de rol o privilegios.

![Visitante · Registro](capturas/23-registro-publico.jpg)

### 24. Visitante · Campos obligatorios

**Resultado observado:** Se envió el registro vacío: mostró errores por usuario y contraseñas obligatorios, sin crear una cuenta.

![Visitante · Campos obligatorios](capturas/24-registro-validacion.jpg)

