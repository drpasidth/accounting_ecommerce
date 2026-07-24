from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0015_product_add_extra_fields'),
    ]

    operations = [
        migrations.AddField(
            model_name='product',
            name='product_type',
            field=models.CharField(
                choices=[('product', 'สินค้า'), ('service', 'บริการ')],
                default='product',
                max_length=10,
            ),
        ),
    ]
