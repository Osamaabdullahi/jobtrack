from django.urls import path

from .views import DashboardStatsView, UpcomingInterviewsView

urlpatterns = [
    path("stats/", DashboardStatsView.as_view(), name="dashboard-stats"),
    path(
        "upcoming-interviews/",
        UpcomingInterviewsView.as_view(),
        name="dashboard-upcoming-interviews",
    ),
]
