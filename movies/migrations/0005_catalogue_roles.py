from django.db import migrations


def configure_roles(apps, schema_editor):
    db = schema_editor.connection.alias
    groups = apps.get_model('auth', 'Group').objects.using(db)
    permissions = apps.get_model('auth', 'Permission').objects.using(db)
    types = apps.get_model('contenttypes', 'ContentType').objects.using(db)
    roles = {
        'Editors': [('movies', 'movie', ('view', 'add', 'change', 'delete')),
                    ('actors', 'actor', ('view', 'add', 'change', 'delete'))],
        'Moderators': [('movies', 'review', ('delete',))],
    }
    for name, models in roles.items():
        group, _ = groups.get_or_create(name=name)
        grants = []
        for app_label, model, actions in models:
            content_type, _ = types.get_or_create(app_label=app_label, model=model)
            for action in actions:
                permission, _ = permissions.get_or_create(
                    content_type=content_type, codename=f'{action}_{model}',
                    defaults={'name': f'Can {action} {model}'},
                )
                grants.append(permission)
        group.permissions.set(grants)


class Migration(migrations.Migration):
    dependencies = [
        ('movies', '0004_review_moderation'),
        ('actors', '0001_initial'),
        ('auth', '0012_alter_user_first_name_max_length'),
    ]
    operations = [migrations.RunPython(configure_roles, migrations.RunPython.noop)]
