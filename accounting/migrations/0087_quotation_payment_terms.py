from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0086_quotationitem_unit'),
    ]

    operations = [
        migrations.AddField(
            model_name='quotation',
            name='payment_terms',
            field=models.CharField(blank=True, default='', max_length=500, verbose_name='เงื่อนไขชำระเงิน'),
        ),
    ]
