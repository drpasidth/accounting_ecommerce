import django.db.models.deletion
from decimal import Decimal
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0028_employee_commute'),
    ]

    operations = [
        migrations.AddField(
            model_name='employee',
            name='annual_allowance',
            field=models.DecimalField(
                decimal_places=2,
                default=Decimal('60000.00'),
                help_text='รวมค่าลดหย่อนส่วนตัว คู่สมรส บุตร ประกันชีวิต ฯลฯ',
                max_digits=12,
                verbose_name='ค่าลดหย่อนส่วนตัว (บาท/ปี)',
            ),
        ),
        migrations.AddField(
            model_name='payrollpayment',
            name='withholding_tax',
            field=models.DecimalField(
                decimal_places=2,
                default=Decimal('0.00'),
                max_digits=14,
                verbose_name='ภาษีหัก ณ ที่จ่าย',
            ),
        ),
    ]
