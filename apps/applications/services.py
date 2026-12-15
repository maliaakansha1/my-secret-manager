import secrets
from django.contrib.auth.hashers import make_password
from django.contrib.auth.hashers import check_password
from django.core.exceptions import ValidationError
from .models import Application

def generate_client_secret():

    client_secret = secrets.token_urlsafe(32)

    secret_hash = make_password(client_secret)

    return client_secret, secret_hash

def authenticate_application(client_id, client_secret):

    try:
        application = Application.objects.get(
            client_id=client_id,
            is_active=True
        )

    except (Application.DoesNotExist, ValidationError):
        return None

    if not check_password(
        client_secret,
        application.client_secret_hash
    ):
        return None

    return application