from unittest.mock import Mock, patch

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .services.job_importer import JobImporter
from .services.page_fetcher import PageFetchError, PageFetcher


class PageFetcherTests(APITestCase):

    def test_rejects_non_http_url(self):
        with self.assertRaises(PageFetchError):
            PageFetcher.validate_url(
                "ftp://example.com/job"
            )

    def test_rejects_localhost(self):
        with self.assertRaises(PageFetchError):
            PageFetcher.validate_url(
                "http://localhost:8000"
            )

    def test_rejects_loopback_ip(self):
        with self.assertRaises(PageFetchError):
            PageFetcher.validate_url(
                "http://127.0.0.1"
            )

    def test_rejects_private_ip(self):
        with self.assertRaises(PageFetchError):
            PageFetcher.validate_url(
                "http://192.168.1.10"
            )

    def test_accepts_public_url(self):
        with patch(
            "imports.services.page_fetcher.socket.getaddrinfo"
        ) as mock_getaddrinfo:

            mock_getaddrinfo.return_value = [
                (
                    None,
                    None,
                    None,
                    None,
                    ("8.8.8.8", 0),
                )
            ]

            PageFetcher.validate_url(
                "https://example.com/job"
            )


class JobImporterTests(APITestCase):

    def test_extracts_job_from_json_ld(self):
        html = """
        <html>
            <head>
                <script type="application/ld+json">
                {
                    "@context": "https://schema.org",
                    "@type": "JobPosting",
                    "title": "Software Engineer",
                    "hiringOrganization": {
                        "name": "Example Company"
                    },
                    "jobLocation": {
                        "address": {
                            "addressLocality": "Nairobi",
                            "addressCountry": "Kenya"
                        }
                    },
                    "employmentType": "FULL_TIME",
                    "description": "Build software."
                }
                </script>
            </head>
            <body>
                <h1>Software Engineer</h1>
            </body>
        </html>
        """

        with patch(
            "imports.services.job_importer.PageFetcher.fetch",
            return_value=html,
        ):
            result = JobImporter.import_from_url(
                "https://example.com/job"
            )

        self.assertEqual(
            result["company"],
            "Example Company",
        )

        self.assertEqual(
            result["job_title"],
            "Software Engineer",
        )

        self.assertEqual(
            result["location"],
            "Nairobi, Kenya",
        )

        self.assertEqual(
            result["employment_type"],
            "FULL_TIME",
        )

    @patch(
        "imports.services.job_importer.AIJobExtractor.extract"
    )
    def test_uses_ai_when_json_ld_is_missing(
        self,
        mock_extract,
    ):
        html = """
        <html>
            <body>
                <h1>Junior Developer</h1>
                <p>
                    We are looking for a junior developer.
                </p>
            </body>
        </html>
        """

        mock_extract.return_value = {
            "company": "Example Company",
            "job_title": "Junior Developer",
            "location": "Remote",
            "employment_type": "Full-Time",
            "experience_years": None,
            "salary_min": None,
            "salary_max": None,
            "currency": None,
            "description": "Junior developer role.",
            "responsibilities": [
                "Write software."
            ],
            "requirements": [
                "Know Python."
            ],
            "preferred_qualifications": [],
            "skills": [
                "Python"
            ],
            "application_url": None,
        }

        with patch(
            "imports.services.job_importer.PageFetcher.fetch",
            return_value=html,
        ):
            result = JobImporter.import_from_url(
                "https://example.com/job"
            )

        mock_extract.assert_called_once()

        self.assertEqual(
            result["company"],
            "Example Company",
        )

        self.assertEqual(
            result["job_title"],
            "Junior Developer",
        )

    @patch(
        "imports.services.job_importer.AIJobExtractor.extract"
    )
    def test_ai_result_is_normalized(
        self,
        mock_extract,
    ):
        html = """
        <html>
            <body>
                <h1>Software Engineer</h1>
            </body>
        </html>
        """

        mock_extract.return_value = {
            "company": "Example Company",
            "job_title": "Software Engineer",
            "location": "Kenya",
            "employment_type": "Full-Time",
            "experience_years": 3,
            "salary_min": 100000,
            "salary_max": 150000,
            "currency": "USD",
            "description": "Build software.",
            "responsibilities": [],
            "requirements": [],
            "preferred_qualifications": [],
            "skills": ["Python"],
            "application_url": None,
        }

        with patch(
            "imports.services.job_importer.PageFetcher.fetch",
            return_value=html,
        ):
            result = JobImporter.import_from_url(
                "https://example.com/job"
            )

        self.assertEqual(
            result["experience_years"],
            3,
        )

        self.assertEqual(
            result["salary_min"],
            100000,
        )

        self.assertEqual(
            result["currency"],
            "USD",
        )


class JobImportAPITests(APITestCase):

    def setUp(self):
        from accounts.models import User

        self.user = User.objects.create_user(
            email="test@example.com",
            password="TestPassword123!",
        )

        self.client.force_authenticate(
            user=self.user
        )

    @patch(
        "imports.views.JobImporter.import_from_url"
    )
    def test_authenticated_user_can_import_job(
        self,
        mock_import,
    ):
        mock_import.return_value = {
            "company": "Example Company",
            "job_title": "Software Engineer",
            "location": "Nairobi",
            "employment_type": "Full-Time",
            "experience_years": None,
            "salary_min": None,
            "salary_max": None,
            "currency": None,
            "description": "Build software.",
            "responsibilities": [],
            "requirements": [],
            "preferred_qualifications": [],
            "skills": ["Python"],
            "application_url": None,
            "source_url": "https://example.com/job",
        }

        response = self.client.post(
            "/api/v1/imports/job/",
            {
                "url": "https://example.com/job",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            response.data["company"],
            "Example Company",
        )

        self.assertEqual(
            response.data["job_title"],
            "Software Engineer",
        )

    def test_unauthenticated_user_cannot_import_job(
        self,
    ):
        self.client.force_authenticate(
            user=None
        )

        response = self.client.post(
            "/api/v1/imports/job/",
            {
                "url": "https://example.com/job",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_invalid_request_is_rejected(self):
        response = self.client.post(
            "/api/v1/imports/job/",
            {
                "url": "not-a-url",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )