"""Datos ficticios repetibles para desarrollo local; sin borrar ni reiniciar datos."""
from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from appointments.models import Cita
from appointments.selectors import obtener_horarios_disponibles
from appointments.services import cancelar_cita, reservar_cita
from seguridad.roles import ADMINISTRADOR, BARBERO, CLIENTE, obtener_rol
from seguridad.services import asignar_rol
from services.models import Servicio


class Command(BaseCommand):
    help = 'Carga datos ficticios locales: cuentas demo_ (clave admin), servicios y citas. No duplica ni restablece contraseñas.'

    def _cuenta(self, username, nombre, rol, actor=None):
        Usuario = get_user_model()
        correo = f'{username}@example.invalid'
        usuario = Usuario.objects.filter(username=username).first()
        if usuario is not None:
            if usuario.email != correo or obtener_rol(usuario) != rol or not usuario.is_active:
                raise CommandError(f'{username} ya existe con otra identidad, rol o estado. No se modificó: resuelve el conflicto antes de cargar.')
            if rol == BARBERO and not hasattr(usuario, 'perfil_barbero'):
                raise CommandError(f'{username} no tiene perfil de barbero. Revisa la asignación antes de cargar.')
            return usuario
        usuario = Usuario.objects.create_user(
            username=username, password='admin', first_name=nombre,
            email=correo, debe_cambiar_password=False,
        )
        if actor is None:
            # Inicialización explícita de la cuenta administradora ficticia del negocio.
            usuario.groups.add(Group.objects.get(name=ADMINISTRADOR))
        else:
            usuario = asignar_rol(actor=actor, usuario=usuario, rol=rol)
        return usuario

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError('La carga de datos de prueba requiere DEBUG=True (desarrollo local).')
        roles = (ADMINISTRADOR, BARBERO, CLIENTE)
        if Group.objects.filter(name__in=roles).count() != len(roles):
            call_command('preparar_roles', stdout=self.stdout)
        admin = self._cuenta('demo_admin', 'Administrador Demo', ADMINISTRADOR)
        if not admin.has_perm('services.add_servicio'):
            raise CommandError('Faltan permisos de roles. Ejecuta preparar_roles y vuelve a intentarlo.')
        barberos = []
        for numero, nombre in enumerate(('Alex Demo', 'Bruno Demo', 'Carlos Demo'), 1):
            usuario = self._cuenta(f'demo_barbero{numero}', nombre, BARBERO, admin)
            perfil = usuario.perfil_barbero
            if not perfil.activo:
                raise CommandError(f'El perfil {usuario.username} está inactivo; no se reactivó automáticamente.')
            if not perfil.descripcion:
                perfil.descripcion = 'Perfil ficticio para probar el catálogo y la agenda de Distrito Barber.'
                perfil.save(update_fields=['descripcion', 'fecha_modificacion'])
            barberos.append(perfil)
        clientes = [self._cuenta(f'demo_cliente{n}', f'Cliente Demo {n}', CLIENTE, admin) for n in range(1, 4)]
        servicios = []
        for nombre, precio, duracion, descripcion in (
            ('Demo · Corte clásico', '8.00', 30, 'Corte y acabado clásico.'),
            ('Demo · Arreglo de barba', '5.00', 15, 'Perfilado y arreglo de barba.'),
            ('Demo · Corte y barba', '12.00', 45, 'Servicio combinado de corte y barba.'),
            ('Demo · Corte premium', '15.00', 60, 'Corte con acabado detallado.'),
        ):
            servicio, _ = Servicio.objects.get_or_create(nombre=nombre, defaults={
                'precio': Decimal(precio), 'duracion_minutos': duracion,
                'descripcion': 'Servicio ficticio de demostración. ' + descripcion,
            })
            servicios.append(servicio)
        fechas = []
        fecha = timezone.localdate()
        while len(fechas) < 3:
            fecha += timedelta(days=1)
            if fecha.weekday() != 6:
                fechas.append(fecha)
        nuevas = 0
        for dia, fecha in enumerate(fechas):
            for indice, barbero in enumerate(barberos):
                cliente = clientes[(indice + dia) % 3]
                servicio = servicios[dia]
                # Identidad estable de cada ejemplo: cliente + barbero + servicio.
                # Se conserva aunque cambie la fecha o se cancele/complete después.
                if Cita.objects.filter(cliente=cliente, barbero=barbero, servicio=servicio).exists():
                    continue
                horarios = obtener_horarios_disponibles(servicio_id=servicio.pk, barbero_id=barbero.pk, fecha=fecha)
                if not horarios:
                    raise CommandError(f'No hay disponibilidad de demostración el {fecha} para {barbero.usuario.username}. No se forzaron citas.')
                try:
                    cita = reservar_cita(actor=cliente, servicio_id=servicio.pk, barbero_id=barbero.pk, fecha_inicio=horarios[0])
                    if dia == 2:
                        cancelar_cita(actor=cliente, cita_id=cita.pk, motivo='Cancelación ficticia para demostrar el historial.')
                except ValidationError as error:
                    raise CommandError('; '.join(error.messages)) from error
                nuevas += 1
        self.stdout.write(self.style.SUCCESS(f'Datos de prueba disponibles. Citas nuevas: {nuevas}.'))
        self.stdout.write('Cuentas: demo_admin; demo_barbero1/2/3; demo_cliente1/2/3. Contraseña inicial: admin.')
        self.stdout.write('Las cuentas existentes conservan su contraseña. No se creó un superusuario de Django Admin.')
        citas = Cita.objects.filter(cliente__username__in=[c.username for c in clientes], barbero__in=barberos, servicio__in=servicios)
        for cita in citas.order_by('fecha_inicio', 'pk'):
            inicio = timezone.localtime(cita.fecha_inicio)
            self.stdout.write(f'{inicio:%Y-%m-%d %H:%M} | {cita.barbero.usuario.username} | {cita.cliente.username} | {cita.get_estado_display()}')
