"""
Site-admin pages now check `is_staff` instead of the hardcoded username
'atharva' (Task 15). Grant that existing owner account the staff flag so it
keeps the same access. No-op if the account doesn't exist.
"""
from django.db import migrations


def grant_staff(apps, schema_editor):
    User = apps.get_model("auth", "User")
    User.objects.filter(username="atharva").update(is_staff=True)


class Migration(migrations.Migration):
    dependencies = [
        ("mainapp", "0022_project_electrical_also_in_categories"),
        ("auth", "0012_alter_user_first_name_max_length"),
    ]

    operations = [
        migrations.RunPython(grant_staff, migrations.RunPython.noop),
    ]
