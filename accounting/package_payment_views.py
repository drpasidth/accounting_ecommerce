"""Package upgrade payment (PromptPay QR + slip) and superuser approval."""

from datetime import timedelta
from pathlib import Path
import mimetypes
import uuid

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.files.base import ContentFile
from django.http import FileResponse, Http404, HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.text import get_valid_filename
from django.views.decorators.http import require_GET, require_http_methods

from .mail_notify import (
    notify_applicant_package_payment_result,
    notify_superusers_package_payment,
)
from .models import AppSetting, Package, PackagePayment
from .permissions import invalidate_tenant_permissions, sync_tenant_package_permissions
from .promptpay import promptpay_qr_data_uri
from .views import tenant_redirect
from .activity_log import CAT_PACKAGE, log_activity
from .package_rules import (
    BILLING_UPGRADE_DIFF,
    can_select_package,
    resolve_billing,
)

ALLOWED_SLIP_EXT = {'.png', '.jpg', '.jpeg', '.gif', '.webp', '.bmp', '.pdf'}
MAX_SLIP_BYTES = 15 * 1024 * 1024


def _tenant_access_ok(request, tenant):
    if not tenant:
        return False
    if request.user.is_superuser:
        return True
    profile = getattr(request.user, 'profile', None)
    return bool(profile and profile.tenant_id == tenant.id)


def _ensure_slip_storage_dir():
    path = Path(settings.MEDIA_ROOT) / 'package_slips'
    path.mkdir(parents=True, exist_ok=True)
    return path


def _store_payment_slip(payment, uploaded_file):
    """Persist slip bytes to MEDIA_ROOT with a unique name; verify file exists."""
    _ensure_slip_storage_dir()
    data = b''.join(chunk for chunk in uploaded_file.chunks())
    if not data:
        raise ValueError('ไฟล์สลิปว่างเปล่า')
    if len(data) > MAX_SLIP_BYTES:
        raise ValueError('ไฟล์สลิปใหญ่เกิน 15MB')

    original = get_valid_filename(Path(getattr(uploaded_file, 'name', '') or 'slip.png').name)
    ext = Path(original).suffix.lower()
    if ext not in ALLOWED_SLIP_EXT:
        raise ValueError('รองรับเฉพาะไฟล์รูปภาพหรือ PDF (png, jpg, gif, webp, bmp, pdf)')

    tenant_id = payment.tenant_id or 'x'
    basename = f't{tenant_id}_{uuid.uuid4().hex}{ext}'

    if payment.slip:
        try:
            payment.slip.delete(save=False)
        except Exception:
            pass

    # Basename only — FileField.upload_to adds package_slips/%Y/%m/
    payment.slip.save(basename, ContentFile(data), save=False)
    if not payment.slip or not payment.slip.storage.exists(payment.slip.name):
        raise ValueError('บันทึกไฟล์สลิปไม่สำเร็จ กรุณาลองใหม่')
    return payment.slip.name


def _can_view_payment_slip(request, payment):
    if request.user.is_superuser:
        return True
    return _tenant_access_ok(request, payment.tenant)


def _apply_paid_package(tenant, package, *, extend_period=True):
    """
    Assign package after payment approval.

    - extend_period=True (default renew / new cycle): extend expiry by subscription days
    - extend_period=False (mid-cycle upgrade paying difference): keep current expiry, only change package
    """
    from datetime import datetime, time

    now = timezone.now()
    local_today = timezone.localdate()

    if extend_period:
        days = package.billing_period_days() or 365
        existing = tenant.package_expiry_local_date()
        if existing and existing >= local_today:
            base_date = existing
        else:
            base_date = local_today
        last_valid_day = base_date + timedelta(days=days)
        expire_at = timezone.make_aware(
            datetime.combine(last_valid_day + timedelta(days=1), time.min)
        )
        tenant.trial_ends_at = expire_at
        tenant.package_started_at = now
        tenant.expiry_warn_14d_sent_for = None
        tenant.lock_warn_sent_for = None

    tenant.package = package
    if package and getattr(package, 'is_free_tier', False):
        tenant.has_used_starter = True
    if not tenant.is_active:
        tenant.is_active = True
    tenant.save()
    sync_tenant_package_permissions(tenant)
    invalidate_tenant_permissions(tenant)


def _billing_context():
    app = AppSetting.get_singleton()
    return {
        'billing_company_name': app.billing_company_name or app.app_title,
        'billing_address': app.billing_address,
        'billing_tax_id': app.billing_tax_id,
        'promptpay_id': app.promptpay_id,
        'promptpay_account_name': app.promptpay_account_name,
    }


@login_required
@require_GET
def package_payment_slip_view(request, payment_id):
    """Authenticated slip download/view (avoids broken public /media/ links)."""
    payment = get_object_or_404(PackagePayment.objects.select_related('tenant'), pk=payment_id)
    if not _can_view_payment_slip(request, payment):
        return HttpResponseForbidden('ไม่มีสิทธิ์ดูสลิป')
    if not payment.slip:
        raise Http404('ไม่มีไฟล์สลิป')
    if not payment.slip_file_exists():
        raise Http404('ไม่พบไฟล์สลิปบนเซิร์ฟเวอร์ — กรุณาอัปโหลดใหม่')

    content_type, _ = mimetypes.guess_type(payment.slip.name)
    response = FileResponse(
        payment.slip.open('rb'),
        content_type=content_type or 'application/octet-stream',
    )
    filename = Path(payment.slip.name).name
    response['Content-Disposition'] = f'inline; filename="{filename}"'
    return response


@login_required
@require_http_methods(['GET', 'POST'])
def package_payment_view(request, package_id):
    """PromptPay QR payment page + slip upload for package upgrade/renew."""
    tenant = getattr(request, 'tenant', None)
    if not _tenant_access_ok(request, tenant):
        return HttpResponseForbidden('ไม่มีสิทธิ์เข้าถึง')

    package = get_object_or_404(Package, pk=package_id, is_active=True)
    allowed, reason = can_select_package(tenant, package)
    if not allowed:
        messages.error(request, reason)
        return tenant_redirect(request, 'accounting:package_renew')

    billing_info = resolve_billing(tenant, package)
    amount = billing_info['amount']
    billing = _billing_context()

    payment = (
        PackagePayment.objects.filter(
            tenant=tenant,
            package=package,
            status__in=[
                PackagePayment.STATUS_PENDING_PAYMENT,
                PackagePayment.STATUS_PENDING_APPROVAL,
            ],
        )
        .order_by('-id')
        .first()
    )
    if payment is None:
        payment = PackagePayment.objects.create(
            tenant=tenant,
            user=request.user,
            package=package,
            amount=amount,
            list_price=billing_info['list_price'],
            credit_amount=billing_info['credit'],
            billing_kind=billing_info['billing_kind'],
            status=PackagePayment.STATUS_PENDING_PAYMENT,
        )
    elif payment.status == PackagePayment.STATUS_PENDING_PAYMENT:
        changed = False
        for field, value in (
            ('amount', amount),
            ('list_price', billing_info['list_price']),
            ('credit_amount', billing_info['credit']),
            ('billing_kind', billing_info['billing_kind']),
        ):
            if getattr(payment, field) != value:
                setattr(payment, field, value)
                changed = True
        if changed:
            payment.save(update_fields=['amount', 'list_price', 'credit_amount', 'billing_kind'])

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'upload_slip':
            slip = request.FILES.get('slip')
            note = (request.POST.get('note') or '').strip()[:500]
            if not slip:
                messages.error(request, 'กรุณาอัปโหลดสลิปโอนเงิน')
            else:
                try:
                    stored = _store_payment_slip(payment, slip)
                except ValueError as exc:
                    messages.error(request, str(exc))
                except Exception as exc:
                    messages.error(request, f'อัปโหลดสลิปไม่สำเร็จ: {exc}')
                else:
                    payment.note = note
                    payment.status = PackagePayment.STATUS_PENDING_APPROVAL
                    payment.submitted_at = timezone.now()
                    payment.user = request.user
                    payment.amount = amount
                    payment.list_price = billing_info['list_price']
                    payment.credit_amount = billing_info['credit']
                    payment.billing_kind = billing_info['billing_kind']
                    payment.save()
                    if not payment.slip_file_exists():
                        messages.error(request, 'บันทึกสลิปไม่สำเร็จ (ไฟล์ไม่พบบนเซิร์ฟเวอร์) กรุณาลองใหม่')
                        return tenant_redirect(request, 'accounting:package_payment', package.id)
                    mailed = notify_superusers_package_payment(payment=payment, request=request)
                    log_activity(
                        tenant=tenant,
                        user=request.user,
                        category=CAT_PACKAGE,
                        action='package.slip_upload',
                        object_type='PackagePayment',
                        object_id=payment.pk,
                        object_label=package.name,
                        detail=f'amount={payment.amount} kind={payment.billing_kind} file={stored}',
                        request=request,
                    )
                    messages.success(
                        request,
                        'อัปโหลดสลิปแล้ว — รอผู้ดูแลอนุมัติ'
                        + ('' if mailed else ' (แจ้งผู้ดูแลอาจส่งอีเมลไม่สำเร็จ)'),
                    )
                    return tenant_redirect(request, 'accounting:package_renew')

    qr_data_uri = ''
    qr_error = ''
    if billing['promptpay_id'] and amount > 0:
        try:
            qr_data_uri = promptpay_qr_data_uri(billing['promptpay_id'], amount)
        except Exception as exc:
            qr_error = str(exc)
    elif not billing['promptpay_id']:
        qr_error = 'ยังไม่ได้ตั้งค่า PromptPay ID (Super Admin → ตั้งค่าบริษัท)'
    elif amount <= 0:
        qr_error = 'ยอดชำระเป็นศูนย์ — ติดต่อผู้ดูแลระบบ'

    slip_ok = payment.slip_file_exists() if payment.slip else False
    return render(request, 'accounting/package_payment.html', {
        'section': 'renew',
        'package': package,
        'payment': payment,
        'amount': amount,
        'billing_info': billing_info,
        'current_package': tenant.package,
        'expiry_date': tenant.package_expiry_local_date(),
        'period_days': package.billing_period_days(),
        'qr_data_uri': qr_data_uri,
        'qr_error': qr_error,
        'slip_ok': slip_ok,
        **billing,
    })


@login_required
@require_http_methods(['GET', 'POST'])
def package_payments_admin_view(request):
    """Superuser: approve/reject package payment slips."""
    if not request.user.is_superuser:
        return HttpResponseForbidden('เฉพาะ Superuser')

    if request.method == 'POST':
        payment = get_object_or_404(PackagePayment, pk=request.POST.get('payment_id'))
        action = request.POST.get('action')
        admin_note = (request.POST.get('admin_note') or '').strip()[:500]
        if action == 'approve' and payment.status == PackagePayment.STATUS_PENDING_APPROVAL:
            payment.status = PackagePayment.STATUS_APPROVED
            payment.admin_note = admin_note
            payment.reviewed_at = timezone.now()
            payment.reviewed_by = request.user
            payment.save()
            extend = payment.billing_kind != BILLING_UPGRADE_DIFF
            _apply_paid_package(payment.tenant, payment.package, extend_period=extend)
            notify_applicant_package_payment_result(payment=payment, approved=True)
            log_activity(
                tenant=payment.tenant,
                user=request.user,
                category=CAT_PACKAGE,
                action='package.payment_approve',
                object_type='PackagePayment',
                object_id=payment.pk,
                object_label=payment.package.name,
                detail=f'expiry={payment.tenant.package_expiry_local_date()} kind={payment.billing_kind}',
                request=request,
            )
            messages.success(
                request,
                f'อนุมัติแล้ว — {payment.tenant.name} ได้แพ็กเกจ {payment.package.name}'
                + (' (อัปเกรดส่วนต่าง — คงวันหมดอายุเดิม)' if not extend else ''),
            )
        elif action == 'reject' and payment.status == PackagePayment.STATUS_PENDING_APPROVAL:
            payment.status = PackagePayment.STATUS_REJECTED
            payment.admin_note = admin_note
            payment.reviewed_at = timezone.now()
            payment.reviewed_by = request.user
            payment.save(update_fields=['status', 'admin_note', 'reviewed_at', 'reviewed_by'])
            notify_applicant_package_payment_result(payment=payment, approved=False)
            log_activity(
                tenant=payment.tenant,
                user=request.user,
                category=CAT_PACKAGE,
                action='package.payment_reject',
                object_type='PackagePayment',
                object_id=payment.pk,
                object_label=payment.package.name,
                detail=admin_note,
                request=request,
            )
            messages.success(request, f'ปฏิเสธการชำระของ {payment.tenant.name} แล้ว')
        return redirect('package_payments_admin')

    pending = (
        PackagePayment.objects.filter(status=PackagePayment.STATUS_PENDING_APPROVAL)
        .select_related('tenant', 'package', 'user')
        .order_by('submitted_at', 'id')
    )
    recent = (
        PackagePayment.objects.exclude(status=PackagePayment.STATUS_PENDING_APPROVAL)
        .select_related('tenant', 'package', 'user', 'reviewed_by')
        .order_by('-reviewed_at', '-id')[:30]
    )
    return render(request, 'accounting/package_payments_admin.html', {
        'pending': pending,
        'recent': recent,
    })
