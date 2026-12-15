from .services import create_audit_log


class AuditLogMixin:

    audit_actions = {}
    audit_resource = 'unknown'

    def finalize_response(
        self, request, response, *args, **kwargs
    ):

        response = super().finalize_response(
            request, response, *args, **kwargs
        )

        action = self.audit_actions.get(request.method)

        if action:

            actor = getattr(
                self,
                'audit_actor',
                request.user
            )

            resource_id = kwargs.get('pk')

            if resource_id is None:
                resource_id = getattr(
                    self,
                    'audit_resource_id',
                    None
                )

            create_audit_log(
                actor=actor,
                action=action,
                resource_type=self.audit_resource,
                resource_id=resource_id,
                status_code=response.status_code
            )

        return response