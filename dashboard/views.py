from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import DashboardStatsSerializer, UpcomingInterviewSerializer
from .services.dashboard_service import DashboardService


class DashboardStatsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        stats = DashboardService.get_stats(request.user)
        serializer = DashboardStatsSerializer(stats)
        return Response(serializer.data)


class UpcomingInterviewsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        interviews = DashboardService.get_upcoming_interviews(request.user)
        serializer = UpcomingInterviewSerializer(interviews, many=True)
        return Response(serializer.data)
