from cryptography.fernet import Fernet
from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import override_settings
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient, APITestCase


class HTTPSClient(APIClient):
    def generic(self, method, path, *args, **kwargs):
        kwargs['secure'] = True
        return super().generic(method, path, *args, **kwargs)


@override_settings(
    ENCRYPTION_KEY=Fernet.generate_key().decode(), PREVIOUS_ENCRYPTION_KEY=''
)
class VaultAPICase(APITestCase):
    client_class = HTTPSClient

    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user('owner')
        cls.staff = User.objects.create_user('staff', is_staff=True)

    def setUp(self):
        # The local throttle cache survives transaction rollbacks.
        cache.clear()
        self.addCleanup(cache.clear)

    def authenticate(self, user):
        token, _ = Token.objects.get_or_create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
        return token

    def create_secret(self):
        self.authenticate(self.owner)
        response = self.client.post(
            '/api/v1/secrets/',
            {
                'name': 'example',
                'value': 'initial value',
                'category': 'password',
                'environment': 'testing',
            },
            format='json',
        )
        self.assertEqual(response.status_code, 201)
        self.assertNotIn('value', response.data['data'])
        return response.data['data']['id']
