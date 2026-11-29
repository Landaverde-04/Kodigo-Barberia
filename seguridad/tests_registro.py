from io import StringIO
from urllib.parse import urlencode, urlsplit, parse_qs
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from barbers.models import Barbero
from seguridad.roles import CLIENTE, ADMINISTRADOR
from services.models import Servicio


@override_settings(PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'])
class RegistroPublicoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('preparar_roles', stdout=StringIO())

    def setUp(self):
        self.url = reverse('seguridad:registro')
        self.datos = {
            'username': 'nuevo_cliente', 'first_name': 'Ana', 'last_name': 'Ejemplo',
            'email': 'ana@example.invalid',
            'password1': 'DistritoSeguro_739!', 'password2': 'DistritoSeguro_739!',
        }

    def test_formulario_publico_y_enlaces_de_entrada(self):
        self.assertContains(self.client.get(self.url), 'Crear cuenta de cliente')
        for pagina in ('seguridad:login', 'website:portada'):
            self.assertContains(self.client.get(reverse(pagina)), self.url)
        self.assertFalse(get_user_model().objects.exists())

    def test_registro_fuerza_cliente_y_no_admite_privilegios(self):
        datos = {**self.datos, 'is_staff': 'on', 'is_superuser': 'on', 'is_active': '',
                 'groups': Group.objects.get(name=ADMINISTRADOR).pk,
                 'rol': 'Administrador', 'user_permissions': '1', 'debe_cambiar_password': 'on'}
        respuesta = self.client.post(self.url, datos, follow=True)
        self.assertRedirects(respuesta, reverse('seguridad:login'))
        self.assertContains(respuesta, 'Tu cuenta de cliente está lista.')
        usuario = get_user_model().objects.get(username=self.datos['username'])
        self.assertTrue(usuario.check_password(self.datos['password1']))
        self.assertEqual(list(usuario.groups.values_list('name', flat=True)), [CLIENTE])
        self.assertFalse(usuario.is_staff)
        self.assertFalse(usuario.is_superuser)
        self.assertFalse(usuario.debe_cambiar_password)
        self.assertTrue(usuario.is_active)
        self.assertFalse(usuario.user_permissions.exists())
        self.assertFalse(Barbero.objects.exists())
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_campos_opcionales_pueden_quedar_vacios(self):
        for campo in ('first_name', 'last_name', 'email'):
            self.datos.pop(campo)
        self.assertRedirects(self.client.post(self.url, self.datos), reverse('seguridad:login'))

    def test_usuario_duplicado_muestra_error_y_no_crea_otra_cuenta(self):
        get_user_model().objects.create_user(username=self.datos['username'])
        respuesta = self.client.post(self.url, self.datos)
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn('username', respuesta.context['form'].errors)
        self.assertEqual(get_user_model().objects.count(), 1)

    def test_datos_invalidos_no_crean_cuenta(self):
        for cambios, campo in (
            ({'password1': 'admin', 'password2': 'admin'}, 'password2'),
            ({'password2': 'OtraClave_123!'}, 'password2'),
            ({'email': 'correo-invalido'}, 'email'),
            ({'username': ''}, 'username'),
        ):
            with self.subTest(campo=campo, cambios=cambios):
                respuesta = self.client.post(self.url, {**self.datos, **cambios})
                self.assertEqual(respuesta.status_code, 200)
                self.assertIn(campo, respuesta.context['form'].errors)
                self.assertFalse(get_user_model().objects.exists())
                self.assertNotContains(respuesta, 'value="DistritoSeguro_739!"')

    def test_reserva_continua_despues_de_registro_y_login(self):
        servicio = Servicio.objects.create(nombre='Corte registro', precio=8, duracion_minutos=30)
        destino = reverse('appointments:reservar') + '?' + urlencode({'servicio': servicio.pk})
        formulario = self.client.get(self.url, {'next': destino})
        self.assertEqual(formulario.context['next'], destino)
        respuesta = self.client.post(self.url, {**self.datos, 'next': destino})
        self.assertEqual(parse_qs(urlsplit(respuesta.url).query)['next'], [destino])
        respuesta = self.client.post(reverse('seguridad:login'), {
            'username': self.datos['username'], 'password': self.datos['password1'], 'next': destino,
        }, follow=True)
        self.assertRedirects(respuesta, destino)
        self.assertEqual(str(respuesta.context['form']['servicio'].value()), str(servicio.pk))

    def test_destino_externo_no_se_conserva(self):
        for destino in ('https://externo.example/', '//externo.example/'):
            self.assertEqual(self.client.get(self.url, {'next': destino}).context['next'], '')
        respuesta = self.client.post(self.url, {**self.datos, 'next': 'https://externo.example/'})
        self.assertRedirects(respuesta, reverse('seguridad:login'))

    def test_cuenta_autenticada_no_puede_crear_otra(self):
        usuario = get_user_model().objects.create_user(username='existente')
        self.client.force_login(usuario)
        self.assertRedirects(self.client.post(self.url, self.datos), reverse('core:home'))
        self.assertEqual(get_user_model().objects.count(), 1)

    def test_post_exige_csrf_y_metodos_no_admitidos_no_crean_cuentas(self):
        cliente = Client(enforce_csrf_checks=True)
        self.assertEqual(cliente.post(self.url, self.datos).status_code, 403)
        self.assertEqual(self.client.put(self.url, self.datos).status_code, 405)
        cliente.get(self.url)
        respuesta = cliente.post(self.url, {**self.datos, 'csrfmiddlewaretoken': cliente.cookies['csrftoken'].value})
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(get_user_model().objects.count(), 1)

    def test_error_del_servicio_se_muestra_sin_anunciar_exito(self):
        with patch('seguridad.services.registrar_cliente', side_effect=ValidationError('No se pudo registrar.')):
            respuesta = self.client.post(self.url, self.datos)
        self.assertContains(respuesta, 'No se pudo registrar.')
        self.assertFalse(get_user_model().objects.exists())
