from rest_framework import serializers
from .models import Application,ApplicationPermission


class ApplicationSerializer(serializers.ModelSerializer):

    class Meta:
        model = Application

        fields = [
            'id',
            'name',
            'description',
            'client_id',
            'is_active',
            'created_by',
            'created_at',
            'updated_at'
        ]

        read_only_fields = [
            'id',
            'client_id',
            'is_active',
            'created_by',
            'created_at',
            'updated_at'
        ]
        
class ApplicationPermissionSerializer(serializers.ModelSerializer):

    application_name = serializers.CharField(
        source='application.name',
        read_only=True
    )

    secret_name = serializers.CharField(
        source='secret.name',
        read_only=True
    )

    class Meta:
        model = ApplicationPermission

        fields = [
            'id',
            'application',
            'application_name',
            'secret',
            'secret_name',
            'granted_by',
            'created_at'
        ]

        read_only_fields = [
            'id',
            'granted_by',
            'created_at'
        ]