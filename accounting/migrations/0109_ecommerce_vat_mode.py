from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0108_ecommerce_banner_text_align'),
    ]

    operations = [
        migrations.AddField(
            model_name='ecommercesetting',
            name='ecommerce_vat_mode',
            field=models.CharField(
                blank=True,
                choices=[
                    ('inclusive', 'VAT Inclusive (รวม VAT ในราคา)'),
                    ('exclusive', 'VAT Exclusive (บวก VAT เพิ่ม)'),
                ],
                default='inclusive',
                max_length=10,
            ),
        ),
    ]
