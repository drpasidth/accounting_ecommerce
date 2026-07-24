"""Convert monetary amounts to words (Thai handled in templatetags; English here)."""

from decimal import Decimal

ONES = (
    'Zero', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine',
    'Ten', 'Eleven', 'Twelve', 'Thirteen', 'Fourteen', 'Fifteen', 'Sixteen',
    'Seventeen', 'Eighteen', 'Nineteen',
)
TENS = ('', '', 'Twenty', 'Thirty', 'Forty', 'Fifty', 'Sixty', 'Seventy', 'Eighty', 'Ninety')
SCALES = ('', 'Thousand', 'Million', 'Billion', 'Trillion')


def _int_to_english(number):
    number = int(number)
    if number == 0:
        return 'Zero'
    if number < 0:
        return f'Minus {_int_to_english(-number)}'

    parts = []
    scale_index = 0
    while number > 0:
        chunk = number % 1000
        if chunk:
            chunk_words = _chunk_to_english(chunk)
            scale = SCALES[scale_index]
            parts.insert(0, f'{chunk_words} {scale}'.strip())
        number //= 1000
        scale_index += 1
    return ' '.join(parts)


def _chunk_to_english(chunk):
    words = []
    hundreds = chunk // 100
    remainder = chunk % 100
    if hundreds:
        words.append(f'{ONES[hundreds]} Hundred')
    if remainder:
        if remainder < 20:
            words.append(ONES[remainder])
        else:
            tens_word = TENS[remainder // 10]
            ones_digit = remainder % 10
            if ones_digit:
                words.append(f'{tens_word}-{ONES[ones_digit]}')
            else:
                words.append(tens_word)
    return ' '.join(words)


def amount_to_english_words(value):
    amount = Decimal(str(value or '0.00')).quantize(Decimal('0.01'))
    sign = 'Minus ' if amount < 0 else ''
    amount = abs(amount)
    integer_part = int(amount)
    decimal_part = int((amount - Decimal(integer_part)) * 100)
    baht_words = _int_to_english(integer_part)
    if decimal_part == 0:
        return f'{sign}{baht_words} Baht Only'
    satang_words = _int_to_english(decimal_part)
    return f'{sign}{baht_words} Baht and {satang_words} Satang'


THAI_DIGITS = ['ศูนย์', 'หนึ่ง', 'สอง', 'สาม', 'สี่', 'ห้า', 'หก', 'เจ็ด', 'แปด', 'เก้า']
THAI_POSITIONS = ['', 'สิบ', 'ร้อย', 'พัน', 'หมื่น', 'แสน', 'ล้าน']


def _read_thai_number(number_text):
    if not number_text or int(number_text) == 0:
        return 'ศูนย์'
    if len(number_text) > 6:
        prefix = number_text[:-6]
        suffix = number_text[-6:]
        prefix_text = _read_thai_number(prefix)
        suffix_text = _read_thai_number(suffix) if int(suffix) else ''
        return f'{prefix_text}ล้าน{suffix_text}'
    result = []
    digits = [int(char) for char in number_text]
    total_digits = len(digits)
    for index, digit in enumerate(digits):
        if digit == 0:
            continue
        position = total_digits - index - 1
        if position == 0:
            if total_digits > 1 and digit == 1:
                result.append('เอ็ด')
            else:
                result.append(THAI_DIGITS[digit])
        elif position == 1:
            if digit == 1:
                result.append('สิบ')
            elif digit == 2:
                result.append('ยี่สิบ')
            else:
                result.append(f'{THAI_DIGITS[digit]}สิบ')
        else:
            result.append(f'{THAI_DIGITS[digit]}{THAI_POSITIONS[position]}')
    return ''.join(result)


def amount_to_thai_words(value):
    """Convert amount to Thai baht text, e.g. สองสิบเอ็ดบาทหกสตางค์"""
    amount = Decimal(str(value or '0.00')).quantize(Decimal('0.01'))
    sign = 'ลบ' if amount < 0 else ''
    amount = abs(amount)
    integer_part, decimal_part = f'{amount:.2f}'.split('.')
    baht_text = _read_thai_number(integer_part)
    satang_value = int(decimal_part)
    if satang_value == 0:
        return f'{sign}{baht_text}บาทถ้วน'
    satang_text = _read_thai_number(str(satang_value))
    return f'{sign}{baht_text}บาท{satang_text}สตางค์'
