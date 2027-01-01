from django.contrib.auth.hashers import check_password
from django.utils import timezone

from apps.audit.models import AuditLog
from apps.secret.models import Secret
from apps.test_support import HTTPSClient, VaultAPICase

from .models import Application, ApplicationPermission


class ApplicationTests(VaultAPICase):
    base = '/api/v1/applications/'
    permissions = base + 'permissions/'

    def setUp(self):
        super().setUp()
        self.secret_id = self.create_secret()
        self.retrieve = f'{self.base}secrets/{self.secret_id}/retrieve/'
        self.authenticate(self.staff)
        response = self.client.post(self.base, {'name': 'service'})
        self.assertEqual(response.status_code, 201)
        self.app = response.data['data']
        self.detail = self.base + str(self.app['id']) + '/'
        self.service = HTTPSClient()
        self.service.credentials(
            HTTP_X_CLIENT_ID=self.app['client_id'],
            HTTP_X_CLIENT_SECRET=self.app['client_secret'],
        )

    def grant(self):
        response = self.client.post(
            self.permissions, {'application': self.app['id'], 'secret': self.secret_id}
        )
        self.assertEqual(response.status_code, 201)
        return response.data['data']['id']

    def test_grant_choices_expose_only_id_name_and_owner_to_staff(self):
        path = self.permissions + 'secrets/'
        response = self.client.get(path)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Cache-Control'], 'no-store')
        self.assertEqual(
            response.json(),
            {
                'success': True,
                'count': 1,
                'data': [{'id': self.secret_id, 'name': 'example', 'owner': 'owner'}],
            },
        )
        self.authenticate(self.owner)
        self.assertEqual(self.client.get(path).status_code, 403)
        self.client.credentials()
        self.assertEqual(self.client.get(path).status_code, 401)
        self.assertEqual(self.service.get(path).status_code, 401)

    def test_registration_and_credential_storage(self):
        app = Application.objects.get(pk=self.app['id'])
        self.assertTrue(
            check_password(self.app['client_secret'], app.client_secret_hash)
        )
        listed = self.client.get(self.base).data['data'][0]
        self.assertNotIn('client_secret', listed)
        self.assertNotIn('client_secret_hash', listed)
        invalid = self.client.post(self.base, {})
        self.assertEqual(invalid.status_code, 400)
        self.assertFalse(invalid.data['success'])
        self.assertIn('name', invalid.data['errors'])

    def test_management_requires_staff_even_for_owner(self):
        permission = self.grant()
        self.authenticate(self.owner)
        for method, path in [
            ('post', self.base),
            ('post', self.permissions),
            ('delete', f'{self.permissions}{permission}/'),
            ('post', self.detail + 'rotate-secret/'),
            ('patch', self.detail + 'status/'),
        ]:
            with self.subTest(path=path):
                self.assertEqual(getattr(self.client, method)(path).status_code, 403)
        self.assertTrue(ApplicationPermission.objects.filter(pk=permission).exists())

    def test_permission_grant_retrieval_and_revocation(self):
        self.assertEqual(self.service.get(self.retrieve).status_code, 403)
        pk = self.grant()
        result = self.service.get(self.retrieve)
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.data['data']['value'], 'initial value')
        self.assertEqual(result['Cache-Control'], 'no-store')
        self.assertTrue(
            AuditLog.objects.filter(
                action='APPLICATION_SECRET_RETRIEVED',
                actor_type='application',
                actor_id=self.app['id'],
                resource_id=self.secret_id,
                status='success',
            ).exists()
        )
        self.assertEqual(
            self.client.delete(f'{self.permissions}{pk}/').status_code, 200
        )
        self.assertEqual(self.service.get(self.retrieve).status_code, 403)

    def test_missing_or_invalid_credentials(self):
        self.grant()
        self.assertEqual(self.client.get(self.retrieve).status_code, 401)
        self.service.credentials(
            HTTP_X_CLIENT_ID=self.app['client_id'], HTTP_X_CLIENT_SECRET='wrong'
        )
        self.assertEqual(self.service.get(self.retrieve).status_code, 401)

    def test_inactive_application(self):
        self.grant()
        for active, expected in [(False, 401), (True, 200)]:
            response = self.client.patch(
                self.detail + 'status/', {'is_active': active}, format='json'
            )
            self.assertEqual(response.status_code, 200)
            self.assertEqual(self.service.get(self.retrieve).status_code, expected)

    def test_rotation_invalidates_old_credential(self):
        self.grant()
        response = self.client.post(self.detail + 'rotate-secret/')
        self.assertEqual(response.status_code, 200)
        rotated = response.data['data']
        self.assertEqual(str(rotated['client_id']), str(self.app['client_id']))
        self.assertEqual(self.service.get(self.retrieve).status_code, 401)
        self.service.credentials(
            HTTP_X_CLIENT_ID=self.app['client_id'],
            HTTP_X_CLIENT_SECRET=rotated['client_secret'],
        )
        self.assertEqual(self.service.get(self.retrieve).status_code, 200)

    def test_expired_secret_denied_even_with_permission(self):
        self.grant()
        Secret.objects.filter(pk=self.secret_id).update(expires_at=timezone.now())
        response = self.service.get(self.retrieve)
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.data['message'], 'Secret has expired')
