"""Read-only Tax Audit Trail UI (RD compliance)."""

import json

from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render

from .audit_trail import ACTION_LABELS, RD_AUDIT_POLICY_TEXT, SCOPE_LABELS
from .models import TaxAuditTrail
from .permissions import user_has_feature_permission


def _can_view_audit_trail(request):
    if getattr(request.user, 'is_superuser', False):
        return True
    from .services import is_tenant_admin_user
    tenant = getattr(request, 'tenant', None)
    if tenant and is_tenant_admin_user(request.user, tenant):
        return True
    if tenant and user_has_feature_permission(request.user, tenant, 'audit_trail', 'view'):
        return True
    if tenant and user_has_feature_permission(request.user, tenant, 'tax_reports', 'view'):
        return True
    return False


def audit_trail_view(request):
    if not hasattr(request, 'tenant') or not request.tenant:
        from django.http import HttpResponse
        return HttpResponse('Tenant not found', status=404)
    if not _can_view_audit_trail(request):
        from django.http import HttpResponseForbidden
        return HttpResponseForbidden('ไม่มีสิทธิ์ดู Audit Trail')

    tenant = request.tenant
    action = (request.GET.get('action') or '').strip()
    scope = (request.GET.get('scope') or '').strip()
    q = (request.GET.get('q') or '').strip()

    qs = TaxAuditTrail.objects.filter(tenant=tenant).select_related('user')
    if action in dict(TaxAuditTrail.ACTION_CHOICES):
        qs = qs.filter(action=action)
    if scope in SCOPE_LABELS:
        qs = qs.filter(scopes__icontains=scope)
    if q:
        qs = qs.filter(
            Q(summary__icontains=q)
            | Q(object_label__icontains=q)
            | Q(object_id__icontains=q)
            | Q(username__icontains=q)
            | Q(reason__icontains=q)
            | Q(object_type__icontains=q)
        )

    page = Paginator(qs, 40).get_page(request.GET.get('page') or 1)
    rows = []
    for entry in page.object_list:
        scope_keys = [s for s in (entry.scopes or '').split(',') if s]
        rows.append({
            'entry': entry,
            'action_label': ACTION_LABELS.get(entry.action, entry.action),
            'scope_labels': [SCOPE_LABELS.get(s, s) for s in scope_keys],
            'before_json': json.dumps(entry.before_data, ensure_ascii=False, indent=2) if entry.before_data else '',
            'after_json': json.dumps(entry.after_data, ensure_ascii=False, indent=2) if entry.after_data else '',
        })

    return render(request, 'accounting/audit_trail.html', {
        'section': 'audit_trail',
        'page': page,
        'rows': rows,
        'action': action,
        'scope': scope,
        'q': q,
        'action_choices': TaxAuditTrail.ACTION_CHOICES,
        'scope_choices': list(SCOPE_LABELS.items()),
        'rd_policy_text': RD_AUDIT_POLICY_TEXT,
    })
