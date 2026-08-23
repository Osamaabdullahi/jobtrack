from django.db import transaction

from applications.models import ApplicationEvent

from interviews.models import Interview


class InterviewService:

    @staticmethod
    @transaction.atomic
    def create_interview(validated_data):
        interview = Interview.objects.create(**validated_data)

        ApplicationEvent.objects.create(
            application=interview.application,
            event_type=ApplicationEvent.EventType.NOTE_ADDED,
            description=f"{interview.interview_type} scheduled",
        )

        return interview