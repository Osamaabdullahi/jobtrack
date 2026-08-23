from django.db import transaction

from applications.models import Application, ApplicationEvent


class InvalidStatusTransition(Exception):
    pass


class ApplicationService:

    VALID_TRANSITIONS = {
        Application.Status.SAVED: {
            Application.Status.APPLIED,
            Application.Status.WITHDRAWN,
        },
        Application.Status.APPLIED: {
            Application.Status.SCREENING,
            Application.Status.REJECTED,
            Application.Status.WITHDRAWN,
        },
        Application.Status.SCREENING: {
            Application.Status.INTERVIEW,
            Application.Status.REJECTED,
            Application.Status.WITHDRAWN,
        },
        Application.Status.INTERVIEW: {
            Application.Status.OFFER,
            Application.Status.REJECTED,
            Application.Status.WITHDRAWN,
        },
        Application.Status.OFFER: {
            Application.Status.REJECTED,
            Application.Status.WITHDRAWN,
        },
        Application.Status.REJECTED: set(),
        Application.Status.WITHDRAWN: set(),
    }

    @staticmethod
    @transaction.atomic
    def change_status(application, new_status):
        old_status = application.status

        if old_status == new_status:
            return application

        allowed_statuses = ApplicationService.VALID_TRANSITIONS.get(old_status, set())

        if new_status not in allowed_statuses:
            raise InvalidStatusTransition(
                f"Cannot change status from {old_status} to {new_status}."
            )

        application.status = new_status
        application.save(update_fields=["status", "updated_at"])

        ApplicationEvent.objects.create(
            application=application,
            event_type=ApplicationEvent.EventType.STATUS_CHANGED,
            description=f"Status changed from {old_status} to {new_status}",
            old_status=old_status,
            new_status=new_status,
        )

        return application