from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import Interview
from .serializers import InterviewSerializer
from django_filters.rest_framework import DjangoFilterBackend
from .services.interview_service import InterviewService


class InterviewListCreateView(generics.ListCreateAPIView):
    serializer_class = InterviewSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["application", "status", "outcome"]

    def get_queryset(self):
        return Interview.objects.filter(
            application__user=self.request.user
        ).select_related("application")

    def perform_create(self, serializer):
        interview = InterviewService.create_interview(serializer.validated_data)
        serializer.instance = interview


class InterviewDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = InterviewSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Interview.objects.filter(
            application__user=self.request.user
        ).select_related("application")