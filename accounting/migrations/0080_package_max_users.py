from django.db import migrations, models


DEFAULT_MAX_USERS = {
    'starter': 3,
    'business': 10,
    'enterprise': 20,
}


def seed_max_users(apps, schema_editor):
    Package = apps.get_model('accounting', 'Package')
    for pkg in Package.objects.all():
        pkg.max_users = DEFAULT_MAX_USERS.get(pkg.code, 3)
        pkg.save(update_fields=['max_users'])


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0079_contact_message'),
    ]

    operations = [
        migrations.AddField(
            model_name='package',
            name='max_users',
            field=models.PositiveIntegerField(
                default=3,
                help_text='Starter 3 / Business 10 / Enterprise 20',
                verbose_name='จำนวนผู้ใช้สูงสุด',
            ),
        ),
        migrations.RunPython(seed_max_users, noop_reverse),
    ]
