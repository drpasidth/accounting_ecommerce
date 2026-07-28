from decimal import Decimal

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0109_ecommerce_vat_mode'),
    ]

    operations = [
        migrations.AddField(
            model_name='ecommercesetting',
            name='ecommerce_vat_rate_percent',
            field=models.DecimalField(decimal_places=2, default=Decimal('7.00'), max_digits=5),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='promptpay_mobile',
            field=models.CharField(blank=True, default='', max_length=20),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='promptpay_qr_image',
            field=models.ImageField(blank=True, null=True, upload_to='ecommerce/'),
        ),
    ]
