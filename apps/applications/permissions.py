from rest_framework.permissions import BasePermission

from .models import Application, ApplicationPermission


class HasSecretAccess(BasePermission):

    message = "Application does not have permission to access this secret"

    def has_permission(self, request, view):

        if not isinstance(request.user, Application):
            return False

        secret_id = view.kwargs.get('pk')

        return ApplicationPermission.objects.filter(
            application=request.user,
            secret_id=secret_id
        ).exists()