from datetime import timedelta

from django.db.models import Count, Q
from django.utils import timezone

from applications.models import Application
from interviews.models import Interview

# Statuses that count as "the employer responded" for response-rate purposes.
RESPONDED_STATUSES = [
    Application.Status.SCREENING,
    Application.Status.INTERVIEW,
    Application.Status.OFFER,
    Application.Status.REJECTED,
]


class DashboardService:
    """
    Aggregation-only reads over Application / ApplicationEvent / Interview.
    No Dashboard model - this is purely a summarization layer for the
    frontend, backed entirely by Django ORM aggregation (no per-row
    Python loops over the user's applications).
    """

    @staticmethod
    def get_stats(user):
        now = timezone.now()

        start_of_week = (now - timedelta(days=now.weekday())).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        start_of_month = now.replace(
            day=1, hour=0, minute=0, second=0, microsecond=0
        )

        base_qs = Application.objects.filter(user=user)

        totals = base_qs.aggregate(
            total=Count("id"),
            applications_this_week=Count(
                "id", filter=Q(created_at__gte=start_of_week)
            ),
            applications_this_month=Count(
                "id", filter=Q(created_at__gte=start_of_month)
            ),
            # "Applied" = anything past the SAVED (not-yet-submitted) stage.
            applied=Count(
                "id", filter=~Q(status=Application.Status.SAVED)
            ),
            responded=Count(
                "id", filter=Q(status__in=RESPONDED_STATUSES)
            ),
        )

        status_counts = {
            choice_value: 0 for choice_value, _ in Application.Status.choices
        }
        for row in base_qs.values("status").annotate(count=Count("id")):
            status_counts[row["status"]] = row["count"]

        applied = totals["applied"]
        responded = totals["responded"]
        response_rate = round((responded / applied) * 100, 1) if applied else 0.0

        return {
            "total_applications": totals["total"],
            "applications_by_status": status_counts,
            "applications_this_week": totals["applications_this_week"],
            "applications_this_month": totals["applications_this_month"],
            "response_rate": response_rate,
        }

    @staticmethod
    def get_upcoming_interviews(user):
        now = timezone.now()

        return (
            Interview.objects.filter(
                application__user=user,
                status=Interview.Status.SCHEDULED,
                scheduled_at__gte=now,
            )
            .select_related("application")
            .order_by("scheduled_at")
        )
