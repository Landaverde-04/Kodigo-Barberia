---
name: qa-barberia
description: Revisa entregas de Distrito Barber con evidencia de código y pruebas Django/PostgreSQL. Úsala para comprobar permisos, propiedad de citas, disponibilidad, transiciones, validación de formularios o regresiones de flujos de cliente, barbero y administrador. Produce hallazgos reproducibles y distingue pruebas automatizadas de revisión visual; no implementa funciones nuevas durante una revisión.
metadata:
  author: equipo-distrito-barber
  version: "1.0"
---

# QA de Distrito Barber

Evalúa la entrega solicitada sin convertir una revisión limitada en una auditoría de todo el proyecto. Esta skill dirige al agente que verifica el sistema; no añade un chatbot a Django.

## Delimitar la revisión

Localiza la raíz con `manage.py` y `AGENTS.md`. Lee AGENTS, README, DECISIONES, MODELOS, CONTRATOS y TRABAJO_EN_EQUIPO dentro de docs donde corresponda, más el documento del responsable. Contrasta esas fuentes con el código real y el estado de Git. No atribuyas todos los cambios locales a la entrega revisada.

Identifica el comportamiento esperado, archivos afectados, actores y entradas manipulables. Si falta una regla de negocio o se propone cambiar un contrato, presenta la incertidumbre al equipo; no inventes el resultado esperado. Un permiso existente para implementar una tarea no exige pedirlo otra vez.

## Elegir comprobaciones con sentido

Usa [matriz.md](references/matriz.md) para seleccionar los casos pertinentes. Para cada riesgo relevante verifica una acción permitida y una prohibida o entrada inválida. Examina backend además de botones: los filtros visuales no demuestran aislamiento de datos.

- Comprueba roles/permisos y propiedad antes de confiar en el contenido de una respuesta.
- En reservas verifica que la escritura siga pasando por los servicios de Samuel y que no se alteren snapshots, transacciones ni restricciones PostgreSQL.
- Para cambios de solo lectura verifica parámetros, mensajes de error y ausencia de escrituras.
- Usa datos sintéticos en la base temporal de Django. No cargues datos demo en una base real ni borres información para facilitar una prueba sin autorización.
- Ejecuta desde la raíz `.venv\Scripts\python.exe manage.py check`, `manage.py makemigrations --check --dry-run`, pruebas pertinentes con `manage.py test <etiquetas> --noinput` y `git diff --check`. Integridad y concurrencia requieren PostgreSQL. No lo sustituyas por SQLite.
- Si una prueba falla, reproduce y localiza la causa. Una revisión no autoriza corregir archivos por sí sola; si también se encargaron correcciones, limita el arreglo al alcance autorizado y vuelve a comprobar los casos afectados.
- Si el entorno impide ejecutar una comprobación, registra el bloqueo y continúa las independientes. No anuncies éxito basándote solo en leer pruebas existentes.

## Entregar evidencia honesta

Presenta primero los hallazgos confirmados, con impacto, archivo/línea, reproducción, resultado esperado y observado. Separa sospechas de fallos reproducidos. Si no encuentras fallos, indica el alcance comprobado, sin garantizar que no existan errores fuera de él.

Registra comandos y resultados reales, número de pruebas y limitaciones: una respuesta HTML de Django no demuestra diseño móvil ni revisión visual en navegador. No marques pruebas de humo manuales como ejecutadas por mostrar una lista de pasos. No inventes activación automática de la skill ni independencia de revisión cuando el mismo agente desarrolló y revisó.

Cuando la tarea pida evidencia para la rúbrica, guarda el informe en `docs/evidencias/`, con fecha, solicitud, mecanismo real de carga de la skill, versión base y decisiones verificadas. Excluye credenciales y `.env`. No hagas commit/push/despliegue salvo autorización vigente.
