---
name: desarrollar-modulos-barberia
description: Implementa o modifica funciones Django de Distrito Barber respetando los contratos entre seguridad, servicios, citas, barberos y dashboard. Úsala al desarrollar formularios, vistas, consultas, plantillas o lógica de negocio del proyecto; identifica al responsable, reutiliza servicios y valida permisos y propiedad. Una revisión sin cambios corresponde al flujo de QA.
metadata:
  author: equipo-distrito-barber
  version: "1.0"
---

# Desarrollar módulos de Distrito Barber

Entrega la función solicitada sobre el código existente, conservando los límites entre módulos. Esta skill dirige al agente de desarrollo; no añade un agente al sitio ni autoriza funciones adicionales.

## Ubicar la tarea

1. Localiza la raíz real del repositorio: debe contener `manage.py` y `AGENTS.md`. No asumas que el directorio abierto es la barbería. Todos los caminos del proyecto citados aquí parten de esa raíz; los de `references/` parten de esta carpeta.
2. Lee `AGENTS.md`, `README.md`, `docs/DECISIONES.md`, `docs/MODELOS.md`, `docs/CONTRATOS.md` y `docs/TRABAJO_EN_EQUIPO.md`. Lee el documento del responsable: `LANDAVERDE-04.md` para seguridad/core/configuración/integración; `SAMUEL.md` para appointments; `MAX.md` para services/website; `WILBER.md` para barbers/dashboard.
3. Examina el estado de Git y el código relevante antes de editar. Conserva cambios ajenos. Distingue un contrato documentado de una función realmente implementada.
4. Explica brevemente el módulo afectado, qué reutilizarás y el comportamiento observable esperado. No detengas cambios ya autorizados para pedir aprobación rutinaria.

## Resolver incertidumbres

Si falta una regla de negocio o la solución exige modificar modelos, firmas compartidas, dependencias, permisos canónicos o el alcance de otro integrante, comprueba primero si el usuario ya lo autorizó. Si no existe respuesta, presenta la duda, su impacto y una propuesta al integrante para que consulte al equipo. Deja pendiente solo esa parte y continúa lo independiente. No interpretes el silencio como acuerdo. Las elecciones ordinarias de implementación que respetan los contratos no requieren nueva consulta.

## Implementar sobre las interfaces existentes

- Conserva `seguridad.Usuario`; no crees otro usuario, cliente, servicio, barbero ni cita equivalente. Formularios con campos editables explícitos; nombres propios en español sin tildes e interfaz en español.
- Coloca presentación en templates, validación de entrada en forms, coordinación HTTP en views y reglas reutilizables en services/selectors según la estructura real de la app. No muevas código ajeno solo por uniformidad.
- Registro público: reutiliza `seguridad.services.registrar_cliente`; no aceptes roles, staff, superusuario o permisos del navegador. Asignación de roles: reutiliza `asignar_rol`.
- Toda escritura de citas pasa por `appointments/services.py`: `reservar_cita`, `cancelar_cita` o `completar_cita`. Las agendas consumen los selectores existentes. No escribas estados desde formularios, vistas, señales o admin para saltar esa capa.
- Aplica rol, permisos y propiedad en el backend. En vistas privadas usa los helpers existentes; filtra citas por el actor antes de devolverlas. POST y CSRF para escrituras. Los botones ocultos solo complementan estas verificaciones.
- Conserva snapshots, transacciones, orden de bloqueo y restricción de superposición descritos en CONTRATOS. Reutiliza `core.horarios`; no copies horarios ni inventes estados, pagos, turnos individuales o políticas de reprogramación.
- Usa namespaces y bloques de plantillas reales. Cuando cambies enlaces, comprueba que la ruta exista y que rol/permisos coincidan con el destino. Conserva los parámetros necesarios del flujo y valida destinos de redirección.

## Verificar y entregar

Elige pruebas observables según lo modificado: un caso válido y los fallos relevantes de permisos, propiedad, validación o concurrencia. Si cambias un flujo compartido, comprueba las pantallas consumidoras. No inventes resultados ni crees pruebas que solo comparen el código con su propia implementación.

En Windows utiliza el Python local `.venv\Scripts\python.exe` desde la raíz. Ejecuta `manage.py check`, `manage.py makemigrations --check --dry-run` y las pruebas pertinentes con `manage.py test <etiquetas> --noinput`; usa PostgreSQL para integridad y concurrencia. Ejecuta `git diff --check`. Si falta entorno o acceso, informa qué no pudiste ejecutar y por qué; no cambies a SQLite ni borres migraciones para conseguir un resultado positivo. La carga `cargar_datos_prueba` modifica la base local: úsala solo cuando la tarea requiera datos y exista autorización.

Informa qué cambió, archivos afectados, comandos realmente ejecutados, resultados y pendientes. No declares que hubo una revisión visual por ejecutar pruebas de Django. Haz commit, push o despliegue únicamente cuando la petición o autorización vigente lo incluya.

Para solicitudes de ejemplo y criterios observables consulta [ejemplos.md](references/ejemplos.md). Para registrar una ejecución de la skill para la rúbrica consulta [evidencia.md](references/evidencia.md). No presentes ejemplos como ejecuciones realizadas.
