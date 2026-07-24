from django.db import migrations, models


DEFAULT_NOTICE = (
    'ซอฟต์แวร์นี้เขียนขึ้นหรือพัฒนาโดยห้างหุ้นส่วนจำกัด พีเอส อีโวลูชั่น '
    '(PS Evolution Limited Partnership) ซึ่งมีเลขประจำตัวซอฟต์แวร์เฮ้าส์เลขที่ ................... '
    'เป็นซอฟต์แวร์เลขที่ ก-0001 และเป็นซอฟต์แวร์ตามมาตรฐานซอฟต์แวร์เพื่อภาษีสรรพากรของกรมสรรพากร ชนิด ก.'
)


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0082_rd_tax_compliance_fields'),
    ]

    operations = [
        migrations.AddField(
            model_name='appsetting',
            name='rd_software_notice',
            field=models.TextField(
                blank=True,
                default=DEFAULT_NOTICE,
                help_text='แสดงที่ท้ายหน้า Home — ว่าง = ไม่แสดง',
                verbose_name='ข้อความรับรองซอฟต์แวร์ (กรมสรรพากร)',
            ),
        ),
    ]
