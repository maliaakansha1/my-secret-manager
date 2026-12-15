from django.db import models

# Create your models here.
import uuid
from django.db import models
from django.conf import settings
from apps.secret.models import Secret


class Application(models.Model):

    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    client_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    client_secret_hash = models.CharField(max_length=128)

    is_active = models.BooleanField(default=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name



class ApplicationPermission(models.Model):

    application = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        related_name='permissions'
    )

    secret = models.ForeignKey(
        Secret,
        on_delete=models.CASCADE,
        related_name='application_permissions'
    )

    granted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['application', 'secret'],
                name='unique_application_secret'
            )
        ]

    def __str__(self):
        return f"{self.application.name} - {self.secret.name}"