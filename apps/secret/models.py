

# Create your models here.
from django.db import models
from django.conf import settings
from django.utils import timezone

class Secret(models.Model):

    CATEGORY_CHOICES = [
        ('database', 'Database'),
        ('api_key', 'API Key'),
        ('password', 'Password'),
        ('other', 'Other'),
    ]

    ENVIRONMENT_CHOICES = [
        ('development', 'Development'),
        ('testing', 'Testing'),
        ('production', 'Production'),
    ]

    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    category = models.CharField(
        max_length=30,
        choices=CATEGORY_CHOICES
    )

    environment = models.CharField(
        max_length=30,
        choices=ENVIRONMENT_CHOICES
    )

    encrypted_data = models.TextField()
    
    expires_at = models.DateTimeField(
    null=True,
    blank=True
)
    current_version = models.PositiveIntegerField(default=1)

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='secrets'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name
    
    @property
    def is_expired(self):

     if self.expires_at is None:
        return False

     return timezone.now() >= self.expires_at
    
class SecretVersion(models.Model):

    secret = models.ForeignKey(
        Secret,
        on_delete=models.CASCADE,
        related_name='versions'
    )

    version_number = models.PositiveIntegerField()

    encrypted_data = models.TextField()

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['secret', 'version_number'],
                name='unique_secret_version'
            )
        ]

    def __str__(self):
        return f"{self.secret.name} - V{self.version_number}"