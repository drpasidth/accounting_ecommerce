import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0087_quotation_payment_terms'),
    ]

    operations = [
        migrations.AddField(
            model_name='quotation',
            name='salesperson',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='quotations',
                to='accounting.employee',
                verbose_name='พนักงานขาย',
            ),
        ),
        migrations.AddField(
            model_name='quotationitem',
            name='line_no',
            field=models.CharField(blank=True, default='', max_length=30, verbose_name='หมายเลขหัวข้อ'),
        ),
    ]
