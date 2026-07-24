from decimal import Decimal

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0032_companysetting_social_security_max'),
    ]

    operations = [
        migrations.AddField(
            model_name='payrollpayment',
            name='social_security_deduction',
            field=models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=14, verbose_name='หักประกันสังคม'),
        ),
    ]
