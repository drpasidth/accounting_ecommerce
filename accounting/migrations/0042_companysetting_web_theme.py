from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0041_aichatsetting_timeout_seconds'),
    ]

    operations = [
        migrations.AddField(
            model_name='companysetting',
            name='theme_preset',
            field=models.CharField(
                choices=[
                    ('classic', 'Classic Blue'),
                    ('ocean', 'Ocean'),
                    ('forest', 'Forest'),
                    ('sunset', 'Sunset'),
                    ('dark', 'Dark Mode'),
                    ('custom', 'Custom'),
                ],
                default='classic',
                max_length=30,
            ),
        ),
        migrations.AddField(
            model_name='companysetting',
            name='sidebar_color',
            field=models.CharField(default='#17385d', max_length=7),
        ),
        migrations.AddField(
            model_name='companysetting',
            name='sidebar_text_color',
            field=models.CharField(default='#ffffff', max_length=7),
        ),
        migrations.AddField(
            model_name='companysetting',
            name='screen_background_color',
            field=models.CharField(default='#f4f7fb', max_length=7),
        ),
        migrations.AddField(
            model_name='companysetting',
            name='panel_background_color',
            field=models.CharField(default='#ffffff', max_length=7),
        ),
        migrations.AddField(
            model_name='companysetting',
            name='primary_color',
            field=models.CharField(default='#17385d', max_length=7),
        ),
        migrations.AddField(
            model_name='companysetting',
            name='table_header_color',
            field=models.CharField(default='#17385d', max_length=7),
        ),
        migrations.AddField(
            model_name='companysetting',
            name='accent_color',
            field=models.CharField(default='#ffc107', max_length=7),
        ),
    ]
