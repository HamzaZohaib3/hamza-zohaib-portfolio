"""Create the database tables and collect static files before a host serves the site."""

import os

import django
from django.core.management import call_command

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()


def main():
    call_command("migrate", interactive=False)
    call_command("collectstatic", interactive=False, verbosity=1)


if __name__ == "__main__":
    main()
