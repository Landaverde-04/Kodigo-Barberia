# Distrito Barber

Sistema de una barbería desarrollado por cuatro integrantes en cinco días. Esta entrega prepara la base compartida: modelos, migraciones, estructura, utilidades de seguridad/horario y documentación para trabajar en paralelo. Las funcionalidades de cada módulo se desarrollan a partir de esta base.

## Empieza por tu documento

| Integrante | Aplicaciones | Documento |
|---|---|---|
| Landaverde-04 | seguridad, core y arquitectura | [Tu trabajo](LANDAVERDE-04.md) |
| Samuel | appointments | [Citas y disponibilidad](SAMUEL.md) |
| Max | services, website | [Servicios y sitio público](MAX.md) |
| Wilber | barbers, dashboard | [Barberos, agenda y dashboard](WILBER.md) |

Antes de pasar tu tarea a una IA, indícale que lea [AGENTS.md](AGENTS.md), los documentos comunes y tu archivo individual. Cada tarea incluye un prompt. Ante dudas, incertidumbre o cambios que afecten trabajo ajeno, consultar al equipo antes de implementarlos.

## Documentación común

- [Guía corta de GitHub con capturas](GUIA_GITHUB.md).

- [Instalación Windows paso a paso](docs/INSTALACION_WINDOWS.md).
- [Decisiones aprobadas y límites](docs/DECISIONES.md).
- [Modelos y relaciones](docs/MODELOS.md).
- [Contratos entre módulos](docs/CONTRATOS.md).
- [Trabajo en equipo y Git](docs/TRABAJO_EN_EQUIPO.md).
- [CLAUDE.md](CLAUDE.md): entrada a las mismas reglas para Claude.

## Estado real

Disponible: autenticación, cuentas y roles; PostgreSQL y modelos compartidos; catálogo y administración de servicios; portada y catálogo público de barberos; disponibilidad, reserva confirmada, citas propias, historial y cancelación; perfiles de barbero, agenda propia con cancelación/finalización y dashboard administrativo por fecha. El menú ofrece accesos según rol y permisos. El catálogo enlaza con reservas y conserva el servicio elegido al solicitar inicio de sesión.

Disponible también: registro público de clientes en `/seguridad/registro/`, accesible desde el sitio público y el login. La cuenta se crea sin privilegios, valida contraseña y nombre de usuario, y permite continuar la reserva después de iniciar sesión.

Pendiente: dos skills con evidencia de uso y preparación final del despliegue. La raíz / conserva el inicio privado; la portada pública está en /web/.

El catálogo se puede cargar desde Django Admin con un superusuario. Allí usuarios, grupos, perfiles y citas se ofrecen en modo consulta para evitar escrituras que omitan reglas. Las cuentas y sus roles se editan desde /seguridad/; la asignación Barbero crea/reactiva el perfil. No se crean superusuarios ni contraseñas predeterminadas.

## Estructura

```text
distrito_barber/  configuración y rutas generales — usuario
core/             ModeloBase, horario, identidad y layout — usuario
seguridad/        Usuario, roles, autenticación y permisos — usuario
services/         Servicio y catálogo — Max
website/          sitio público, sin tablas propias — Max
appointments/     Cita, disponibilidad y transiciones — Samuel
barbers/          Barbero y agenda propia — Wilber
dashboard/        consultas administrativas, sin tablas propias — Wilber
docs/             decisiones, contratos, instalación y tareas
```

Usuario único: seguridad.Usuario. No crear accounts.User ni una tabla Cliente. Las apps conservan los nombres distribuidos; los modelos/campos/funciones nuevos siguen el español sin tildes de la plantilla.

## Acuerdos básicos

- Grupos fijos: Cliente, Barbero y Administrador. Superusuario equivale a administrador; is_staff por sí solo no es rol del negocio.
- Horario común: lunes a sábado, 08:00–17:00, zona America/El_Salvador; comienzos y duraciones en intervalos de 15 minutos.
- Reserva disponible: CONFIRMED automáticamente. Solo se pasa a CANCELLED o COMPLETED.
- Cliente cancela su cita antes del inicio. Barbero asignado/admin cancelan confirmadas y completan a partir de la hora de fin.
- Precio/duración/nombre se conservan en la cita al reservar. No recalcular históricos al editar el catálogo.
- PostgreSQL local; Render se prepara al final.

## Instalación rápida (PowerShell)

Para principiantes, seguir la guía detallada enlazada arriba. Aquí se asumen Python 3.12 y PostgreSQL 18 instalados.

```powershell
git clone https://github.com/Landaverde-04/Kodigo-Barberia.git
cd Kodigo-Barberia
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

En pgAdmin, conectar al servidor local como postgres. En Login/Group Roles → Create → Login/Group Role, crear barberia, asignarle una contraseña y activar Can login? y Create databases? (para pruebas locales). Mantener Superuser? y Create roles? en No. En Databases → Create → Database, crear distrito_barber y seleccionar Owner: barberia.

La guía detallada explica cada pestaña, valor y comprobación. Si el usuario o la base ya existen, revisar sus propiedades; no borrarlos ni recrearlos.

En PowerShell, copiar .env.example a .env solo si todavía no existe. Completar SECRET_KEY y DATABASE_URL con los valores de tu equipo. Generar una clave con:

```powershell
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(50))"
```

No subir .env ni compartir sus credenciales. Conservar DEBUG=True y los hosts locales para desarrollo.

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py preparar_roles
.\.venv\Scripts\python.exe manage.py runserver
```

Abrir http://127.0.0.1:8000/ e ingresar con la cuenta creada. Django Admin está en /admin/. preparar_roles es idempotente: inicializa los tres grupos y establece la matriz canónica de permisos; no crea cuentas. No ejecutarlo para conservar cambios experimentales de permisos: coordinar antes cualquier modificación de esa matriz.

La migración de appointments instala btree_gist, necesaria para evitar intervalos superpuestos. La cuenta propietaria de la base puede instalar esta extensión trusted. Si falla, consultar permisos/instalación con el equipo; no quitar la operación ni la restricción. Las migraciones anteriores de seguridad se conservan intactas.

## Datos de prueba para empezar

Después de configurar `.env` y ejecutar `migrate`, puedes llenar tu base local sin crear manualmente los servicios, barberos y clientes:

```powershell
.\.venv\Scripts\python.exe manage.py cargar_datos_prueba
```

El script es un comando Django ubicado en `core/management/commands/cargar_datos_prueba.py`. Requiere `DEBUG=True`. Si faltan grupos, inicializa los roles canónicos; si ya existen, conserva su configuración. No requiere un superusuario previo.

| Rol | Usuarios | Contraseña inicial |
|---|---|---|
| Administrador del sistema | `demo_admin` | `admin` |
| Barberos | `demo_barbero1`, `demo_barbero2`, `demo_barbero3` | `admin` |
| Clientes | `demo_cliente1`, `demo_cliente2`, `demo_cliente3` | `admin` |

Son cuentas ficticias para desarrollo local, con correos `@example.invalid`, sin cambio obligatorio de contraseña. `demo_admin` usa el login normal del sistema; no es superusuario ni permite entrar a `/admin/`. Para Django Admin sigue siendo necesario `createsuperuser`.

La carga añade cuatro servicios ficticios (15, 30, 45 y 60 minutos), tres perfiles de barbero y nueve citas: seis confirmadas y tres canceladas, distribuidas en los próximos tres días de lunes a sábado. Reserva en el primer horario disponible y conserva precios y duraciones históricos mediante los servicios de Samuel. No crea citas completadas de forma artificial.

El comando imprime las fechas, horas y cuentas de cada cita. Con `demo_cliente1`, consulta **Mis citas**; con `demo_barbero1`, abre **Mi agenda** en la fecha impresa; con `demo_admin`, consulta **Panel administrativo** en esa misma fecha. En `/web/servicios/` puedes iniciar otra reserva. Las fotos son opcionales y no se cargan imágenes.

Puedes repetir el comando: no duplica los ejemplos existentes ni restablece contraseñas o estados de citas. Conserva tus datos y las cuentas `prueba_*`; si un nombre `demo_*` pertenece a otra cuenta o tiene otro rol/estado, detiene y revierte la carga en lugar de sobrescribirlo. Las fechas de ejemplos ya creados no se mueven al repetir: para una reserva nueva usa la pantalla de reservas. Los precios de estos servicios son ficticios, no una decisión comercial.

## Actualización y comprobaciones

Después de incorporar una actualización coordinada, instalar requirements.txt y aplicar migrate. No ejecutar makemigrations solo por descargar código.

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe manage.py test
git diff --check
```

Las pruebas usan PostgreSQL y crean/destruyen su propia base temporal. No borrar migraciones o datos de otros compañeros. La instalación no importa automáticamente información desde SQLite.

## Imágenes y despliegue

Las imágenes locales van a media/ y se sirven bajo /media/ únicamente con DEBUG=True. media/, .venv/ y .env están ignorados por Git. La marca se configura con NOMBRE_BARBERIA; el sello del inicio contiene además las palabras DISTRITO/BARBER.

Render y la persistencia de imágenes en producción se prepararán al final. No añadir archivos ni dependencias de despliegue en esta etapa.
