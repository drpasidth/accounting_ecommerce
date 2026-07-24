from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0080_package_max_users'),
    ]

    operations = [
        migrations.AddField(
            model_name='aichatsetting',
            name='ingest_webhook_url',
            field=models.URLField(
                blank=True,
                default='',
                help_text='n8n webhook สำหรับอัปโหลดผังบัญชีเข้า Qdrant (เช่น .../webhook/accounting-coa-ingest)',
                max_length=500,
                verbose_name='Chart-of-accounts ingest webhook URL',
            ),
        ),
    ]
