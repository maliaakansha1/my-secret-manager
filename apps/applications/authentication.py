from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from .services import authenticate_application


class ApplicationAuthentication(BaseAuthentication):

    def authenticate(self, request):

        client_id = request.headers.get('X-Client-ID')
        client_secret = request.headers.get('X-Client-Secret')

        if not client_id or not client_secret:
            raise AuthenticationFailed(
                "Application credentials are required"
            )

        application = authenticate_application(
            client_id,
            client_secret
        )

        if application is None:
            raise AuthenticationFailed(
                "Invalid application credentials"
            )

        return (application, None)

    def authenticate_header(self, request):
        return 'Application'