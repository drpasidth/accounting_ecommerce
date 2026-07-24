from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import get_object_or_404, redirect, render

from .models import Package
from .permissions import FEATURES, FEATURE_GROUPS, FEATURE_KEYS, invalidate_tenant_permissions


def _is_superuser(user):
    return bool(user and user.is_authenticated and user.is_superuser)


def _parse_feature_keys(posted):
    selected = []
    for key, _label, _group in FEATURES:
        if posted.get(f'feature_{key}') == 'on':
            selected.append(key)
    if 'dashboard' not in selected:
        selected.insert(0, 'dashboard')
    return [key for key in selected if key in FEATURE_KEYS]


def _parse_highlights(raw_text):
    lines = []
    for line in (raw_text or '').splitlines():
        text = line.strip().lstrip('•-').strip()
        if text:
            lines.append(text)
    return lines[:12]


@user_passes_test(_is_superuser, login_url='/login/')
def packages_view(request):
    """Superuser page: configure package features and marketing content."""
    packages = list(Package.objects.all().order_by('sort_order', 'id'))

    if request.method == 'POST':
        action = request.POST.get('action')
        package = get_object_or_404(Package, pk=request.POST.get('package_id'))

        if action == 'save_package':
            package.name = (request.POST.get('name') or package.name).strip()
            package.tagline = (request.POST.get('tagline') or '').strip()
            package.description = (request.POST.get('description') or '').strip()
            package.price_label = (request.POST.get('price_label') or '').strip()
            package.price_note = (request.POST.get('price_note') or '').strip()
            try:
                package.trial_days = max(0, int(request.POST.get('trial_days') or 0))
            except ValueError:
                package.trial_days = 0
            try:
                package.sort_order = int(request.POST.get('sort_order') or package.sort_order)
            except ValueError:
                pass
            package.is_featured = request.POST.get('is_featured') == 'on'
            package.is_active = request.POST.get('is_active') == 'on'
            package.highlight_features = _parse_highlights(request.POST.get('highlight_features'))
            package.feature_keys = _parse_feature_keys(request.POST)
            package.save()

            for tenant in package.tenants.all():
                invalidate_tenant_permissions(tenant)

            messages.success(request, f'บันทึกแพ็กเกจ {package.name} แล้ว ({len(package.feature_keys)} ฟีเจอร์)')
            return redirect('packages')

        if action == 'reset_features':
            from .permissions import DEFAULT_PACKAGE_FEATURES
            defaults = DEFAULT_PACKAGE_FEATURES.get(package.code)
            if defaults:
                package.feature_keys = list(defaults)
                package.save(update_fields=['feature_keys', 'updated_at'])
                for tenant in package.tenants.all():
                    invalidate_tenant_permissions(tenant)
                messages.success(request, f'รีเซ็ตฟีเจอร์ {package.name} เป็นค่าเริ่มต้นแล้ว')
            return redirect('packages')

    feature_groups = []
    for group_key, group_label in FEATURE_GROUPS:
        items = [
            {'key': key, 'label': label}
            for key, label, group in FEATURES
            if group == group_key
        ]
        if items:
            feature_groups.append({'key': group_key, 'label': group_label, 'features': items})

    package_rows = []
    for pkg in packages:
        enabled = set(pkg.feature_keys or [])
        package_rows.append({
            'package': pkg,
            'enabled': enabled,
            'highlight_text': '\n'.join(pkg.highlight_features or []),
            'tenant_count': pkg.tenants.count(),
        })

    return render(request, 'accounting/packages.html', {
        'package_rows': package_rows,
        'feature_groups': feature_groups,
    })
