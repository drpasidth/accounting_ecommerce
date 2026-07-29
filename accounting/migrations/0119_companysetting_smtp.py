from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0118_onlineorder_customer_email_tax_id'),
    ]

    operations = [
        migrations.AddField(
            model_name='companysetting',
            name='smtp_host',
            field=models.CharField(
                blank=True,
                default='smtp.gmail.com',
                help_text='เช่น smtp.gmail.com',
                max_length=255,
                verbose_name='SMTP Host',
            ),
        ),
        migrations.AddField(
            model_name='companysetting',
            name='smtp_port',
            field=models.PositiveIntegerField(
                default=587,
                help_text='Gmail TLS = 587, SSL = 465',
                verbose_name='SMTP Port',
            ),
        ),
        migrations.AddField(
            model_name='companysetting',
            name='smtp_use_tls',
            field=models.BooleanField(default=True, verbose_name='ใช้ TLS'),
        ),
        migrations.AddField(
            model_name='companysetting',
            name='smtp_use_ssl',
            field=models.BooleanField(default=False, verbose_name='ใช้ SSL'),
        ),
        migrations.AddField(
            model_name='companysetting',
            name='smtp_username',
            field=models.CharField(
                blank=True,
                default='',
                help_text='ปกติเป็นอีเมล Gmail ที่ใช้ส่ง',
                max_length=255,
                verbose_name='SMTP Username / Email',
            ),
        ),
        migrations.AddField(
            model_name='companysetting',
            name='smtp_password',
            field=models.CharField(
                blank=True,
                default='',
                help_text='App Password จาก Google Account (ไม่ใช่รหัสผ่านปกติ)',
                max_length=255,
                verbose_name='SMTP App Password',
            ),
        ),
        migrations.AddField(
            model_name='companysetting',
            name='smtp_from_email',
            field=models.EmailField(
                blank=True,
                default='',
                help_text='ถ้าว่าง จะใช้ SMTP Username หรือ Email บริษัท',
                max_length=255,
                verbose_name='From Email',
            ),
        ),
    ]
