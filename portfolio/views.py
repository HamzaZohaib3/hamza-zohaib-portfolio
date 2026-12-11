from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.models import User
from django.core.files.storage import default_storage
from django.db.models import Max
from django.http import Http404, HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render

from .access import is_owner, owner_required
from .forms import (
    AssetsForm,
    CertificateForm,
    EducationForm,
    ExperienceForm,
    InquiryForm,
    OwnerPasswordForm,
    PageCopyForm,
    ProjectForm,
    RewardForm,
    SkillForm,
)
from .models import Certificate, Education, Experience, Project, Reward, SiteAssets, Skill

CATALOG = {
    "experience": {"model": Experience, "form": ExperienceForm, "label": "Experience"},
    "education": {"model": Education, "form": EducationForm, "label": "Education"},
    "project": {"model": Project, "form": ProjectForm, "label": "Project"},
    "skill": {"model": Skill, "form": SkillForm, "label": "Tool"},
    "certificate": {"model": Certificate, "form": CertificateForm, "label": "Certificate"},
    "reward": {"model": Reward, "form": RewardForm, "label": "Reward"},
}


def overview(request):
    return render(request, "portfolio/overview.html")


def work(request):
    return render(request, "portfolio/work.html", {"jobs": Experience.objects.all()})


def projects(request):
    return render(request, "portfolio/projects.html", {"projects": Project.objects.all()})


def profile(request):
    return render(
        request,
        "portfolio/profile.html",
        {
            "skills": Skill.objects.all(),
            "education": Education.objects.all(),
            "certificates": Certificate.objects.all(),
            "rewards": Reward.objects.all(),
        },
    )


def contact(request):
    form = InquiryForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Saved. This note is now in the record.")
        return redirect("contact")
    return render(request, "portfolio/contact.html", {"form": form})


def owner_user():
    return User.objects.filter(email__iexact=settings.OWNER_EMAIL).first()


def login_view(request):
    if is_owner(request.user):
        return redirect("edit")
    existing = owner_user()
    setup = existing is None
    form = OwnerPasswordForm(request.POST or None, setup=setup, user=existing)
    if request.method == "POST" and form.is_valid():
        password = form.cleaned_data["password"]
        if setup:
            user = User.objects.create_user(
                username=settings.OWNER_EMAIL,
                email=settings.OWNER_EMAIL,
                password=password,
            )
            login(request, user)
            return redirect("edit")
        if existing.check_password(password) and existing.email.lower() == settings.OWNER_EMAIL.lower():
            login(request, existing)
            return redirect("edit")
        form.add_error("password", "That password does not open this record.")
    return render(
        request,
        "portfolio/login.html",
        {"form": form, "setup": setup},
    )


def logout_view(request):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    logout(request)
    return redirect("overview")


@owner_required
def edit(request):
    assets = SiteAssets.load()
    previous_photo = assets.photo.name if assets.photo else ""
    previous_resume = assets.resume.name if assets.resume else ""
    pages = PageCopyForm(instance=assets)
    form = AssetsForm(instance=assets)
    if request.method == "POST" and request.POST.get("form") == "pages":
        pages = PageCopyForm(request.POST, instance=assets)
        if pages.is_valid():
            pages.save()
            messages.success(request, "Work and projects headings updated.")
            return redirect("edit")
    elif request.method == "POST":
        form = AssetsForm(request.POST, request.FILES, instance=assets)
        if form.is_valid():
            form.save()
            if "photo" in request.FILES and previous_photo:
                default_storage.delete(previous_photo)
            if "resume" in request.FILES and previous_resume:
                default_storage.delete(previous_resume)
            messages.success(request, "Profile introduction updated.")
            return redirect("edit")
    return render(
        request,
        "portfolio/edit.html",
        {
            "form": form,
            "pages": pages,
            "experiences": Experience.objects.all(),
            "education": Education.objects.all(),
            "projects": Project.objects.all(),
            "skills": Skill.objects.all(),
            "certificates": Certificate.objects.all(),
            "rewards": Reward.objects.all(),
        },
    )


@owner_required
def entry_edit(request, kind, pk=None):
    spec = CATALOG.get(kind)
    if spec is None:
        raise Http404
    instance = get_object_or_404(spec["model"], pk=pk) if pk else None
    form = spec["form"](request.POST or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        entry = form.save(commit=False)
        if entry.pk is None:
            current = spec["model"].objects.aggregate(Max("position"))["position__max"]
            entry.position = (current if current is not None else -1) + 1
        entry.save()
        messages.success(request, f"{spec['label']} saved.")
        return redirect("edit")
    return render(
        request,
        "portfolio/edit_entry.html",
        {"form": form, "label": spec["label"], "kind": kind, "editing": instance is not None},
    )


@owner_required
def entry_delete(request, kind, pk):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    spec = CATALOG.get(kind)
    if spec is None:
        raise Http404
    entry = get_object_or_404(spec["model"], pk=pk)
    entry.delete()
    messages.success(request, f"{spec['label']} removed.")
    return redirect("edit")
