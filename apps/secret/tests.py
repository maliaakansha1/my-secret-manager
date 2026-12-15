from django.test import TestCase

# Create your tests here.
from django.test import SimpleTestCase, override_settings
from cryptography.fernet import Fernet

from .services import encrypt_secret, decrypt_secret


@override_settings(
    ENCRYPTION_KEY=Fernet.generate_key().decode()
)
class EncryptionTests(SimpleTestCase):

    def test_encryption_decryption(self):
        original = "TestPassword@123"

        encrypted = encrypt_secret(original)

        self.assertEqual(
            decrypt_secret(encrypted),
            original
        )

    def test_different_encrypted_values(self):
        value = "TestPassword@123"

        self.assertNotEqual(
            encrypt_secret(value),
            encrypt_secret(value)
        )

    def test_invalid_encrypted_data(self):
        with self.assertRaises(ValueError):
            decrypt_secret("invalid_data")