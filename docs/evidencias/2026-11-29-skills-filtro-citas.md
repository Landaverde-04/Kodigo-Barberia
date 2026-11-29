# Ejecución real de skills: filtro de Mis citas

Fecha: 29 de noviembre de 2026 (America/El_Salvador). Herramienta: Codex de escritorio. Rama: `kevin`. Commit base: `315f790`. Cambios de esta ejecución aún sin commit.

## Solicitud y carga

El usuario respondió «dale hazlo» a la propuesta de crear la skill de QA, utilizar la de desarrollo en una mejora pequeña y revisar esa misma mejora con QA. La mejora concretada fue el filtro por estado en Mis citas, ya propuesto en este chat.

Se leyeron explícitamente los archivos SKILL.md de ambas skills desde el repositorio. No se utilizó ni comprobó descubrimiento automático. Se aplicó primero `desarrollar-modulos-barberia` y luego `qa-barberia`. El mismo agente realizó ambas fases; esta ejecución no es una revisión independiente ni una comparación experimental con/sin skill.

## Desarrollo guiado

Se consultaron AGENTS, README, SAMUEL y las decisiones, modelos, contratos y reglas de trabajo compartidas. Se inspeccionaron `appointments/forms.py`, `views.py`, `selectors.py`, la plantilla de Mis citas y las pruebas existentes.

Las instrucciones de la skill se reflejan en decisiones verificables:

- Se identificó appointments como módulo responsable, sin cambiar modelos, firmas compartidas ni reglas de reserva.
- Se reutilizó `obtener_citas_cliente(actor=request.user)` antes de aplicar el filtro; no se sustituyó por un listado global.
- `FiltroCitasForm` obtiene opciones de `EstadoCita.choices`, sin introducir estados nuevos.
- El filtro es opcional, usa GET y afecta tanto Próximas como Historial. Un valor desconocido muestra error y no devuelve resultados; Limpiar filtro restaura la vista sin selección.
- Se conservaron las protecciones de sesión, rol Cliente y permiso de consulta.

Archivos funcionales: `appointments/forms.py`, `appointments/views.py`, `appointments/templates/appointments/mis_citas.html`. Pruebas: `appointments/tests_filtro.py`.

## QA aplicado

Se leyó `qa-barberia/references/matriz.md` y se revisó el diff. Se seleccionaron riesgos de un cambio de lectura: aislamiento entre clientes en los tres estados, parámetros manipulados, estado no válido, coincidencias vacías, confirmadas vencidas en historial, roles/permisos y ausencia de escrituras.

Se usaron datos sintéticos en la base temporal PostgreSQL de Django. La prueba de finalización utiliza un reloj simulado solo dentro de los tests; no altera el reloj del equipo ni datos reales. Las ocho pruebas nuevas usan un hasher rápido únicamente bajo override_settings del test; no cambian la configuración de la aplicación.

### Comandos y salidas observadas

Ejecutados desde la raíz del repositorio:

```powershell
.\.venv\Scripts\python.exe manage.py check
# System check identified no issues (0 silenced).

.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
# No changes detected

.\.venv\Scripts\python.exe manage.py test appointments.tests_filtro --noinput
# Ran 8 tests in 2.167s — OK

.\.venv\Scripts\python.exe manage.py test appointments.tests.VistasCitaTests appointments.tests.SelectoresCitaTests --noinput
# Ran 11 tests in 43.554s — OK

git diff --check
# Sin errores
```

Además se ejecutó el validador `quick_validate.py` incluido con skill-creator sobre las dos carpetas: ambas devolvieron `Skill is valid!`. Se reutilizó PyYAML de un directorio temporal; no se modificaron dependencias del proyecto. La validación de formato por sí sola no prueba comportamiento; las decisiones y pruebas anteriores documentan la aplicación concreta.

### Resultado y límites

19 pruebas aprobadas en dos ejecuciones. No se encontraron fallos en el alcance revisado. No se ejecutó la suite completa en esta tarea, ni se comprobó visualmente el navegador o el diseño móvil. No se crearon citas en la base local del usuario, migraciones, commits o publicaciones para demostrar la skill.

## Reproducción manual pendiente

Entrar como cliente, abrir Mis citas y elegir Confirmada o Cancelada; comprobar que solo quedan citas propias de ese estado. Pulsar Limpiar filtro para volver al listado. Visitar `/citas/?estado=PENDING`: debe mostrarse el error de validación sin un error 500. Estos pasos son una propuesta para el usuario, no una prueba manual ejecutada por el agente.

## Huellas de los artefactos evaluados

Las huellas corresponden al contenido de esta ejecución y permiten detectar cambios posteriores; no sustituyen el historial Git.

| Archivo | SHA-256 |
|---|---|
| `.github/skills/desarrollar-modulos-barberia/SKILL.md` | `4583ec3658f9e14a0e50d604f53098eb00d2e25e7ae77955500dcbb3c4e3021f` |
| `.github/skills/qa-barberia/SKILL.md` | `c3bdf5655bf7313df1ea31460aaec5c34c4d7a470415db6b64791e55c5b1b170` |
| `appointments/forms.py` | `935b142ccd12c5ce2abd8658ed99802a0afc8895d4c8933782644b8f15fa0b62` |
| `appointments/views.py` | `6568b0e0164ea16b45e2c913c92b5e229895a888e8db23c94690f800acab1d4b` |
| `appointments/templates/appointments/mis_citas.html` | `162876ff9ad1a1df02c3208e566d6d100170ebf966655991d022e125043dd3a2` |
| `appointments/tests_filtro.py` | `5bde76f4f619af3c88ff38d5349c8059a5b68323bb92ee83bcd06a58df284131` |
