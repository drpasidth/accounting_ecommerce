from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0117_ecommerce_bilingual_content'),
    ]

    operations = [
        migrations.AddField(
            model_name='onlineorder',
            name='customer_email',
            field=models.EmailField(blank=True, default='', max_length=255),
        ),
        migrations.AddField(
            model_name='onlineorder',
            name='customer_tax_id',
            field=models.CharField(
                blank=True,
                default='',
                max_length=20,
                verbose_name='เลขประจำตัวนิติบุคคล',
            ),
        ),
    ]
