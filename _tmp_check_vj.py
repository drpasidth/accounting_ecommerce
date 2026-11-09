import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from accounting.models import Package
from accounting.permissions import FEATURE_KEYS, DEFAULT_PACKAGE_FEATURES

for p in Package.objects.all().order_by('id'):
    keys = list(p.feature_keys or [])
    print(f'{p.code}\t{p.name}\tn={len(keys)}\tvj={("virtual_journals" in keys)}')

ent = Package.objects.filter(code='enterprise').first()
if ent:
    print('--- enterprise keys ---')
    for k in sorted(ent.feature_keys or []):
        print(k)
    missing = sorted(set(FEATURE_KEYS) - set(ent.feature_keys or []))
    print('--- missing vs FEATURE_KEYS ---')
    print(missing or 'none')
    print('DEFAULT enterprise includes vj:', 'virtual_journals' in DEFAULT_PACKAGE_FEATURES.get('enterprise', []))
