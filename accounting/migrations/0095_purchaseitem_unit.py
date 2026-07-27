from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0094_purchase_attachment'),
    ]

    operations = [
        migrations.AddField(
            model_name='purchaseitem',
            name='unit',
            field=models.CharField(blank=True, default='', max_length=50, verbose_name='หน่วย'),
        ),
    ]
