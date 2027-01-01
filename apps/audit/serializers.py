from rest_framework import serializers

from .models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog

        fields = [
            'id',
            'actor_type',
            'actor_id',
            'actor_name',
            'action',
            'resource_type',
            'resource_id',
            'status',
            'status_code',
            'created_at',
        ]

        read_only_fields = fields
