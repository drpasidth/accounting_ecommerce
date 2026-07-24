from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0049_vendordeposit'),
    ]

    operations = [
        migrations.AddField(
            model_name='companysetting',
            name='customer_deposit_color',
            field=models.CharField(default='#F59E0B', max_length=7),
        ),
    ]
