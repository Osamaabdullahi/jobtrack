from django.urls import path

from .views import (
    ApplicationDetailView,
    ApplicationListCreateView,
    ApplicationStatusUpdateView,
)


urlpatterns = [
    path("", ApplicationListCreateView.as_view(), name="application-list-create"),
    path("<uuid:pk>/", ApplicationDetailView.as_view(), name="application-detail"),
    path("<uuid:pk>/status/", ApplicationStatusUpdateView.as_view(), name="application-status"),
]