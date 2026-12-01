import requests
from flask import flash

from ..config import settings


class APIError(Exception):
    def __init__(self, message, status_code=500):
        super().__init__(message)
        self.status_code = status_code


def _request(method, url, **kwargs):
    try:
        r = requests.request(method, url, timeout=8, **kwargs)
    except requests.RequestException as e:
        raise APIError(f"Service unavailable: {e}", 503)
    if r.status_code >= 400:
        detail = None
        try:
            detail = r.json().get("detail")
        except Exception:
            detail = r.text
        raise APIError(detail or "Request failed", r.status_code)
    if r.status_code == 204 or not r.content:
        return None
    return r.json()


def users_api(method, path, **kwargs):
    return _request(method, f"{settings.users_service_url}{path}", **kwargs)


def appointments_api(method, path, **kwargs):
    return _request(method, f"{settings.appointments_service_url}{path}", **kwargs)


def billing_api(method, path, **kwargs):
    return _request(method, f"{settings.billing_service_url}{path}", **kwargs)


def handle_api_error(err: APIError, fallback="Ошибка запроса"):
    flash(f"{fallback}: {err}", "danger")
