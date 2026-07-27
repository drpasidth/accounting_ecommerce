"""Replace manual_accounting.html standard-accounts section from the new CoA CSV."""

from __future__ import annotations

import csv
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / 'media' / 'chart_of_accounts' / 'standard_thai_account.csv'
HTML_PATH = ROOT / 'manual_accounting.html'

CONTROL_CODES = {
    '10', '11', '12', '20', '21', '22', '30', '31', '40', '41', '42', '50', '51',
    '60', '61', '62', '63', '64',
    '1000', '1100', '1200', '2000', '2100', '2200', '3000', '4000', '4100', '5000', '6000',
}


def sort_key(code: str):
    return (len(code), code)


def main():
    rows = list(csv.DictReader(CSV_PATH.open(encoding='utf-8-sig')))
    parent_refs = {(r.get('parent') or '').strip() for r in rows if (r.get('parent') or '').strip()}
    control_codes = CONTROL_CODES | parent_refs
    rows_sorted = sorted(rows, key=lambda r: sort_key(str(r['code'])))

    body_lines = []
    for r in rows_sorted:
        code = str(r['code']).strip()
        name = str(r['name']).strip()
        atype = str(r['type']).strip()
        normal = str(r['normal']).strip()
        parent = str(r.get('parent') or '').strip()
        opening = str(r.get('opening_balance') or '0').strip()
        active = str(r.get('is_active') or 'TRUE').strip()
        role = 'บัญชีคุม' if code in control_codes else 'ลงรายการได้'
        body_lines.append(
            f"                            <tr><td>{escape(code)}</td><td>{escape(name)}</td><td>{escape(atype)}</td>"
            f"<td>{escape(normal)}</td><td>{escape(parent)}</td><td class=\"right\">{escape(opening)}</td>"
            f"<td>{escape(active)}</td><td>{role}</td></tr>"
        )

    control_n = sum(1 for r in rows_sorted if str(r['code']).strip() in control_codes)
    postable_n = len(rows_sorted) - control_n
    tbody = '\n'.join(body_lines)

    new_section = f'''            <section id="standard-accounts">
                <h2>11. ผังบัญชีมาตรฐานไทย (พร้อมบัญชีคุม)</h2>
                <p>ตารางนี้มาจากไฟล์ใหม่ <code>media/chart_of_accounts/standard_thai_account.xlsx</code>
                (และ <code>standard_thai_account.csv</code>) สำหรับใช้เป็นผังอ้างอิงมาตรฐานไทย อัปโหลดเข้าแอป / Qdrant
                และเป็น fallback ของ AI เมื่อค้นหาบัญชี</p>
                <div class="notice">
                    <strong>โครงสร้างบัญชีคุม:</strong>
                    กลุ่มหลัก <code>10/20/30/40/50/60</code> → บัญชีคุมกลาง
                    <code>11/12, 21/22, 31, 41/42, 51, 61-64</code> → บัญชีลงรายการรหัส 4 หลัก
                    และมีรหัส <code>x000</code> เช่น <code>1000, 1100, 1200, 2000, 2100, 4000, 6000</code>
                    เป็นบัญชีคุมสำรองให้ระบบ/AI อ้างอิง โดยไม่ทับรหัส leaf ของมาตรฐานไทย
                </div>
                <p>รวม <strong>{len(rows_sorted)}</strong> บัญชี
                (บัญชีคุม <strong>{control_n}</strong> · ลงรายการได้ <strong>{postable_n}</strong>)
                — สร้างซ้ำได้ด้วย <code>python scripts/build_standard_thai_coa_with_controls.py</code></p>
                <div class="table-wrap">
                    <table>
                        <thead>
                            <tr>
                                <th>code</th>
                                <th>name</th>
                                <th>type</th>
                                <th>normal</th>
                                <th>parent</th>
                                <th class="right">opening_balance</th>
                                <th>is_active</th>
                                <th>role</th>
                            </tr>
                        </thead>
                        <tbody>
{tbody}
                        </tbody>
                    </table>
                </div>
            </section>'''

    html = HTML_PATH.read_text(encoding='utf-8')
    pattern = re.compile(r'            <section id="standard-accounts">.*?</section>', re.S)
    if not pattern.search(html):
        raise SystemExit('standard-accounts section not found')
    html = pattern.sub(new_section, html, count=1)
    html = html.replace(
        'e:\\AI\\manual_accounting\\standard_thai_account.csv',
        'media/chart_of_accounts/standard_thai_account.xlsx',
    )
    html = html.replace(
        '<a href="#standard-accounts">11. ผังบัญชีมาตรฐาน</a>',
        '<a href="#standard-accounts">11. ผังบัญชีมาตรฐานไทย (พร้อมบัญชีคุม)</a>',
    )
    html = html.replace('อัปเดต: 9 กรกฎาคม 2026', 'อัปเดต: 27 กรกฎาคม 2026')
    HTML_PATH.write_text(html, encoding='utf-8')
    print(f'Updated {HTML_PATH} with {len(rows_sorted)} accounts (control={control_n}, postable={postable_n})')


if __name__ == '__main__':
    main()
