EDUCATION = [
    {
        "title": "BS Computer Science · CGPA 3.34",
        "detail": "University of Central Punjab, Lahore · Oct 2021 — Jul 2025",
    },
    {
        "title": "Intermediate, Pre-Engineering",
        "detail": "Punjab Group of Colleges, Sheikhupura · Mar 2019 — Sep 2021",
    },
]

CERTIFICATES = [
    {
        "title": "AWS Academy Cloud Foundations",
        "detail": "Graduate, 2024.",
    },
    {
        "title": "HTML and CSS training",
        "detail": "ICT Institute, 2023.",
    },
]

REWARDS = [
    {
        "title": "Shield of Excellence · MLSA UCP",
        "detail": "For a session on Git integration in Visual Studio.",
    },
    {
        "title": "Best Sub-core Shield · TAAKRA 2025",
        "detail": "Registration team: onboarding, coordination, and records.",
    },
    {
        "title": "Best Performance Shield · Takhayyul 2025",
        "detail": "Registration head and founding member.",
    },
    {
        "title": "Appreciation",
        "detail": "Tech Tehwaar 2024, Tabeer 2025, Open House 2024 and 2025, CyberFest 2024.",
    },
]


def load_initial(apps, jobs):
    Experience = apps.get_model("portfolio", "Experience")
    Certificate = apps.get_model("portfolio", "Certificate")
    Reward = apps.get_model("portfolio", "Reward")
    SiteAssets = apps.get_model("portfolio", "SiteAssets")
    SiteAssets.objects.get_or_create(pk=1)
    if not Experience.objects.exists():
        for index, job in enumerate(jobs):
            Experience.objects.create(
                position=index,
                when=job["when"],
                place=job["place"],
                title=job["title"],
                org=job["org"],
                detail="\n".join(job["points"]),
            )
    if not Certificate.objects.exists():
        for index, item in enumerate(CERTIFICATES):
            Certificate.objects.create(position=index, **item)
    if not Reward.objects.exists():
        for index, item in enumerate(REWARDS):
            Reward.objects.create(position=index, **item)


def load_projects(apps, schema_editor):
    from portfolio.data import PROJECTS

    Project = apps.get_model("portfolio", "Project")
    if Project.objects.exists():
        return
    for index, item in enumerate(PROJECTS):
        filters = set(item["filters"].split())
        Project.objects.create(
            position=index,
            number=item["number"],
            title=item["title"],
            summary=item["summary"],
            tags=", ".join(item["tags"]),
            href=item["href"],
            side=item["side"],
            is_backend="backend" in filters,
            is_platform="platform" in filters,
            is_hardware="hardware" in filters,
            is_game="game" in filters,
        )


def load_skills(apps, schema_editor):
    from portfolio.data import SKILLS

    Skill = apps.get_model("portfolio", "Skill")
    if Skill.objects.exists():
        return
    for index, (name, emphasis) in enumerate(SKILLS):
        Skill.objects.create(position=index, name=name, emphasis=emphasis)


def load_education(apps, schema_editor):
    Education = apps.get_model("portfolio", "Education")
    if Education.objects.exists():
        return
    for index, item in enumerate(EDUCATION):
        Education.objects.create(position=index, **item)
