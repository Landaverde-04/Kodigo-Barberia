from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings

from appointments.models import Cita, EstadoCita
from barbers.models import Barbero
from services.models import Servicio


@override_settings(DEBUG=True, PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'])
class DatosPruebaTests(TestCase):
    def cargar(self):
        call_command('cargar_datos_prueba', stdout=StringIO())

    def test_carga_roles_perfiles_servicios_y_citas_coherentes(self):
        self.cargar()
        self.assertEqual(get_user_model().objects.count(), 7)
        self.assertEqual(Barbero.objects.count(), 3)
        self.assertEqual(Servicio.objects.count(), 4)
        self.assertEqual(Cita.objects.filter(estado=EstadoCita.CONFIRMADA).count(), 6)
        self.assertEqual(Cita.objects.filter(estado=EstadoCita.CANCELADA).count(), 3)
        for usuario in get_user_model().objects.all():
            self.assertTrue(usuario.check_password('admin'))
            self.assertFalse(usuario.is_superuser)
        for cita in Cita.objects.all():
            cita.full_clean()

    def test_repetir_conserva_cuentas_ediciones_y_citas(self):
        self.cargar()
        usuario = get_user_model().objects.get(username='demo_cliente1')
        usuario.set_password('ClaveCambiada_123')
        usuario.save()
        servicio = Servicio.objects.first()
        servicio.precio = 20
        servicio.save()
        self.cargar()
        self.assertEqual(get_user_model().objects.count(), 7)
        self.assertEqual(Cita.objects.count(), 9)
        usuario.refresh_from_db()
        servicio.refresh_from_db()
        self.assertTrue(usuario.check_password('ClaveCambiada_123'))
        self.assertEqual(servicio.precio, 20)

    def test_nombre_ocupado_no_se_sobrescribe_y_revierte_la_carga(self):
        usuario = get_user_model().objects.create_user(username='demo_cliente2', password='Original_123')
        with self.assertRaises(CommandError):
            self.cargar()
        self.assertEqual(get_user_model().objects.count(), 1)
        self.assertFalse(Barbero.objects.exists())
        usuario.refresh_from_db()
        self.assertTrue(usuario.check_password('Original_123'))

    @override_settings(DEBUG=False)
    def test_no_carga_fuera_del_entorno_local(self):
        with self.assertRaises(CommandError):
            self.cargar()
        self.assertFalse(get_user_model().objects.exists())
