from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0039_quicktutorial'),
    ]

    operations = [
        migrations.CreateModel(
            name='AIChatSetting',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(default='Default AI Advisor', max_length=100)),
                ('webhook_url', models.URLField(blank=True, max_length=500)),
                ('is_enabled', models.BooleanField(default=True)),
                ('system_prompt', models.TextField(blank=True, default='You are an accounting advisor for a Thai managerial accounting system. Answer clearly and practically.')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'ordering': ['-is_enabled', 'name'],
            },
        ),
    ]
