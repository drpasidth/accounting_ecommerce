import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from accounting.models import Package, Tenant, CompanySetting
from accounting.permissions import DEFAULT_PACKAGE_FEATURES, FEATURE_KEYS, sync_tenant_package_permissions

ent = Package.objects.filter(code='enterprise').first()
if ent:
    keys = list(ent.feature_keys or [])
    changed = False
    if 'virtual_journals' not in keys:
        keys.append('virtual_journals')
        ent.feature_keys = keys
        ent.save(update_fields=['feature_keys'])
        print('added virtual_journals to enterprise')
    else:
        print('enterprise already has virtual_journals')

    for tenant in Tenant.objects.filter(package=ent):
        cs, created = CompanySetting.objects.get_or_create(tenant=tenant)
        if not cs.virtual_journal_enabled:
            cs.virtual_journal_enabled = True
            cs.save(update_fields=['virtual_journal_enabled'])
            print(f'enabled VJ setting for tenant {tenant.slug}')
        else:
            print(f'tenant {tenant.slug} already has VJ on')
        try:
            sync_tenant_package_permissions(tenant)
            print(f'synced permissions for {tenant.slug}')
        except Exception as exc:
            print(f'permission sync skip {tenant.slug}: {exc}')
else:
    print('no enterprise package')
