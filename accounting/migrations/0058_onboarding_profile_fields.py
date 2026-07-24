from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0057_userprofile_google_sub'),
    ]

    operations = [
        migrations.AddField(
            model_name='userprofile',
            name='applicant_role',
            field=models.CharField(
                blank=True,
                choices=[
                    ('owner', 'เจ้าของธุรกิจ'),
                    ('inhouse_accountant', 'นักบัญชีในบริษัท'),
                    ('employee', 'พนักงาน'),
                    ('accounting_firm', 'สำนักงานบัญชี/นักบัญชีอิสระ'),
                    ('student', 'นักเรียน/นักศึกษา'),
                ],
                default='',
                max_length=40,
                verbose_name='บทบาทในบริษัท (ผู้สมัคร)',
            ),
        ),
        migrations.AddField(
            model_name='userprofile',
            name='onboarding_completed',
            field=models.BooleanField(default=True, verbose_name='กรอกข้อมูลสมัครครบแล้ว'),
        ),
        migrations.AddField(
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
