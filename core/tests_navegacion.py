from io import StringIO
from urllib.parse import urlencode

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from seguridad.roles import ADMINISTRADOR, BARBERO, CLIENTE
from services.models import Servicio


class NavegacionIntegradaTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('preparar_roles', stdout=StringIO())
        cls.usuarios = {}
        for rol in (CLIENTE, BARBERO, ADMINISTRADOR):
            usuario = get_user_model().objects.create_user(username='nav_' + rol)
            usuario.groups.add(Group.objects.get(name=rol))
            cls.usuarios[rol] = usuario
        cls.servicio = Servicio.objects.create(nombre='Corte navegación', precio=8, duracion_minutos=30)

    def test_menu_ofrece_solo_destinos_del_rol(self):
        destinos = {
            CLIENTE: ('appointments:reservar', 'appointments:mis_citas'),
            BARBERO: ('barbers:agenda', 'barbers:mi_perfil'),
            ADMINISTRADOR: ('services:lista_servicios', 'barbers:lista_barberos', 'dashboard:panel'),
        }
        for rol, usuario in self.usuarios.items():
            self.client.force_login(usuario)
            respuesta = self.client.get(reverse('core:home'))
            for propietario, nombres in destinos.items():
                for nombre in nombres:
                    enlace = f'href="{reverse(nombre)}"'
                    if propietario == rol:
                        self.assertContains(respuesta, enlace)
                    else:
                        self.assertNotContains(respuesta, enlace)

    def test_permiso_suelto_no_muestra_menu_de_administrador_al_cliente(self):
        usuario = self.usuarios[CLIENTE]
        usuario.user_permissions.add(*Permission.objects.filter(content_type__app_label='services'))
        self.client.force_login(usuario)
        respuesta = self.client.get(reverse('core:home'))
        self.assertNotContains(respuesta, f'href="{reverse("services:lista_servicios")}"')

    def test_sin_permiso_no_ofrece_reservar(self):
        Group.objects.get(name=CLIENTE).permissions.remove(
            Permission.objects.get(content_type__app_label='appointments', codename='add_cita')
        )
        self.client.force_login(self.usuarios[CLIENTE])
        self.assertNotContains(self.client.get(reverse('core:home')), f'href="{reverse("appointments:reservar")}"')
        self.assertNotContains(self.client.get(reverse('website:catalogo_servicios')), 'Reservar este servicio')

    def test_catalogo_conserva_servicio_al_pedir_login(self):
        destino = reverse('appointments:reservar') + '?' + urlencode({'servicio': self.servicio.pk})
        self.assertContains(self.client.get(reverse('website:catalogo_servicios')), f'href="{destino}"')
        respuesta = self.client.get(destino)
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn('next=', respuesta.url)
        self.assertIn('servicio', respuesta.url)
        self.client.force_login(self.usuarios[CLIENTE])
        respuesta = self.client.get(destino)
        self.assertEqual(respuesta.status_code, 200)
        form = respuesta.context['form']
        self.assertFalse(form.is_bound)
        self.assertEqual(str(form['servicio'].value()), str(self.servicio.pk))
        self.assertNotContains(respuesta, 'Elige un barbero.')

    def test_catalogo_no_invita_a_reservar_a_barbero_o_administrador(self):
        for rol in (BARBERO, ADMINISTRADOR):
            self.client.force_login(self.usuarios[rol])
            self.assertNotContains(self.client.get(reverse('website:catalogo_servicios')), 'Reservar este servicio')
