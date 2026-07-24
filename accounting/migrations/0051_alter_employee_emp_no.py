from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0050_companysetting_customer_deposit_color'),
    ]

    operations = [
        migrations.AlterField(
            model_name='employee',
            name='emp_no',
            field=models.CharField(max_length=30),
        ),
    ]
