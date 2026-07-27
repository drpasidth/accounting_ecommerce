from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0089_companysetting_signature_stamp'),
    ]

    operations = [
        migrations.AddField(
            model_name='companysetting',
            name='show_signature_on_docs',
            field=models.BooleanField(
                default=True,
                help_text='เปิด/ปิดการแสดงลายเซ็นอิเล็กทรอนิกส์บนเอกสารพิมพ์ได้แยกจากตรายาง',
                verbose_name='แสดงลายเซ็นบนเอกสาร',
            ),
        ),
        migrations.AddField(
            model_name='companysetting',
            name='show_stamp_on_docs',
            field=models.BooleanField(
                default=True,
                help_text='เปิด/ปิดการแสดงตรายางบนเอกสารพิมพ์ได้แยกจากลายเซ็น',
                verbose_name='แสดงตรายางบนเอกสาร',
            ),
        ),
        migrations.AlterField(
            model_name='companysetting',
            name='stamp_image',
            field=models.ImageField(
                blank=True,
                help_text='แสดงข้างลายเซ็นฝั่งบริษัทบนเอกสารพิมพ์',
                null=True,
                upload_to='company_stamps/',
                verbose_name='ตรายางบริษัท',
            ),
        ),
    ]
