from decimal import Decimal

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('accounting', '0084_tax_audit_trail'),
    ]

    operations = [
        migrations.AlterField(
            model_name='withholdingtaxcertificate',
            name='form_type',
            field=models.CharField(
                choices=[
                    ('pnd2', 'ภ.ง.ด.2'),
                    ('pnd3', 'ภ.ง.ด.3'),
                    ('pnd53', 'ภ.ง.ด.53'),
                    ('pnd54', 'ภ.ง.ด.54'),
                ],
                max_length=10,
            ),
        ),
        migrations.CreateModel(
            name='TaxMonthClose',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('year', models.PositiveIntegerField(db_index=True)),
                ('month', models.PositiveSmallIntegerField(db_index=True)),
                ('status', models.CharField(
                    choices=[('open', 'ยังไม่ปิดงวด'), ('closed', 'ปิดงวดแล้ว')],
                    db_index=True,
                    default='open',
                    max_length=20,
                )),
                ('sales_vat', models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=14)),
                ('purchase_vat', models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=14)),
                ('net_vat', models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=14)),
                ('wht_pnd1', models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=14)),
                ('wht_pnd1k', models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=14)),
                ('wht_pnd2', models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=14)),
                ('wht_pnd3', models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=14)),
                ('wht_pnd53', models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=14)),
                ('wht_pnd54', models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=14)),
                ('wht_total', models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=14)),
                ('note', models.TextField(blank=True, default='')),
                ('closed_at', models.DateTimeField(blank=True, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('closed_by', models.ForeignKey(
                    blank=True,
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='tax_months_closed',
                    to=settings.AUTH_USER_MODEL,
                )),
                ('tenant', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='tax_month_closes',
                    to='accounting.tenant',
                )),
                ('vat_journal', models.ForeignKey(
                    blank=True,
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='tax_month_vat_closes',
                    to='accounting.journal',
                    verbose_name='ใบสรุป VAT เข้าบัญชีแยกประเภท',
                )),
                ('wht_journal', models.ForeignKey(
                    blank=True,
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='tax_month_wht_closes',
                    to='accounting.journal',
                    verbose_name='ใบนำส่งภาษีหัก ณ ที่จ่าย',
                )),
            ],
            options={
                'verbose_name': 'ปิดงวดภาษีรายเดือน',
                'verbose_name_plural': 'ปิดงวดภาษีรายเดือน',
                'ordering': ['-year', '-month', '-id'],
                'unique_together': {('tenant', 'year', 'month')},
            },
        ),
    ]
