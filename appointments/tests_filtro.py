from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth.models import Group
from django.test import TestCase, override_settings
from django.urls import reverse

from appointments.models import Cita, EstadoCita
from appointments.services import cancelar_cita, completar_cita
from appointments.tests import EscenarioCitasMixin
from seguridad.roles import CLIENTE


@override_settings(PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'])
class FiltroCitasTests(EscenarioCitasMixin, TestCase):
    def setUp(self):
        self.preparar_escenario()
        self.propias = {}
        self.ajenas = {}
        for indice, estado in enumerate(EstadoCita.values):
            for actor, barbero, destino in (
                (self.cliente, self.barbero, self.propias),
                (self.otro_cliente, self.otro_barbero, self.ajenas),
            ):
                cita = self.reservar(actor=actor, barbero_id=barbero.pk,
                                     inicio=self.inicio + timedelta(hours=indice))
                if estado == EstadoCita.CANCELADA:
                    cancelar_cita(actor=actor, cita_id=cita.pk)
                elif estado == EstadoCita.COMPLETADA:
                    with patch('appointments.services.timezone.now', return_value=cita.fecha_fin):
                        completar_cita(actor=self.admin, cita_id=cita.pk)
                destino[estado] = cita.pk
        self.client.force_login(self.cliente)
        self.url = reverse('appointments:mis_citas')

    def ids(self, respuesta):
        return {c.pk for clave in ('proximas', 'historial') for c in respuesta.context[clave]}

    def test_sin_filtro_y_opcion_todos_conservan_listado_propio(self):
        for parametros in ({}, {'estado': ''}):
            respuesta = self.client.get(self.url, parametros)
            self.assertEqual(self.ids(respuesta), set(self.propias.values()))
            self.assertEqual({c.pk for c in respuesta.context['proximas']}, {self.propias[EstadoCita.CONFIRMADA]})

    def test_cada_estado_filtra_y_nunca_incluye_citas_ajenas(self):
        for estado, pk in self.propias.items():
            respuesta = self.client.get(self.url, {'estado': estado})
            self.assertEqual(self.ids(respuesta), {pk})
            for ajena in self.ajenas.values():
                self.assertNotContains(respuesta, reverse('appointments:detalle_cita', args=[ajena]))
            self.assertEqual(respuesta.context['filtro']['estado'].value(), estado)

    def test_parametros_de_otro_cliente_no_amplian_la_consulta(self):
        for estado, pk in self.propias.items():
            respuesta = self.client.get(self.url, {'estado': estado, 'cliente_id': self.otro_cliente.pk,
                                                  'actor': self.otro_cliente.pk})
            self.assertEqual(self.ids(respuesta), {pk})

    def test_estado_desconocido_muestra_error_sin_resultados(self):
        respuesta = self.client.get(self.url, {'estado': 'PENDING'})
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'Selecciona un estado válido.')
        self.assertEqual(self.ids(respuesta), set())

    def test_sin_coincidencias_muestra_mensaje_y_limpiar_restaura(self):
        with patch('appointments.services.timezone.now', return_value=self.inicio - timedelta(hours=1)):
            cancelar_cita(actor=self.cliente, cita_id=self.propias[EstadoCita.CONFIRMADA])
        respuesta = self.client.get(self.url, {'estado': EstadoCita.CONFIRMADA})
        self.assertContains(respuesta, 'No hay citas que coincidan con la selección.')
        self.assertEqual(self.ids(respuesta), set())
        self.assertEqual(len(self.ids(self.client.get(self.url))), 3)

    def test_filtrar_no_modifica_citas(self):
        antes = list(Cita.objects.order_by('pk').values())
        for estado in ('', *EstadoCita.values, 'invalido'):
            self.client.get(self.url, {'estado': estado})
        self.assertEqual(list(Cita.objects.order_by('pk').values()), antes)

    def test_confirmada_vencida_permanece_en_historial_filtrado(self):
        with patch('appointments.views.timezone.now', return_value=self.inicio + timedelta(days=1)):
            respuesta = self.client.get(self.url, {'estado': EstadoCita.CONFIRMADA})
        self.assertFalse(respuesta.context['proximas'].exists())
        self.assertEqual({c.pk for c in respuesta.context['historial']}, {self.propias[EstadoCita.CONFIRMADA]})

    def test_acceso_sigue_exigiendo_cliente_y_permiso(self):
        self.client.logout()
        self.assertEqual(self.client.get(self.url, {'estado': EstadoCita.CONFIRMADA}).status_code, 302)
        for usuario in (self.admin, self.cuenta_barbero):
            self.client.force_login(usuario)
            self.assertEqual(self.client.get(self.url).status_code, 403)
        Group.objects.get(name=CLIENTE).permissions.clear()
        self.client.force_login(self.cliente)
        self.assertEqual(self.client.get(self.url).status_code, 403)
