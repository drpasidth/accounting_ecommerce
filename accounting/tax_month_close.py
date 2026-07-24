"""Monthly tax period close: summarize VAT/WHT into GL and filing pack."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from .models import Account, TaxMonthClose
from .services import post_journal


def _ensure_account(tenant, *, preferred_codes, keywords, account_type, normal, default_name, parent_hint=''):
    accounts = Account.objects.filter(tenant=tenant, is_active=True, type=account_type)
    for code in preferred_codes:
        hit = accounts.filter(code=code).first()
        if hit:
            return hit.code
    for kw in keywords:
        hit = accounts.filter(name__icontains=kw).order_by('code').first()
        if hit:
            return hit.code
    base = preferred_codes[0] if preferred_codes else '2299'
    code = base
    if Account.objects.filter(tenant=tenant, code=code).exists():
        for i in range(1, 50):
            candidate = f'{base[:-1]}{i}' if len(base) >= 2 else f'{base}{i}'
            if not Account.objects.filter(tenant=tenant, code=candidate).exists():
                code = candidate
                break
    parent = parent_hint or (f'{code[0]}000' if code else '')
    Account.objects.create(
        tenant=tenant,
        code=code,
        name=default_name,
        type=account_type,
        normal=normal,
        parent=parent,
        is_active=True,
    )
    return code


def resolve_vat_output_account(tenant):
    return _ensure_account(
        tenant,
        preferred_codes=['2201', '2200'],
        keywords=['ภาษีมูลค่าเพิ่มขาย', 'ภาษีขาย', 'vat output', 'output vat'],
        account_type='liability',
        normal='credit',
        default_name='ภาษีมูลค่าเพิ่มขายรอนำส่ง',
        parent_hint='2200',
    )


def resolve_vat_input_account(tenant):
    return _ensure_account(
        tenant,
        preferred_codes=['1401', '1600'],
        keywords=['ภาษีมูลค่าเพิ่มซื้อ', 'ภาษีซื้อ', 'vat input', 'input vat'],
        account_type='asset',
        normal='debit',
        default_name='ภาษีมูลค่าเพิ่มซื้อรอเครดิต',
        parent_hint='1400',
    )


def resolve_vat_payable_account(tenant):
    return _ensure_account(
        tenant,
        preferred_codes=['2210', '2203', '2290'],
        keywords=['ภาษีมูลค่าเพิ่มค้าง', 'ภาษีมูลค่าเพิ่มรอนำส่ง', 'vat payable'],
        account_type='liability',
        normal='credit',
        default_name='ภาษีมูลค่าเพิ่มค้างนำส่ง',
        parent_hint='2200',
    )


def resolve_vat_receivable_account(tenant):
    return _ensure_account(
        tenant,
        preferred_codes=['1403', '1410'],
        keywords=['ภาษีมูลค่าเพิ่มรอคืน', 'vat receivable', 'VAT รอคืน'],
        account_type='asset',
        normal='debit',
        default_name='ภาษีมูลค่าเพิ่มรอคืน',
        parent_hint='1400',
    )


def resolve_wht_payable_account(tenant):
    return _ensure_account(
        tenant,
        preferred_codes=['2202', '2211'],
        keywords=['ภาษีหัก ณ ที่จ่าย', 'หัก ณ ที่จ่ายค้าง', 'ภงด'],
        account_type='liability',
        normal='credit',
        default_name='ภาษีหัก ณ ที่จ่ายรอนำส่ง',
        parent_hint='2200',
    )


def resolve_cash_account(tenant):
    return _ensure_account(
        tenant,
        preferred_codes=['1110', '1100', '1120'],
        keywords=['ธนาคาร', 'เงินฝาก', 'bank', 'เงินสด'],
        account_type='asset',
        normal='debit',
        default_name='เงินฝากธนาคาร',
        parent_hint='1100',
    )


def get_or_init_month_close(tenant, year, month):
    obj, _ = TaxMonthClose.objects.get_or_create(
        tenant=tenant, year=year, month=month,
        defaults={'status': TaxMonthClose.STATUS_OPEN},
    )
    return obj


def build_vat_settlement_lines(tenant, sales_vat, purchase_vat):
    """Clear monthly VAT control accounts into payable/receivable."""
    sales_vat = Decimal(str(sales_vat or 0)).quantize(Decimal('0.01'))
    purchase_vat = Decimal(str(purchase_vat or 0)).quantize(Decimal('0.01'))
    net = (sales_vat - purchase_vat).quantize(Decimal('0.01'))
    if sales_vat == 0 and purchase_vat == 0:
        return [], net

    output_code = resolve_vat_output_account(tenant)
    input_code = resolve_vat_input_account(tenant)
    lines = []
    # Debit VAT output (clear credit balance)
    if sales_vat > 0:
        lines.append((output_code, 'สรุปภาษีขายรอนำส่งประจำเดือน', sales_vat, Decimal('0.00')))
    # Credit VAT input (clear debit balance)
    if purchase_vat > 0:
        lines.append((input_code, 'สรุปภาษีซื้อรอเครดิตประจำเดือน', Decimal('0.00'), purchase_vat))

    if net > 0:
        payable = resolve_vat_payable_account(tenant)
        lines.append((payable, 'ภาษีมูลค่าเพิ่มค้างนำส่งประจำเดือน', Decimal('0.00'), net))
    elif net < 0:
        receivable = resolve_vat_receivable_account(tenant)
        lines.append((receivable, 'ภาษีมูลค่าเพิ่มรอคืนประจำเดือน', abs(net), Decimal('0.00')))
    return lines, net


def build_wht_remit_lines(tenant, wht_total):
    wht_total = Decimal(str(wht_total or 0)).quantize(Decimal('0.01'))
    if wht_total <= 0:
        return []
    wht_code = resolve_wht_payable_account(tenant)
    cash_code = resolve_cash_account(tenant)
    return [
        (wht_code, 'นำส่งภาษีหัก ณ ที่จ่ายประจำเดือน', wht_total, Decimal('0.00')),
        (cash_code, 'นำส่งภาษีหัก ณ ที่จ่ายประจำเดือน', Decimal('0.00'), wht_total),
    ]


@transaction.atomic
def close_tax_month(
    *,
    tenant,
    year,
    month,
    user=None,
    note='',
    remit_wht=True,
    post_vat=True,
    vat_report=None,
    wht_report=None,
):
    """Close a tax month: snapshot totals, post GL, mark closed."""
    close = get_or_init_month_close(tenant, year, month)
    if close.status == TaxMonthClose.STATUS_CLOSED:
        raise ValueError(f'งวด {close.period_label} ถูกปิดแล้ว')

    sales_vat = Decimal(str((vat_report or {}).get('sales_vat_total') or 0))
    purchase_vat = Decimal(str((vat_report or {}).get('purchase_vat_total') or 0))
    net_vat = (sales_vat - purchase_vat).quantize(Decimal('0.01'))

    wht = wht_report or {}
    wht_pnd1 = Decimal(str(wht.get('pnd1_withheld_total') or 0))
    wht_pnd1k = Decimal(str(wht.get('pnd1k_withheld_total') or 0))
    wht_pnd2 = Decimal(str(wht.get('pnd2_withheld_total') or 0))
    wht_pnd3 = Decimal(str(wht.get('pnd3_withheld_total') or 0))
    wht_pnd53 = Decimal(str(wht.get('pnd53_withheld_total') or 0))
    wht_pnd54 = Decimal(str(wht.get('pnd54_withheld_total') or 0))
    # Monthly remittance excludes annual 1ก (already counted in monthly PND1)
    wht_monthly_total = (wht_pnd1 + wht_pnd2 + wht_pnd3 + wht_pnd53 + wht_pnd54).quantize(Decimal('0.01'))

    import calendar
    last_day = calendar.monthrange(year, month)[1]
    close_date = date(year, month, last_day)

    vat_journal = None
    if post_vat:
        lines, _ = build_vat_settlement_lines(tenant, sales_vat, purchase_vat)
        if lines:
            vat_journal = post_journal(
                close_date,
                f'ปิดงวดภาษีมูลค่าเพิ่ม {month:02d}/{year}',
                lines,
                'tax_month_vat',
                f'{year}-{month:02d}',
                tenant=tenant,
            )

    wht_journal = None
    if remit_wht and wht_monthly_total > 0:
        wht_lines = build_wht_remit_lines(tenant, wht_monthly_total)
        if wht_lines:
            wht_journal = post_journal(
                close_date,
                f'ปิดงวดนำส่งภาษีหัก ณ ที่จ่าย {month:02d}/{year}',
                wht_lines,
                'tax_month_wht',
                f'{year}-{month:02d}',
                tenant=tenant,
            )

    close.sales_vat = sales_vat
    close.purchase_vat = purchase_vat
    close.net_vat = net_vat
    close.wht_pnd1 = wht_pnd1
    close.wht_pnd1k = wht_pnd1k
    close.wht_pnd2 = wht_pnd2
    close.wht_pnd3 = wht_pnd3
    close.wht_pnd53 = wht_pnd53
    close.wht_pnd54 = wht_pnd54
    close.wht_total = wht_monthly_total
    close.vat_journal = vat_journal
    close.wht_journal = wht_journal
    close.note = (note or '')[:2000]
    close.status = TaxMonthClose.STATUS_CLOSED
    close.closed_at = timezone.now()
    close.closed_by = user if getattr(user, 'pk', None) else None
    close.save()
    return close
