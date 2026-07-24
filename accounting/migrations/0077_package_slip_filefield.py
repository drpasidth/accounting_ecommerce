# Alter PackagePayment.slip ImageField -> FileField (more reliable uploads)

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0076_package_upgrade_rules'),
    ]

    operations = [
        migrations.AlterField(
            model_name='packagepayment',
            name='slip',
            field=models.FileField(blank=True, null=True, upload_to='package_slips/%Y/%m/', verbose_name='สลิปโอนเงิน'),
        ),
    ]
