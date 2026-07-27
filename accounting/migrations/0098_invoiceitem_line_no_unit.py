from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0097_electricitybill_peak_demand'),
    ]

    operations = [
        migrations.AddField(
            model_name='invoiceitem',
            name='line_no',
            field=models.CharField(blank=True, default='', max_length=30, verbose_name='หมายเลขหัวข้อ'),
        ),
        migrations.AddField(
            model_name='invoiceitem',
            name='unit',
            field=models.CharField(blank=True, default='', max_length=50, verbose_name='หน่วย'),
        ),
    ]
