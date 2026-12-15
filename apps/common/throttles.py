from rest_framework.throttling import SimpleRateThrottle
from apps.applications.models import Application


class LoginThrottle(SimpleRateThrottle):

    scope = 'login'

    def get_cache_key(self, request, view):

        return self.cache_format % {
            'scope': self.scope,
            'ident': self.get_ident(request)
        }


class RegisterThrottle(SimpleRateThrottle):

    scope = 'register'

    def get_cache_key(self, request, view):

        return self.cache_format % {
            'scope': self.scope,
            'ident': self.get_ident(request)
        }


class ApplicationThrottle(SimpleRateThrottle):

    scope = 'application'

    def get_cache_key(self, request, view):

        if not isinstance(request.user, Application):
            return None

        return self.cache_format % {
            'scope': self.scope,
            'ident': str(request.user.id)
        }