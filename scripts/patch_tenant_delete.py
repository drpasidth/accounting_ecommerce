#!/usr/bin/env python3
"""Patch /var/www/accounting_3 tenants delete to wipe related rows first.

Run ON THE SERVER:
  python3 /tmp/patch_tenant_delete.py
  # then restart the app, e.g.:
  # systemctl restart accounting_3   (or gunicorn/uwsgi unit name)
"""

from pathlib import Path
import re
import sys

VIEWS = Path('/var/www/accounting_3/accounting/views.py')

WIPE_FUNCS = '''
def wipe_tenant_business_data(tenant):
    """Delete all tenant business data (no re-seed). Order respects PROTECT FKs."""
    from .models import (
        Account, Budget, CompanySetting, CreditDebitNote, CreditDebitNoteItem,
        Customer, CustomerDeposit, CustomerDepositApplication, ElectricityBill,
        Employee, FinancialStatementMapping, FiscalYear, FixedAsset, Invoice,
        InvoiceItem, Journal, JournalLine, JobCost, JobOrder, JobOrderEmployee,
        OverheadAllocationLine, OverheadAllocationRun, OverheadPool,
        OverheadPoolAccount, Payment, PayrollPayment, PayrollPeriod, PayrollRecord,
        Product, Purchase, PurchaseItem, Quotation, QuotationItem, Receipt,
        StockMove, Supplier, UserFeaturePermission, UserProfile, VendorDeposit,
        VendorDepositApplication, WithholdingTaxCertificate,
    )
    tf = {'tenant': tenant}
    CustomerDepositApplication.objects.filter(deposit__tenant=tenant).delete()
    CustomerDeposit.objects.filter(**tf).delete()
    VendorDepositApplication.objects.filter(deposit__tenant=tenant).delete()
    VendorDeposit.objects.filter(**tf).delete()
    WithholdingTaxCertificate.objects.filter(**tf).delete()
    CreditDebitNoteItem.objects.filter(note__tenant=tenant).delete()
    CreditDebitNote.objects.filter(**tf).delete()
    Receipt.objects.filter(**tf).delete()
    Payment.objects.filter(**tf).delete()
    InvoiceItem.objects.filter(invoice__tenant=tenant).delete()
    Invoice.objects.filter(**tf).delete()
    PurchaseItem.objects.filter(purchase__tenant=tenant).delete()
    Purchase.objects.filter(**tf).delete()
    QuotationItem.objects.filter(quotation__tenant=tenant).delete()
    Quotation.objects.filter(**tf).delete()
    PayrollPayment.objects.filter(**tf).delete()
    PayrollRecord.objects.filter(**tf).delete()
    PayrollPeriod.objects.filter(**tf).delete()
    Employee.objects.filter(**tf).delete()
    StockMove.objects.filter(**tf).delete()
    ElectricityBill.objects.filter(**tf).delete()
    FixedAsset.objects.filter(**tf).delete()
    Budget.objects.filter(**tf).delete()
    FinancialStatementMapping.objects.filter(**tf).delete()
    JournalLine.objects.filter(journal__tenant=tenant).delete()
    Journal.objects.filter(**tf).delete()
    OverheadAllocationLine.objects.filter(run__tenant=tenant).delete()
    OverheadAllocationRun.objects.filter(**tf).delete()
    JobCost.objects.filter(**tf).delete()
    JobOrderEmployee.objects.filter(**tf).delete()
    JobOrder.objects.filter(**tf).delete()
    OverheadPoolAccount.objects.filter(pool__tenant=tenant).delete()
    OverheadPool.objects.filter(**tf).delete()
    Product.objects.filter(**tf).delete()
    Customer.objects.filter(**tf).delete()
    Supplier.objects.filter(**tf).delete()
    Account.objects.filter(**tf).delete()
    FiscalYear.objects.filter(**tf).delete()
    CompanySetting.objects.filter(**tf).delete()
    UserFeaturePermission.objects.filter(**tf).delete()
    UserProfile.objects.filter(**tf).delete()


def purge_tenant_completely(tenant):
    wipe_tenant_business_data(tenant)
    tenant.delete()

'''

NEW_DELETE = '''        elif action == 'delete':
            tenant_id = request.POST.get('tenant_id')
            tenant = get_object_or_404(Tenant, pk=tenant_id)
            tenant_name = tenant.name
            try:
                from django.db import transaction
                from django.db.models import ProtectedError
                with transaction.atomic():
                    purge_tenant_completely(tenant)
                messages.success(request, f'ลบ Tenant {tenant_name} และข้อมูลที่เกี่ยวข้องทั้งหมดแล้ว')
            except ProtectedError as exc:
                blocked = sorted({obj.__class__.__name__ for obj in exc.protected_objects})
                messages.error(
                    request,
                    f'ไม่สามารถลบ Tenant {tenant_name} ได้: ' + ', '.join(blocked[:12]),
                )
            except Exception as exc:
                messages.error(request, f'ลบ Tenant ไม่สำเร็จ: {exc}')
'''


def main():
    if not VIEWS.exists():
        print(f'Missing {VIEWS}', file=sys.stderr)
        sys.exit(1)

    text = VIEWS.read_text(encoding='utf-8')
    backup = VIEWS.with_suffix('.py.bak_tenant_delete')
    backup.write_text(text, encoding='utf-8')
    print(f'Backup: {backup}')

    if 'def purge_tenant_completely(' not in text:
        # Insert wipe helpers just before tenants_view
        if 'def tenants_view(' not in text:
            print('tenants_view not found', file=sys.stderr)
            sys.exit(1)
        text = text.replace('def tenants_view(', WIPE_FUNCS + '\ndef tenants_view(', 1)
        print('Inserted wipe_tenant_business_data / purge_tenant_completely')
    else:
        print('purge_tenant_completely already present')

    pattern = re.compile(
        r"        elif action == 'delete':\n"
        r"            tenant_id = request\.POST\.get\('tenant_id'\)\n"
        r"            tenant = get_object_or_404\(Tenant, pk=tenant_id\)\n"
        r"            tenant_name = tenant\.name\n"
        r"            tenant\.delete\(\)\n"
        r"            messages\.success\(request, f'ลบ Tenant \{tenant_name\} แล้ว'\)\n",
    )
    # Also match ASCII-ish success message variants
    pattern2 = re.compile(
        r"        elif action == 'delete':\n"
        r"(?:.*\n){1,6}?"
        r"            tenant\.delete\(\)\n"
        r"            messages\.success\(request, .*?\n",
        re.MULTILINE,
    )

    if pattern.search(text):
        text = pattern.sub(NEW_DELETE, text, count=1)
        print('Replaced delete block (exact match)')
    elif 'purge_tenant_completely(tenant)' in text and "elif action == 'delete':" in text:
        print('Delete block already patched')
    elif pattern2.search(text):
        text = pattern2.sub(NEW_DELETE, text, count=1)
        print('Replaced delete block (flexible match)')
    else:
        print('WARNING: could not find simple tenant.delete() block — inserting helper only', file=sys.stderr)
        # Fall through — helpers still help if user switches manually

    VIEWS.write_text(text, encoding='utf-8')

    # Verify
    snippet = Path('/var/www/accounting_3/accounting/views.py').read_text(encoding='utf-8')
    if 'purge_tenant_completely(tenant)' in snippet:
        print('OK: views.py now calls purge_tenant_completely')
    elif 'tenant.delete()' in snippet.split("action == 'delete'")[1][:400]:
        print('FAIL: delete still uses bare tenant.delete()', file=sys.stderr)
        sys.exit(2)
    print('Done. Restart the web process now.')


if __name__ == '__main__':
    main()
