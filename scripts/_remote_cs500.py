from django.test import Client
from django.contrib.auth import get_user_model
from accounting.models import Tenant
import traceback

U = get_user_model()
u = U.objects.filter(is_superuser=True).first()
t = Tenant.objects.filter(slug='pasidthdr').first()
c = Client(HTTP_HOST='biz-flow.org')
c.force_login(u)
if t:
    session = c.session
    session['tenant_id'] = t.id
    session.save()

try:
    r = c.get('/pasidthdr/company-settings/')
    print('STATUS', r.status_code)
    if r.status_code >= 500:
        print(r.content.decode('utf-8', 'replace')[:8000])
except Exception:
    traceback.print_exc()
