from decimal import Decimal

from django.db import migrations, models
import django.db.models.deletion


def seed_warehouses_and_balances(apps, schema_editor):
    Tenant = apps.get_model('accounting', 'Tenant')
    Product = apps.get_model('accounting', 'Product')
    Warehouse = apps.get_model('accounting', 'Warehouse')
    StockBalance = apps.get_model('accounting', 'StockBalance')
    StockMove = apps.get_model('accounting', 'StockMove')

    for tenant in Tenant.objects.all():
        warehouse, _ = Warehouse.objects.get_or_create(
            tenant=tenant,
            code='MAIN',
            defaults={
                'name': 'คลังหลัก',
                'address': '',
                'is_default': True,
                'is_active': True,
                'sort_order': 0,
            },
        )
        if not warehouse.is_default:
            warehouse.is_default = True
            warehouse.save(update_fields=['is_default'])

        for product in Product.objects.filter(tenant=tenant, product_type='product'):
            qty = product.qty or Decimal('0.00')
            StockBalance.objects.update_or_create(
                tenant=tenant,
                product=product,
                warehouse=warehouse,
                defaults={'qty': qty},
            )

        StockMove.objects.filter(tenant=tenant, warehouse__isnull=True).update(warehouse=warehouse)


def unseed_warehouses(apps, schema_editor):
    # Keep data on reverse; nothing destructive required.
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0095_purchaseitem_unit'),
    ]

    operations = [
        migrations.CreateModel(
            name='Warehouse',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('code', models.CharField(max_length=30, verbose_name='รหัสคลัง')),
                ('name', models.CharField(max_length=255, verbose_name='ชื่อคลัง / Location')),
                ('address', models.TextField(blank=True, default='', verbose_name='ที่อยู่ / รายละเอียด')),
                ('is_default', models.BooleanField(default=False, verbose_name='คลังหลัก')),
                ('is_active', models.BooleanField(default=True, verbose_name='ใช้งาน')),
                ('sort_order', models.PositiveIntegerField(default=0)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('tenant', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='warehouses', to='accounting.tenant', verbose_name='Tenant')),
            ],
            options={
                'verbose_name': 'คลังสินค้า / Location',
                'verbose_name_plural': 'คลังสินค้า / Location',
                'ordering': ['sort_order', 'code'],
                'unique_together': {('tenant', 'code')},
            },
        ),
        migrations.CreateModel(
            name='StockBalance',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('qty', models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=14)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('product', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='stock_balances', to='accounting.product')),
                ('tenant', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='stock_balances', to='accounting.tenant')),
                ('warehouse', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='stock_balances', to='accounting.warehouse')),
            ],
            options={
                'verbose_name': 'ยอดคงเหลือตามคลัง',
                'verbose_name_plural': 'ยอดคงเหลือตามคลัง',
                'ordering': ['warehouse__code', 'product__code'],
                'unique_together': {('tenant', 'product', 'warehouse')},
            },
        ),
        migrations.AddField(
            model_name='stockmove',
            name='transfer_warehouse',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='transfer_stock_moves', to='accounting.warehouse', verbose_name='คลังปลายทาง/ต้นทาง'),
        ),
        migrations.AddField(
            model_name='stockmove',
            name='warehouse',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='stock_moves', to='accounting.warehouse', verbose_name='คลังสินค้า'),
        ),
        migrations.AlterField(
            model_name='stockmove',
            name='move_type',
            field=models.CharField(choices=[('in', 'รับเข้า'), ('out', 'จ่ายออก'), ('adjust', 'ปรับปรุง'), ('transfer', 'ย้ายคลัง')], max_length=20),
        ),
        migrations.RunPython(seed_warehouses_and_balances, unseed_warehouses),
    ]
