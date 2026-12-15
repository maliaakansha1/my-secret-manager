from django.core.management.base import (
    BaseCommand,
    CommandError
)

from django.db import transaction
from django.conf import settings
from cryptography.fernet import InvalidToken

from apps.secret.models import Secret, SecretVersion
from apps.secret.services import get_fernet


class Command(BaseCommand):

    help = "Rotate encryption keys for all secrets"

    @transaction.atomic
    def handle(self, *args, **options):

        if not settings.PREVIOUS_ENCRYPTION_KEY:
            raise CommandError(
                "Previous encryption key is required"
            )

        fernet = get_fernet()

        secret_count = 0
        version_count = 0

        try:

            for secret in Secret.objects.select_for_update():

                secret.encrypted_data = fernet.rotate(
                    secret.encrypted_data.encode()
                ).decode()

                secret.save(
                    update_fields=['encrypted_data']
                )

                secret_count += 1

            for version in SecretVersion.objects.select_for_update():

                version.encrypted_data = fernet.rotate(
                    version.encrypted_data.encode()
                ).decode()

                version.save(
                    update_fields=['encrypted_data']
                )

                version_count += 1

        except InvalidToken:
            raise CommandError(
                "Rotation failed. Check encryption keys."
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Rotated {secret_count} secrets and "
                f"{version_count} versions"
            )
        )