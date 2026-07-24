from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0029_wht'),
    ]

    operations = [
        migrations.AddField(
            model_name='payrollpayment',
            name='wht_remitted',
            field=models.BooleanField(default=False, verbose_name='นำส่งภาษีแล้ว'),
        ),
    ]
