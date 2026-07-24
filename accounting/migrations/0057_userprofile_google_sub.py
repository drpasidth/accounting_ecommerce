from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0056_userprofile_phone'),
    ]

    operations = [
        migrations.AddField(
            model_name='userprofile',
            name='google_sub',
            field=models.CharField(blank=True, db_index=True, default='', max_length=64, verbose_name='Google Subject ID'),
        ),
    ]
