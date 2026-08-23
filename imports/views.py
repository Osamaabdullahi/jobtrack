from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .serializers import (
    JobImportRequestSerializer,
    JobImportResultSerializer,
)
from .services.job_importer import JobImportError, JobImporter


class JobImportView(APIView):

    permission_classes = [
        IsAuthenticated,
    ]

    # Makes an outbound HTTP request plus a Gemini call per hit - throttle
    # it separately from the general API rate (see DEFAULT_THROTTLE_RATES).
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "job_import"

    def post(self, request):
        request_serializer = JobImportRequestSerializer(
            data=request.data
        )

        request_serializer.is_valid(
            raise_exception=True
        )

        url = request_serializer.validated_data["url"]

        try:
            job_data = JobImporter.import_from_url(
                url
            )
        except JobImportError as exc:
            return Response(
                {
                    "detail": str(exc)
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        result_serializer = JobImportResultSerializer(
            data=job_data
        )

        result_serializer.is_valid(
            raise_exception=True
        )

        return Response(
            result_serializer.validated_data,
            status=status.HTTP_200_OK,
        )