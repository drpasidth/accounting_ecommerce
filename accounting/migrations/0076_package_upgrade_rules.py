# Tenant package upgrade rules + starter-once flag

from django.db import migrations, models


def mark_existing_starter_users(apps, schema_editor):
    Tenant = apps.get_model('accounting', 'Tenant')
    Package = apps.get_model('accounting', 'Package')
    starter_ids = list(Package.objects.filter(code='starter').values_list('id', flat=True))
    if starter_ids:
        Tenant.objects.filter(package_id__in=starter_ids).update(has_used_starter=True)
    # Anyone who ever paid for a package has left starter (or never had it) —
    # if they currently have a paid package, treat starter as already consumed.
    Tenant.objects.exclude(package_id__in=starter_ids).exclude(package_id=None).update(has_used_starter=True)


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0075_tenant_activity_log'),
    ]

    operations = [
        migrations.AddField(
            model_name='tenant',
            name='has_used_starter',
            field=models.BooleanField(
                default=False,
                help_text='Tenant ใช้แพ็กเกจ Starter ได้เพียงครั้งเดียว',
                verbose_name='เคยใช้ Starter แล้ว',
            ),
        ),
        migrations.AddField(
            model_name='packagepayment',
            name='billing_kind',
            field=models.CharField(
                choices=[('full', 'ราคาเต็ม (ต่ออายุ/เปลี่ยนรอบ)'), ('upgrade_diff', 'ส่วนต่างอัปเกรด')],
                default='full',
                max_length=20,
                verbose_name='ประเภทการคิดเงิน',
            ),
        ),
        migrations.AddField(
            model_name='packagepayment',
            name='credit_amount',
            field=models.DecimalField(decimal_places=2, default=0, max_digits=12, verbose_name='ส่วนลด/เครดิต'),
        ),
        migrations.AddField(
            model_name='packagepayment',
            name='list_price',
            field=models.DecimalField(decimal_places=2, default=0, max_digits=12, verbose_name='ราคาเต็ม'),
        ),
        migrations.RunPython(mark_existing_starter_users, migrations.RunPython.noop),
    ]
