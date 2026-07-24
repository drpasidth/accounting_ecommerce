#!/usr/bin/env python3
"""One-shot: delete a tenant by slug with full data wipe. Run on the SERVER.

  cd /var/www/accounting_3 && source venv/bin/activate
  python manage.py shell < /tmp/force_delete_tenant.py
  # or:
  python /tmp/force_delete_tenant.py   # if DJANGO_SETTINGS_MODULE set via manage.py run

Easier:
  cd /var/www/accounting_3 && source venv/bin/activate
  python manage.py shell
  then paste the block below after setting SLUG.
"""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.db import transaction

SLUG = os.environ.get('TENANT_SLUG', '').strip()
if not SLUG:
    raise SystemExit('Set TENANT_SLUG env var, e.g. TENANT_SLUG=myslug python ...')

from accounting.models import (
    Account, Budget, CompanySetting, CreditDebitNote, CreditDebitNoteItem,
    Customer, CustomerDeposit, CustomerDepositApplication, ElectricityBill,
    Employee, FinancialStatementMapping, FiscalYear, FixedAsset, Invoice,
    InvoiceItem, Journal, JournalLine, JobCost, JobOrder, JobOrderEmployee,
    OverheadAllocationLine, OverheadAllocationRun, OverheadPool,
    OverheadPoolAccount, Payment, PayrollPayment, PayrollPeriod, PayrollRecord,
    Product, Purchase, PurchaseItem, Quotation, QuotationItem, Receipt,
    StockMove, Supplier, Tenant, UserFeaturePermission, UserProfile, VendorDeposit,
    VendorDepositApplication, WithholdingTaxCertificate,
)

tenant = Tenant.objects.filter(slug=SLUG).first()
if not tenant:
    raise SystemExit(f'No tenant slug={SLUG}')

tf = {'tenant': tenant}
with transaction.atomic():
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
    name = tenant.name
    tenant.delete()
    print(f'Deleted {name} ({SLUG})')
