import io

from django.conf import settings
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from PIL import Image

from .models import Education, Experience, Inquiry, Project, Skill


class ContactTests(TestCase):
    def test_note_is_stored(self):
        response = self.client.post(
            reverse("contact"),
            {
                "name": "Ada",
                "email": "ada@example.com",
                "message": "Looking at the Django work.",
            },
        )
        self.assertRedirects(response, reverse("contact"))
        self.assertEqual(Inquiry.objects.count(), 1)
        note = Inquiry.objects.get()
        self.assertEqual(note.name, "Ada")


class RecordAccessTests(TestCase):
    def test_overview_is_a_walkthrough(self):
        response = self.client.get(reverse("overview"))
        self.assertNotContains(response, "Last role")
        self.assertNotContains(response, "spec-row")
        self.assertContains(response, "A walk through the record.")

    def test_stranger_cannot_open_the_editor(self):
        other = User.objects.create_user("someone-else@example.com", "someone-else@example.com", "Harbor-Record-19")
        self.client.force_login(other)
        response = self.client.get(reverse("edit"))
        self.assertRedirects(response, reverse("login"))

    def test_only_the_owner_can_add_experience(self):
        before = Experience.objects.count()
        payload = {
            "when": "2026",
            "place": "Lahore",
            "title": "Studio",
            "org": "Personal",
            "detail": "A private note.",
        }
        denied = self.client.post(reverse("entry_new", args=["experience"]), payload)
        self.assertRedirects(denied, reverse("login"))
        self.assertEqual(Experience.objects.count(), before)

        owner = User.objects.create_user(settings.OWNER_EMAIL, settings.OWNER_EMAIL, "Harbor-Record-19")
        self.client.force_login(owner)
        saved = self.client.post(reverse("entry_new", args=["experience"]), payload)
        self.assertRedirects(saved, reverse("edit"))
        self.assertTrue(Experience.objects.filter(title="Studio").exists())

    def test_only_the_owner_can_add_education(self):
        before = Education.objects.count()
        payload = {"title": "Course", "detail": "A short course."}
        denied = self.client.post(reverse("entry_new", args=["education"]), payload)
        self.assertRedirects(denied, reverse("login"))
        self.assertEqual(Education.objects.count(), before)
        owner = User.objects.create_user(settings.OWNER_EMAIL, settings.OWNER_EMAIL, "Harbor-Record-19")
        self.client.force_login(owner)
        saved = self.client.post(reverse("entry_new", args=["education"]), payload)
        self.assertRedirects(saved, reverse("edit"))
        self.assertTrue(Education.objects.filter(title="Course").exists())

    def test_only_the_owner_can_edit_tools(self):
        before = Skill.objects.count()
        payload = {"name": "Docker", "emphasis": "70"}
        denied = self.client.post(reverse("entry_new", args=["skill"]), payload)
        self.assertRedirects(denied, reverse("login"))
        self.assertEqual(Skill.objects.count(), before)
        owner = User.objects.create_user(settings.OWNER_EMAIL, settings.OWNER_EMAIL, "Harbor-Record-19")
        self.client.force_login(owner)
        saved = self.client.post(reverse("entry_new", args=["skill"]), payload)
        self.assertRedirects(saved, reverse("edit"))
        self.assertTrue(Skill.objects.filter(name="Docker", emphasis=70).exists())

    def test_owner_can_edit_the_profile_introduction(self):
        from .models import SiteAssets

        owner = User.objects.create_user(settings.OWNER_EMAIL, settings.OWNER_EMAIL, "Harbor-Record-19")
        self.client.force_login(owner)
        assets = SiteAssets.load()
        saved = self.client.post(
            reverse("edit"),
            {
                "headline": "A cleaner table.",
                "caption": assets.caption,
                "place_label": assets.place_label,
                "edge_label": assets.edge_label,
                "intro": assets.intro,
                "story": assets.story,
                "quote": assets.quote,
                "quote_name": assets.quote_name,
            },
        )
        self.assertRedirects(saved, reverse("edit"))
        assets.refresh_from_db()
        self.assertEqual(assets.headline, "A cleaner table.")
        page = self.client.get(reverse("profile"))
        self.assertContains(page, "A cleaner table.")

    def test_sports_wearhub_counts_as_a_platform(self):
        project = Project.objects.get(title="Sports WearHub")
        self.assertTrue(project.is_backend)
        self.assertTrue(project.is_platform)
        page = self.client.get(reverse("projects"))
        self.assertContains(page, 'data-tags="backend platform"')

    def test_owner_can_edit_page_headings(self):
        owner = User.objects.create_user(settings.OWNER_EMAIL, settings.OWNER_EMAIL, "Harbor-Record-19")
        self.client.force_login(owner)
        saved = self.client.post(
            reverse("edit"),
            {
                "form": "pages",
                "work_heading": "The service log.",
                "work_quote": "What shipped with a team.",
                "projects_heading": "Selected builds.",
                "projects_quote": "Filter the case files.",
            },
        )
        self.assertRedirects(saved, reverse("edit"))
        work = self.client.get(reverse("work"))
        projects = self.client.get(reverse("projects"))
        self.assertContains(work, "The service log.")
        self.assertContains(projects, "Selected builds.")

    def test_owner_can_replace_the_portrait(self):
        owner = User.objects.create_user(settings.OWNER_EMAIL, settings.OWNER_EMAIL, "Harbor-Record-19")
        self.client.force_login(owner)
        buffer = io.BytesIO()
        Image.new("RGB", (8, 8), (20, 40, 80)).save(buffer, format="PNG")
        upload = SimpleUploadedFile("portrait.png", buffer.getvalue(), content_type="image/png")
        from .models import SiteAssets

        assets = SiteAssets.load()
        response = self.client.post(
            reverse("edit"),
            {
                "photo": upload,
                "headline": assets.headline,
                "caption": assets.caption,
                "place_label": assets.place_label,
                "edge_label": assets.edge_label,
                "intro": assets.intro,
                "story": assets.story,
                "quote": assets.quote,
                "quote_name": assets.quote_name,
            },
        )
        self.assertRedirects(response, reverse("edit"))
        page = self.client.get(reverse("overview"))
        self.assertContains(page, "/media/profile/portrait-")
