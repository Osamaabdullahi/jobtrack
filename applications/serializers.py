from rest_framework import serializers

from .models import Application, ApplicationEvent


class ApplicationEventSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = ApplicationEvent
        fields = [
            "id",
            "event_type",
            "description",
            "old_status",
            "new_status",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "created_at",
        ]

class ApplicationSerializer(serializers.ModelSerializer):
    events = ApplicationEventSerializer(many=True, read_only=True)

    class Meta:
        model = Application
        fields = [
            "id",
            "company",
            "job_title",
            "job_url",
            "location",
            "employment_type",
            "status",
            "notes",
            "applied_at",
            "created_at",
            "updated_at",
            "events",
        ]
        read_only_fields = ["id", "status", "created_at", "updated_at", "events"]


class ApplicationStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Application.Status.choices)