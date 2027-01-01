from apps.test_support import VaultAPICase

from .models import AuditLog


class AuditTests(VaultAPICase):
    def test_owner_update_and_denied_access_are_attributed(self):
        pk = self.create_secret()
        path = f'/api/v1/secrets/{pk}/'
        self.assertEqual(
            self.client.patch(path, {'description': 'updated'}).status_code, 200
        )
        self.assertEqual(self.client.get('/api/v1/audit/').status_code, 403)
        self.authenticate(self.staff)
        self.assertEqual(self.client.get(path + 'retrieve/').status_code, 404)
        event = AuditLog.objects.get(action='SECRET_RETRIEVED')
        self.assertEqual(
            (event.actor_id, event.status_code, event.resource_id),
            (self.staff.pk, 404, pk),
        )
        response = self.client.get(
            '/api/v1/audit/?action=SECRET_UPDATED&actor_type=user&status=success'
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        entry = response.data['data'][0]
        self.assertEqual((entry['actor_id'], entry['resource_id']), (self.owner.pk, pk))
        self.assertNotIn(b'initial value', response.content)

    def test_failed_login_records_denial_without_password(self):
        response = self.client.post(
            '/api/v1/accounts/login/',
            {'username': 'owner', 'password': 'wrong-password'},
        )
        self.assertEqual(response.status_code, 401)
        event = AuditLog.objects.get(action='USER_LOGIN')
        self.assertEqual(
            (event.actor_type, event.status, event.status_code),
            ('anonymous', 'denied', 401),
        )
        self.assertNotIn('wrong-password', str(vars(event)))
