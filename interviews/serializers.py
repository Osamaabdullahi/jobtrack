from rest_framework import serializers

from applications.models import Application

from .models import Interview


class InterviewSerializer(serializers.ModelSerializer):

    class Meta:
        model = Interview
        fields = [
            "id",
            "application",
            "interview_type",
            "scheduled_at",
            "duration_minutes",
            "location",
            "meeting_url",
            "notes",
            "status",
            "outcome",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_application(self, application):
        request = self.context["request"]

        if application.user != request.user:
            raise serializers.ValidationError(
                "You do not have permission to use this application."
            )

        return application