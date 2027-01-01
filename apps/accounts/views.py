from copy import copy

from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.mixins import AuditLogMixin
from apps.common.throttles import LoginThrottle, RegisterThrottle

from .authentication import login_token
from .serializers import LoginSerializer, RegisterSerializer


class RegisterView(AuditLogMixin, APIView):
    audit_resource = 'account'

    audit_actions = {'POST': 'USER_REGISTERED'}
    throttle_classes = [RegisterThrottle]

    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['Accounts'],
        summary='Register a new user',
        request=RegisterSerializer,
        responses={201: dict, 400: dict},
    )
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)

        if serializer.is_valid():
            user = serializer.save()
            self.audit_actor = user
            self.audit_resource_id = user.id

            return Response(
                {
                    "success": True,
                    "message": "User registered successfully",
                    "data": serializer.data,
                },
                status=status.HTTP_201_CREATED,
            )

        return Response(
            {"success": False, "errors": serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )


class LoginView(AuditLogMixin, APIView):
    audit_resource = 'account'

    audit_actions = {'POST': 'USER_LOGIN'}
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [LoginThrottle]

    @extend_schema(
        tags=['Accounts'],
        summary='Login and generate authentication token',
        request=LoginSerializer,
        responses={200: dict, 400: dict, 401: dict},
    )
    def post(self, request):
        serializer = LoginSerializer(data=request.data)

        if serializer.is_valid():
            user = serializer.validated_data['user']

            self.audit_actor = user
            self.audit_resource_id = user.id

            token = login_token(user)

            return Response(
                {
                    "success": True,
                    "message": "Login successful",
                    "data": {"token": token.key},
                },
                status=status.HTTP_200_OK,
            )

        invalid_credentials = any(
            error.code == 'invalid_credentials'
            for error in serializer.errors.get('non_field_errors', [])
        )
        return Response(
            {"success": False, "errors": serializer.errors},
            status=status.HTTP_401_UNAUTHORIZED
            if invalid_credentials
            else status.HTTP_400_BAD_REQUEST,
            headers={'WWW-Authenticate': 'Token'} if invalid_credentials else None,
        )


class LogoutView(AuditLogMixin, APIView):
    audit_resource = 'account'
    audit_actions = {'POST': 'USER_LOGOUT'}
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Accounts'],
        summary='Logout and invalidate token',
        request=None,
        responses={200: dict, 401: dict},
    )
    def post(self, request):
        self.audit_resource_id = request.user.id
        request.auth.delete()

        return Response(
            {"success": True, "message": "Logout successful"}, status=status.HTTP_200_OK
        )


class DeleteAccountView(AuditLogMixin, APIView):
    audit_resource = 'account'
    audit_actions = {'DELETE': 'USER_ACCOUNT_DELETED'}

    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Accounts'],
        summary='Delete user account',
        request=None,
        responses={200: dict, 401: dict},
        operation_id='delete_user_account',
    )
    def delete(self, request):

        user = request.user
        self.audit_actor = copy(user)
        self.audit_resource_id = user.id
        user.delete()

        return Response(
            {"success": True, "message": "Account deleted successfully"},
            status=status.HTTP_200_OK,
        )
