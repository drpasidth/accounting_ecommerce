"""Thai PromptPay (EMV QRCPS) payload + QR image helpers.

Payload format aligned with https://github.com/dtinth/promptpay-qr
"""

from __future__ import annotations

import base64
import io
import re
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional, Union


def _tlv(tag: str, value: str) -> str:
    return f'{tag}{len(value):02d}{value}'


def _crc16_ccitt_false(data: str) -> str:
    """CRC-16/CCITT-FALSE (same as Node `crc.crc16xmodem` used by promptpay-qr)."""
    crc = 0xFFFF
    for ch in data.encode('ascii'):
        crc ^= ch << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return f'{crc:04X}'


def sanitize_target(target: str) -> str:
    return re.sub(r'\D', '', target or '')


def format_promptpay_target(target: str) -> tuple[str, str]:
    """
    Return (id_tag, formatted_id).
    Phone numbers must be 13 digits: 0xxxxxxxxx → 0066xxxxxxxxx
    Tax ID / National ID: 13 digits as-is
    e-Wallet: 15+ digits as-is
    """
    numbers = sanitize_target(target)
    if not numbers:
        raise ValueError('PromptPay ID ว่างเปล่า')

    if len(numbers) >= 15:
        return '03', numbers  # e-wallet
    if len(numbers) >= 13:
        return '02', numbers  # tax / national ID

    # Mobile: replace leading 0 with 66, then left-pad to 13 digits
    # e.g. 0812345678 → 66812345678 → 0066812345678
    mobile = re.sub(r'^0', '66', numbers)
    mobile = mobile[-13:].rjust(13, '0')
    if len(mobile) != 13:
        raise ValueError(f'PromptPay เบอร์โทรไม่ถูกต้อง: {target}')
    return '01', mobile


def generate_promptpay_payload(
    target: str,
    amount: Optional[Union[Decimal, float, int, str]] = None,
) -> str:
    """
    Build EMVCo Merchant-Presented PromptPay payload.
    target: phone (0xxxxxxxxx), national/tax ID (13 digits), or e-wallet ID.
    amount: THB (optional); when set, QR is dynamic (one-time).
    """
    id_tag, pp_id = format_promptpay_target(target)

    merchant_info = _tlv('00', 'A000000677010111') + _tlv(id_tag, pp_id)
    has_amount = amount is not None and str(amount) != ''

    # Field order matches dtinth/promptpay-qr:
    # 00, 01, 29, 58 (country), 53 (currency), 54 (amount), 63 (crc)
    parts = [
        _tlv('00', '01'),
        _tlv('01', '12' if has_amount else '11'),
        _tlv('29', merchant_info),
        _tlv('58', 'TH'),
        _tlv('53', '764'),
    ]
    if has_amount:
        amt = Decimal(str(amount)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        if amt < 0:
            raise ValueError('ยอดเงินต้องไม่ติดลบ')
        # Strip trailing zeros style used by banks: always 2 decimal places
        parts.append(_tlv('54', f'{amt:.2f}'))

    payload = ''.join(parts)
    payload_for_crc = payload + '6304'
    payload += '6304' + _crc16_ccitt_false(payload_for_crc)
    return payload


def promptpay_qr_data_uri(
    target: str,
    amount: Optional[Union[Decimal, float, int, str]] = None,
    *,
    box_size: int = 8,
    border: int = 2,
) -> str:
    """Return a PNG data-URI for embedding in HTML <img src=... >."""
    try:
        import qrcode
    except ImportError as exc:
        raise ImportError('ต้องติดตั้งแพ็กเกจ qrcode (pip install qrcode)') from exc

    payload = generate_promptpay_payload(target, amount=amount)
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=box_size,
        border=border,
    )
    qr.add_data(payload)
    qr.make(fit=True)
    img = qr.make_image(fill_color='black', back_color='white')
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    b64 = base64.b64encode(buf.getvalue()).decode('ascii')
    return f'data:image/png;base64,{b64}'
