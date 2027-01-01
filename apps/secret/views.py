from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.mixins import AuditLogMixin

from .models import Secret, SecretVersion
from .serializers import SecretSerializer, SecretVersionSerializer
from .services import decrypt_secret


class SecretListCreateView(AuditLogMixin, APIView):
    audit_resource = 'secret'

    audit_actions = {'GET': 'SECRET_LIST', 'POST': 'SECRET_CREATED'}

    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Secrets'],
        summary='List all user secrets',
        responses={200: dict},
        operation_id='list_user_secrets',
    )
    def get(self, request):

        secrets = Secret.objects.filter(owner=request.user).order_by('-created_at')

        serializer = SecretSerializer(secrets, many=True)

        return Response(
            {"success": True, "count": len(serializer.data), "data": serializer.data},
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        tags=['Secrets'],
        summary='Create an encrypted secret',
        request=SecretSerializer,
        responses={201: dict, 400: dict},
    )
    def post(self, request):

        serializer = SecretSerializer(data=request.data)

        if serializer.is_valid():
            secret = serializer.save(owner=request.user)

            self.audit_resource_id = secret.id

            return Response(
                {
                    "success": True,
                    "message": "Secret created successfully",
                    "data": serializer.data,
                },
                status=status.HTTP_201_CREATED,
            )

        return Response(
            {"success": False, "errors": serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )


class SecretDetailView(AuditLogMixin, APIView):
    audit_resource = 'secret'

    audit_actions = {
        'GET': 'SECRET_DETAILS_VIEWED',
        'PUT': 'SECRET_UPDATED',
        'PATCH': 'SECRET_UPDATED',
        'DELETE': 'SECRET_DELETED',
    }

    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Secrets'],
        summary='View secret details',
        responses={200: dict, 401: dict, 404: dict},
        operation_id='get_secret_details',
    )
    def get(self, request, pk):

        secret = get_object_or_404(Secret, id=pk, owner=request.user)

        serializer = SecretSerializer(secret)

        return Response(
            {"success": True, "data": serializer.data}, status=status.HTTP_200_OK
        )

    @extend_schema(
        tags=['Secrets'],
        summary='Update a specific secret',
        request=SecretSerializer,
        responses={200: dict, 400: dict, 404: dict},
    )
    def put(self, request, pk):
        return self._update(request, pk, partial=False)

    @extend_schema(
        tags=['Secrets'],
        summary='Partially update a secret',
        request=SecretSerializer,
        responses={200: dict, 400: dict, 404: dict},
    )
    def patch(self, request, pk):
        return self._update(request, pk, partial=True)

    def _update(self, request, pk, *, partial):
        secret = get_object_or_404(Secret, id=pk, owner=request.user)

        serializer = SecretSerializer(secret, data=request.data, partial=partial)

        if serializer.is_valid():
            serializer.save()

            return Response(
                {
                    "success": True,
                    "message": "Secret updated successfully",
                    "data": serializer.data,
                },
                status=status.HTTP_200_OK,
            )

        return Response(
            {"success": False, "errors": serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )

    @extend_schema(
        tags=['Secrets'],
        summary='Delete a specific secret',
        responses={200: dict, 404: dict},
    )
    def delete(self, request, pk):

        secret = get_object_or_404(Secret, id=pk, owner=request.user)

        secret.delete()

        return Response(
            {"success": True, "message": "Secret deleted successfully"},
            status=status.HTTP_200_OK,
        )


class SecretRetrieveView(AuditLogMixin, APIView):
    audit_resource = 'secret'

    audit_actions = {'GET': 'SECRET_RETRIEVED'}

    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Secrets'],
        summary='Retrieve a specific secret',
        responses={200: dict, 403: dict, 404: dict},
    )
    def get(self, request, pk):

        secret = get_object_or_404(Secret, id=pk, owner=request.user)

        if secret.is_expired:
            return Response(
                {"success": False, "message": "Secret has expired"},
                status=status.HTTP_403_FORBIDDEN,
            )

        try:
            value = decrypt_secret(secret.encrypted_data)

        except ValueError:
            return Response(
                {"success": False, "message": "Unable to retrieve secret"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        return Response(
            {
                "success": True,
                "message": "Secret retrieved successfully",
                "data": {
                    "id": secret.id,
                    "name": secret.name,
                    "category": secret.category,
                    "environment": secret.environment,
                    "value": value,
                },
            },
            status=status.HTTP_200_OK,
            headers={"Cache-Control": "no-store"},
        )


class SecretVersionListView(AuditLogMixin, APIView):
    audit_resource = 'secret'

    audit_actions = {'GET': 'SECRET_VERSIONS_VIEWED'}

    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Secrets'],
        summary='List all versions of a specific secret',
        responses={200: dict, 404: dict},
    )
    def get(self, request, pk):

        secret = get_object_or_404(Secret, id=pk, owner=request.user)

        versions = secret.versions.all().order_by('-version_number')

        serializer = SecretVersionSerializer(versions, many=True)

        return Response(
            {
                "success": True,
                "secret_name": secret.name,
                "current_version": secret.current_version,
                "count": versions.count(),
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )


class SecretVersionRetrieveView(AuditLogMixin, APIView):
    audit_resource = 'secret'

    audit_actions = {'GET': 'SECRET_VERSION_RETRIEVED'}

    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Secrets'],
        summary='Retrieve a specific secret version',
        responses={200: dict, 403: dict, 404: dict},
    )
    def get(self, request, pk, version):

        secret = get_object_or_404(Secret, id=pk, owner=request.user)

        if secret.is_expired:
            return Response(
                {"success": False, "message": "Secret has expired"},
                status=status.HTTP_403_FORBIDDEN,
            )

        secret_version = get_object_or_404(
            SecretVersion, secret=secret, version_number=version
        )

        try:
            value = decrypt_secret(secret_version.encrypted_data)

        except ValueError:
            return Response(
                {"success": False, "message": "Unable to retrieve secret version"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        return Response(
            {
                "success": True,
                "message": "Secret version retrieved successfully",
                "data": {
                    "secret_id": secret.id,
                    "name": secret.name,
                    "version_number": secret_version.version_number,
                    "is_current": (
                        secret_version.version_number == secret.current_version
                    ),
                    "value": value,
                },
            },
            status=status.HTTP_200_OK,
            headers={"Cache-Control": "no-store"},
        )
