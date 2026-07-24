from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0036_fixedasset'),
    ]

    operations = [
        migrations.CreateModel(
            name='FinancialStatementMapping',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('statement', models.CharField(choices=[('income_statement', 'งบกำไร-ขาดทุน'), ('balance_sheet', 'งบดุล'), ('cash_flow', 'งบกระแสเงินสด')], max_length=30)),
                ('section', models.CharField(choices=[('revenue', 'รายได้'), ('cogs', 'ต้นทุนขาย'), ('expense', 'ค่าใช้จ่าย'), ('asset', 'สินทรัพย์'), ('liability', 'หนี้สิน'), ('equity', 'ส่วนของผู้ถือหุ้น'), ('cash', 'เงินสดและรายการเทียบเท่าเงินสด'), ('operating', 'กิจกรรมดำเนินงาน'), ('investing', 'กิจกรรมลงทุน'), ('financing', 'กิจกรรมจัดหาเงิน')], max_length=30)),
                ('account', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='financial_statement_mappings', to='accounting.account')),
                ('tenant', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='financial_statement_mappings', to='accounting.tenant')),
            ],
            options={
                'ordering': ['statement', 'section', 'account__code'],
                'unique_together': {('tenant', 'statement', 'section', 'account')},
            },
        ),
    ]
