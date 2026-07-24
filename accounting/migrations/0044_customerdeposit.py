import django.db.models.deletion
from decimal import Decimal
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0043_companysetting_ai_advisor_icon'),
    ]

    operations = [
        migrations.CreateModel(
            name='CustomerDeposit',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('dep_no', models.CharField(max_length=30)),
                ('ddate', models.DateField()),
                ('amount', models.DecimalField(decimal_places=2, max_digits=14)),
                ('applied_amount', models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=14)),
                ('refunded_amount', models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=14)),
                ('method', models.CharField(choices=[('โอนเงิน', 'โอนเงิน'), ('เงินสด', 'เงินสด'), ('เช็ค', 'เช็ค'), ('บัตรเครดิต', 'บัตรเครดิต')], max_length=50)),
                ('status', models.CharField(choices=[('open', 'คงเหลือ'), ('partial', 'ใช้บางส่วน'), ('applied', 'ใช้ครบแล้ว'), ('refunded', 'คืนเงินแล้ว')], default='open', max_length=20)),
                ('note', models.TextField(blank=True)),
                ('customer', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='deposits', to='accounting.customer')),
                ('journal', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='customer_deposits', to='accounting.journal')),
                ('refund_journal', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='customer_deposit_refunds', to='accounting.journal')),
                ('tenant', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='customer_deposits', to='accounting.tenant', verbose_name='Tenant')),
            ],
            options={
                'ordering': ['-id'],
                'unique_together': {('tenant', 'dep_no')},
            },
        ),
        migrations.CreateModel(
            name='CustomerDepositApplication',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('adate', models.DateField()),
                ('amount', models.DecimalField(decimal_places=2, max_digits=14)),
                ('deposit', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='applications', to='accounting.customerdeposit')),
                ('invoice', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='deposit_applications', to='accounting.invoice')),
                ('journal', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='accounting.journal')),
            ],
            options={
                'ordering': ['-id'],
            },
        ),
    ]
