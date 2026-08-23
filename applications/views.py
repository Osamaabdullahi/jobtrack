from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from .models import Application, ApplicationEvent
from .serializers import ApplicationSerializer,ApplicationStatusSerializer
from .services.application_service import ApplicationService, InvalidStatusTransition
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter,OrderingFilter

class ApplicationListCreateView(generics.ListCreateAPIView):
    serializer_class = ApplicationSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["status", "employment_type", "location"]
    search_fields = ["company", "job_title", "location"]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    ordering_fields = ["created_at", "updated_at", "applied_at", "company", "job_title"]
    ordering = ["-created_at"]

    def get_queryset(self):
        return Application.objects.filter(user=self.request.user).prefetch_related("events")

    def perform_create(self, serializer):
        application = serializer.save(user=self.request.user)

        ApplicationEvent.objects.create(
            application=application,
            event_type=ApplicationEvent.EventType.CREATED,
            description="Application created",
            new_status=application.status,
        )

class ApplicationDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ApplicationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Application.objects.filter(user=self.request.user).prefetch_related("events")

    def perform_update(self, serializer):
        application = self.get_object()
        new_status = serializer.validated_data.pop("status", None)

        if new_status is not None:
            try:
                ApplicationService.change_status(application, new_status)
            except InvalidStatusTransition as exc:
                raise ValidationError({"status": str(exc)})

        if serializer.validated_data:
            serializer.save()

        else:
            serializer.instance = application


class ApplicationStatusUpdateView(generics.UpdateAPIView):
    serializer_class = ApplicationStatusSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["patch"]

    def get_queryset(self):
        return Application.objects.filter(user=self.request.user)

    def patch(self, request, *args, **kwargs):
        application = self.get_object()

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            ApplicationService.change_status(
                application,
                serializer.validated_data["status"],
            )
        except InvalidStatusTransition as exc:
            raise ValidationError({"status": str(exc)})

        return Response(ApplicationSerializer(application).data)