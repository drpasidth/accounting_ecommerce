from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0027_budget'),
    ]

    operations = [
        migrations.AddField(
            model_name='employee',
            name='commute_type',
            field=models.CharField(
                blank=True,
                choices=[
                    ('car', 'รถยนต์ส่วนตัว'),
                    ('motorcycle', 'รถมอเตอร์ไซด์ส่วนตัว'),
                    ('taxi', 'รถรับจ้างสาธารณะ (แท็กซี่)'),
                    ('moto_taxi', 'วินมอเตอร์ไซด์'),
                    ('bts_mrt', 'รถไฟฟ้า (BTS/MRT)'),
                    ('bus', 'รถเมล์'),
                    ('other', 'อื่น ๆ'),
                ],
                max_length=20,
                verbose_name='วิธีเดินทาง',
            ),
        ),
        migrations.AddField(
            model_name='employee',
            name='vehicle_brand',
            field=models.CharField(blank=True, max_length=100, verbose_name='ยี่ห้อรถ'),
        ),
        migrations.AddField(
            model_name='employee',
            name='vehicle_age',
            field=models.PositiveSmallIntegerField(blank=True, null=True, verbose_name='อายุรถ (ปี)'),
        ),
        migrations.AddField(
            model_name='employee',
            name='fuel_type',
            field=models.CharField(
                blank=True,
                choices=[
                    ('benzin', 'เบนซิน'),
                    ('diesel', 'ดีเซล'),
                    ('lpg', 'LPG'),
                    ('ngv', 'NGV'),
                    ('ev', 'EV (ไฟฟ้า)'),
                ],
                max_length=10,
                verbose_name='ประเภทเชื้อเพลิง',
            ),
        ),
        migrations.AddField(
            model_name='employee',
            name='commute_distance_km',
            field=models.DecimalField(
                blank=True, decimal_places=2, max_digits=7,
                null=True, verbose_name='ระยะทางบ้าน-ที่ทำงาน (KM)',
            ),
        ),
    ]
