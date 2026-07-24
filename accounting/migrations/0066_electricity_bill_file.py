from django.db import migrations, models

import accounting.models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0065_invoice_other_fees'),
    ]

    operations = [
        migrations.AddField(
            model_name='electricitybill',
            name='bill_file',
            field=models.FileField(
                blank=True,
                null=True,
                upload_to=accounting.models.electricity_bill_upload_to,
                verbose_name='ไฟล์บิลค่าไฟฟ้า',
            ),
        ),
        migrations.AddField(
            model_name='electricitybill',
            name='bill_file_name',
            field=models.CharField(blank=True, max_length=255),
        ),
        migrations.AddField(
            model_name='electricitybill',
            name='bill_file_content_type',
            field=models.CharField(blank=True, max_length=100),
        ),
    ]
