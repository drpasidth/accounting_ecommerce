from decimal import Decimal

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0031_companysetting_social_security_rate'),
    ]

    operations = [
        migrations.AddField(
            model_name='companysetting',
            name='social_security_max',
            field=models.DecimalField(decimal_places=2, default=Decimal('875.00'), max_digits=10),
        ),
    ]
