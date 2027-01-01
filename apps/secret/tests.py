from cryptography.fernet import Fernet
from django.test import TestCase, override_settings
from django.utils import timezone

from apps.test_support import VaultAPICase

from .models import Secret, SecretVersion
from .services import decrypt_secret, encrypt_secret


@override_settings(
    ENCRYPTION_KEY=Fernet.generate_key().decode(), PREVIOUS_ENCRYPTION_KEY=''
)
class EncryptionTests(TestCase):
    def test_encryption_decryption(self):
        original = "TestPassword@123"

        encrypted = encrypt_secret(original)

        self.assertEqual(decrypt_secret(encrypted), original)

    def test_different_encrypted_values(self):
        value = "TestPassword@123"

        self.assertNotEqual(encrypt_secret(value), encrypt_secret(value))

    def test_invalid_encrypted_data(self):
        with self.assertRaises(ValueError):
            decrypt_secret("invalid_data")


class SecretTests(VaultAPICase):
    def setUp(self):
        super().setUp()
        self.pk = self.create_secret()
        self.path = f'/api/v1/secrets/{self.pk}/'

    def test_ciphertext_and_metadata(self):
        secret = Secret.objects.get(pk=self.pk)
        self.assertEqual(secret.owner, self.owner)
        self.assertNotEqual(secret.encrypted_data, 'initial value')
        self.assertEqual(decrypt_secret(secret.encrypted_data), 'initial value')
        self.assertEqual(secret.versions.get().encrypted_data, secret.encrypted_data)
        for path in ('/api/v1/secrets/', self.path, self.path + 'versions/'):
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200)
            self.assertNotIn(b'initial value', response.content)
            self.assertNotIn(b'encrypted_data', response.content)
        self.assertEqual(
            self.client.get(self.path + 'retrieve/').data['data']['value'],
            'initial value',
        )

    def test_put_and_delete(self):
        self.assertEqual(
            self.client.put(self.path, {'name': 'partial'}).status_code, 400
        )
        response = self.client.put(
            self.path,
            {
                'name': 'updated',
                'category': 'other',
                'environment': 'production',
                'value': 'changed',
            },
            format='json',
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['data']['current_version'], 2)
        self.assertEqual(
            self.client.get(self.path + 'retrieve/').data['data']['value'], 'changed'
        )
        self.assertEqual(self.client.delete(self.path).status_code, 200)
        self.assertEqual(self.client.get(self.path).status_code, 404)
        self.assertFalse(SecretVersion.objects.filter(secret_id=self.pk).exists())

    def test_metadata_and_unchanged_value_preserve_ciphertext(self):
        original = Secret.objects.get(pk=self.pk).encrypted_data
        for change in ({'name': 'renamed'}, {'value': 'initial value'}):
            response = self.client.patch(self.path, change, format='json')
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.data['data']['current_version'], 1)
        secret = Secret.objects.get(pk=self.pk)
        self.assertEqual(secret.name, 'renamed')
        self.assertEqual(secret.encrypted_data, original)
        self.assertEqual(secret.versions.count(), 1)

    def test_patch_preserves_history(self):
        response = self.client.patch(self.path, {'value': 'next value'})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('value', response.data['data'])
        versions = self.path + 'versions/'
        self.assertEqual(
            [v['version_number'] for v in self.client.get(versions).data['data']],
            [2, 1],
        )
        for number, value in [(1, 'initial value'), (2, 'next value')]:
            data = self.client.get(f'{versions}{number}/retrieve/').data['data']
            self.assertEqual(data['value'], value)
            self.assertEqual(data['is_current'], number == 2)
        self.assertEqual(self.client.get(versions + '3/retrieve/').status_code, 404)

    def test_owner_isolation_including_staff(self):
        self.client.credentials()
        self.assertEqual(self.client.get(self.path).status_code, 401)
        self.authenticate(self.staff)
        self.assertEqual(self.client.get('/api/v1/secrets/').data['data'], [])
        for method, suffix in [
            ('get', ''),
            ('get', 'retrieve/'),
            ('get', 'versions/'),
            ('get', 'versions/1/retrieve/'),
            ('patch', ''),
            ('put', ''),
            ('delete', ''),
        ]:
            with self.subTest(method=method, suffix=suffix):
                self.assertEqual(
                    getattr(self.client, method)(self.path + suffix).status_code, 404
                )
        self.assertTrue(Secret.objects.filter(pk=self.pk, owner=self.owner).exists())

    def test_expiration_blocks_current_and_historical_reads(self):
        response = self.client.patch(
            self.path, {'expires_at': timezone.now().isoformat()}
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('expires_at', response.data['errors'])
        Secret.objects.filter(pk=self.pk).update(expires_at=timezone.now())
        self.assertTrue(self.client.get(self.path).data['data']['is_expired'])
        for suffix in ('retrieve/', 'versions/1/retrieve/'):
            self.assertEqual(self.client.get(self.path + suffix).status_code, 403)
