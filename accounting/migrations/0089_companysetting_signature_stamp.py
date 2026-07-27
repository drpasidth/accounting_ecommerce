from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0088_quotation_salesperson_line_no'),
    ]

    operations = [
        migrations.AddField(
            model_name='companysetting',
            name='signature_image',
            field=models.ImageField(
                blank=True,
                help_text='แสดงในช่องลงนามฝั่งบริษัทบนเอกสารพิมพ์',
                null=True,
                upload_to='company_signatures/',
                verbose_name='ลายเซ็นอิเล็กทรอนิกส์',
            ),
        ),
        migrations.AddField(
            model_name='companysetting',
            name='stamp_image',
            field=models.ImageField(
                blank=True,
                help_text='แสดงทับบริเวณลงนามฝั่งบริษัทบนเอกสารพิมพ์',
                null=True,
                upload_to='company_stamps/',
                verbose_name='ตรายางบริษัท',
            ),
        ),
    ]
