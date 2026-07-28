from django.db import migrations


def add_ecommerce_feature_to_packages(apps, schema_editor):
    Package = apps.get_model('accounting', 'Package')
    target_codes = {'business', 'enterprise'}
    for package in Package.objects.filter(code__in=target_codes):
        feature_keys = list(package.feature_keys or [])
        if 'ecommerce' not in feature_keys:
            feature_keys.append('ecommerce')
            package.feature_keys = feature_keys
            package.save(update_fields=['feature_keys'])


def remove_ecommerce_feature_from_packages(apps, schema_editor):
    Package = apps.get_model('accounting', 'Package')
    target_codes = {'business', 'enterprise'}
    for package in Package.objects.filter(code__in=target_codes):
        feature_keys = [key for key in (package.feature_keys or []) if key != 'ecommerce']
        package.feature_keys = feature_keys
        package.save(update_fields=['feature_keys'])


class Migration(migrations.Migration):
    dependencies = [
        ('accounting', '0103_alter_invoiceitem_options_and_more'),
    ]

    operations = [
        migrations.RunPython(
            add_ecommerce_feature_to_packages,
            remove_ecommerce_feature_from_packages,
        ),
    ]
