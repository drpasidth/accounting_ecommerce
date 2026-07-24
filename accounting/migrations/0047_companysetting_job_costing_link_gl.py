from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0046_job_order_employees'),
    ]

    operations = [
        migrations.AddField(
            model_name='companysetting',
            name='job_costing_link_gl',
            field=models.BooleanField(
                default=False,
                help_text='ถ้าเปิด ระบบจะบันทึกรายการบัญชีเมื่อเบิกวัตถุดิบ บันทึกค่าแรง และจัดสรรค่าโสหุ้ย',
                verbose_name='Job Costing เชื่อมโยงบัญชี',
            ),
        ),
    ]
