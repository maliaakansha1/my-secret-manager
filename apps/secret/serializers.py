from rest_framework import serializers
from django.db import transaction

from .models import Secret, SecretVersion
from .services import encrypt_secret, decrypt_secret
from django.utils import timezone

class SecretSerializer(serializers.ModelSerializer):

    value = serializers.CharField(
        write_only=True,
        trim_whitespace=False
    )
    
    is_expired = serializers.BooleanField(
    read_only=True
    )
    expires_at = serializers.DateTimeField(
    format="%d-%m-%Y %I:%M %p",
    input_formats=[
        "%d-%m-%Y %I:%M %p",
        "iso-8601"
    ],
    required=False,
    allow_null=True
)

    class Meta:
        model = Secret

        fields = [
            'id',
            'name',
            'description',
            'category',
            'environment',
            'value',
            'current_version',
            'expires_at',
            'is_expired',
            'created_at',
            'updated_at'
        ]

        read_only_fields = [
            'id',
            'current_version',
            'is_expired',
            'created_at',
            'updated_at'
        ]

    @transaction.atomic
    def create(self, validated_data):

        value = validated_data.pop('value')

        validated_data['encrypted_data'] = encrypt_secret(value)

        secret = Secret.objects.create(**validated_data)

        SecretVersion.objects.create(
            secret=secret,
            version_number=1,
            encrypted_data=secret.encrypted_data,
            created_by=secret.owner
        )

        return secret

    @transaction.atomic
    def update(self, instance, validated_data):

        instance = Secret.objects.select_for_update().get(
            pk=instance.pk
        )

        value = validated_data.pop('value', None)

        if value is not None:

            old_value = decrypt_secret(instance.encrypted_data)

            if value != old_value:

                instance.current_version += 1

                instance.encrypted_data = encrypt_secret(value)

                SecretVersion.objects.create(
                    secret=instance,
                    version_number=instance.current_version,
                    encrypted_data=instance.encrypted_data,
                    created_by=instance.owner
                )

        for attr, val in validated_data.items():
            setattr(instance, attr, val)

        instance.save()

        return instance
    def validate_expires_at(self, value):

     if value is not None and value <= timezone.now():

        raise serializers.ValidationError(
            "Expiration date must be in the future."
        )

     return value
    
class SecretVersionSerializer(serializers.ModelSerializer):

    class Meta:
        model = SecretVersion

        fields = [
            'id',
            'secret',
            'version_number',
            'created_by',
            'created_at'
        ]

        read_only_fields = fields