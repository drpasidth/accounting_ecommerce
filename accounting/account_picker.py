from .models import Account


def accounts_for_types(tenant, account_types):
    return Account.objects.filter(
        tenant=tenant, is_active=True, type__in=account_types,
    ).order_by('code')


def try_account_resolver(resolver, tenant, *args, **kwargs):
    if resolver is None:
        return ''
    try:
        if args or kwargs:
            return resolver(tenant, *args, **kwargs) or ''
        return resolver(tenant) or ''
    except (ValueError, TypeError):
        return ''


def pick_account_code(tenant, field_name, post_data, resolver=None, account_types=None):
    if post_data:
        manual = (post_data.get(field_name) or '').strip()
        if manual and Account.objects.filter(tenant=tenant, code=manual, is_active=True).exists():
            return manual
    suggested = try_account_resolver(resolver, tenant)
    if suggested:
        return suggested
    if account_types:
        fallback = accounts_for_types(tenant, account_types).first()
        if fallback:
            return fallback.code
    return None


def account_field(tenant, field_name, label, account_types, resolver=None, role='', required=True):
    suggested = try_account_resolver(resolver, tenant)
    accounts = list(accounts_for_types(tenant, account_types))
    if not suggested and len(accounts) == 1:
        suggested = accounts[0].code
    return {
        'field_name': field_name,
        'label': label,
        'account_types': account_types,
        'accounts': accounts,
        'suggested_code': suggested,
        'role': role,
        'required': required,
    }
