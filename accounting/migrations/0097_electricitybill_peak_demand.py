from decimal import Decimal

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0096_warehouse_stock_balance'),
    ]

    operations = [
        migrations.AddField(
            model_name='electricitybill',
            name='peak_demand',
            field=models.DecimalField(
                decimal_places=2, default=Decimal('0.00'), max_digits=10,
                verbose_name='Peak Demand (kW)',
            ),
        ),
        migrations.AddField(
            model_name='electricitybill',
            name='peak_demand_charge',
            field=models.DecimalField(
                decimal_places=2, default=Decimal('0.00'), max_digits=14,
                verbose_name='ค่า Peak Demand',
            ),
        ),
    ]
