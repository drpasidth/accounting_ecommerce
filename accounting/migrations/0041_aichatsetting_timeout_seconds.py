from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0040_aichatsetting'),
    ]

    operations = [
        migrations.AddField(
            model_name='aichatsetting',
            name='timeout_seconds',
            field=models.PositiveIntegerField(default=120),
        ),
    ]
