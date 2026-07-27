from django.db import migrations, models

import accounting.models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0093_companysetting_logo_height'),
    ]

    operations = [
        migrations.AddField(
            model_name='purchase',
            name='attachment',
            field=models.FileField(
                blank=True,
                null=True,
                upload_to=accounting.models.purchase_attachment_upload_to,
                verbose_name='ไฟล์แนบใบสั่งซื้อ',
            ),
        ),
        migrations.AddField(
            model_name='purchase',
            name='attachment_name',
            field=models.CharField(blank=True, max_length=255),
        ),
        migrations.AddField(
            model_name='purchase',
            name='attachment_content_type',
            field=models.CharField(blank=True, max_length=100),
        ),
    ]
