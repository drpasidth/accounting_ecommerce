from decimal import Decimal

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0030_payrollpayment_wht_remitted'),
    ]

    operations = [
        migrations.AddField(
            model_name='companysetting',
            name='social_security_rate',
            field=models.DecimalField(decimal_places=2, default=Decimal('5.00'), max_digits=5),
        ),
    ]
