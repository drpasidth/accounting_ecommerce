from django.db import migrations, models
import django.db.models.deletion


def seed_default_categories(apps, schema_editor):
    EcommerceProductCategory = apps.get_model('accounting', 'EcommerceProductCategory')
    EcommerceSetting = apps.get_model('accounting', 'EcommerceSetting')
    Tenant = apps.get_model('accounting', 'Tenant')

    settings_by_tenant = {
        row.tenant_id: row
        for row in EcommerceSetting.objects.all()
    }
    for tenant in Tenant.objects.all():
        if EcommerceProductCategory.objects.filter(tenant_id=tenant.id).exists():
            continue
        setting = settings_by_tenant.get(tenant.id)
        name = (getattr(setting, 'featured_title', None) or '').strip() or 'Featured'
        eyebrow = (getattr(setting, 'featured_eyebrow', None) or '').strip() or 'Les Archives'
        EcommerceProductCategory.objects.create(
            tenant_id=tenant.id,
            name=name,
            eyebrow=eyebrow,
            sort_order=1,
            is_active=True,
        )


def unseed_default_categories(apps, schema_editor):
    EcommerceProductCategory = apps.get_model('accounting', 'EcommerceProductCategory')
    EcommerceProductCategory.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0113_ecommerce_item_order'),
    ]

    operations = [
        migrations.CreateModel(
            name='EcommerceProductCategory',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=120, verbose_name='ชื่อหมวด')),
                ('eyebrow', models.CharField(blank=True, default='', max_length=120, verbose_name='Eyebrow')),
                ('sort_order', models.PositiveIntegerField(default=1, verbose_name='ลำดับ')),
                ('is_active', models.BooleanField(default=True)),
                ('tenant', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='ecommerce_product_categories',
                    to='accounting.tenant',
                )),
            ],
            options={
                'verbose_name': 'หมวดสินค้า Ecommerce',
                'verbose_name_plural': 'หมวดสินค้า Ecommerce',
                'ordering': ['sort_order', 'id'],
            },
        ),
        migrations.AddField(
            model_name='product',
            name='ecommerce_category',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='products',
                to='accounting.ecommerceproductcategory',
                verbose_name='หมวด Ecommerce',
            ),
        ),
        migrations.RunPython(seed_default_categories, unseed_default_categories),
    ]
