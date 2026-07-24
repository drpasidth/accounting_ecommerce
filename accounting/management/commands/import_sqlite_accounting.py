import sqlite3
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from accounting.models import Account, Customer, Invoice, InvoiceItem, Journal, JournalLine, Payment, Product, Purchase, PurchaseItem, Receipt, StockMove, Supplier


class Command(BaseCommand):
    help = 'Import accounting data from the legacy SQLite database into PostgreSQL.'

    def add_arguments(self, parser):
        parser.add_argument('--sqlite-path', required=True)
        parser.add_argument('--truncate', action='store_true')

    @transaction.atomic
    def handle(self, *args, **options):
        sqlite_path = options['sqlite_path']
        try:
            conn = sqlite3.connect(sqlite_path)
            conn.row_factory = sqlite3.Row
        except Exception as exc:
            raise CommandError(str(exc))

        if options['truncate']:
            Payment.objects.all().delete()
            Receipt.objects.all().delete()
            InvoiceItem.objects.all().delete()
            PurchaseItem.objects.all().delete()
            Invoice.objects.all().delete()
            Purchase.objects.all().delete()
            StockMove.objects.all().delete()
            Product.objects.all().delete()
            Customer.objects.all().delete()
            Supplier.objects.all().delete()
            JournalLine.objects.all().delete()
            Journal.objects.all().delete()
            Account.objects.all().delete()

        self._import_accounts(conn)
        self._import_journals(conn)
        self._import_customers(conn)
        self._import_suppliers(conn)
        self._import_products(conn)
        self._import_stock_moves(conn)
        self._import_invoices(conn)
        self._import_purchases(conn)
        self._import_receipts(conn)
        self._import_payments(conn)
        self.stdout.write(self.style.SUCCESS('Import completed successfully.'))

    def _rows(self, conn, table):
        return conn.execute(f'SELECT * FROM {table}').fetchall()

    def _to_decimal(self, value):
        return Decimal(str(value or 0))

    def _import_accounts(self, conn):
        for row in self._rows(conn, 'accounts'):
            Account.objects.update_or_create(code=row['code'], defaults={'name': row['name'], 'type': row['type'], 'normal': row['normal'], 'parent': row['parent'] or '', 'is_active': bool(row['is_active'])})

    def _import_journals(self, conn):
        for row in self._rows(conn, 'journals'):
            Journal.objects.update_or_create(id=row['id'], defaults={'entry_no': row['entry_no'], 'jdate': row['jdate'], 'description': row['description'], 'ref_type': row['ref_type'] or 'manual', 'ref_id': row['ref_id'] or ''})
        for row in self._rows(conn, 'jlines'):
            JournalLine.objects.update_or_create(id=row['id'], defaults={'journal_id': row['journal_id'], 'account_id': row['account_code'], 'description': row['description'] or '', 'debit': self._to_decimal(row['debit']), 'credit': self._to_decimal(row['credit'])})

    def _import_customers(self, conn):
        for row in self._rows(conn, 'customers'):
            Customer.objects.update_or_create(id=row['id'], defaults={'code': row['code'], 'name': row['name'], 'tax_id': row['tax_id'] or '', 'address': row['address'] or '', 'phone': row['phone'] or '', 'credit_days': row['credit_days'] or 30})

    def _import_suppliers(self, conn):
        for row in self._rows(conn, 'suppliers'):
            Supplier.objects.update_or_create(id=row['id'], defaults={'code': row['code'], 'name': row['name'], 'tax_id': row['tax_id'] or '', 'address': row['address'] or '', 'phone': row['phone'] or '', 'credit_days': row['credit_days'] or 30})

    def _import_products(self, conn):
        for row in self._rows(conn, 'products'):
            Product.objects.update_or_create(id=row['id'], defaults={'code': row['code'], 'name': row['name'], 'unit': row['unit'] or 'ชิ้น', 'cost': self._to_decimal(row['cost']), 'price': self._to_decimal(row['price']), 'qty': self._to_decimal(row['qty']), 'min_qty': self._to_decimal(row['min_qty']), 'is_active': bool(row['is_active'])})

    def _import_stock_moves(self, conn):
        for row in self._rows(conn, 'stock_moves'):
            StockMove.objects.update_or_create(id=row['id'], defaults={'sdate': row['sdate'], 'product_id': row['product_id'], 'move_type': row['move_type'], 'qty': self._to_decimal(row['qty']), 'cost': self._to_decimal(row['cost']), 'ref_type': row['ref_type'] or '', 'ref_id': row['ref_id'] or '', 'note': row['note'] or ''})

    def _import_invoices(self, conn):
        for row in self._rows(conn, 'invoices'):
            Invoice.objects.update_or_create(id=row['id'], defaults={'inv_no': row['inv_no'], 'idate': row['idate'], 'due_date': row['due_date'], 'customer_id': row['customer_id'], 'subtotal': self._to_decimal(row['subtotal']), 'discount': self._to_decimal(row['discount']), 'vat': self._to_decimal(row['vat']), 'total': self._to_decimal(row['total']), 'status': row['status'] or 'issued', 'journal_id': row['journal_id'], 'note': row['note'] or ''})
        for row in self._rows(conn, 'inv_items'):
            InvoiceItem.objects.update_or_create(id=row['id'], defaults={'invoice_id': row['invoice_id'], 'product_id': row['product_id'], 'description': row['description'] or '', 'qty': self._to_decimal(row['qty']), 'price': self._to_decimal(row['price']), 'amount': self._to_decimal(row['amount'])})

    def _import_purchases(self, conn):
        for row in self._rows(conn, 'purchases'):
            Purchase.objects.update_or_create(id=row['id'], defaults={'pur_no': row['pur_no'], 'pdate': row['pdate'], 'due_date': row['due_date'], 'supplier_id': row['supplier_id'], 'subtotal': self._to_decimal(row['subtotal']), 'vat': self._to_decimal(row['vat']), 'total': self._to_decimal(row['total']), 'status': row['status'] or 'issued', 'journal_id': row['journal_id'], 'note': row['note'] or ''})
        for row in self._rows(conn, 'pur_items'):
            PurchaseItem.objects.update_or_create(id=row['id'], defaults={'purchase_id': row['purchase_id'], 'product_id': row['product_id'], 'description': row['description'] or '', 'qty': self._to_decimal(row['qty']), 'cost': self._to_decimal(row['cost']), 'amount': self._to_decimal(row['amount'])})

    def _import_receipts(self, conn):
        for row in self._rows(conn, 'receipts'):
            Receipt.objects.update_or_create(id=row['id'], defaults={'rec_no': row['rec_no'], 'rdate': row['rdate'], 'invoice_id': row['invoice_id'], 'customer_id': row['customer_id'], 'amount': self._to_decimal(row['amount']), 'method': row['method'] or 'โอนเงิน', 'journal_id': row['journal_id'], 'note': row['note'] or ''})

    def _import_payments(self, conn):
        for row in self._rows(conn, 'payments'):
            Payment.objects.update_or_create(id=row['id'], defaults={'pay_no': row['pay_no'], 'pdate': row['pdate'], 'purchase_id': row['purchase_id'], 'supplier_id': row['supplier_id'], 'amount': self._to_decimal(row['amount']), 'method': row['method'] or 'โอนเงิน', 'journal_id': row['journal_id'], 'note': row['note'] or ''})
