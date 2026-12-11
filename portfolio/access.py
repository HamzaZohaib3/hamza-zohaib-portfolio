from functools import wraps

from django.conf import settings
from django.shortcuts import redirect


def is_owner(user):
    email = getattr(user, "email", "") or ""
    return user.is_authenticated and email.lower() == settings.OWNER_EMAIL.lower()


def owner_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not is_owner(request.user):
            return redirect("login")
        return view(request, *args, **kwargs)

    return wrapper
