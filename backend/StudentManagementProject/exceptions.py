"""
One consistent error envelope for every failed API call:

    {
      "status": "error",
      "message": "Validation failed. Please correct the highlighted fields.",
      "errors": {"email": ["Enter a valid email address."]}
    }

Stack traces and internals are never returned to the client.
"""
import logging

from django.http import Http404
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger("api")


def _flatten(detail):
    """Convert DRF error detail into {field: [messages]}."""
    if isinstance(detail, dict):
        return {k: (v if isinstance(v, list) else [v]) if not isinstance(v, dict) else _flatten(v)
                for k, v in detail.items()}
    if isinstance(detail, list):
        return {"non_field_errors": [str(i) for i in detail]}
    return {"non_field_errors": [str(detail)]}


def api_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is None:  # unexpected error -> generic 500, details only in server log
        logger.exception("Unhandled API error", exc_info=exc)
        return Response(
            {"status": "error", "message": "An unexpected server error occurred.", "errors": {}},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    if isinstance(exc, ValidationError):
        errors = _flatten(response.data)
        message = "Validation failed. Please correct the highlighted fields."
        if "non_field_errors" in errors and len(errors) == 1:
            message = errors["non_field_errors"][0]
    elif isinstance(exc, Http404) or response.status_code == 404:
        errors, message = {}, "The requested record was not found."
    else:
        message = str(response.data.get("detail", "Request failed.")) if isinstance(response.data, dict) else "Request failed."
        errors = {}

    response.data = {"status": "error", "message": message, "errors": errors}
    return response
