from django.conf import settings
from django.db.utils import OperationalError, ProgrammingError
from django.templatetags.static import static

from .access import is_owner
from .models import SiteAssets


def record(request):
    photo_url = static("portfolio/hamza.jpg")
    resume_url = static("portfolio/Hamza-Zohaib-Resume.pdf")
    try:
        assets = SiteAssets.objects.filter(pk=1).first()
    except (OperationalError, ProgrammingError):
        assets = None
    if assets and assets.photo:
        photo_url = assets.photo.url
    if assets and assets.resume:
        resume_url = assets.resume.url
    copy_fields = (
        "headline",
        "caption",
        "place_label",
        "edge_label",
        "intro",
        "story",
        "quote",
        "quote_name",
        "work_heading",
        "work_quote",
        "projects_heading",
        "projects_quote",
    )
    profile_copy = {}
    for name in copy_fields:
        field = SiteAssets._meta.get_field(name)
        saved = getattr(assets, name, "") if assets else ""
        profile_copy[name] = saved or field.default
    return {
        "can_edit": is_owner(request.user),
        "owner_email": settings.OWNER_EMAIL,
        "photo_url": photo_url,
        "resume_url": resume_url,
        "profile_copy": profile_copy,
    }
