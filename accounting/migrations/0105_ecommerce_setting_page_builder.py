from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0104_backfill_ecommerce_feature'),
    ]

    operations = [
        migrations.AddField(
            model_name='ecommercesetting',
            name='logo',
            field=models.ImageField(blank=True, null=True, upload_to='ecommerce/'),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='nav_items',
            field=models.TextField(
                blank=True,
                default='Home|#\nShop|#shop\nNew In|#new-in\nAbout|#about',
                help_text='หนึ่งบรรทัดต่อเมนู เช่น Home|# หรือ Shop|#shop',
            ),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='hero_image',
            field=models.ImageField(blank=True, null=True, upload_to='ecommerce/'),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='hero_eyebrow',
            field=models.CharField(blank=True, default='E-Shop', max_length=120),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='hero_cta_label',
            field=models.CharField(blank=True, default='Shop now', max_length=120),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='banner_1_title',
            field=models.CharField(blank=True, default='Couture', max_length=120),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='banner_1_image',
            field=models.ImageField(blank=True, null=True, upload_to='ecommerce/'),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='banner_2_title',
            field=models.CharField(blank=True, default='Sunglasses', max_length=120),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='banner_2_image',
            field=models.ImageField(blank=True, null=True, upload_to='ecommerce/'),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='banner_3_title',
            field=models.CharField(blank=True, default='Heritage', max_length=120),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='banner_3_image',
            field=models.ImageField(blank=True, null=True, upload_to='ecommerce/'),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='banner_4_title',
            field=models.CharField(blank=True, default='Bags', max_length=120),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='banner_4_image',
            field=models.ImageField(blank=True, null=True, upload_to='ecommerce/'),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='new_in_title',
            field=models.CharField(blank=True, default='New In', max_length=120),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='featured_title',
            field=models.CharField(blank=True, default='Featured', max_length=120),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='featured_eyebrow',
            field=models.CharField(blank=True, default='Les Archives', max_length=120),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='promo_1_eyebrow',
            field=models.CharField(blank=True, default='Collection', max_length=120),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='promo_1_title',
            field=models.CharField(blank=True, default='', max_length=255),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='promo_1_image',
            field=models.ImageField(blank=True, null=True, upload_to='ecommerce/'),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='promo_2_eyebrow',
            field=models.CharField(blank=True, default='Limited', max_length=120),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='promo_2_title',
            field=models.CharField(blank=True, default='', max_length=255),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='promo_2_image',
            field=models.ImageField(blank=True, null=True, upload_to='ecommerce/'),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='world_title',
            field=models.CharField(blank=True, default='Our World', max_length=255),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='world_subtitle',
            field=models.TextField(blank=True, default=''),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='world_cta_label',
            field=models.CharField(blank=True, default='Join us', max_length=120),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='world_image',
            field=models.ImageField(blank=True, null=True, upload_to='ecommerce/'),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='service_1_title',
            field=models.CharField(blank=True, default='Secure payment', max_length=120),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='service_1_text',
            field=models.CharField(blank=True, default='3D secure', max_length=255),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='service_2_title',
            field=models.CharField(blank=True, default='Free shipping', max_length=120),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='service_2_text',
            field=models.CharField(blank=True, default='Nationwide delivery', max_length=255),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='service_3_title',
            field=models.CharField(blank=True, default='Return', max_length=120),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='service_3_text',
            field=models.CharField(blank=True, default='14-day return policy', max_length=255),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='service_4_title',
            field=models.CharField(blank=True, default='A question?', max_length=120),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='service_4_text',
            field=models.CharField(blank=True, default='Contact us', max_length=255),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='newsletter_title',
            field=models.CharField(blank=True, default='Newsletter', max_length=120),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='newsletter_text',
            field=models.CharField(blank=True, default='Subscribe for new arrivals', max_length=255),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='copyright_text',
            field=models.CharField(blank=True, default='', max_length=255),
        ),
    ]
