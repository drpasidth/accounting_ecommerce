from datetime import date

from django.http import HttpResponse
from django.shortcuts import render

from .analysis_services import (
    AGING_BUCKETS,
    build_analysis_hub_summary,
    build_ap_aging_report,
    build_ar_aging_report,
    build_ecommerce_online_orders,
    build_ecommerce_sales_by_customer,
    build_ecommerce_sales_by_month,
    build_ecommerce_sales_by_product,
    build_ecommerce_sales_product_month_matrix,
    build_ecommerce_sales_summary,
    build_sales_by_customer,
    build_sales_by_month,
    build_sales_by_product,
)
from .services import thb
from .views import _current_fiscal_year_for_request, build_report_context


def _require_tenant(request):
    if not hasattr(request, 'tenant') or not request.tenant:
        return None
    return request.tenant


def _parse_optional_date(value):
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def _analysis_context(request, section, subsection=''):
    tenant = _require_tenant(request)
    if tenant is None:
        return None, HttpResponse('Tenant not found', status=404)
    current_fy = _current_fiscal_year_for_request(request)
    return {
        'section': section,
        'analysis_subsection': subsection,
        'current_fy': current_fy,
        'thb': thb,
        'tenant': tenant,
    }, None


def business_analysis_view(request):
    ctx, error = _analysis_context(request, 'business_analysis', 'hub')
    if error:
        return error
    ctx['summary'] = build_analysis_hub_summary(ctx['tenant'], fiscal_year=ctx['current_fy'])
    return render(request, 'accounting/business_analysis.html', ctx)


def ar_aging_view(request):
    ctx, error = _analysis_context(request, 'business_analysis', 'ar_aging')
    if error:
        return error
    as_of = _parse_optional_date(request.GET.get('as_of')) or date.today()
    ctx['as_of'] = as_of
    ctx['report'] = build_ar_aging_report(ctx['tenant'], fiscal_year=ctx['current_fy'], as_of=as_of)
    ctx['bucket_labels'] = AGING_BUCKETS
    return render(request, 'accounting/ar_aging.html', ctx)


def ap_aging_view(request):
    ctx, error = _analysis_context(request, 'business_analysis', 'ap_aging')
    if error:
        return error
    as_of = _parse_optional_date(request.GET.get('as_of')) or date.today()
    ctx['as_of'] = as_of
    ctx['report'] = build_ap_aging_report(ctx['tenant'], fiscal_year=ctx['current_fy'], as_of=as_of)
    ctx['bucket_labels'] = AGING_BUCKETS
    return render(request, 'accounting/ap_aging.html', ctx)


def sales_analysis_view(request):
    ctx, error = _analysis_context(request, 'business_analysis', 'sales_analysis')
    if error:
        return error
    view_mode = request.GET.get('view', 'customer')
    if view_mode not in ('customer', 'product', 'month'):
        view_mode = 'customer'
    start_date = _parse_optional_date(request.GET.get('start_date'))
    end_date = _parse_optional_date(request.GET.get('end_date'))
    tenant = ctx['tenant']
    fiscal_year = ctx['current_fy']

    if view_mode == 'product':
        rows, grand_total = build_sales_by_product(tenant, fiscal_year, start_date, end_date)
    elif view_mode == 'month':
        rows, grand_total = build_sales_by_month(tenant, fiscal_year, start_date, end_date)
    else:
        rows, grand_total = build_sales_by_customer(tenant, fiscal_year, start_date, end_date)

    ctx.update({
        'view_mode': view_mode,
        'start_date': start_date,
        'end_date': end_date,
        'rows': rows,
        'grand_total': grand_total,
    })
    return render(request, 'accounting/sales_analysis.html', ctx)


def budget_analysis_view(request):
    ctx, error = _analysis_context(request, 'business_analysis', 'budget_analysis')
    if error:
        return error
    tenant = ctx['tenant']
    current_fy = ctx['current_fy']
    use_report_mapping = request.session.get('report_mapping_mode', 'mapping') == 'mapping'
    report_ctx = build_report_context(current_fy, tenant=tenant, use_mapping=use_report_mapping)
    variance_rows = []
    for label, actual, budget, variance in [
        ('รายได้', report_ctx['revenue'], report_ctx['budget_revenue'], report_ctx['var_revenue']),
        ('ต้นทุนขาย', report_ctx['cogs'], report_ctx['budget_cogs'], report_ctx['var_cogs']),
        ('กำไรขั้นต้น', report_ctx['gross_profit'], report_ctx['budget_gross_profit'], report_ctx['var_gross_profit']),
        ('ค่าใช้จ่าย', report_ctx['expenses'], report_ctx['budget_expenses'], report_ctx['var_expenses']),
        ('กำไรสุทธิ', report_ctx['net_profit'], report_ctx['budget_net_profit'], report_ctx['var_net_profit']),
    ]:
        pct = None
        if budget:
            pct = round(float(variance) / float(budget) * 100, 1)
        variance_rows.append({
            'label': label,
            'actual': actual,
            'budget': budget,
            'variance': variance,
            'pct': pct,
        })

    account_rows = []
    for group_label, items in [
        ('รายได้', report_ctx['revenue_items']),
        ('ต้นทุนขาย', report_ctx['cogs_items']),
        ('ค่าใช้จ่าย', report_ctx['expense_items']),
    ]:
        for item in items:
            if not item.get('budget') and not item.get('balance'):
                continue
            account_rows.append({
                'group': group_label,
                'code': item['code'],
                'name': item['name'],
                'actual': item['balance'],
                'budget': item.get('budget', 0),
                'variance': item.get('variance', 0),
            })

    ctx.update({
        'variance_rows': variance_rows,
        'account_rows': account_rows,
        'has_budget': any(row['budget'] for row in variance_rows),
    })
    return render(request, 'accounting/budget_analysis.html', ctx)


def ecommerce_sales_report_view(request):
    from decimal import Decimal

    from .models import OnlineOrder

    ctx, error = _analysis_context(request, 'ecommerce_sales_report', 'ecommerce_sales_report')
    if error:
        return error
    view_mode = request.GET.get('view', 'overview')
    if view_mode not in ('overview', 'product', 'customer', 'matrix', 'orders'):
        view_mode = 'overview'
    start_date = _parse_optional_date(request.GET.get('start_date'))
    end_date = _parse_optional_date(request.GET.get('end_date'))
    status_filter = (request.GET.get('status') or '').strip()
    if status_filter not in {
        OnlineOrder.STATUS_PENDING,
        OnlineOrder.STATUS_PENDING_APPROVAL,
        OnlineOrder.STATUS_APPROVED,
    }:
        status_filter = ''
    tenant = ctx['tenant']
    fiscal_year = ctx['current_fy']

    summary = None
    rows = []
    grand_total = Decimal('0.00')
    matrix = None
    orders = []

    if view_mode == 'product':
        rows, grand_total = build_ecommerce_sales_by_product(tenant, fiscal_year, start_date, end_date)
    elif view_mode == 'customer':
        rows, grand_total = build_ecommerce_sales_by_customer(tenant, fiscal_year, start_date, end_date)
    elif view_mode == 'matrix':
        matrix = build_ecommerce_sales_product_month_matrix(tenant, fiscal_year, start_date, end_date)
        grand_total = matrix['grand_total']
    elif view_mode == 'orders':
        orders, grand_total = build_ecommerce_online_orders(
            tenant, fiscal_year, start_date, end_date, status=status_filter or None,
        )
    else:
        summary = build_ecommerce_sales_summary(tenant, fiscal_year, start_date, end_date)
        rows, grand_total = build_ecommerce_sales_by_month(tenant, fiscal_year, start_date, end_date)

    ctx.update({
        'view_mode': view_mode,
        'start_date': start_date,
        'end_date': end_date,
        'status_filter': status_filter,
        'rows': rows,
        'grand_total': grand_total,
        'summary': summary,
        'matrix': matrix,
        'orders': orders,
    })
    return render(request, 'accounting/ecommerce_sales_report.html', ctx)
