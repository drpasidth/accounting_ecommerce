from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0115_product_online_image_sort_order'),
    ]

    operations = [
        migrations.AddField(
            model_name='product',
            name='online_link_url',
            field=models.CharField(
                blank=True,
                default='',
                help_text='เช่น ลิงก์ไปหน้า Software',
                max_length=500,
                verbose_name='ลิงก์ Ecommerce',
            ),
        ),
        migrations.AddField(
            model_name='product',
            name='online_link_label',
            field=models.CharField(
                blank=True,
                default='',
                max_length=120,
                verbose_name='ข้อความลิงก์',
            ),
        ),
    ]
