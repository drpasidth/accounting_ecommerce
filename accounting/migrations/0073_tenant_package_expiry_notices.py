# Generated manually

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0072_appsetting_notify_email'),
    ]

    operations = [
        migrations.AddField(
            model_name='tenant',
            name='expiry_warn_14d_sent_for',
            field=models.DateField(
                blank=True,
                null=True,
                verbose_name='ส่งแจ้งเตือน 14 วันแล้วสำหรับวันหมดอายุ',
            ),
        ),
        migrations.AddField(
            model_name='tenant',
            name='lock_warn_sent_for',
            field=models.DateField(
                blank=True,
                null=True,
                verbose_name='ส่งแจ้งเตือนล็อกแล้วสำหรับวันหมดอายุ',
            ),
        ),
    ]
