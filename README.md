# Distrito Barber

Aplicación web para gestionar una barbería: catálogo público de servicios y barberos, registro de clientes, reservas con confirmación automática, agenda del barbero y panel administrativo.

Desarrollada con Django, PostgreSQL y plantillas HTML con Bootstrap. Incluye dos skills propias para guiar a un agente de IA durante el desarrollo y la revisión de funcionalidades.

## Demostración visual

Consulta las [pruebas de humo con 24 capturas y resultados](docs/evidencias/humo-2026-11-29/INFORME.md). Para verlas sin ejecutar Django, descarga el proyecto y abre [la galería local](docs/evidencias/humo-2026-11-29/galeria.html) en tu navegador. El informe explica las acciones realizadas, cambios en datos y límites de la comprobación.

## Funcionalidades

| Acceso | Funciones |
|---|---|
| Visitante | Consultar servicios, precios, duración y barberos; crear una cuenta de cliente. |
| Cliente | Consultar disponibilidad, reservar, ver próximas citas e historial, filtrar por estado y cancelar una cita propia antes de su inicio. |
| Barbero | Editar su descripción/foto, consultar su agenda por fecha y cancelar o completar las citas asignadas. |
| Administrador | Gestionar cuentas y roles, servicios y perfiles de barbero; consultar citas y estadísticas por fecha. |

Las reservas disponibles se confirman automáticamente. El horario común es de lunes a sábado, de **08:00 a 17:00**, en la zona `America/El_Salvador`, con inicios y duraciones en intervalos de 15 minutos. El barbero asignado o administrador puede cancelar citas confirmadas y completarlas desde su hora de fin.

Los estados son Confirmada, Cancelada y Completada. PostgreSQL impide superposiciones de citas no canceladas del mismo barbero. Cada reserva conserva el nombre, precio y duración del servicio de ese momento, aunque después se edite el catálogo.

## Tecnologías y requisitos

- Python 3.12.
- Django 6.0.4 y dependencias fijadas en [requirements.txt](requirements.txt).
- PostgreSQL 18 para desarrollo local y pruebas.
- pgAdmin para crear y administrar la base local.
- Git para descargar el proyecto.
- Bootstrap 5 para la interfaz; sus recursos se cargan desde CDN.

El entorno local y la base de datos se configuran por separado. `.venv/` contiene Python y librerías; `.env` contiene variables de configuración y credenciales. Ambos están excluidos de Git.

## Instalación local en Windows

Para instrucciones con más detalle, consulta la [guía de instalación](docs/INSTALACION_WINDOWS.md).

### 1. Descargar e instalar dependencias

Abre PowerShell y ejecuta:

```powershell
git clone https://github.com/Landaverde-04/Kodigo-Barberia.git
cd Kodigo-Barberia
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Los comandos siguientes se ejecutan desde la raíz del proyecto, donde está `manage.py`. Se usa directamente el Python del entorno, sin necesidad de activarlo.

### 2. Crear la base con pgAdmin

Conecta a tu servidor PostgreSQL local como `postgres`:

1. En **Login/Group Roles → Create → Login/Group Role**, crea el usuario `barberia` y asigna una contraseña.
2. En **Privileges**, activa **Can login?** y **Create databases?**. Este último permiso permite que Django cree su base temporal de pruebas. Mantén **Superuser?** y **Create roles?** desactivados.
3. En **Databases → Create → Database**, crea `distrito_barber` con **Owner: barberia**.

Si el usuario o la base ya existen, utiliza sus datos actuales sin borrarlos. Las migraciones instalan la extensión `btree_gist` para la restricción contra reservas superpuestas; la cuenta propietaria debe poder instalarla.

### 3. Configurar las variables de entorno

Copia el archivo de ejemplo solo si todavía no tienes `.env`:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Genera una clave para Django:

```powershell
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(50))"
```

Edita `.env` y completa los valores:

```dotenv
DEBUG=True
SECRET_KEY=PEGA_AQUI_LA_CLAVE_GENERADA
ALLOWED_HOSTS=localhost,127.0.0.1
NOMBRE_BARBERIA=Distrito Barber
DATABASE_URL=postgresql://barberia:TU_PASSWORD@127.0.0.1:5432/distrito_barber
```

Usa la contraseña asignada en pgAdmin. Los caracteres reservados de una URL deben codificarse dentro de la contraseña; por ejemplo, `@` se representa como `%40`. `.env.example` contiene la plantilla completa. No publiques tu `.env` ni sus credenciales.

### 4. Preparar el sistema

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py preparar_roles
```

`preparar_roles` inicializa Cliente, Barbero y Administrador con sus permisos canónicos. No crea cuentas. Repetirlo restablece esa matriz de permisos, por lo que no debe usarse para conservar personalizaciones manuales de los grupos.

### 5. Cargar datos de demostración

Para empezar con servicios, barberos, clientes y citas disponibles:

```powershell
.\.venv\Scripts\python.exe manage.py cargar_datos_prueba
```

La carga requiere `DEBUG=True` y está implementada en [cargar_datos_prueba.py](core/management/commands/cargar_datos_prueba.py). Incluye:

- Cuatro servicios ficticios de 15, 30, 45 y 60 minutos, con precios de ejemplo.
- Tres perfiles de barbero y tres clientes.
- Una cuenta administradora del negocio.
- Nueve citas iniciales: seis confirmadas y tres canceladas, distribuidas en los próximos tres días de lunes a sábado.

| Rol | Usuarios | Contraseña inicial |
|---|---|---|
| Administrador | `demo_admin` | `admin` |
| Barbero | `demo_barbero1`, `demo_barbero2`, `demo_barbero3` | `admin` |
| Cliente | `demo_cliente1`, `demo_cliente2`, `demo_cliente3` | `admin` |

Son cuentas locales ficticias con correos `@example.invalid`. El comando imprime las fechas y horas de las citas; usa esas fechas para consultar la agenda y el panel. Las imágenes son opcionales y no se cargan fotos de ejemplo.

La carga puede repetirse: conserva contraseñas, estados y fechas de ejemplos existentes y no los duplica. No elimina datos anteriores. Si encuentra un nombre de cuenta demo ocupado con otra identidad o rol, detiene y revierte la carga. No desplaza las citas antiguas a nuevas fechas al repetirla.

`demo_admin` entra por el login normal de la aplicación; no es superusuario y no permite acceder a Django Admin. Para usar `/admin/`, crea aparte un superusuario:

```powershell
.\.venv\Scripts\python.exe manage.py createsuperuser
```

También puedes omitir los datos demo y crear las cuentas y servicios desde las pantallas administrativas usando un superusuario. El registro público siempre crea clientes y aplica validación de contraseñas; las cuentas de demostración no representan esa política de registro.

### 6. Ejecutar

```powershell
.\.venv\Scripts\python.exe manage.py runserver
```

Abre el [sitio público](http://127.0.0.1:8000/web/) o [inicia sesión](http://127.0.0.1:8000/seguridad/login/). El menú privado ofrece accesos según el rol y sus permisos. Para detener el servidor, presiona `Ctrl+C` en la terminal.

## Pantallas y rutas

| Pantalla | Ruta | Acceso |
|---|---|---|
| Portada | `/web/` | Público |
| Catálogo de servicios | `/web/servicios/` | Público |
| Catálogo de barberos | `/web/barberos/` | Público |
| Crear cuenta | `/seguridad/registro/` | Visitante |
| Iniciar sesión | `/seguridad/login/` | Público |
| Inicio privado | `/` | Sesión iniciada |
| Mis citas e historial | `/citas/` | Cliente |
| Reservar | `/citas/reservar/` | Cliente |
| Agenda propia | `/barberos/agenda/` | Barbero |
| Perfil del barbero | `/barberos/mi-perfil/` | Barbero |
| Gestión de servicios | `/servicios/` | Administrador |
| Gestión de barberos | `/barberos/` | Administrador |
| Gestión de cuentas | `/seguridad/usuarios/` | Administrador |
| Panel administrativo | `/panel/` | Administrador |
| Django Admin | `/admin/` | Superusuario o staff con los permisos correspondientes |

Las vistas privadas comprueban permisos además del rol. Desde el catálogo, **Reservar este servicio** conserva el servicio seleccionado al pedir inicio de sesión. Un visitante puede crear su cuenta y después continuar con la reserva.

## Skills propias

Las skills guían al agente de IA que desarrolla y revisa el proyecto; no son un chatbot integrado en la aplicación. Están organizadas en `.github/skills/` siguiendo el formato [Agent Skills](https://agentskills.io/specification).

| Skill | Ubicación | Propósito |
|---|---|---|
| Desarrollo de módulos | [SKILL.md](.github/skills/desarrollar-modulos-barberia/SKILL.md) | Implementar funciones reutilizando contratos, modelos y servicios; validar permisos y consultar incertidumbres. |
| QA de barbería | [SKILL.md](.github/skills/qa-barberia/SKILL.md) | Revisar cambios con una matriz de riesgos y producir hallazgos y resultados verificables. |

La de desarrollo incluye [ejemplos](.github/skills/desarrollar-modulos-barberia/references/ejemplos.md) y una [guía de evidencia](.github/skills/desarrollar-modulos-barberia/references/evidencia.md). La de QA incluye una [matriz de revisión](.github/skills/qa-barberia/references/matriz.md).

Para utilizarlas, selecciónalas si tu herramienta las detecta o solicita su lectura explícita:

```text
Lee y aplica .github/skills/desarrollar-modulos-barberia/SKILL.md
para implementar [función solicitada].
```

```text
Lee y aplica .github/skills/qa-barberia/SKILL.md
para revisar [cambio o flujo solicitado].
```

La detección automática de `.github/skills/` depende de la herramienta. La [evidencia de uso real](docs/evidencias/2026-11-29-skills-filtro-citas.md) documenta la aplicación de ambas al filtro por estado de Mis citas: ocho pruebas nuevas y once existentes aprobadas, con carga por lectura explícita. Detalla alcance, comandos y limitaciones.

## Estructura del proyecto

```text
.github/skills/     Skills y recursos para el agente de IA
distrito_barber/    Configuración Django y rutas generales
core/              Utilidades comunes, identidad, navegación y comandos de datos
seguridad/         Usuarios, registro, autenticación, roles y permisos
services/          Modelo y administración del catálogo de servicios
website/           Portada y catálogos públicos
appointments/      Reservas, disponibilidad, historial y transiciones de citas
barbers/           Perfiles y agenda privada del barbero
dashboard/         Consultas y resumen administrativo
docs/              Instalación, modelos, contratos y evidencia
media/             Imágenes locales subidas; excluidas de Git
manage.py          Comandos Django
requirements.txt   Dependencias fijadas
.env.example       Plantilla de configuración local
```

## Comprobaciones y pruebas

Con PostgreSQL en ejecución y `.env` configurado:

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe manage.py test --noinput
```

Django crea y destruye una base temporal de pruebas; el usuario de PostgreSQL necesita permiso para crear bases. Las comprobaciones de integridad y concurrencia utilizan PostgreSQL. No hace falta cargar datos demo para ejecutar los tests.

Para comprobar específicamente el filtro por estado:

```powershell
.\.venv\Scripts\python.exe manage.py test appointments.tests_filtro --noinput
```

Para actualizar una instalación existente, descarga los cambios y ejecuta:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
```

## Documentación y alcance

- [Instalación detallada en Windows y pgAdmin](docs/INSTALACION_WINDOWS.md).
- [Modelos y relaciones](docs/MODELOS.md).
- [Contratos e interfaces entre módulos](docs/CONTRATOS.md).
- [Decisiones y reglas del negocio](docs/DECISIONES.md).
- [Evidencia de aplicación de las skills](docs/evidencias/2026-11-29-skills-filtro-citas.md).

La marca se configura con `NOMBRE_BARBERIA`; algunos sellos decorativos contienen el texto Distrito Barber en sus plantillas. Las imágenes se almacenan en `media/` y Django las sirve localmente con `DEBUG=True`. La configuración de despliegue y persistencia de imágenes en producción está pendiente. El alcance actual no incluye pagos, notificaciones ni horarios individuales por barbero.
