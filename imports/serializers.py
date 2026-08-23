from rest_framework import serializers


class JobImportRequestSerializer(serializers.Serializer):

    url = serializers.URLField(
        max_length=2048
    )


class JobImportResultSerializer(serializers.Serializer):

    company = serializers.CharField(
        allow_blank=True,
        allow_null=True,
        required=False,
    )

    job_title = serializers.CharField(
        allow_blank=True,
        allow_null=True,
        required=False,
    )

    location = serializers.CharField(
        allow_blank=True,
        allow_null=True,
        required=False,
    )

    employment_type = serializers.CharField(
        allow_blank=True,
        allow_null=True,
        required=False,
    )

    experience_years = serializers.IntegerField(
        allow_null=True,
        required=False,
    )

    salary_min = serializers.FloatField(
        allow_null=True,
        required=False,
    )

    salary_max = serializers.FloatField(
        allow_null=True,
        required=False,
    )

    currency = serializers.CharField(
        allow_blank=True,
        allow_null=True,
        required=False,
    )

    description = serializers.CharField(
        allow_blank=True,
        allow_null=True,
        required=False,
    )

    responsibilities = serializers.ListField(
        child=serializers.CharField(),
        required=False,
    )

    requirements = serializers.ListField(
        child=serializers.CharField(),
        required=False,
    )

    preferred_qualifications = serializers.ListField(
        child=serializers.CharField(),
        required=False,
    )

    skills = serializers.ListField(
        child=serializers.CharField(),
        required=False,
    )

    application_url = serializers.URLField(
        allow_blank=True,
        allow_null=True,
        required=False,
    )

    source_url = serializers.URLField(
        max_length=2048
    )