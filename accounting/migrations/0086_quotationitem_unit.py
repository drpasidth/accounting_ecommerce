from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0085_tax_month_close_and_pnd_forms'),
    ]

    operations = [
        migrations.AddField(
            model_name='quotationitem',
            name='unit',
            field=models.CharField(blank=True, default='', max_length=50, verbose_name='หน่วย'),
        ),
    ]
