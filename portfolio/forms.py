from django import forms
from django.contrib.auth.password_validation import validate_password
from django.core.validators import MaxValueValidator, MinValueValidator

from .models import Certificate, Education, Experience, Inquiry, Project, Reward, SiteAssets, Skill


class InquiryForm(forms.ModelForm):
    class Meta:
        model = Inquiry
        fields = ["name", "email", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"autocomplete": "name"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
            "message": forms.Textarea(
                attrs={
                    "placeholder": "What you are hiring for, or which project you opened.",
                }
            ),
        }
        labels = {
            "name": "Name",
            "email": "Email",
            "message": "Note",
        }


class AssetsForm(forms.ModelForm):
    class Meta:
        model = SiteAssets
        fields = [
            "photo",
            "resume",
            "headline",
            "caption",
            "place_label",
            "edge_label",
            "intro",
            "story",
            "quote",
            "quote_name",
        ]
        labels = {
            "photo": "Profile picture",
            "resume": "Résumé PDF",
            "headline": "Headline",
            "caption": "Portrait caption",
            "place_label": "Place line",
            "edge_label": "Side label",
            "intro": "Opening paragraph",
            "story": "Second paragraph",
            "quote": "Quote",
            "quote_name": "Quote name",
        }
        widgets = {
            "intro": forms.Textarea,
            "story": forms.Textarea,
            "quote": forms.Textarea,
        }

    def clean_photo(self):
        photo = self.cleaned_data.get("photo")
        if not photo or not getattr(photo, "content_type", ""):
            return photo
        if photo.size > 5 * 1024 * 1024:
            raise forms.ValidationError("Keep the picture under 5 MB.")
        if photo.content_type not in {"image/jpeg", "image/png", "image/webp"}:
            raise forms.ValidationError("Use a JPG, PNG, or WebP picture.")
        return photo

    def clean_resume(self):
        resume = self.cleaned_data.get("resume")
        if not resume or not getattr(resume, "content_type", ""):
            return resume
        if resume.size > 8 * 1024 * 1024:
            raise forms.ValidationError("Keep the résumé under 8 MB.")
        name = resume.name.lower()
        if not name.endswith(".pdf"):
            raise forms.ValidationError("Upload the résumé as a PDF.")
        return resume


class PageCopyForm(forms.ModelForm):
    class Meta:
        model = SiteAssets
        fields = ["work_heading", "work_quote", "projects_heading", "projects_quote"]
        labels = {
            "work_heading": "Work heading",
            "work_quote": "Work quote",
            "projects_heading": "Projects heading",
            "projects_quote": "Projects quote",
        }
        widgets = {
            "work_quote": forms.Textarea,
            "projects_quote": forms.Textarea,
        }


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = [
            "title",
            "summary",
            "tags",
            "href",
            "side",
            "is_backend",
            "is_platform",
            "is_hardware",
            "is_game",
        ]
        labels = {
            "title": "Project",
            "summary": "Summary",
            "tags": "Labels",
            "href": "Link",
            "side": "Link label",
            "is_backend": "Backend",
            "is_platform": "Platform",
            "is_hardware": "Hardware",
            "is_game": "Game",
        }
        widgets = {"summary": forms.Textarea}


class ExperienceForm(forms.ModelForm):
    class Meta:
        model = Experience
        fields = ["when", "place", "title", "org", "detail"]
        labels = {
            "when": "When",
            "place": "Place",
            "title": "Title",
            "org": "Organization",
            "detail": "What you did",
        }
        widgets = {
            "detail": forms.Textarea(attrs={"placeholder": "One point per line."}),
        }


class SkillForm(forms.ModelForm):
    emphasis = forms.IntegerField(
        min_value=1,
        max_value=100,
        label="Bar length",
        help_text="1 to 100. This sets how long the bar looks, not a score.",
        validators=[MinValueValidator(1), MaxValueValidator(100)],
    )

    class Meta:
        model = Skill
        fields = ["name", "emphasis"]
        labels = {"name": "Tool"}


class EducationForm(forms.ModelForm):
    class Meta:
        model = Education
        fields = ["title", "detail"]
        labels = {"title": "Qualification", "detail": "School and dates"}


class CertificateForm(forms.ModelForm):
    class Meta:
        model = Certificate
        fields = ["title", "detail"]
        labels = {"title": "Certificate", "detail": "Detail"}


class RewardForm(forms.ModelForm):
    class Meta:
        model = Reward
        fields = ["title", "detail"]
        labels = {"title": "Reward", "detail": "Detail"}


class OwnerPasswordForm(forms.Form):
    password = forms.CharField(label="Password", widget=forms.PasswordInput)
    confirm = forms.CharField(label="Confirm password", widget=forms.PasswordInput, required=False)

    def __init__(self, *args, setup=False, user=None, **kwargs):
        self.setup = setup
        self.user = user
        super().__init__(*args, **kwargs)
        if not setup:
            self.fields.pop("confirm")

    def clean(self):
        cleaned = super().clean()
        password = cleaned.get("password")
        if not password:
            return cleaned
        if self.setup:
            if password != cleaned.get("confirm"):
                self.add_error("confirm", "Type the same password in both fields.")
                return cleaned
            validate_password(password, self.user)
        return cleaned
