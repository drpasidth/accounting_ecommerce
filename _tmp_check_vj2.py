import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from pathlib import Path
from accounting.permissions import FEATURE_KEYS, FEATURES, NAV_FEATURE_MAP
from accounting.models import Package, Tenant, CompanySetting

print('FEATURES has vj:', any(k == 'virtual_journals' for k, *_ in FEATURES))
print('FEATURE_KEYS has vj:', 'virtual_journals' in FEATURE_KEYS)
print('NAV_FEATURE_MAP vj:', NAV_FEATURE_MAP.get('virtual_journals'))

base = Path('/var/www/accounting_ecommerce/templates/accounting/base.html').read_text(encoding='utf-8', errors='replace')
print('base.html has virtual_journals:', 'virtual_journals' in base)
print('base.html has show_virtual_journals_nav:', 'show_virtual_journals_nav' in base)

ctx = Path('/var/www/accounting_ecommerce/accounting/context_processors.py').read_text(encoding='utf-8', errors='replace')
print('context has show_virtual_journals_nav:', 'show_virtual_journals_nav' in ctx)

ent = Package.objects.filter(code='enterprise').first()
tenants = list(Tenant.objects.filter(package=ent).order_by('slug')[:20]) if ent else []
print('enterprise tenants:', len(Tenant.objects.filter(package=ent)) if ent else 0)
for t in tenants:
    cs = CompanySetting.objects.filter(tenant=t).first()
    enabled = bool(cs and getattr(cs, 'virtual_journal_enabled', False))
    print(f'  {t.slug}\tvj_setting={enabled}\tfeatures_vj={("virtual_journals" in (t.enabled_feature_keys() if hasattr(t,"enabled_feature_keys") else set()))}')
