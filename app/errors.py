"""Every error is returned as JSON in the same shape: {"error": {"code", "message", "details"}}."""

import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

logger = logging.getLogger(__name__)


class APIError(Exception):
    def __init__(self, status, message, details=None):
        super().__init__(message)
        self.status = status
        self.message = message
        self.details = details


def error_response(status, code, message, details=None):
    body = {"error": {"code": code, "message": message}}
    if details:
        body["error"]["details"] = details
    return jsonify(body), status


def register_error_handlers(app, jwt):
    @app.errorhandler(APIError)
    def handle_api_error(e):
        return error_response(e.status, _code_for(e.status), e.message, e.details)

    @app.errorhandler(HTTPException)
    def handle_http_error(e):
        return error_response(e.code, _code_for(e.code), e.description)

    @app.errorhandler(Exception)
    def handle_unexpected(e):
        logger.exception("Unhandled error")
        return error_response(500, "internal_error", "Something went wrong on our side.")

    # JWT problems become clear 401s instead of the library's default messages
    @jwt.unauthorized_loader
    def missing_token(reason):
        return error_response(401, "unauthorized", "Missing or invalid Authorization header.")

    @jwt.invalid_token_loader
    def invalid_token(reason):
        return error_response(401, "unauthorized", "Invalid token.")

    @jwt.expired_token_loader
    def expired_token(header, payload):
        return error_response(401, "token_expired", "Token has expired. Please log in again.")


def _code_for(status):
    return {
        400: "bad_request",
        401: "unauthorized",
        403: "forbidden",
        404: "not_found",
        405: "method_not_allowed",
        409: "conflict",
        415: "unsupported_media_type",
        422: "validation_error",
    }.get(status, "error")
