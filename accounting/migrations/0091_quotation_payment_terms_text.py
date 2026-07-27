from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0090_companysetting_sign_stamp_options'),
    ]

    operations = [
        migrations.AlterField(
            model_name='quotation',
            name='payment_terms',
            field=models.TextField(blank=True, default='', verbose_name='เงื่อนไขชำระเงิน'),
        ),
    ]
