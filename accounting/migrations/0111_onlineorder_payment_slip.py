from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0110_ecommerce_vat_and_promptpay_fields'),
    ]

    operations = [
        migrations.AddField(
            model_name='onlineorder',
            name='payment_slip',
            field=models.ImageField(blank=True, null=True, upload_to='online_orders/slips/'),
        ),
    ]
