from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0081_aichatsetting_ingest_webhook_url'),
    ]

    operations = [
        migrations.AddField(
            model_name='companysetting',
            name='branch_code',
            field=models.CharField(
                blank=True,
                default='00000',
                help_text='ตามกรมสรรพากร: สำนักงานใหญ่ = 00000, สาขา = รหัส 5 หลัก',
                max_length=5,
                verbose_name='รหัสสาขา (VAT)',
            ),
        ),
        migrations.AddField(
            model_name='companysetting',
            name='is_vat_registered',
            field=models.BooleanField(
                default=True,
                help_text='เปิดเมื่อกิจการจดทะเบียน VAT — ใช้แสดงบนใบกำกับภาษีและรายงานภาษี',
                verbose_name='จดทะเบียนภาษีมูลค่าเพิ่ม',
            ),
        ),
        migrations.AddField(
            model_name='customer',
            name='branch_code',
            field=models.CharField(
                blank=True,
                default='00000',
                help_text='สำนักงานใหญ่ = 00000',
                max_length=5,
                verbose_name='รหัสสาขา',
            ),
        ),
        migrations.AddField(
            model_name='supplier',
            name='branch_code',
            field=models.CharField(
                blank=True,
                default='00000',
                help_text='สำนักงานใหญ่ = 00000',
                max_length=5,
                verbose_name='รหัสสาขา',
            ),
        ),
        migrations.AddField(
            model_name='purchase',
            name='supplier_tax_invoice_no',
            field=models.CharField(
                blank=True,
                default='',
                help_text='เลขที่ใบกำกับภาษีจากผู้ขาย (ใช้ในรายงานภาษีซื้อ / ภ.พ.30)',
                max_length=50,
                verbose_name='เลขที่ใบกำกับภาษีซื้อ',
            ),
        ),
        migrations.AddField(
            model_name='purchase',
            name='supplier_tax_invoice_date',
            field=models.DateField(blank=True, null=True, verbose_name='วันที่ใบกำกับภาษีซื้อ'),
        ),
        migrations.AddField(
            model_name='withholdingtaxcertificate',
            name='payer_branch_code',
            field=models.CharField(blank=True, default='00000', max_length=6, verbose_name='รหัสสาขาผู้จ่าย'),
        ),
        migrations.AddField(
            model_name='withholdingtaxcertificate',
            name='payee_branch_code',
            field=models.CharField(blank=True, default='00000', max_length=6, verbose_name='รหัสสาขาผู้ถูกหัก'),
        ),
        migrations.AlterField(
            model_name='companysetting',
            name='tax_id',
            field=models.CharField(blank=True, max_length=50, verbose_name='เลขประจำตัวผู้เสียภาษี'),
        ),
        migrations.AlterField(
            model_name='customer',
            name='tax_id',
            field=models.CharField(blank=True, max_length=50, verbose_name='เลขประจำตัวผู้เสียภาษี'),
        ),
        migrations.AlterField(
            model_name='supplier',
            name='tax_id',
            field=models.CharField(blank=True, max_length=50, verbose_name='เลขประจำตัวผู้เสียภาษี'),
        ),
    ]
