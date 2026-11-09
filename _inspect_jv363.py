
import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()
from decimal import Decimal
from accounting.models import Journal, JournalLine, Purchase, PaymentVoucher
from django.db.models import Q

for no in ('JV00362', 'JV00363'):
    js = list(Journal.objects.filter(entry_no=no).select_related('tenant'))
    print('===', no, 'count', len(js))
    for j in js:
        print(' id', j.id, 'tenant', j.tenant.slug if j.tenant else None,
              'date', j.jdate, 'posted', j.is_posted,
              'ref_type', j.ref_type, 'ref_id', j.ref_id,
              'desc', (j.description or '')[:80])
        for line in j.lines.select_related('account').all():
            print('  line', line.account.code, line.account.name,
                  'Dr', line.debit, 'Cr', line.credit, (line.description or '')[:40])
        # find reverse of this journal
        rev = Journal.objects.filter(tenant=j.tenant, ref_type='reverse_entry', ref_id=str(j.id))
        print('  reverses_of_this', list(rev.values_list('entry_no', 'id', 'jdate')))
        # if this is reverse, find original
        if j.ref_type == 'reverse_entry' and j.ref_id:
            orig = Journal.objects.filter(pk=j.ref_id).first()
            print('  original', orig.entry_no if orig else None, orig.id if orig else None)
        # linked purchases
        purchases = Purchase.objects.filter(tenant=j.tenant).filter(
            Q(journal_id=j.id) | Q(payment_journal_id=j.id)
        )
        print('  purchases', [(p.purchase_no, p.status, p.vat_amount, p.invoice_no, p.invoice_date) for p in purchases])
        pvs = PaymentVoucher.objects.filter(tenant=j.tenant, journal_id=j.id)
        print('  pvs', [(v.voucher_no, v.status, v.vat_amount, v.claim_vat) for v in pvs])
