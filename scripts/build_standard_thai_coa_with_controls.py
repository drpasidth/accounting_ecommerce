"""Build standard_thai_account.xlsx with missing control (parent) accounts for Qdrant."""

from __future__ import annotations

import re
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = Path(__file__).resolve().parents[1]
HTML_PATH = ROOT / 'manual_accounting.html'
OUT_DIR = ROOT / 'media' / 'chart_of_accounts'
OUT_XLSX = OUT_DIR / 'standard_thai_account.xlsx'
OUT_CSV = OUT_DIR / 'standard_thai_account.csv'
CHART_FILE = 'standard_thai_account'

# Control accounts referenced by leaf parents in standard_thai_account, plus top-level groups.
CONTROL_ACCOUNTS = [
    # Top-level
    ('10', 'สินทรัพย์', 'asset', 'debit', ''),
    ('20', 'หนี้สิน', 'liability', 'credit', ''),
    ('30', 'ส่วนของผู้ถือหุ้น', 'equity', 'credit', ''),
    ('40', 'รายได้', 'revenue', 'credit', ''),
    ('50', 'ต้นทุน', 'cogs', 'debit', ''),
    ('60', 'ค่าใช้จ่าย', 'expense', 'debit', ''),
    # Mid-level (บัญชีคุมที่ leaf อ้างอยู่)
    ('11', 'สินทรัพย์หมุนเวียน', 'asset', 'debit', '10'),
    ('12', 'สินทรัพย์ไม่หมุนเวียน', 'asset', 'debit', '10'),
    ('21', 'หนี้สินหมุนเวียน', 'liability', 'credit', '20'),
    ('22', 'หนี้สินไม่หมุนเวียน', 'liability', 'credit', '20'),
    ('31', 'ทุนและส่วนเกิน / กำไรสะสม', 'equity', 'credit', '30'),
    ('41', 'รายได้จากการดำเนินงาน', 'revenue', 'credit', '40'),
    ('42', 'รายได้อื่น', 'revenue', 'credit', '40'),
    ('51', 'ต้นทุนขายและบริการ', 'cogs', 'debit', '50'),
    ('61', 'ค่าใช้จ่ายในการขาย', 'expense', 'debit', '60'),
    ('62', 'ค่าใช้จ่ายในการบริหาร', 'expense', 'debit', '60'),
    ('63', 'ค่าใช้จ่ายทางการเงิน', 'expense', 'debit', '60'),
    ('64', 'ภาษีเงินได้', 'expense', 'debit', '60'),
    # x000 aliases สำหรับระบบที่อ้างรหัสสี่หลัก (ไม่ทับรหัส leaf ของมาตรฐานไทย)
    ('1000', 'สินทรัพย์ (บัญชีคุม)', 'asset', 'debit', ''),
    ('1100', 'สินทรัพย์หมุนเวียน (บัญชีคุม)', 'asset', 'debit', '1000'),
    ('1200', 'สินทรัพย์ไม่หมุนเวียน (บัญชีคุม)', 'asset', 'debit', '1000'),
    ('2000', 'หนี้สิน (บัญชีคุม)', 'liability', 'credit', ''),
    ('2100', 'หนี้สินหมุนเวียน (บัญชีคุม)', 'liability', 'credit', '2000'),
    ('2200', 'หนี้สินไม่หมุนเวียน (บัญชีคุม)', 'liability', 'credit', '2000'),
    ('3000', 'ส่วนของผู้ถือหุ้น (บัญชีคุม)', 'equity', 'credit', ''),
    ('4000', 'รายได้ (บัญชีคุม)', 'revenue', 'credit', ''),
    ('4100', 'รายได้จากการดำเนินงาน (บัญชีคุม)', 'revenue', 'credit', '4000'),
    ('5000', 'ต้นทุน (บัญชีคุม)', 'cogs', 'debit', ''),
    ('6000', 'ค่าใช้จ่าย (บัญชีคุม)', 'expense', 'debit', ''),
]


def parse_leaf_accounts(html_text: str) -> list[tuple[str, str, str, str, str]]:
    pattern = re.compile(
        r'<tr><td>([^<]+)</td><td>([^<]+)</td><td>([^<]+)</td><td>([^<]+)</td><td>([^<]*)</td>'
        r'<td class="right">([^<]*)</td><td>([^<]+)</td></tr>'
    )
    rows = []
    for match in pattern.finditer(html_text):
        code, name, atype, normal, parent, _opening, _active = match.groups()
        rows.append((code.strip(), name.strip(), atype.strip(), normal.strip(), parent.strip()))
    if not rows:
        raise SystemExit('No accounts found in manual_accounting.html')
    return rows


def account_sort_key(code: str):
    # Prefer numeric-ish ordering while keeping short control codes first within group.
    return (len(code), code)


def qdrant_text(chart_file: str, code: str, name: str, atype: str, normal: str, parent: str, is_postable: bool) -> str:
    role = 'postable' if is_postable else 'parent'
    return (
        f'[{chart_file}] Account {code} | {name} | type={atype} | normal={normal} | '
        f'parent={parent or "-"} | {role}'
    )


def main():
    html = HTML_PATH.read_text(encoding='utf-8')
    leaf_rows = parse_leaf_accounts(html)
    leaf_codes = {code for code, *_ in leaf_rows}
    control_by_code = {code: row for code, *row in CONTROL_ACCOUNTS}

    # Keep leaf parents (11/12/...) as-is; insert missing control rows.
    merged = {}
    for code, name, atype, normal, parent in CONTROL_ACCOUNTS:
        merged[code] = {
            'code': code,
            'name': name,
            'type': atype,
            'normal': normal,
            'parent': parent,
            'opening_balance': 0,
            'is_active': True,
            'is_control': True,
        }
    for code, name, atype, normal, parent in leaf_rows:
        if code in merged:
            # Prefer leaf definition if code collides (should not happen).
            continue
        merged[code] = {
            'code': code,
            'name': name,
            'type': atype,
            'normal': normal,
            'parent': parent,
            'opening_balance': 0,
            'is_active': True,
            'is_control': False,
        }

    parent_refs = {row['parent'] for row in merged.values() if row['parent']}
    for code, row in merged.items():
        row['is_postable'] = code not in parent_refs and not row['is_control']
        row['text'] = qdrant_text(
            CHART_FILE, row['code'], row['name'], row['type'], row['normal'], row['parent'], row['is_postable']
        )

    ordered = sorted(merged.values(), key=lambda r: account_sort_key(r['code']))
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    wb = Workbook()
    ws = wb.active
    ws.title = 'Chart of Accounts'
    headers = ['code', 'name', 'type', 'normal', 'parent', 'opening_balance', 'is_active', 'is_postable', 'role', 'text']
    ws.append(headers)
    header_fill = PatternFill('solid', fgColor='1F4E79')
    header_font = Font(color='FFFFFF', bold=True)
    control_fill = PatternFill('solid', fgColor='FFF2CC')
    for col, _ in enumerate(headers, start=1):
        cell = ws.cell(1, col)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center')

    for row in ordered:
        values = [
            row['code'],
            row['name'],
            row['type'],
            row['normal'],
            row['parent'],
            row['opening_balance'],
            'TRUE' if row['is_active'] else 'FALSE',
            'TRUE' if row['is_postable'] else 'FALSE',
            'parent' if not row['is_postable'] else 'postable',
            row['text'],
        ]
        ws.append(values)
        if not row['is_postable']:
            for col in range(1, len(headers) + 1):
                ws.cell(ws.max_row, col).fill = control_fill

    widths = {'A': 10, 'B': 48, 'C': 12, 'D': 10, 'E': 10, 'F': 16, 'G': 12, 'H': 12, 'I': 10, 'J': 90}
    for col, width in widths.items():
        ws.column_dimensions[col].width = width

    # Compact sheet for app import (standard columns only)
    ws_import = wb.create_sheet('Import')
    import_headers = ['code', 'name', 'type', 'normal', 'parent', 'opening_balance', 'is_active']
    ws_import.append(import_headers)
    for row in ordered:
        ws_import.append([
            row['code'],
            row['name'],
            row['type'],
            row['normal'],
            row['parent'],
            row['opening_balance'],
            'TRUE' if row['is_active'] else 'FALSE',
        ])

    # Qdrant-friendly sheet: one document per row
    ws_q = wb.create_sheet('Qdrant')
    ws_q.append(['id', 'pageContent', 'chart_file', 'account_code', 'account_name', 'account_type', 'normal', 'parent', 'is_postable', 'source'])
    for row in ordered:
        ws_q.append([
            f"{CHART_FILE}__{row['code']}",
            row['text'],
            CHART_FILE,
            row['code'],
            row['name'],
            row['type'],
            row['normal'],
            row['parent'],
            bool(row['is_postable']),
            'standard_thai_account_with_controls',
        ])

    wb.save(OUT_XLSX)

    # CSV for convenience
    import csv
    with OUT_CSV.open('w', newline='', encoding='utf-8-sig') as fh:
        writer = csv.writer(fh)
        writer.writerow(import_headers)
        for row in ordered:
            writer.writerow([
                row['code'],
                row['name'],
                row['type'],
                row['normal'],
                row['parent'],
                row['opening_balance'],
                'TRUE' if row['is_active'] else 'FALSE',
            ])

    controls = [r for r in ordered if not r['is_postable']]
    postables = [r for r in ordered if r['is_postable']]
    missing_parents = sorted(parent_refs - set(merged))
    print(f'Wrote {OUT_XLSX}')
    print(f'Wrote {OUT_CSV}')
    print(f'Total={len(ordered)} control/parent={len(controls)} postable={len(postables)}')
    print(f'Added control codes: {", ".join(c for c in control_by_code if c not in leaf_codes)}')
    if missing_parents:
        print(f'WARNING missing parent rows still referenced: {missing_parents}')


if __name__ == '__main__':
    main()
