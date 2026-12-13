"""Small, explicit input validation helpers (no extra library needed)."""

import re

from flask import request

from .errors import APIError
from .models import PROJECT_STATUSES

USERNAME_RE = re.compile(r"^[a-zA-Z0-9_]{3,50}$")


def get_json_body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise APIError(400, "Request body must be a JSON object.")
    return data


def validate_credentials(data):
    errors = {}
    username = data.get("username")
    password = data.get("password")

    if not isinstance(username, str) or not USERNAME_RE.match(username):
        errors["username"] = "3-50 characters: letters, numbers and underscores only."
    if not isinstance(password, str) or len(password) < 8:
        errors["password"] = "Must be at least 8 characters."

    if errors:
        raise APIError(422, "Invalid input.", errors)
    return username, password


def validate_project(data, partial=False):
    """Validate a project payload. With partial=True (PATCH), every field is optional."""
    errors = {}
    clean = {}

    if "name" in data or not partial:
        name = data.get("name")
        if not isinstance(name, str) or not name.strip():
            errors["name"] = "Required, non-empty string."
        elif len(name.strip()) > 100:
            errors["name"] = "Must be 100 characters or fewer."
        else:
            clean["name"] = name.strip()

    if "description" in data:
        desc = data.get("description")
        if desc is None:
            desc = ""
        if not isinstance(desc, str):
            errors["description"] = "Must be a string."
        elif len(desc) > 500:
            errors["description"] = "Must be 500 characters or fewer."
        else:
            clean["description"] = desc.strip()

    if "status" in data:
        status = data.get("status")
        if status not in PROJECT_STATUSES:
            errors["status"] = f"Must be one of: {', '.join(PROJECT_STATUSES)}."
        else:
            clean["status"] = status

    unknown = set(data) - {"name", "description", "status"}
    if unknown:
        errors["unknown_fields"] = f"Not allowed: {', '.join(sorted(unknown))}."

    if partial and not clean and not errors:
        errors["body"] = "Provide at least one of: name, description, status."

    if errors:
        raise APIError(422, "Invalid input.", errors)
    return clean


def get_pagination():
    try:
        page = int(request.args.get("page", 1))
        per_page = int(request.args.get("per_page", 20))
    except ValueError:
        raise APIError(400, "page and per_page must be integers.") from None
    if page < 1 or not 1 <= per_page <= 100:
        raise APIError(400, "page must be >= 1 and per_page between 1 and 100.")
    return page, per_page
