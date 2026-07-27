from decimal import Decimal

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0091_quotation_payment_terms_text'),
    ]

    operations = [
        migrations.AddField(
            model_name='quotation',
            name='discount_percent',
            field=models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=7, verbose_name='ส่วนลด (%)'),
        ),
        migrations.AddField(
            model_name='quotation',
            name='discount_type',
            field=models.CharField(
                choices=[('amount', 'จำนวนเงิน'), ('percent', 'เปอร์เซ็นต์')],
                default='amount',
                max_length=10,
                verbose_name='ประเภทส่วนลด',
            ),
        ),
    ]
