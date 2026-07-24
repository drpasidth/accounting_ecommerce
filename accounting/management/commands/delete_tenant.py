"""
Force-delete a tenant and all related business data (respects PROTECT FKs).

Usage on server:
  cd /var/www/accounting_3
  source venv/bin/activate
  python manage.py delete_tenant THE_SLUG --yes
"""

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import ProtectedError


class Command(BaseCommand):
    help = 'Delete a tenant and all related data (invoices, journals, accounts, …)'

    def add_arguments(self, parser):
        parser.add_argument('slug', help='Tenant URL slug to delete')
        parser.add_argument(
            '--yes',
            action='store_true',
            help='Skip interactive confirmation',
        )

    def handle(self, *args, **options):
        from accounting.models import Tenant

        slug = (options['slug'] or '').strip()
        tenant = Tenant.objects.filter(slug=slug).first()
        if not tenant:
            raise CommandError(f'Tenant slug "{slug}" not found')

        if not options['yes']:
            confirm = input(f'Type "{slug}" to permanently delete tenant "{tenant.name}": ').strip()
            if confirm != slug:
                raise CommandError('Aborted — confirmation did not match')

        name = tenant.name
        try:
            with transaction.atomic():
                self._wipe(tenant)
                tenant.delete()
        except ProtectedError as exc:
            blocked = sorted({obj.__class__.__name__ for obj in exc.protected_objects})
            raise CommandError(
                'Still protected by: ' + ', '.join(blocked[:20])
            ) from exc

        self.stdout.write(self.style.SUCCESS(f'Deleted tenant {name} ({slug})'))

    def _wipe(self, tenant):
        from accounting.models import (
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

        # JournalLine.account is PROTECT — clear lines before accounts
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
