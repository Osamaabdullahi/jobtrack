from datetime import timedelta

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from applications.models import Application
from interviews.models import Interview

from accounts.models import User


class DashboardStatsTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(email="a@example.com", password="pw12345678")
        self.other_user = User.objects.create_user(email="b@example.com", password="pw12345678")
        self.client.force_authenticate(self.user)

    def _create_application(self, user, status_value, **kwargs):
        return Application.objects.create(
            user=user,
            company=kwargs.get("company", "Acme"),
            job_title=kwargs.get("job_title", "Engineer"),
            status=status_value,
        )

    def test_stats_only_include_own_applications(self):
        self._create_application(self.user, Application.Status.SAVED)
        self._create_application(self.user, Application.Status.APPLIED)
        self._create_application(self.other_user, Application.Status.APPLIED)

        response = self.client.get(reverse("dashboard-stats"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["total_applications"], 2)

    def test_response_rate_calculation(self):
        self._create_application(self.user, Application.Status.SAVED)
        self._create_application(self.user, Application.Status.APPLIED)
        self._create_application(self.user, Application.Status.REJECTED)

        response = self.client.get(reverse("dashboard-stats"))

        # applied (non-SAVED) = 2, responded (REJECTED) = 1 -> 50%
        self.assertEqual(response.data["response_rate"], 50.0)

    def test_requires_authentication(self):
        self.client.force_authenticate(None)

        response = self.client.get(reverse("dashboard-stats"))

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class UpcomingInterviewsTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(email="a@example.com", password="pw12345678")
        self.other_user = User.objects.create_user(email="b@example.com", password="pw12345678")
        self.client.force_authenticate(self.user)
        self.application = Application.objects.create(
            user=self.user, company="Acme", job_title="Engineer"
        )
        self.other_application = Application.objects.create(
            user=self.other_user, company="Other Co", job_title="Analyst"
        )

    def test_only_returns_own_upcoming_scheduled_interviews(self):
        future = timezone.now() + timedelta(days=3)
        past = timezone.now() - timedelta(days=3)

        Interview.objects.create(
            application=self.application,
            interview_type="Phone Screen",
            scheduled_at=future,
        )
        Interview.objects.create(
            application=self.application,
            interview_type="Past one",
            scheduled_at=past,
        )
        Interview.objects.create(
            application=self.other_application,
            interview_type="Not mine",
            scheduled_at=future,
        )

        response = self.client.get(reverse("dashboard-upcoming-interviews"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["interview_type"], "Phone Screen")
        self.assertEqual(response.data[0]["company"], "Acme")
