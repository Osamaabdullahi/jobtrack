from django.urls import path

from .views import JobImportView


urlpatterns = [
    path(
        "job/",
        JobImportView.as_view(),
        name="job-import",
    ),
]