"""Package selection / upgrade / billing rules for tenants."""

from __future__ import annotations

from decimal import Decimal

from django.utils import timezone

from .models import Package

# Billing kinds stored on PackagePayment
BILLING_FULL = 'full'
BILLING_UPGRADE_DIFF = 'upgrade_diff'

PACKAGE_RANK = {
    Package.CODE_STARTER: 0,
    Package.CODE_BUSINESS: 1,
    Package.CODE_ENTERPRISE: 2,
}


def package_rank(package) -> int:
    if package is None:
        return -1
    if package.code in PACKAGE_RANK:
        return PACKAGE_RANK[package.code]
    return int(getattr(package, 'sort_order', 0) or 0)


def package_price(package) -> Decimal:
    if package is None:
        return Decimal('0.00')
    return package.price_amount or Decimal('0.00')


def is_upgrade(current, target) -> bool:
    return package_rank(target) > package_rank(current)


def is_downgrade(current, target) -> bool:
    return package_rank(target) < package_rank(current)


def is_same_package(current, target) -> bool:
    if current is None or target is None:
        return False
    return current.id == target.id


def is_in_choice_window(tenant) -> bool:
    """
    Last day of package, grace (2 days), or already locked —
    tenant may pick any paid package including a lower tier.
    """
    if tenant is None:
        return False
    if tenant.is_in_package_grace_period() or tenant.is_package_locked():
        return True
    days_left = tenant.days_until_package_expiry()
    # Last calendar day of validity
    return days_left is not None and days_left <= 0


def can_select_package(tenant, target) -> tuple[bool, str]:
    """Return (allowed, error_message) for selecting target package."""
    if target is None:
        return False, 'ไม่พบแพ็กเกจ'
    if not target.is_active:
        return False, 'แพ็กเกจนี้ไม่ได้เปิดใช้งาน'

    current = getattr(tenant, 'package', None)

    # Starter once per tenant lifetime
    if target.is_free_tier:
        if current and current.is_free_tier:
            return False, 'แพ็กเกจ Starter / Free ไม่สามารถต่ออายุได้ กรุณาอัปเกรดเป็น Business หรือ Enterprise'
        if getattr(tenant, 'has_used_starter', False):
            return False, 'Tenant นี้ใช้แพ็กเกจ Starter ไปแล้ว — ใช้ได้เพียงครั้งเดียว ไม่สามารถกลับไปใช้ Starter ได้'
        return False, 'ไม่สามารถเลือกแพ็กเกจ Starter จากหน้านี้ได้ — ใช้ได้เฉพาะตอนสมัครครั้งแรก'

    # Downgrade only on last day / grace / lock window
    if current and is_downgrade(current, target) and not is_in_choice_window(tenant):
        exp = tenant.package_expiry_local_date()
        exp_txt = exp.strftime('%d/%m/%Y') if exp else 'วันสุดท้ายของแพ็กเกจ'
        return False, (
            f'ไม่สามารถลดแพ็กเกจได้จนกว่าจะถึงวันสุดท้าย ({exp_txt}) '
            f'จากนั้นมีเวลาอีก 2 วันในการเลือกแพ็กเกจใหม่'
        )

    return True, ''


def resolve_billing(tenant, target) -> dict:
    """
    Decide charge amount and whether approving extends the subscription period.

    - Mid-cycle upgrade (higher tier, still active before last day): pay price difference, keep expiry
    - Same package renew, or any change in choice window, or no current package: pay full list price, extend
    """
    list_price = package_price(target)
    current = getattr(tenant, 'package', None)
    credit = Decimal('0.00')
    kind = BILLING_FULL
    extend = True
    label = f'ราคาเต็ม {list_price:,.2f} บาท'

    if (
        current
        and not current.is_free_tier
        and is_upgrade(current, target)
        and not is_in_choice_window(tenant)
        and tenant.days_until_package_expiry() is not None
        and tenant.days_until_package_expiry() > 0
    ):
        credit = package_price(current)
        amount = list_price - credit
        if amount < 0:
            amount = Decimal('0.00')
        kind = BILLING_UPGRADE_DIFF
        extend = False
        label = (
            f'อัปเกรดจ่ายส่วนต่าง {amount:,.2f} บาท '
            f'(จาก {current.name} {credit:,.2f} → {target.name} {list_price:,.2f})'
        )
        return {
            'amount': amount,
            'list_price': list_price,
            'credit': credit,
            'billing_kind': kind,
            'extend_period': extend,
            'label': label,
            'is_upgrade_diff': True,
        }

    if current and is_same_package(current, target):
        label = f'ต่ออายุ {target.name} {list_price:,.2f} บาท'
    elif current and is_upgrade(current, target):
        label = f'อัปเกรดเป็น {target.name} {list_price:,.2f} บาท'
    elif current and is_downgrade(current, target):
        label = f'เปลี่ยนเป็น {target.name} {list_price:,.2f} บาท (ช่วงเลือกแพ็กเกจใหม่)'

    return {
        'amount': list_price,
        'list_price': list_price,
        'credit': credit,
        'billing_kind': kind,
        'extend_period': extend,
        'label': label,
        'is_upgrade_diff': False,
    }


def package_card_state(tenant, package) -> dict:
    """UI helpers for renew page cards."""
    allowed, reason = can_select_package(tenant, package)
    billing = resolve_billing(tenant, package) if allowed and not package.is_free_tier else None
    current = getattr(tenant, 'package', None)
    return {
        'package': package,
        'allowed': allowed,
        'block_reason': reason,
        'billing': billing,
        'is_current': bool(current and current.id == package.id),
        'is_upgrade': bool(current and is_upgrade(current, package)),
        'is_downgrade': bool(current and is_downgrade(current, package)),
    }


def mark_starter_used(tenant, save=True):
    if tenant is None:
        return
    if getattr(tenant, 'has_used_starter', False):
        return
    tenant.has_used_starter = True
    if save:
        tenant.save(update_fields=['has_used_starter'])
