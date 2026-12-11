from django.db import migrations


def drop_math_minor(apps, schema_editor):
    SiteAssets = apps.get_model("portfolio", "SiteAssets")
    Education = apps.get_model("portfolio", "Education")
    for row in SiteAssets.objects.all():
        intro = row.intro.replace(
            ", with mathematics as a minor and a 3.34 CGPA",
            ", with a 3.34 CGPA",
        ).replace(" with mathematics as a minor", "")
        if intro != row.intro:
            row.intro = intro
            row.save(update_fields=["intro"])
    for row in Education.objects.all():
        detail = row.detail.replace(" · Minor in Mathematics", "").replace(
            " Minor in Mathematics", ""
        )
        if detail != row.detail:
            row.detail = detail
            row.save(update_fields=["detail"])


class Migration(migrations.Migration):

    dependencies = [
        ("portfolio", "0005_profile_copy"),
    ]

    operations = [
        migrations.RunPython(drop_math_minor, migrations.RunPython.noop),
    ]
