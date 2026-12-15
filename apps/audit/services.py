from .models import AuditLog
from apps.applications.models import Application


def create_audit_log(
    actor,
    action,
    resource_type,
    resource_id,
    status_code
):

    if isinstance(actor, Application):

        actor_type = 'application'
        actor_id = actor.id
        actor_name = actor.name

    elif getattr(actor, 'is_authenticated', False):

        actor_type = (
            'admin' if actor.is_staff else 'user'
        )

        actor_id = actor.id
        actor_name = actor.username

    else:

        actor_type = 'anonymous'
        actor_id = None
        actor_name = 'Anonymous'

    if 200 <= status_code < 300:
        log_status = 'success'

    elif status_code in [401, 403]:
        log_status = 'denied'

    else:
        log_status = 'failed'

    return AuditLog.objects.create(
        actor_type=actor_type,
        actor_id=actor_id,
        actor_name=actor_name,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        status=log_status,
        status_code=status_code
    )