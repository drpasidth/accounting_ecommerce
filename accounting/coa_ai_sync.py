"""Track chart-of-accounts fingerprint vs last successful n8n/Qdrant ingest."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from django.utils.text import get_valid_filename


def chart_file_qdrant_key(filename: str) -> str:
    name = (filename or '').strip()
    if not name:
        return ''
    return Path(name).stem


def _chart_of_accounts_storage_dir(*, create=False):
    from django.conf import settings

    chart_dir = Path(settings.MEDIA_ROOT) / 'chart_of_accounts'
    if create:
        chart_dir.mkdir(parents=True, exist_ok=True)
    return chart_dir


def selected_chart_of_accounts_name(tenant) -> str:
    if not tenant:
        return ''
    tenant_key = get_valid_filename(getattr(tenant, 'slug', '') or str(tenant.pk))
    selection_path = _chart_of_accounts_storage_dir() / 'selections' / f'{tenant_key}.txt'
    if not selection_path.exists():
        return ''
    filename = selection_path.read_text(encoding='utf-8').strip()
    if not filename:
        return ''
    chart_path = _chart_of_accounts_storage_dir() / Path(filename).name
    if not chart_path.exists() or not chart_path.is_file():
        return ''
    return Path(filename).name


def coa_fingerprint(tenant) -> str:
    from .models import Account

    if not tenant:
        return ''
    rows = list(
        Account.objects.filter(tenant=tenant, is_active=True)
        .order_by('code')
        .values_list('code', 'name', 'type', 'normal', 'parent')
    )
    selected = selected_chart_of_accounts_name(tenant) or ''
    lines = [f'selected={selected}']
    for code, name, account_type, normal, parent in rows:
        lines.append(f'{code}|{name}|{account_type}|{normal}|{parent or ""}')
    return hashlib.sha256('\n'.join(lines).encode('utf-8')).hexdigest()


def coa_ai_sync_state_path(tenant, *, create=False) -> Path:
    sync_dir = _chart_of_accounts_storage_dir(create=create) / 'ai_sync'
    if create:
        sync_dir.mkdir(parents=True, exist_ok=True)
    tenant_key = get_valid_filename(getattr(tenant, 'slug', '') or str(tenant.pk))
    return sync_dir / f'{tenant_key}.json'


def mark_coa_synced_to_ai(tenant, *, chart_file=''):
    from django.utils import timezone

    from .models import Account

    if not tenant:
        return
    path = coa_ai_sync_state_path(tenant, create=True)
    key = chart_file or chart_file_qdrant_key(selected_chart_of_accounts_name(tenant)) or f'tenant_{tenant.slug}_active'
    payload = {
        'fingerprint': coa_fingerprint(tenant),
        'chart_file': key,
        'account_count': Account.objects.filter(tenant=tenant, is_active=True).count(),
        'synced_at': timezone.now().isoformat(),
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')


def coa_ai_sync_status(tenant) -> dict:
    from .models import Account

    status = {
        'needs_resync': False,
        'never_synced': False,
        'synced_at': '',
        'synced_chart_file': '',
        'synced_account_count': 0,
    }
    if not tenant:
        return status
    if not Account.objects.filter(tenant=tenant, is_active=True).exists():
        return status

    path = coa_ai_sync_state_path(tenant)
    current_fp = coa_fingerprint(tenant)
    if not path.exists():
        status['needs_resync'] = True
        status['never_synced'] = True
        return status
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except Exception:
        status['needs_resync'] = True
        status['never_synced'] = True
        return status

    status['synced_at'] = data.get('synced_at') or ''
    status['synced_chart_file'] = data.get('chart_file') or ''
    status['synced_account_count'] = int(data.get('account_count') or 0)
    if data.get('fingerprint') != current_fp:
        status['needs_resync'] = True
    return status
