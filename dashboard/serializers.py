from rest_framework import serializers


class DashboardStatsSerializer(serializers.Serializer):
    total_applications = serializers.IntegerField()
    applications_by_status = serializers.DictField(child=serializers.IntegerField())
    applications_this_week = serializers.IntegerField()
    applications_this_month = serializers.IntegerField()
    response_rate = serializers.FloatField()


class UpcomingInterviewSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    application_id = serializers.UUIDField(source="application.id")
    company = serializers.CharField(source="application.company")
    position = serializers.CharField(source="application.job_title")
    interview_type = serializers.CharField()
    status = serializers.CharField()
    scheduled_at = serializers.DateTimeField()
