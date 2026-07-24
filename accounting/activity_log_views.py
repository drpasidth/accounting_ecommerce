"""Tenant activity log book (read-only list for tenant admins)."""

from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render

from .activity_log import ACTION_LABELS, CATEGORY_LABELS
from .models import TenantActivityLog
from .permission_middleware import tenant_admin_required


@tenant_admin_required
def activity_log_view(request):
    tenant = request.tenant
    category = (request.GET.get('category') or '').strip()
    q = (request.GET.get('q') or '').strip()

    qs = TenantActivityLog.objects.filter(tenant=tenant).select_related('user')
    if category in dict(TenantActivityLog.CATEGORY_CHOICES):
        qs = qs.filter(category=category)
    if q:
        qs = qs.filter(
            Q(summary__icontains=q)
            | Q(object_label__icontains=q)
            | Q(username__icontains=q)
            | Q(detail__icontains=q)
        )

    page = Paginator(qs, 50).get_page(request.GET.get('page') or 1)
    rows = []
    for log in page.object_list:
        rows.append({
            'log': log,
            'category_label': CATEGORY_LABELS.get(log.category, log.category),
            'action_label': ACTION_LABELS.get(log.action, log.action),
        })

    return render(request, 'accounting/activity_log.html', {
        'section': 'activity_log',
        'page': page,
        'rows': rows,
        'category': category,
        'q': q,
        'category_choices': TenantActivityLog.CATEGORY_CHOICES,
    })
