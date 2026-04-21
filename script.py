from functools import wraps
from flask import session, redirect, url_for, flash


def role_required(*allowed_roles):
    """
    Protect a route so that only users with allowed roles can access it.
    Usage:
        @role_required("Manager", "Admin")
        def some_route():
            ...
    """

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            role = session.get("role")  # get current user role from session
            if role not in allowed_roles:
                flash("Don't have permission to this page.", "error")
                return redirect(url_for("auth.login"))  # redirect to login or home
            return func(*args, **kwargs)

        return wrapper

    return decorator
