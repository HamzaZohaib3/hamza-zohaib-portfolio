from django.urls import path

from . import views

urlpatterns = [
    path("", views.overview, name="overview"),
    path("work/", views.work, name="work"),
    path("projects/", views.projects, name="projects"),
    path("profile/", views.profile, name="profile"),
    path("contact/", views.contact, name="contact"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("edit/", views.edit, name="edit"),
    path("edit/<slug:kind>/new/", views.entry_edit, name="entry_new"),
    path("edit/<slug:kind>/<int:pk>/", views.entry_edit, name="entry_edit"),
    path("edit/<slug:kind>/<int:pk>/delete/", views.entry_delete, name="entry_delete"),
]
