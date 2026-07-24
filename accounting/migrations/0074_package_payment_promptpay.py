from decimal import Decimal

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


def seed_package_prices(apps, schema_editor):
    Package = apps.get_model('accounting', 'Package')
    defaults = {
        'starter': {'price_amount': Decimal('0.00'), 'subscription_days': 90},
        'business': {'price_amount': Decimal('1990.00'), 'subscription_days': 365, 'price_label': '1,990 บาท/ปี'},
        'enterprise': {'price_amount': Decimal('4990.00'), 'subscription_days': 365, 'price_label': '4,990 บาท/ปี'},
    }
    for code, data in defaults.items():
        pkg = Package.objects.filter(code=code).first()
        if not pkg:
            continue
        for key, value in data.items():
            setattr(pkg, key, value)
        pkg.save()


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('accounting', '0073_tenant_package_expiry_notices'),
    ]

    operations = [
        migrations.AddField(
            model_name='appsetting',
            name='billing_address',
            field=models.TextField(blank=True, default='', verbose_name='ที่อยู่ (ใบแจ้งชำระ)'),
        ),
        migrations.AddField(
            model_name='appsetting',
            name='billing_company_name',
            field=models.CharField(blank=True, default='', max_length=255, verbose_name='ชื่อบริษัท (ใบแจ้งชำระ)'),
        ),
        migrations.AddField(
            model_name='appsetting',
            name='billing_tax_id',
            field=models.CharField(blank=True, default='', max_length=50, verbose_name='เลขประจำตัวผู้เสียภาษีอากร'),
        ),
        migrations.AddField(
            model_name='appsetting',
            name='promptpay_account_name',
            field=models.CharField(blank=True, default='', max_length=255, verbose_name='ชื่อบัญชี PromptPay'),
        ),
        migrations.AddField(
            model_name='appsetting',
            name='promptpay_id',
            field=models.CharField(
                blank=True,
                default='',
                help_text='เบอร์โทร (0xxxxxxxxx) หรือเลขประจำตัวผู้เสียภาษี 13 หลัก',
                max_length=32,
                verbose_name='PromptPay ID',
            ),
        ),
        migrations.AddField(
            model_name='package',
            name='price_amount',
            field=models.DecimalField(
                decimal_places=2,
                default=Decimal('0.00'),
                help_text='ยอดเงินสำหรับ PromptPay QR เมื่ออัปเกรด/ต่ออายุ',
                max_digits=12,
                verbose_name='ราคาชำระ (บาท)',
            ),
        ),
        migrations.AddField(
            model_name='package',
            name='subscription_days',
            field=models.PositiveIntegerField(
                default=365,
                help_text='เมื่ออนุมัติการชำระ ระบบต่ออายุตามจำนวนวันนี้ (Starter ใช้ค่าทดลองใช้ถ้าไม่ระบุ)',
                verbose_name='อายุสมาชิกหลังชำระ (วัน)',
            ),
        ),
        migrations.CreateModel(
            name='PackagePayment',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('amount', models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=12)),
                ('status', models.CharField(
                    choices=[
                        ('pending_payment', 'รอชำระเงิน'),
                        ('pending_approval', 'รออนุมัติ'),
                        ('approved', 'อนุมัติแล้ว'),
                        ('rejected', 'ปฏิเสธ'),
                    ],
                    default='pending_payment',
                    max_length=20,
                )),
                ('slip', models.ImageField(blank=True, null=True, upload_to='package_slips/', verbose_name='สลิปโอนเงิน')),
                ('note', models.CharField(blank=True, default='', max_length=500)),
                ('admin_note', models.CharField(blank=True, default='', max_length=500)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('submitted_at', models.DateTimeField(blank=True, null=True)),
                ('reviewed_at', models.DateTimeField(blank=True, null=True)),
                ('package', models.ForeignKey(
                    on_delete=django.db.models.deletion.PROTECT,
                    related_name='payments',
                    to='accounting.package',
                )),
                ('reviewed_by', models.ForeignKey(
                    blank=True,
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='reviewed_package_payments',
                    to=settings.AUTH_USER_MODEL,
                )),
                ('tenant', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='package_payments',
                    to='accounting.tenant',
                )),
                ('user', models.ForeignKey(
                    blank=True,
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='package_payments',
                    to=settings.AUTH_USER_MODEL,
                )),
            ],
            options={
                'verbose_name': 'การชำระแพ็กเกจ',
                'verbose_name_plural': 'การชำระแพ็กเกจ',
                'ordering': ['-created_at'],
            },
        ),
        migrations.RunPython(seed_package_prices, migrations.RunPython.noop),
    ]
