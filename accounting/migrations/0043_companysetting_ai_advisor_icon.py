from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0042_companysetting_web_theme'),
    ]

    operations = [
        migrations.AddField(
            model_name='companysetting',
            name='ai_advisor_icon',
            field=models.CharField(
                choices=[
                    ('ai', 'AI Symbol'),
                    ('robot', 'Robot'),
                    ('sparkles', 'Sparkles'),
                    ('brain', 'Brain'),
                    ('chat', 'Chat'),
                    ('calculator', 'Calculator'),
                ],
                default='ai',
                max_length=30,
            ),
        ),
    ]
