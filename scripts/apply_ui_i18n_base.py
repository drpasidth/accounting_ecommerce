from pathlib import Path

path = Path(__file__).resolve().parents[1] / 'templates' / 'accounting' / 'base.html'
text = path.read_text(encoding='utf-8')

replacements = [
    ('<html lang="th">', '<html lang="{{ ui_language }}">'),
    ('<h3 class="mb-1">📒 Managerial Accounting</h3>', '<h3 class="mb-1">📒 {% ui "app.title" %}</h3>'),
    ('Management Accounting System', '{% ui "app.subtitle" %}'),
    ('title="ซ่อนเมนู" aria-label="ซ่อนเมนู"', 'title="{% ui "common.hide_menu" %}" aria-label="{% ui "common.hide_menu" %}"'),
    ('<small class="text-white-50">Tenant</small>', '<small class="text-white-50">{% ui "common.tenant" %}</small>'),
    ('📘 Quick Tutorial', '📘 {% ui "common.quick_tutorial" %}'),
    ('<small class="text-white-50">ปีงบประมาณ</small>', '<small class="text-white-50">{% ui "common.fiscal_year" %}</small>'),
    ('style="font-size:.75rem;">จัดการ</a>', 'style="font-size:.75rem;">{% ui "common.manage" %}</a>'),
    ('{% else %}— เลือกปีงบประมาณ —{% endif %}', '{% else %}{% ui "common.select_fy" %}{% endif %}'),
    ('<span class="badge bg-success ms-1">ปัจจุบัน</span>', '<span class="badge bg-success ms-1">{% ui "common.current" %}</span>'),
    ('+ สร้างปีงบประมาณ</a>', '{% ui "common.create_fy" %}</a>'),
    ('<span>หน้าหลัก</span>', '<span>{% ui "nav.group.home" %}</span>'),
    ('<span>ตั้งค่า</span>', '<span>{% ui "nav.group.settings" %}</span>'),
    ('<span>บันทึกบัญชี</span>', '<span>{% ui "nav.group.journals" %}</span>'),
    ('<span>ลูกค้า &amp; สินค้า</span>', '<span>{% ui "nav.group.contacts" %}</span>'),
    ('<span>การขาย</span>', '<span>{% ui "nav.group.sales" %}</span>'),
    ('<span>การซื้อ</span>', '<span>{% ui "nav.group.purchases" %}</span>'),
    ('<span>ต้นทุนการผลิต</span>', '<span>{% ui "nav.group.costing" %}</span>'),
    ('<span>การเงิน</span>', '<span>{% ui "nav.group.finance" %}</span>'),
    ('<span>รายงานและการวิเคราะห์</span>', '<span>{% ui "nav.group.reports" %}</span>'),
    ('<span>เอกสารระบบ</span>', '<span>{% ui "nav.group.documents" %}</span>'),
    ('>📊 Dashboard</a>', '>{% ui "nav.dashboard" %}</a>'),
    ('>👤 จัดการผู้ใช้และสิทธิ์</a>', '>{% ui "nav.user_management" %}</a>'),
    ('>🏢 ตั้งค่าบริษัท</a>', '>{% ui "nav.company_settings" %}</a>'),
    ('>📚 ผังบัญชี</a>', '>{% ui "nav.accounts" %}</a>'),
    ('>🏗️ ทะเบียนสินทรัพย์</a>', '>{% ui "nav.fixed_assets" %}</a>'),
    ('>📝 บันทึกรายการ</a>', '>{% ui "nav.journals" %}</a>'),
    ('>⚡ บันทึกอัตโนมัติ</a>', '>{% ui "nav.auto_journal" %}</a>'),
    ('>👥 รายชื่อลูกค้า/คู่ค้า</a>', '>{% ui "nav.contacts" %}</a>'),
    ('>📦 สต็อคสินค้า</a>', '>{% ui "nav.inventory" %}</a>'),
    ('>📊 รายงานสินค้า</a>', '>{% ui "nav.inventory_reports" %}</a>'),
    ('>🛒 รายการขาย</a>', '>{% ui "nav.sales" %}</a>'),
    ('>💰 ลูกหนี้/ขาย</a>', '>{% ui "nav.sales_receivables" %}</a>'),
    ('>📄 ใบเสนอราคา</a>', '>{% ui "nav.quotations" %}</a>'),
    ('>📜 ประวัติการขาย</a>', '>{% ui "nav.sales_history" %}</a>'),
    ('>📋 เครดิต/เดบิตโน้ต</a>', '>{% ui "nav.credit_debit_notes" %}</a>'),
    ('>🧾 รายงานภาษีขาย</a>', '>{% ui "nav.tax_reports_sales" %}</a>'),
    ('>🏪 เจ้าหนี้/ซื้อ</a>', '>{% ui "nav.purchases" %}</a>'),
    ('>⚡ ค่าไฟฟ้า (KWH)</a>', '>{% ui "nav.electricity_bills" %}</a>'),
    ('>🧾 รายงานภาษีซื้อ</a>', '>{% ui "nav.tax_reports_purchase" %}</a>'),
    ('>🏭 ใบสั่งงาน</a>', '>{% ui "nav.job_orders" %}</a>'),
    ('>⚙️ ค่าโสหุ้ย</a>', '>{% ui "nav.overhead_pools" %}</a>'),
    ('>📊 จัดสรรค่าใช้จ่ายทางอ้อม</a>', '>{% ui "nav.overhead_allocate" %}</a>'),
    ('>🏛️ ศูนย์การเงินและภาษี</a>', '>{% ui "nav.finance_hub" %}</a>'),
    ('>💳 รับ-จ่ายชำระ</a>', '>{% ui "nav.payments" %}</a>'),
    ('>💵 เงินมัดจำลูกค้า</a>', '>{% ui "nav.customer_deposits" %}</a>'),
    ('>💸 จ่ายเงินมัดจำ</a>', '>{% ui "nav.vendor_deposits" %}</a>'),
    ('>👥 ค่าจ้าง</a>', '>{% ui "nav.payroll" %}</a>'),
    ('>📋 จัดการภาษีหัก ณ ที่จ่าย</a>', '>{% ui "nav.wht_reports" %}</a>'),
    ('>📊 ภาพรวมวิเคราะห์</a>', '>{% ui "nav.business_analysis" %}</a>'),
    ('>📈 วิเคราะห์ยอดขาย</a>', '>{% ui "nav.sales_analysis" %}</a>'),
    ('>📋 อายุลูกหนี้</a>', '>{% ui "nav.ar_aging" %}</a>'),
    ('>📋 อายุเจ้าหนี้</a>', '>{% ui "nav.ap_aging" %}</a>'),
    ('>🎯 งบประมาณ vs จริง</a>', '>{% ui "nav.budget_analysis" %}</a>'),
    ('>📑 งบการเงิน</a>', '>{% ui "nav.reports" %}</a>'),
    ('>🏭 กำไรต่องาน</a>', '>{% ui "nav.job_cost_report" %}</a>'),
    ('>📘 คู่มือการใช้งาน</a>', '>{% ui "nav.manual" %}</a>'),
    ('>⬇️ Download Document</a>', '>{% ui "nav.doc_download" %}</a>'),
    ('>⬆️ Upload Document</a>', '>{% ui "nav.doc_upload" %}</a>'),
    ('>🏷️ App Version</a>', '>{% ui "nav.app_version" %}</a>'),
    ('🚪 ออกจากระบบ</a>', '{% ui "common.logout" %}</a>'),
    ('<span id="sidebarToggleLabel">ซ่อนเมนู</span>', '<span id="sidebarToggleLabel">{% ui "common.hide_menu" %}</span>'),
    ('<div id="appLoadingText" class="fw-semibold">กำลังโหลดข้อมูล...</div>', '<div id="appLoadingText" class="fw-semibold">{% ui "common.loading" %}</div>'),
    ('<div class="small text-muted mt-1">กรุณารอสักครู่</div>', '<div class="small text-muted mt-1">{% ui "common.please_wait" %}</div>'),
]

for old, new in replacements:
    if old not in text:
        print('MISSING:', old[:70])
    else:
        text = text.replace(old, new)

lang_switcher = '''                <div class="ms-auto d-flex align-items-center gap-1">
                    <form method="post" action="{% tenant_url 'accounting:set_language' %}" class="d-inline">
                        {% csrf_token %}
                        <input type="hidden" name="language" value="th">
                        <input type="hidden" name="next" value="{{ request.path }}">
                        <button type="submit" class="btn btn-sm {% if ui_language == 'th' %}btn-primary{% else %}btn-outline-primary{% endif %}">{% ui "common.lang_th" %}</button>
                    </form>
                    <form method="post" action="{% tenant_url 'accounting:set_language' %}" class="d-inline">
                        {% csrf_token %}
                        <input type="hidden" name="language" value="en">
                        <input type="hidden" name="next" value="{{ request.path }}">
                        <button type="submit" class="btn btn-sm {% if ui_language == 'en' %}btn-primary{% else %}btn-outline-primary{% endif %}">{% ui "common.lang_en" %}</button>
                    </form>
                </div>'''

marker = '<div class="app-topbar">'
if lang_switcher not in text:
    text = text.replace(marker, marker + '\n' + lang_switcher, 1)

path.write_text(text, encoding='utf-8')
print('base.html updated')
