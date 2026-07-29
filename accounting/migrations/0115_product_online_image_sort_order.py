from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0114_ecommerce_product_category'),
    ]

    operations = [
        migrations.AddField(
            model_name='product',
            name='online_sort_order',
            field=models.PositiveIntegerField(default=0, verbose_name='ลำดับแสดง Ecommerce'),
        ),
        migrations.AddField(
            model_name='product',
            name='image_sort_order',
            field=models.PositiveIntegerField(default=0, verbose_name='ลำดับรูปหลัก'),
        ),
    ]
