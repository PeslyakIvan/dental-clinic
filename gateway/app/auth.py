from functools import wraps

from flask import redirect, session, url_for


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("access_token"):
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped


def role_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not session.get("access_token"):
                return redirect(url_for("login"))
            if session.get("role") not in roles:
                return "Доступ запрещён", 403
            return view(*args, **kwargs)

        return wrapped

    return decorator


def auth_headers():
    token = session.get("access_token")
    return {"Authorization": f"Bearer {token}"} if token else {}
