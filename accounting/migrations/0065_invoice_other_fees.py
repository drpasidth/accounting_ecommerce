from decimal import Decimal

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0064_invoice_withholding_tax'),
    ]

    operations = [
        migrations.AddField(
            model_name='invoice',
            name='other_fees',
            field=models.DecimalField(
                decimal_places=2,
                default=Decimal('0.00'),
                max_digits=14,
                verbose_name='ค่าดำเนินการ/ค่าธรรมเนียม',
            ),
        ),
    ]
