from django.db import migrations


def remove_legacy_grants(apps, schema_editor):
    db = schema_editor.connection.alias
    groups = apps.get_model('auth', 'Group').objects.using(db)
    permissions = apps.get_model('auth', 'Permission').objects.using(db)
    review_grants = permissions.filter(content_type__app_label='movies', content_type__model='review')
    for role in ('Editors', 'Moderators'):
        group = groups.get(name=role)
        for member in group.user_set.using(db).filter(is_superuser=False):
            member.user_permissions.remove(*review_grants)


class Migration(migrations.Migration):
    dependencies = [('movies', '0005_catalogue_roles')]
    operations = [migrations.RunPython(remove_legacy_grants, migrations.RunPython.noop)]
