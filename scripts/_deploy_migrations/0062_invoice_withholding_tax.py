from decimal import Decimal

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0061_merge_20260715_1132'),
    ]

    operations = [
        migrations.AddField(
            model_name='invoice',
            name='withholding_tax',
            field=models.DecimalField(
                decimal_places=2,
                default=Decimal('0.00'),
                max_digits=14,
                verbose_name='ภาษีหัก ณ ที่จ่าย',
            ),
        ),
    ]
