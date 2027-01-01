from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers, status
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.mixins import AuditLogMixin
from apps.common.throttles import ApplicationThrottle
from apps.secret.models import Secret
from apps.secret.services import decrypt_secret

from .authentication import ApplicationAuthentication
from .models import Application, ApplicationPermission
from .permissions import HasSecretAccess
from .serializers import ApplicationPermissionSerializer, ApplicationSerializer
from .services import generate_client_secret


class ApplicationListCreateView(AuditLogMixin, APIView):
    audit_resource = 'application'

    audit_actions = {'POST': 'APPLICATION_REGISTERED', 'GET': 'APPLICATION_LIST'}

    permission_classes = [IsAdminUser]

    @extend_schema(
        tags=['Applications'],
        summary='List or create applications',
        request=ApplicationSerializer,
        responses={200: dict, 201: dict, 400: dict},
    )
    def post(self, request):

        serializer = ApplicationSerializer(data=request.data)

        if serializer.is_valid():
            client_secret, secret_hash = generate_client_secret()

            application = serializer.save(
                created_by=request.user, client_secret_hash=secret_hash
            )
            self.audit_resource_id = application.id

            return Response(
                {
                    "success": True,
                    "message": "Application registered successfully",
                    "data": {**serializer.data, "client_secret": client_secret},
                },
                status=status.HTTP_201_CREATED,
                headers={"Cache-Control": "no-store"},
            )

        return Response(
            {"success": False, "errors": serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )

    @extend_schema(
        tags=['Applications'], summary='List applications', responses={200: dict}
    )
    def get(self, request):

        applications = Application.objects.all().order_by('-created_at')

        serializer = ApplicationSerializer(applications, many=True)

        return Response(
            {"success": True, "count": applications.count(), "data": serializer.data},
            status=status.HTTP_200_OK,
        )


class PermissionSecretListView(AuditLogMixin, APIView):
    permission_classes = [IsAdminUser]
    audit_resource = 'secret'
    audit_actions = {'GET': 'PERMISSION_SECRET_LIST'}

    @extend_schema(
        tags=['Applications'],
        summary='List secret IDs, names and owners for permission grants',
        responses={200: dict, 401: dict, 403: dict},
    )
    def get(self, request):
        rows = Secret.objects.order_by('name', 'id').values_list(
            'id', 'name', 'owner__username'
        )
        data = [
            {'id': pk, 'name': name, 'owner': username} for pk, name, username in rows
        ]
        return Response({'success': True, 'count': len(data), 'data': data})


class ApplicationPermissionView(AuditLogMixin, APIView):
    audit_resource = 'permission'

    audit_actions = {'POST': 'PERMISSION_GRANTED', 'GET': 'PERMISSION_LIST'}

    permission_classes = [IsAdminUser]

    @extend_schema(
        tags=['Applications'],
        summary='Grant permission to an application',
        request=ApplicationPermissionSerializer,
        responses={201: dict, 400: dict},
    )
    def post(self, request):

        serializer = ApplicationPermissionSerializer(data=request.data)

        if serializer.is_valid():
            permission = serializer.save(granted_by=request.user)

            self.audit_resource_id = permission.id

            return Response(
                {
                    "success": True,
                    "message": "Permission granted successfully",
                    "data": serializer.data,
                },
                status=status.HTTP_201_CREATED,
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(
        tags=['Applications'],
        summary='List application permissions',
        responses={200: dict},
    )
    def get(self, request):

        permissions = ApplicationPermission.objects.all()

        serializer = ApplicationPermissionSerializer(permissions, many=True)

        return Response(
            {"success": True, "count": permissions.count(), "data": serializer.data},
            status=status.HTTP_200_OK,
        )


class ApplicationPermissionDeleteView(AuditLogMixin, APIView):
    audit_resource = 'permission'

    audit_actions = {'DELETE': 'PERMISSION_REVOKED'}

    permission_classes = [IsAdminUser]

    @extend_schema(
        tags=['Applications'],
        summary='Delete an application permission',
        responses={200: dict, 404: dict},
    )
    def delete(self, request, pk):

        permission = get_object_or_404(ApplicationPermission, id=pk)

        permission.delete()

        return Response(
            {"success": True, "message": "Permission revoked successfully"},
            status=status.HTTP_200_OK,
        )


class ApplicationSecretRetrieveView(AuditLogMixin, APIView):
    audit_resource = 'secret'

    audit_actions = {'GET': 'APPLICATION_SECRET_RETRIEVED'}
    throttle_classes = [ApplicationThrottle]

    authentication_classes = [ApplicationAuthentication]

    permission_classes = [HasSecretAccess]

    @extend_schema(
        tags=['Applications'],
        summary='Retrieve a specific secret',
        responses={200: dict, 403: dict, 404: dict},
    )
    def get(self, request, pk):

        secret = get_object_or_404(Secret, id=pk)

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
                    "expires_at": secret.expires_at,
                    "value": value,
                },
            },
            status=status.HTTP_200_OK,
            headers={"Cache-Control": "no-store"},
        )


class ApplicationRotateSecretView(AuditLogMixin, APIView):
    permission_classes = [IsAdminUser]

    audit_resource = 'application'

    audit_actions = {'POST': 'APPLICATION_SECRET_ROTATED'}

    @extend_schema(
        tags=['Applications'],
        summary='Rotate application client secret',
        request=None,
        responses={200: dict, 401: dict, 403: dict, 404: dict},
        operation_id='rotate_application_secret',
    )
    def post(self, request, pk):

        application = get_object_or_404(Application, id=pk)

        client_secret, secret_hash = generate_client_secret()

        application.client_secret_hash = secret_hash

        application.save(update_fields=['client_secret_hash', 'updated_at'])

        return Response(
            {
                "success": True,
                "message": "Client secret rotated successfully",
                "data": {
                    "client_id": application.client_id,
                    "client_secret": client_secret,
                },
            },
            status=status.HTTP_200_OK,
            headers={"Cache-Control": "no-store"},
        )


class ApplicationStatusView(AuditLogMixin, APIView):
    permission_classes = [IsAdminUser]

    audit_resource = 'application'

    audit_actions = {'PATCH': 'APPLICATION_STATUS_UPDATED'}

    @extend_schema(
        tags=['Applications'],
        summary='Activate or deactivate application',
        request=inline_serializer(
            name='ApplicationStatusRequest',
            fields={'is_active': serializers.BooleanField()},
        ),
        responses={200: dict, 400: dict, 403: dict, 404: dict},
    )
    def patch(self, request, pk):

        application = get_object_or_404(Application, id=pk)

        is_active = request.data.get('is_active')

        if not isinstance(is_active, bool):
            return Response(
                {"success": False, "message": "is_active must be true or false"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        application.is_active = is_active

        application.save(update_fields=['is_active', 'updated_at'])

        return Response(
            {
                "success": True,
                "message": "Application status updated",
                "data": {
                    "id": application.id,
                    "name": application.name,
                    "is_active": application.is_active,
                },
            },
            status=status.HTTP_200_OK,
        )
