import json

from bs4 import BeautifulSoup

from .ai_extractor import AIExtractionError, AIJobExtractor
from .page_fetcher import PageFetchError, PageFetcher


class JobImportError(Exception):
    pass


class JobImporter:

    @classmethod
    def import_from_url(cls, url):
        try:
            html = PageFetcher.fetch(url)
        except PageFetchError as exc:
            raise JobImportError(str(exc)) from exc

        soup = BeautifulSoup(
            html,
            "html.parser",
        )

        structured_data = cls.extract_json_ld(soup)

        if (
            structured_data
            and cls.has_useful_job_data(structured_data)
        ):
            return cls.build_result(
                structured_data,
                url,
            )

        page_text = cls.extract_page_text(soup)

        if not page_text:
            raise JobImportError(
                "Unable to extract usable content from the webpage."
            )

        try:
            ai_result = AIJobExtractor().extract(
                page_text
            )
        except AIExtractionError as exc:
            raise JobImportError(str(exc)) from exc

        return cls.build_result(
            ai_result,
            url,
        )

    @staticmethod
    def extract_json_ld(soup):
        scripts = soup.find_all(
            "script",
            attrs={"type": "application/ld+json"},
        )

        for script in scripts:
            try:
                data = json.loads(
                    script.string or script.get_text()
                )
            except json.JSONDecodeError:
                continue

            items = (
                data
                if isinstance(data, list)
                else [data]
            )

            for item in items:
                if not isinstance(item, dict):
                    continue

                if item.get("@type") == "JobPosting":
                    return JobImporter.normalize_job_posting(
                        item
                    )

        return None

    @staticmethod
    def normalize_job_posting(data):
        organization = (
            data.get("hiringOrganization")
            or {}
        )

        job_location = (
            data.get("jobLocation")
            or {}
        )

        if isinstance(job_location, list):
            job_location = (
                job_location[0]
                if job_location
                else {}
            )

        address = (
            job_location.get("address")
            or {}
        )

        if isinstance(address, dict):
            location_parts = [
                address.get("addressLocality"),
                address.get("addressRegion"),
                address.get("addressCountry"),
            ]

            location = ", ".join(
                part
                for part in location_parts
                if part
            )
        else:
            location = ""

        return {
            "company": organization.get(
                "name",
                "",
            ),
            "job_title": data.get(
                "title",
                "",
            ),
            "location": location,
            "employment_type": data.get(
                "employmentType",
                "",
            ),
            "experience_years": None,
            "salary_min": None,
            "salary_max": None,
            "currency": None,
            "description": data.get(
                "description",
                "",
            ),
            "responsibilities": [],
            "requirements": [],
            "preferred_qualifications": [],
            "skills": [],
            "application_url": data.get(
                "url"
            ),
        }

    @staticmethod
    def has_useful_job_data(data):
        return bool(
            data.get("company")
            or data.get("job_title")
            or data.get("description")
        )

    @staticmethod
    def extract_page_text(soup):
        for element in soup(
            [
                "script",
                "style",
                "noscript",
                "svg",
                "nav",
                "footer",
                "header",
            ]
        ):
            element.decompose()

        text = soup.get_text(
            separator="\n"
        )

        lines = [
            line.strip()
            for line in text.splitlines()
            if line.strip()
        ]

        return "\n".join(lines)

    @staticmethod
    def build_result(data, source_url):
        return {
            "company": data.get(
                "company"
            ),
            "job_title": data.get(
                "job_title"
            ),
            "location": data.get(
                "location"
            ),
            "employment_type": data.get(
                "employment_type"
            ),
            "experience_years": data.get(
                "experience_years"
            ),
            "salary_min": data.get(
                "salary_min"
            ),
            "salary_max": data.get(
                "salary_max"
            ),
            "currency": data.get(
                "currency"
            ),
            "description": data.get(
                "description"
            ),
            "responsibilities": data.get(
                "responsibilities",
                [],
            ),
            "requirements": data.get(
                "requirements",
                [],
            ),
            "preferred_qualifications": data.get(
                "preferred_qualifications",
                [],
            ),
            "skills": data.get(
                "skills",
                [],
            ),
            "application_url": data.get(
                "application_url"
            ),
            "source_url": source_url,
        }