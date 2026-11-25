from django.db import migrations


def merge_offer_content_types(apps, schema_editor):
    ContentType = apps.get_model("contenttypes", "ContentType")
    Permission = apps.get_model("auth", "Permission")
    LogEntry = apps.get_model("admin", "LogEntry")

    old_type = ContentType.objects.filter(
        app_label="OffresApp",
        model="offer",
    ).first()
    current_type = ContentType.objects.filter(
        app_label="OffresApp",
        model="offre",
    ).first()
    if old_type is None or current_type is None:
        return

    for old_permission in Permission.objects.filter(content_type=old_type):
        codename = old_permission.codename.replace("_offer", "_offre", 1)
        current_permission = Permission.objects.filter(
            content_type=current_type,
            codename=codename,
        ).first()
        if current_permission is not None:
            current_permission.group_set.add(*old_permission.group_set.all())
            current_permission.user_set.add(*old_permission.user_set.all())
        old_permission.delete()

    LogEntry.objects.filter(content_type=old_type).update(content_type=current_type)
    old_type.delete()


class Migration(migrations.Migration):

    dependencies = [
        ("OffresApp", "0003_rename_offer_offre"),
        ("admin", "0003_logentry_add_action_flag_choices"),
        ("auth", "0012_alter_user_first_name_max_length"),
        ("contenttypes", "0002_remove_content_type_name"),
    ]

    operations = [
        migrations.RunPython(
            merge_offer_content_types,
            reverse_code=migrations.RunPython.noop,
        ),
    ]
