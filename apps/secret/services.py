from cryptography.fernet import (
    Fernet,
    MultiFernet,
    InvalidToken
)

from django.conf import settings


def get_fernet():

    keys = [settings.ENCRYPTION_KEY]

    if settings.PREVIOUS_ENCRYPTION_KEY:
        keys.append(
            settings.PREVIOUS_ENCRYPTION_KEY
        )

    try:
        return MultiFernet([
            Fernet(key.encode())
            for key in keys
        ])

    except ValueError:
        raise ValueError("Invalid encryption key")


def encrypt_secret(value):

    return get_fernet().encrypt(
        value.encode()
    ).decode()


def decrypt_secret(encrypted_value):

    try:
        return get_fernet().decrypt(
            encrypted_value.encode()
        ).decode()

    except InvalidToken:
        raise ValueError("Unable to decrypt secret")