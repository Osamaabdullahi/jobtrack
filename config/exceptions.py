import logging

from rest_framework import status as http_status
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

logger = logging.getLogger("django.request")

ERROR_CODES_BY_STATUS = {
    400: "VALIDATION_ERROR",
    401: "AUTHENTICATION_FAILED",
    403: "PERMISSION_DENIED",
    404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
    406: "NOT_ACCEPTABLE",
    415: "UNSUPPORTED_MEDIA_TYPE",
    429: "THROTTLED",
}


def _flatten_detail(detail):
    """
    DRF exception `.data` can be a string, a list, or a nested dict of
    field -> [errors]. Normalize it into a (message, details) pair that
    never leaks anything beyond validation-style feedback.
    """
    if isinstance(detail, dict):
        if "detail" in detail and len(detail) == 1:
            return str(detail["detail"]), {}
        return "One or more fields failed validation.", detail

    if isinstance(detail, list):
        return "Validation failed.", {"errors": detail}

    return str(detail), {}


def custom_exception_handler(exc, context):
    """
    Wraps every DRF-handled exception (and any exception that reaches
    DRF's view boundary) into a consistent:

        {"error": {"code": ..., "message": ..., "details": {...}}}

    envelope. Unhandled/unexpected exceptions are logged server-side but
    never expose stack traces, secrets, or internal details to the client.
    """
    response = drf_exception_handler(exc, context)

    if response is not None:
        code = ERROR_CODES_BY_STATUS.get(response.status_code, "ERROR")
        message, details = _flatten_detail(response.data)

        response.data = {
            "error": {
                "code": code,
                "message": message,
                "details": details,
            }
        }
        return response

    # Anything DRF didn't recognize (unexpected server-side errors) -
    # log it fully for us, but return nothing sensitive to the client.
    logger.exception("Unhandled exception in API view", exc_info=exc)

    return Response(
        {
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred. Please try again.",
                "details": {},
            }
        },
        status=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
