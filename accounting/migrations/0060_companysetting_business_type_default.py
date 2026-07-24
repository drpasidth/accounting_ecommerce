from django.db import migrations, models


def fill_null_business_type(apps, schema_editor):
    CompanySetting = apps.get_model('accounting', 'CompanySetting')
    CompanySetting.objects.filter(business_type__isnull=True).update(business_type='')


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0058_onboarding_profile_fields'),
    ]

    operations = [
        migrations.RunPython(fill_null_business_type, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='companysetting',
            name='business_type',
            field=models.CharField(
                blank=True,
                choices=[
                    ('retail', 'ค้าปลีก / ค้าส่ง'),
                    ('service', 'บริการ'),
                    ('manufacturing', 'ผลิต / โรงงาน'),
                    ('construction', 'ก่อสร้าง'),
                    ('restaurant', 'ร้านอาหาร / คาเฟ่'),
                    ('ecommerce', 'อีคอมเมิร์ซ / ออนไลน์'),
                    ('professional', 'วิชาชีพ (บัญชี กฎหมาย ที่ปรึกษา)'),
                    ('tech', 'เทคโนโลยี / ซอฟต์แวร์'),
                    ('agriculture', 'เกษตร / อาหาร'),
                    ('other', 'อื่นๆ'),
                ],
                default='',
                max_length=40,
                verbose_name='ลักษณะธุรกิจ',
            ),
        ),
    ]
