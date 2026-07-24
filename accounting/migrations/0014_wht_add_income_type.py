from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0013_wht_add_purchase_fk'),
    ]

    operations = [
        migrations.AddField(
            model_name='withholdingtaxcertificate',
            name='income_type',
            field=models.CharField(
                blank=True,
                choices=[
                    ('40_1',   '(1) เงินเดือน ค่าจ้าง ตามมาตรา 40(1)'),
                    ('40_2',   '(2) ค่าจ้างทำของ ค่าบริการ ตามมาตรา 40(2)'),
                    ('40_3',   '(3) ค่าแห่งลิขสิทธิ์ ตามมาตรา 40(3)'),
                    ('40_4a',  '(4) ดอกเบี้ย ตามมาตรา 40(4)ก'),
                    ('40_4b',  '(5) เงินปันผล ตามมาตรา 40(4)ข'),
                    ('40_5',   '(6) ค่าเช่า ตามมาตรา 40(5)'),
                    ('40_6',   '(7) วิชาชีพอิสระ ตามมาตรา 40(6)'),
                    ('40_7_8', '(8) ค่ารับเหมา ตามมาตรา 40(7)(8)'),
                    ('other',  '(9) อื่น ๆ'),
                ],
                default='40_2',
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name='withholdingtaxcertificate',
            name='income_description',
            field=models.CharField(blank=True, max_length=255),
        ),
    ]
