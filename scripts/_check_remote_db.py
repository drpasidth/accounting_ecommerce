import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()
from django.db.migrations.recorder import MigrationRecorder
names = list(
    MigrationRecorder.Migration.objects.filter(app='accounting')
    .order_by('name')
    .values_list('name', flat=True)
)
for n in names:
    if n >= '0060':
        print(n)
