from django.db import models

# Create your models here.
from django.db import models


class AuditLog(models.Model):

    ACTOR_CHOICES = [
        ('user', 'User'),
        ('admin', 'Administrator'),
        ('application', 'Application'),
        ('anonymous', 'Anonymous')
    ]

    STATUS_CHOICES = [
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('denied', 'Denied')
    ]

    actor_type = models.CharField(
        max_length=20,
        choices=ACTOR_CHOICES
    )

    actor_id = models.PositiveBigIntegerField(
        null=True,
        blank=True
    )

    actor_name = models.CharField(max_length=150)

    action = models.CharField(max_length=100)

    resource_type = models.CharField(max_length=50)

    resource_id = models.PositiveBigIntegerField(
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES
    )

    status_code = models.PositiveIntegerField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.actor_name} - {self.action}"