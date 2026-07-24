# AppSetting public contact fields

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0077_package_slip_filefield'),
    ]

    operations = [
        migrations.AddField(
            model_name='appsetting',
            name='contact_email',
            field=models.EmailField(blank=True, default='', help_text='ถ้าว่าง จะใช้ค่าอีเมลแจ้งเตือน (notify_email) แทน', max_length=254, verbose_name='อีเมลติดต่อ (แสดงบนเว็บ)'),
        ),
        migrations.AddField(
            model_name='appsetting',
            name='contact_hours',
            field=models.CharField(blank=True, default='', help_text='เช่น จันทร์–ศุกร์ 09:00–18:00 น.', max_length=255, verbose_name='เวลาทำการ'),
        ),
        migrations.AddField(
            model_name='appsetting',
            name='contact_line',
            field=models.CharField(blank=True, default='', max_length=100, verbose_name='LINE ID'),
        ),
        migrations.AddField(
            model_name='appsetting',
            name='contact_phone',
            field=models.CharField(blank=True, default='', max_length=50, verbose_name='เบอร์โทรติดต่อ'),
        ),
        migrations.AddField(
            model_name='appsetting',
            name='contact_website',
            field=models.URLField(blank=True, default='', max_length=255, verbose_name='เว็บไซต์'),
        ),
    ]
