from datetime import date
from decimal import Decimal

from django.db.models import Count, Q, Sum
from django.db.models.functions import TruncMonth

from .models import Invoice, InvoiceItem, OnlineOrder, Purchase

AGING_BUCKETS = [
    ('current', 'ยังไม่ครบกำหนด'),
    ('1_30', '1–30 วัน'),
    ('31_60', '31–60 วัน'),
    ('61_90', '61–90 วัน'),
    ('over_90', 'เกิน 90 วัน'),
]


def aging_bucket(due_date, as_of=None):
    as_of = as_of or date.today()
    days = (as_of - due_date).days
    if days < 0:
        return 'current'
    if days <= 30:
        return '1_30'
    if days <= 60:
        return '31_60'
    if days <= 90:
        return '61_90'
    return 'over_90'


def _empty_buckets():
    return {key: Decimal('0.00') for key, _ in AGING_BUCKETS}


def _filter_invoices(tenant, fiscal_year=None):
    qs = Invoice.objects.filter(tenant=tenant, status='issued').select_related('customer')
    if fiscal_year:
        qs = qs.filter(idate__gte=fiscal_year.start_date, idate__lte=fiscal_year.end_date)
    return qs


def _filter_purchases(tenant, fiscal_year=None):
    qs = Purchase.objects.filter(tenant=tenant, status='issued').select_related('supplier')
    if fiscal_year:
        qs = qs.filter(pdate__gte=fiscal_year.start_date, pdate__lte=fiscal_year.end_date)
    return qs


def build_ar_aging_report(tenant, fiscal_year=None, as_of=None):
    as_of = as_of or date.today()
    bucket_totals = _empty_buckets()
    customers = {}
    detail_rows = []

    for invoice in _filter_invoices(tenant, fiscal_year).order_by('due_date', 'inv_no'):
        bucket = aging_bucket(invoice.due_date, as_of)
        bucket_totals[bucket] += invoice.total
        days_overdue = max(0, (as_of - invoice.due_date).days)
        detail_rows.append({
            'doc_no': invoice.inv_no,
            'doc_date': invoice.idate,
            'due_date': invoice.due_date,
            'party': invoice.customer,
            'party_label': invoice.customer.name,
            'amount': invoice.total,
            'bucket': bucket,
            'bucket_label': dict(AGING_BUCKETS)[bucket],
            'days_overdue': days_overdue,
        })
        party_id = invoice.customer_id
        if party_id not in customers:
            customers[party_id] = {
                'party': invoice.customer,
                'party_label': invoice.customer.name,
                'buckets': _empty_buckets(),
                'total': Decimal('0.00'),
            }
        customers[party_id]['buckets'][bucket] += invoice.total
        customers[party_id]['total'] += invoice.total

    summary_rows = sorted(customers.values(), key=lambda row: row['total'], reverse=True)
    return {
        'bucket_totals': bucket_totals,
        'bucket_labels': AGING_BUCKETS,
        'summary_rows': summary_rows,
        'detail_rows': detail_rows,
        'grand_total': sum(bucket_totals.values(), Decimal('0.00')),
        'as_of': as_of,
    }


def build_ap_aging_report(tenant, fiscal_year=None, as_of=None):
    as_of = as_of or date.today()
    bucket_totals = _empty_buckets()
    suppliers = {}
    detail_rows = []

    for purchase in _filter_purchases(tenant, fiscal_year).order_by('due_date', 'pur_no'):
        bucket = aging_bucket(purchase.due_date, as_of)
        bucket_totals[bucket] += purchase.total
        days_overdue = max(0, (as_of - purchase.due_date).days)
        detail_rows.append({
            'doc_no': purchase.pur_no,
            'doc_date': purchase.pdate,
            'due_date': purchase.due_date,
            'party': purchase.supplier,
            'party_label': purchase.supplier.name,
            'amount': purchase.total,
            'bucket': bucket,
            'bucket_label': dict(AGING_BUCKETS)[bucket],
            'days_overdue': days_overdue,
        })
        party_id = purchase.supplier_id
        if party_id not in suppliers:
            suppliers[party_id] = {
                'party': purchase.supplier,
                'party_label': purchase.supplier.name,
                'buckets': _empty_buckets(),
                'total': Decimal('0.00'),
            }
        suppliers[party_id]['buckets'][bucket] += purchase.total
        suppliers[party_id]['total'] += purchase.total

    summary_rows = sorted(suppliers.values(), key=lambda row: row['total'], reverse=True)
    return {
        'bucket_totals': bucket_totals,
        'bucket_labels': AGING_BUCKETS,
        'summary_rows': summary_rows,
        'detail_rows': detail_rows,
        'grand_total': sum(bucket_totals.values(), Decimal('0.00')),
        'as_of': as_of,
    }


def _invoice_date_filter(qs, start_date=None, end_date=None, fiscal_year=None):
    if fiscal_year:
        qs = qs.filter(idate__gte=fiscal_year.start_date, idate__lte=fiscal_year.end_date)
    if start_date:
        qs = qs.filter(idate__gte=start_date)
    if end_date:
        qs = qs.filter(idate__lte=end_date)
    return qs


def build_sales_by_customer(tenant, fiscal_year=None, start_date=None, end_date=None):
    qs = Invoice.objects.filter(tenant=tenant).select_related('customer')
    qs = _invoice_date_filter(qs, start_date, end_date, fiscal_year)
    rows = (
        qs.values('customer_id', 'customer__name', 'customer__code')
        .annotate(invoice_count=Count('id'), total=Sum('total'))
        .order_by('-total')
    )
    result = []
    grand_total = Decimal('0.00')
    for row in rows:
        amount = row['total'] or Decimal('0.00')
        grand_total += amount
        result.append({
            'code': row['customer__code'] or '—',
            'name': row['customer__name'] or '—',
            'invoice_count': row['invoice_count'],
            'total': amount,
        })
    return result, grand_total


def build_sales_by_product(tenant, fiscal_year=None, start_date=None, end_date=None):
    qs = InvoiceItem.objects.filter(invoice__tenant=tenant).select_related('invoice', 'product')
    if fiscal_year:
        qs = qs.filter(
            invoice__idate__gte=fiscal_year.start_date,
            invoice__idate__lte=fiscal_year.end_date,
        )
    if start_date:
        qs = qs.filter(invoice__idate__gte=start_date)
    if end_date:
        qs = qs.filter(invoice__idate__lte=end_date)

    product_rows = {}
    for item in qs:
        key = item.product_id or f'desc:{item.description}'
        if key not in product_rows:
            product_rows[key] = {
                'code': item.product.code if item.product else '—',
                'name': item.product.name if item.product else item.description,
                'qty': Decimal('0.00'),
                'total': Decimal('0.00'),
            }
        product_rows[key]['qty'] += item.qty
        product_rows[key]['total'] += item.amount

    result = sorted(product_rows.values(), key=lambda row: row['total'], reverse=True)
    grand_total = sum(row['total'] for row in result)
    return result, grand_total


def build_sales_by_month(tenant, fiscal_year=None, start_date=None, end_date=None):
    qs = Invoice.objects.filter(tenant=tenant)
    qs = _invoice_date_filter(qs, start_date, end_date, fiscal_year)
    rows = (
        qs.annotate(month=TruncMonth('idate'))
        .values('month')
        .annotate(invoice_count=Count('id'), total=Sum('total'))
        .order_by('month')
    )
    th_months = ['ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.', 'ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.']
    result = []
    grand_total = Decimal('0.00')
    for row in rows:
        month_date = row['month']
        if not month_date:
            continue
        amount = row['total'] or Decimal('0.00')
        grand_total += amount
        result.append({
            'label': f"{th_months[month_date.month - 1]} {month_date.year + 543}",
            'month': month_date,
            'invoice_count': row['invoice_count'],
            'total': amount,
        })
    return result, grand_total


def _th_month_label(month_date):
    th_months = ['ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.', 'ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.']
    return f"{th_months[month_date.month - 1]} {month_date.year + 543}"


def online_invoice_id_set(tenant):
    """Invoice IDs that originated from approved ecommerce orders."""
    ids = set(
        OnlineOrder.objects.filter(tenant=tenant, approved_invoice_id__isnull=False)
        .values_list('approved_invoice_id', flat=True)
    )
    extra = Invoice.objects.filter(tenant=tenant).filter(
        Q(journal__ref_type='online_sale') | Q(note__startswith='Online order ')
    ).values_list('id', flat=True)
    ids.update(extra)
    return ids


def _ecommerce_invoice_qs(tenant, fiscal_year=None, start_date=None, end_date=None):
    online_ids = online_invoice_id_set(tenant)
    qs = Invoice.objects.filter(tenant=tenant, pk__in=online_ids).select_related('customer')
    return _invoice_date_filter(qs, start_date, end_date, fiscal_year)


def _ecommerce_invoice_item_qs(tenant, fiscal_year=None, start_date=None, end_date=None):
    online_ids = online_invoice_id_set(tenant)
    qs = InvoiceItem.objects.filter(
        invoice__tenant=tenant,
        invoice_id__in=online_ids,
    ).select_related('invoice', 'product')
    if fiscal_year:
        qs = qs.filter(
            invoice__idate__gte=fiscal_year.start_date,
            invoice__idate__lte=fiscal_year.end_date,
        )
    if start_date:
        qs = qs.filter(invoice__idate__gte=start_date)
    if end_date:
        qs = qs.filter(invoice__idate__lte=end_date)
    return qs


def build_ecommerce_sales_summary(tenant, fiscal_year=None, start_date=None, end_date=None):
    invoices = _ecommerce_invoice_qs(tenant, fiscal_year, start_date, end_date)
    invoice_count = invoices.count()
    total = invoices.aggregate(s=Sum('total'))['s'] or Decimal('0.00')
    vat = invoices.aggregate(s=Sum('vat'))['s'] or Decimal('0.00')
    month_rows, _ = build_ecommerce_sales_by_month(tenant, fiscal_year, start_date, end_date)
    product_rows, _ = build_ecommerce_sales_by_product(tenant, fiscal_year, start_date, end_date)
    customer_rows, _ = build_ecommerce_sales_by_customer(tenant, fiscal_year, start_date, end_date)
    pending_orders = OnlineOrder.objects.filter(
        tenant=tenant,
        status__in=[OnlineOrder.STATUS_PENDING, OnlineOrder.STATUS_PENDING_APPROVAL],
    ).count()
    return {
        'invoice_count': invoice_count,
        'total': total,
        'vat': vat,
        'pending_orders': pending_orders,
        'month_rows': month_rows,
        'top_products': product_rows[:10],
        'top_customers': customer_rows[:10],
    }


def build_ecommerce_sales_by_customer(tenant, fiscal_year=None, start_date=None, end_date=None):
    qs = _ecommerce_invoice_qs(tenant, fiscal_year, start_date, end_date)
    rows = (
        qs.values('customer_id', 'customer__name', 'customer__code')
        .annotate(invoice_count=Count('id'), total=Sum('total'))
        .order_by('-total')
    )
    result = []
    grand_total = Decimal('0.00')
    for row in rows:
        amount = row['total'] or Decimal('0.00')
        grand_total += amount
        result.append({
            'code': row['customer__code'] or '—',
            'name': row['customer__name'] or '—',
            'invoice_count': row['invoice_count'],
            'total': amount,
        })
    return result, grand_total


def build_ecommerce_sales_by_product(tenant, fiscal_year=None, start_date=None, end_date=None):
    qs = _ecommerce_invoice_item_qs(tenant, fiscal_year, start_date, end_date)
    product_rows = {}
    for item in qs:
        key = item.product_id or f'desc:{item.description}'
        if key not in product_rows:
            product_rows[key] = {
                'code': item.product.code if item.product else '—',
                'name': item.product.name if item.product else item.description,
                'qty': Decimal('0.00'),
                'total': Decimal('0.00'),
            }
        product_rows[key]['qty'] += item.qty
        product_rows[key]['total'] += item.amount
    result = sorted(product_rows.values(), key=lambda row: row['total'], reverse=True)
    grand_total = sum((row['total'] for row in result), Decimal('0.00'))
    return result, grand_total


def build_ecommerce_sales_by_month(tenant, fiscal_year=None, start_date=None, end_date=None):
    qs = _ecommerce_invoice_qs(tenant, fiscal_year, start_date, end_date)
    rows = (
        qs.annotate(month=TruncMonth('idate'))
        .values('month')
        .annotate(invoice_count=Count('id'), total=Sum('total'))
        .order_by('month')
    )
    result = []
    grand_total = Decimal('0.00')
    for row in rows:
        month_date = row['month']
        if not month_date:
            continue
        amount = row['total'] or Decimal('0.00')
        grand_total += amount
        result.append({
            'label': _th_month_label(month_date),
            'month': month_date,
            'invoice_count': row['invoice_count'],
            'total': amount,
        })
    return result, grand_total


def build_ecommerce_sales_product_month_matrix(tenant, fiscal_year=None, start_date=None, end_date=None):
    """Pivot: product rows × sales month columns."""
    qs = _ecommerce_invoice_item_qs(tenant, fiscal_year, start_date, end_date)
    month_keys = []
    month_labels = {}
    product_map = {}

    for item in qs.iterator():
        idate = item.invoice.idate
        if not idate:
            continue
        month_key = (idate.year, idate.month)
        if month_key not in month_labels:
            month_date = date(idate.year, idate.month, 1)
            month_labels[month_key] = _th_month_label(month_date)
            month_keys.append(month_key)
        prod_key = item.product_id or f'desc:{item.description}'
        if prod_key not in product_map:
            product_map[prod_key] = {
                'code': item.product.code if item.product else '—',
                'name': item.product.name if item.product else item.description,
                'amounts': {},
                'qty': Decimal('0.00'),
                'total': Decimal('0.00'),
            }
        row = product_map[prod_key]
        row['amounts'][month_key] = (row['amounts'].get(month_key, Decimal('0.00')) + item.amount)
        row['qty'] += item.qty
        row['total'] += item.amount

    month_keys = sorted(month_keys)
    columns = [{'key': key, 'label': month_labels[key]} for key in month_keys]
    rows = []
    for product in sorted(product_map.values(), key=lambda r: r['total'], reverse=True):
        cells = []
        for key in month_keys:
            cells.append(product['amounts'].get(key, Decimal('0.00')))
        rows.append({
            'code': product['code'],
            'name': product['name'],
            'qty': product['qty'],
            'cells': cells,
            'total': product['total'],
        })
    column_totals = []
    for idx in range(len(month_keys)):
        column_totals.append(sum((row['cells'][idx] for row in rows), Decimal('0.00')))
    grand_total = sum((row['total'] for row in rows), Decimal('0.00'))
    return {
        'columns': columns,
        'rows': rows,
        'column_totals': column_totals,
        'grand_total': grand_total,
    }


def build_ecommerce_online_orders(tenant, fiscal_year=None, start_date=None, end_date=None, status=None):
    """List online orders for ecommerce sales report."""
    qs = (
        OnlineOrder.objects.filter(tenant=tenant)
        .select_related('approved_invoice', 'approved_by')
        .prefetch_related('items')
        .order_by('-created_at', '-id')
    )
    if fiscal_year:
        qs = qs.filter(
            created_at__date__gte=fiscal_year.start_date,
            created_at__date__lte=fiscal_year.end_date,
        )
    if start_date:
        qs = qs.filter(created_at__date__gte=start_date)
    if end_date:
        qs = qs.filter(created_at__date__lte=end_date)
    if status:
        qs = qs.filter(status=status)

    rows = []
    grand_total = Decimal('0.00')
    for order in qs:
        amount = Decimal(order.total or Decimal('0.00'))
        grand_total += amount
        item_count = order.items.count()
        rows.append({
            'id': order.id,
            'order_no': order.order_no,
            'created_at': order.created_at,
            'customer_name': order.customer_name or '—',
            'customer_phone': order.customer_phone or '—',
            'status': order.status,
            'status_label': order.get_status_display(),
            'item_count': item_count,
            'total': amount,
            'has_payment_slip': bool(order.payment_slip),
            'payment_note': order.payment_note or '',
            'approved_invoice_no': (
                order.approved_invoice.inv_no if order.approved_invoice_id else ''
            ),
            'approved_invoice_id': order.approved_invoice_id,
            'approved_at': order.approved_at,
        })
    return rows, grand_total


def build_analysis_hub_summary(tenant, fiscal_year=None):
    from .services import dashboard_metrics

    metrics = dashboard_metrics(fiscal_year, tenant=tenant)
    ar_report = build_ar_aging_report(tenant, fiscal_year=fiscal_year)
    ap_report = build_ap_aging_report(tenant, fiscal_year=fiscal_year)
    overdue_ar = (
        ar_report['bucket_totals']['1_30']
        + ar_report['bucket_totals']['31_60']
        + ar_report['bucket_totals']['61_90']
        + ar_report['bucket_totals']['over_90']
    )
    overdue_ap = (
        ap_report['bucket_totals']['1_30']
        + ap_report['bucket_totals']['31_60']
        + ap_report['bucket_totals']['61_90']
        + ap_report['bucket_totals']['over_90']
    )
    return {
        'metrics': metrics,
        'ar_open_total': ar_report['grand_total'],
        'ap_open_total': ap_report['grand_total'],
        'ar_overdue_total': overdue_ar,
        'ap_overdue_total': overdue_ap,
        'open_ar_count': len(ar_report['detail_rows']),
        'open_ap_count': len(ap_report['detail_rows']),
    }
