from datetime import timedelta

from django.contrib.auth.models import User
from django.test import override_settings
from django.utils import timezone
from rest_framework.authtoken.models import Token

from apps.test_support import VaultAPICase


class AccountTests(VaultAPICase):
    register = '/api/v1/accounts/register/'
    login = '/api/v1/accounts/login/'
    credentials = {'username': 'reader', 'password': 'Synthetic-only-8274!'}

    def test_registration_login_logout(self):
        data = {**self.credentials, 'email': 'reader@example.org'}
        response = self.client.post(self.register, data, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertNotIn('password', response.data['data'])
        self.assertTrue(
            User.objects.get(username='reader').check_password(data['password'])
        )
        self.assertEqual(self.client.post(self.register, data).status_code, 400)
        login = self.client.post(self.login, self.credentials)
        self.assertEqual(login.status_code, 200)
        key = login.data['data']['token']
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {key}')
        self.assertEqual(self.client.post('/api/v1/accounts/logout/').status_code, 200)
        self.assertFalse(Token.objects.filter(key=key).exists())
        self.assertEqual(self.client.get('/api/v1/secrets/').status_code, 401)

    def test_invalid_registration(self):
        response = self.client.post(self.register, {'email': 'invalid'})
        self.assertEqual(response.status_code, 400)
        self.assertIn('email', response.data['errors'])
        self.assertFalse(response.data['success'])

    def test_bad_credentials_and_missing_fields(self):
        response = self.client.post(self.login, self.credentials)
        self.assertEqual(response.status_code, 401)
        self.assertIn('non_field_errors', response.data['errors'])
        missing = self.client.post(self.login, {'username': 'reader'})
        self.assertEqual(missing.status_code, 400)
        self.assertIn('password', missing.data['errors'])
        self.assertFalse(Token.objects.exists())

    @override_settings(TOKEN_LIFETIME=timedelta(hours=2))
    def test_valid_token_reused_expired_token_replaced(self):
        user = User.objects.create_user(**self.credentials)
        token = self.authenticate(user)
        self.assertEqual(
            self.client.post(self.login, self.credentials).data['data']['token'],
            token.key,
        )
        Token.objects.filter(pk=token.pk).update(
            created=timezone.now() - timedelta(hours=2)
        )
        self.assertEqual(self.client.get('/api/v1/secrets/').status_code, 401)
        fresh = self.client.post(self.login, self.credentials).data['data']['token']
        self.assertNotEqual(fresh, token.key)
        self.assertEqual(self.client.get('/api/v1/secrets/').status_code, 401)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {fresh}')
        self.assertEqual(self.client.get('/api/v1/secrets/').status_code, 200)

    def test_login_and_registration_limits_are_separate(self):
        for path in (self.login, self.register):
            for _ in range(5):
                self.assertEqual(self.client.post(path, {}).status_code, 400)
            limited = self.client.post(path, {})
            self.assertEqual(limited.status_code, 429)
            self.assertIn('Retry-After', limited)

    def test_documentation_requires_staff_session_or_valid_staff_token(self):
        def check(expected):
            for path in ('/api/schema/', '/api/docs/swagger/', '/api/redoc/'):
                with self.subTest(path=path, expected=expected):
                    self.assertEqual(self.client.get(path).status_code, expected)

        check(401)
        self.authenticate(self.owner)
        check(403)
        token = self.authenticate(self.staff)
        check(200)
        Token.objects.filter(pk=token.pk).update(
            created=timezone.now() - timedelta(days=365)
        )
        check(401)
        self.client.credentials()
        self.client.force_login(self.staff)
        check(200)
