from drf_spectacular.extensions import (
    OpenApiAuthenticationExtension
)


class ApplicationAuthenticationScheme(
    OpenApiAuthenticationExtension
):

    target_class = (
        'apps.applications.authentication.'
        'ApplicationAuthentication'
    )

    name = ['ClientID', 'ClientSecret']

    def get_security_definition(self, auto_schema):

        return [
            {
                'type': 'apiKey',
                'in': 'header',
                'name': 'X-Client-ID'
            },
            {
                'type': 'apiKey',
                'in': 'header',
                'name': 'X-Client-Secret'
            }
        ]