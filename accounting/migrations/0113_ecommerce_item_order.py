from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0112_ecommerce_brand_text_styles'),
    ]

    operations = [
        migrations.AddField(
            model_name='ecommercesetting',
            name='banner_1_order',
            field=models.PositiveIntegerField(default=1, verbose_name='ลำดับ Banner 1'),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='banner_2_order',
            field=models.PositiveIntegerField(default=2, verbose_name='ลำดับ Banner 2'),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='banner_3_order',
            field=models.PositiveIntegerField(default=3, verbose_name='ลำดับ Banner 3'),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='banner_4_order',
            field=models.PositiveIntegerField(default=4, verbose_name='ลำดับ Banner 4'),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='service_1_order',
            field=models.PositiveIntegerField(default=1, verbose_name='ลำดับ Service 1'),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='service_2_order',
            field=models.PositiveIntegerField(default=2, verbose_name='ลำดับ Service 2'),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='service_3_order',
            field=models.PositiveIntegerField(default=3, verbose_name='ลำดับ Service 3'),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='service_4_order',
            field=models.PositiveIntegerField(default=4, verbose_name='ลำดับ Service 4'),
        ),
    ]
