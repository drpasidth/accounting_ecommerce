from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0101_online_sales_feature'),
    ]

    operations = [
        migrations.CreateModel(
            name='EcommerceSetting',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('store_name', models.CharField(blank=True, default='', max_length=255)),
                ('hero_title', models.CharField(blank=True, default='', max_length=255)),
                ('hero_subtitle', models.TextField(blank=True, default='')),
                ('about_title', models.CharField(blank=True, default='', max_length=255)),
                ('about_text', models.TextField(blank=True, default='')),
                ('contact_text', models.TextField(blank=True, default='')),
                ('announcement_text', models.CharField(blank=True, default='', max_length=255)),
                ('footer_note', models.CharField(blank=True, default='', max_length=255)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('tenant', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='ecommerce_setting', to='accounting.tenant')),
            ],
            options={
                'verbose_name': 'ตั้งค่า Ecommerce',
                'verbose_name_plural': 'ตั้งค่า Ecommerce',
            },
        ),
    ]
