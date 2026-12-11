import uuid

from django.db import models


def portrait_upload(instance, filename):
    extension = filename.rsplit(".", 1)[-1].lower()
    return f"profile/portrait-{uuid.uuid4().hex}.{extension}"


def resume_upload(instance, filename):
    extension = filename.rsplit(".", 1)[-1].lower()
    return f"profile/resume-{uuid.uuid4().hex}.{extension}"


class SiteAssets(models.Model):
    photo = models.ImageField(upload_to=portrait_upload, blank=True)
    resume = models.FileField(upload_to=resume_upload, blank=True)
    headline = models.CharField(
        max_length=180,
        default="A backend engineer who still likes a clean table.",
    )
    caption = models.CharField(max_length=120, default="Hamza Zohaib · Lahore")
    place_label = models.CharField(max_length=80, default="Johar Town, Lahore")
    edge_label = models.CharField(max_length=80, default="Profile · UCP · CGPA 3.34")
    intro = models.TextField(
        default=(
            "I graduated in Computer Science from the University of Central Punjab in 2025, "
            "with a 3.34 CGPA. The through-line is data that has "
            "to stay correct: Django models at PureLogics, SQL schemas in class, and a "
            "finished internship on SSI 360."
        )
    )
    story = models.TextField(
        default=(
            "I care about serialization, permissions, and APIs that another developer can "
            "read six months later. Machine learning is what I am learning now — NumPy and "
            "Pandas through transformers, large language models, and retrieval — as a real "
            "layer on the backend work."
        )
    )
    quote = models.TextField(
        default=(
            "Great software isn’t just about writing code — it’s about solving real-world "
            "problems through continuous learning and innovation."
        )
    )
    quote_name = models.CharField(max_length=80, default="Hamza Zohaib")
    work_heading = models.CharField(max_length=180, default="Where the code met a real team.")
    work_quote = models.TextField(
        default=(
            "Internships and student leadership, written the way a service log would "
            "keep them: date, place, and what actually shipped."
        )
    )
    projects_heading = models.CharField(
        max_length=180,
        default="Things that had to store, serve, or fight.",
    )
    projects_quote = models.TextField(
        default=(
            "Filter by kind. Professional work sits beside GitHub projects. "
            "Practice notebooks stay off this page on purpose."
        )
    )

    class Meta:
        verbose_name = "portrait and résumé"
        verbose_name_plural = "portrait and résumé"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        assets, _created = cls.objects.get_or_create(pk=1)
        return assets

    def __str__(self):
        return "Portrait and résumé"


class Project(models.Model):
    number = models.CharField(max_length=8, blank=True)
    title = models.CharField(max_length=160)
    summary = models.TextField()
    tags = models.CharField(max_length=200, blank=True, help_text="Comma-separated labels.")
    href = models.URLField(blank=True)
    side = models.CharField(max_length=40, blank=True)
    is_backend = models.BooleanField(default=False)
    is_platform = models.BooleanField(default=False)
    is_hardware = models.BooleanField(default=False)
    is_game = models.BooleanField(default=False)
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["position", "id"]

    @property
    def filters(self):
        kinds = []
        if self.is_backend:
            kinds.append("backend")
        if self.is_platform:
            kinds.append("platform")
        if self.is_game:
            kinds.append("game")
        if self.is_hardware:
            kinds.append("hardware")
        return " ".join(kinds)

    @property
    def tag_list(self):
        return [tag.strip() for tag in self.tags.split(",") if tag.strip()]

    def save(self, *args, **kwargs):
        if not self.number:
            self.number = f"{self.position + 1:02d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class Experience(models.Model):
    when = models.CharField(max_length=80)
    place = models.CharField(max_length=80, blank=True)
    title = models.CharField(max_length=160)
    org = models.CharField(max_length=160)
    detail = models.TextField(blank=True, help_text="One point per line.")
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["position", "id"]

    @property
    def points(self):
        return [line.strip() for line in self.detail.splitlines() if line.strip()]

    def __str__(self):
        return f"{self.title} · {self.org}"


class Skill(models.Model):
    name = models.CharField(max_length=80)
    emphasis = models.PositiveSmallIntegerField(
        default=60,
        help_text="Bar length from 1 to 100. Emphasis, not a score.",
    )
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["position", "id"]

    def __str__(self):
        return self.name


class Education(models.Model):
    title = models.CharField(max_length=180)
    detail = models.TextField(blank=True)
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["position", "id"]

    def __str__(self):
        return self.title


class Certificate(models.Model):
    title = models.CharField(max_length=180)
    detail = models.TextField(blank=True)
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["position", "id"]

    def __str__(self):
        return self.title


class Reward(models.Model):
    title = models.CharField(max_length=180)
    detail = models.TextField(blank=True)
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["position", "id"]

    def __str__(self):
        return self.title


class Inquiry(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    message = models.TextField()
    created_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_on"]

    def __str__(self):
        return f"{self.name} · {self.created_on:%Y-%m-%d}"
