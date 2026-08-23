import json

from django.conf import settings
from google import genai
from google.genai import types


class AIExtractionError(Exception):
    pass


class AIJobExtractor:

    MODEL = "gemini-3.6-flash"

    SYSTEM_PROMPT = """
You are a job listing information extraction system.

Extract structured information from the provided webpage content.

Rules:
- Extract only information explicitly present in the content.
- Never invent or guess missing information.
- Return null when a single-value field is unavailable.
- Return an empty array when a list field has no information.
- Identify the actual hiring company, not the job board.
- Identify the actual advertised job title.
- Extract the stated job location.
- Extract employment type only when explicitly stated.
- Extract experience requirements only when explicitly stated.
- Extract salary information only when explicitly stated.
- Keep the job description faithful to the source.
- Separate responsibilities from requirements.
- Extract skills only when explicitly mentioned.
- Do not treat unrelated webpage content as job information.
"""

    def __init__(self):
        if not settings.GEMINI_API_KEY:
            raise AIExtractionError(
                "GEMINI_API_KEY is not configured."
            )

        self.client = genai.Client(
            api_key=settings.GEMINI_API_KEY
        )

    def extract(self, page_text):
        if not page_text.strip():
            raise AIExtractionError(
                "No webpage content was provided."
            )

        prompt = f"""
{self.SYSTEM_PROMPT}

Extract the job information from the following webpage content.

WEBPAGE CONTENT:
----------------
{page_text}
----------------
"""

        try:
            response = self.client.models.generate_content(
                model=self.MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema={
                        "type": "OBJECT",
                        "properties": {
                            "company": {
                                "type": "STRING",
                                "nullable": True,
                            },
                            "job_title": {
                                "type": "STRING",
                                "nullable": True,
                            },
                            "location": {
                                "type": "STRING",
                                "nullable": True,
                            },
                            "employment_type": {
                                "type": "STRING",
                                "nullable": True,
                            },
                            "experience_years": {
                                "type": "INTEGER",
                                "nullable": True,
                            },
                            "salary_min": {
                                "type": "NUMBER",
                                "nullable": True,
                            },
                            "salary_max": {
                                "type": "NUMBER",
                                "nullable": True,
                            },
                            "currency": {
                                "type": "STRING",
                                "nullable": True,
                            },
                            "description": {
                                "type": "STRING",
                                "nullable": True,
                            },
                            "responsibilities": {
                                "type": "ARRAY",
                                "items": {
                                    "type": "STRING"
                                },
                            },
                            "requirements": {
                                "type": "ARRAY",
                                "items": {
                                    "type": "STRING"
                                },
                            },
                            "preferred_qualifications": {
                                "type": "ARRAY",
                                "items": {
                                    "type": "STRING"
                                },
                            },
                            "skills": {
                                "type": "ARRAY",
                                "items": {
                                    "type": "STRING"
                                },
                            },
                            "application_url": {
                                "type": "STRING",
                                "nullable": True,
                            },
                        },
                        "required": [
                            "company",
                            "job_title",
                            "location",
                            "employment_type",
                            "experience_years",
                            "salary_min",
                            "salary_max",
                            "currency",
                            "description",
                            "responsibilities",
                            "requirements",
                            "preferred_qualifications",
                            "skills",
                            "application_url",
                        ],
                    },
                ),
            )

        except Exception as exc:
            raise AIExtractionError(
                "Gemini extraction failed."
            ) from exc

        if not response.text:
            raise AIExtractionError(
                "Gemini returned an empty response."
            )

        try:
            result = json.loads(
                response.text
            )
        except json.JSONDecodeError as exc:
            raise AIExtractionError(
                "Gemini returned invalid JSON."
            ) from exc

        return result