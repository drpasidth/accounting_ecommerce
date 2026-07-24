"""Email helpers for package signup approval notifications."""

import logging

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail

logger = logging.getLogger(__name__)
User = get_user_model()


def get_package_signup_notify_emails():
    """Collect notify recipients: AppSetting, env, and active superusers with email."""
    recipients = []
    env_email = getattr(settings, 'PACKAGE_SIGNUP_NOTIFY_EMAIL', '') or ''
    if env_email.strip():
        recipients.append(env_email.strip())
    try:
        from .models import AppSetting
        app = AppSetting.get_singleton()
        if getattr(app, 'notify_email', None):
            recipients.append(app.notify_email.strip())
    except Exception:
        pass
    recipients.extend(
        User.objects.filter(is_superuser=True, is_active=True)
        .exclude(email='')
        .values_list('email', flat=True)
    )
    # unique, preserve order
    seen = set()
    unique = []
    for email in recipients:
        key = email.lower()
        if email and key not in seen:
            seen.add(key)
            unique.append(email)
    return unique


def notify_superusers_package_signup(*, user, tenant, package, request=None):
    """Email superusers that a new package signup needs approval."""
    recipients = get_package_signup_notify_emails()
    if not recipients:
        logger.warning(
            'Package signup notify skipped: no recipient email configured '
            '(set AppSetting.notify_email or superuser.email)'
        )
        return False

    site_url = getattr(settings, 'SITE_URL', '') or ''
    if request is not None and not site_url:
        site_url = request.build_absolute_uri('/').rstrip('/')
    if not site_url:
        site_url = 'https://biz-flow.org'
    tenants_url = f'{site_url}/tenants/'
    package_name = package.name if package else '-'
    trial_days = getattr(package, 'trial_days', None) or 0
    subject = f'[Biz-Flow] คำขอสมัครแพ็กเกจใหม่ — {tenant.name}'
    body = (
        f'มีผู้สมัครแพ็กเกจใหม่ รอการอนุมัติ\n\n'
        f'บริษัท/Tenant: {tenant.name}\n'
        f'Slug: {tenant.slug}\n'
        f'แพ็กเกจ: {package_name}'
        + (f' (ทดลองใช้ {trial_days} วัน)' if trial_days else '')
        + f'\n'
        f'อีเมลผู้สมัคร: {user.email or user.username}\n'
        f'เบอร์โทร: {getattr(getattr(user, "profile", None), "phone", "") or "-"}\n'
        f'สถานะ: รออนุมัติ (Tenant ยังปิดใช้งาน)\n\n'
        f'กรุณาเข้าไปอนุมัติที่:\n{tenants_url}\n'
        f'กดปุ่ม "อนุมัติ" เพื่อเปิดใช้งาน Tenant\n'
    )
    try:
        send_mail(
            subject=subject,
            message=body,
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', None),
            recipient_list=recipients,
            fail_silently=False,
        )
        logger.info('Package signup notify sent to %s for tenant %s', recipients, tenant.slug)
        return True
    except Exception:
        logger.exception('Failed to send package signup notify for tenant %s', tenant.slug)
        return False


def notify_applicant_tenant_approved(*, user, tenant):
    """Optional: email applicant when tenant is approved."""
    to_email = (user.email or '').strip()
    if not to_email:
        return False
    site_url = getattr(settings, 'SITE_URL', 'https://biz-flow.org').rstrip('/')
    login_url = f'{site_url}/login/'
    subject = f'[Biz-Flow] อนุมัติบัญชีแล้ว — {tenant.name}'
    body = (
        f'บัญชีของคุณได้รับการอนุมัติแล้ว\n\n'
        f'Tenant: {tenant.name}\n'
        f'URL: {site_url}/{tenant.slug}/\n\n'
        f'เข้าสู่ระบบได้ที่: {login_url}\n'
    )
    try:
        send_mail(
            subject=subject,
            message=body,
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', None),
            recipient_list=[to_email],
            fail_silently=False,
        )
        return True
    except Exception:
        logger.exception('Failed to send approval email to %s', to_email)
        return False


def _site_url(request=None):
    site_url = (getattr(settings, 'SITE_URL', '') or '').rstrip('/')
    if not site_url and request is not None:
        site_url = request.build_absolute_uri('/').rstrip('/')
    return site_url or 'https://biz-flow.org'


def get_tenant_user_emails(tenant):
    """Active tenant users with email addresses."""
    emails = []
    seen = set()
    for profile in tenant.user_profiles.select_related('user').all():
        user = profile.user
        if not user or not user.is_active:
            continue
        email = (user.email or '').strip()
        key = email.lower()
        if email and key not in seen:
            seen.add(key)
            emails.append(email)
    return emails


def _send_html_mail(*, subject, text_body, html_body, recipient_list, reply_to=None):
    from django.core.mail import EmailMultiAlternatives
    if not recipient_list:
        return False
    reply_list = None
    if reply_to:
        reply_list = [reply_to] if isinstance(reply_to, str) else list(reply_to)
    msg = EmailMultiAlternatives(
        subject=subject,
        body=text_body,
        from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', None),
        to=recipient_list,
        reply_to=reply_list,
    )
    msg.attach_alternative(html_body, 'text/html')
    msg.send(fail_silently=False)
    return True


def notify_admin_contact_message(*, name, email, phone, subject, message, request=None):
    """Save contact message and email admin notify recipients (with Reply-To visitor)."""
    from django.utils.html import escape
    from .models import ContactMessage

    row = ContactMessage.objects.create(
        name=name,
        email=email,
        phone=phone or '',
        subject=(subject or '')[:200],
        message=message,
    )

    recipients = get_package_signup_notify_emails()
    if not recipients:
        logger.warning('Contact form notify skipped: no admin email configured (message id=%s saved)', row.pk)
        return True  # saved in inbox even if email cannot send

    site = _site_url(request)
    inbox_url = f'{site}/contact-messages/'
    safe_subject = (subject or 'ข้อความจากหน้าติดต่อเรา').strip()[:200]
    text_body = (
        f'มีข้อความจากหน้าติดต่อเรา\n\n'
        f'ชื่อ: {name}\n'
        f'อีเมล: {email}\n'
        f'โทร: {phone or "-"}\n'
        f'หัวข้อ: {safe_subject}\n\n'
        f'{message}\n\n'
        f'ดูในระบบ: {inbox_url}\n'
        f'(กด Reply เพื่อตอบกลับไปที่ {email})\n'
    )
    html_body = f'''
    <div style="font-family:Segoe UI,Tahoma,sans-serif;line-height:1.6;color:#1f2937;">
      <h2 style="color:#0f766e;">ข้อความจากหน้าติดต่อเรา</h2>
      <table style="border-collapse:collapse;margin:16px 0;">
        <tr><td style="padding:4px 12px 4px 0;color:#64748b;">ชื่อ</td><td><strong>{escape(name)}</strong></td></tr>
        <tr><td style="padding:4px 12px 4px 0;color:#64748b;">อีเมล</td>
            <td><a href="mailto:{escape(email)}">{escape(email)}</a></td></tr>
        <tr><td style="padding:4px 12px 4px 0;color:#64748b;">โทร</td><td>{escape(phone or "-")}</td></tr>
        <tr><td style="padding:4px 12px 4px 0;color:#64748b;">หัวข้อ</td><td>{escape(safe_subject)}</td></tr>
      </table>
      <div style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;padding:16px;white-space:pre-wrap;">{escape(message)}</div>
      <p style="margin-top:20px;">
        <a href="{escape(inbox_url)}" style="display:inline-block;background:#0d9488;color:#fff;padding:10px 16px;
           border-radius:8px;text-decoration:none;font-weight:600;">เปิดกล่องข้อความในระบบ</a>
      </p>
      <p style="color:#64748b;font-size:13px;">กด Reply ในอีเมลนี้เพื่อตอบกลับไปที่ผู้ส่งโดยตรง</p>
    </div>
    '''
    try:
        _send_html_mail(
            subject=f'[Biz-Flow] ติดต่อเรา: {safe_subject}',
            text_body=text_body,
            html_body=html_body,
            recipient_list=recipients,
            reply_to=email,
        )
        row.email_sent = True
        row.save(update_fields=['email_sent'])
        logger.info('Contact message #%s emailed to %s (reply-to %s)', row.pk, recipients, email)
        return True
    except Exception:
        logger.exception('Failed contact form email for message #%s from %s', row.pk, email)
        # Still success for the user — message is stored in admin inbox
        return True


def _package_detail_lines(tenant):
    package = tenant.package
    exp_date = tenant.package_expiry_local_date()
    lock_at = tenant.package_lock_at()
    days = tenant.days_until_package_expiry()
    lines = {
        'tenant_name': tenant.name,
        'slug': tenant.slug,
        'package_name': package.name if package else '-',
        'package_code': package.code if package else '-',
        'price_label': (package.price_label if package else '') or '-',
        'price_note': (package.price_note if package else '') or '-',
        'tagline': (package.tagline if package else '') or '-',
        'trial_days': getattr(package, 'trial_days', 0) or 0,
        'expiry_date': exp_date.strftime('%d/%m/%Y') if exp_date else '-',
        'lock_date': lock_at.strftime('%d/%m/%Y %H:%M') if lock_at else '-',
        'days_left': days if days is not None else '-',
    }
    return lines


def notify_tenant_package_expiry_warning(*, tenant, request=None):
    """14-day (or less) warning before package expiry."""
    recipients = get_tenant_user_emails(tenant)
    if not recipients:
        logger.warning('Expiry warning skipped: no user emails for tenant %s', tenant.slug)
        return False

    info = _package_detail_lines(tenant)
    site = _site_url(request)
    renew_url = f'{site}/{tenant.slug}/renew/'
    subject = f'[Biz-Flow] แพ็กเกจใกล้หมดอายุ — เหลือ {info["days_left"]} วัน ({tenant.name})'
    text_body = (
        f'เรียน ผู้ใช้งาน {info["tenant_name"]}\n\n'
        f'แพ็กเกจของคุณใกล้หมดอายุแล้ว\n\n'
        f'แพ็กเกจปัจจุบัน: {info["package_name"]} ({info["package_code"]})\n'
        f'ราคา: {info["price_label"]} {info["price_note"]}\n'
        f'วันหมดอายุ: {info["expiry_date"]}\n'
        f'จำนวนวันที่เหลือ: {info["days_left"]} วัน\n'
        f'ระบบจะล็อกการใช้งานในวันที่: {info["lock_date"]} (นับจากวันหมดอายุ + 2 วัน เวลา 00:00 น.)\n\n'
        f'ต่ออายุหรือเปลี่ยนแพ็กเกจได้ที่:\n{renew_url}\n'
    )
    html_body = f'''
    <div style="font-family:Segoe UI,Tahoma,sans-serif;line-height:1.6;color:#1f2937;">
      <h2 style="color:#17385d;">แพ็กเกจใกล้หมดอายุ</h2>
      <p>เรียน ผู้ใช้งาน <strong>{info["tenant_name"]}</strong></p>
      <table style="border-collapse:collapse;margin:16px 0;">
        <tr><td style="padding:4px 12px 4px 0;color:#64748b;">แพ็กเกจปัจจุบัน</td>
            <td><strong>{info["package_name"]}</strong> ({info["package_code"]})</td></tr>
        <tr><td style="padding:4px 12px 4px 0;color:#64748b;">รายละเอียด</td>
            <td>{info["tagline"]}</td></tr>
        <tr><td style="padding:4px 12px 4px 0;color:#64748b;">ราคา</td>
            <td>{info["price_label"]} {info["price_note"]}</td></tr>
        <tr><td style="padding:4px 12px 4px 0;color:#64748b;">วันหมดอายุ</td>
            <td><strong>{info["expiry_date"]}</strong></td></tr>
        <tr><td style="padding:4px 12px 4px 0;color:#64748b;">วันที่เหลือ</td>
            <td><strong style="color:#b45309;">{info["days_left"]} วัน</strong></td></tr>
        <tr><td style="padding:4px 12px 4px 0;color:#64748b;">ล็อกระบบวันที่</td>
            <td>{info["lock_date"]} (หมดอายุ + 2 วัน เวลา 00:00 น.)</td></tr>
      </table>
      <p style="margin:24px 0;">
        <a href="{renew_url}" style="display:inline-block;background:#0d9488;color:#fff;padding:12px 20px;
           border-radius:8px;text-decoration:none;font-weight:600;margin-right:8px;">ต่ออายุแพ็กเกจ</a>
        <a href="{renew_url}" style="display:inline-block;background:#17385d;color:#fff;padding:12px 20px;
           border-radius:8px;text-decoration:none;font-weight:600;">เปลี่ยนแพ็กเกจ</a>
      </p>
      <p style="color:#64748b;font-size:13px;">หรือเปิดลิงก์: {renew_url}</p>
    </div>
    '''
    try:
        _send_html_mail(
            subject=subject, text_body=text_body, html_body=html_body, recipient_list=recipients,
        )
        logger.info('Expiry warning sent to %s for tenant %s', recipients, tenant.slug)
        return True
    except Exception:
        logger.exception('Failed expiry warning for tenant %s', tenant.slug)
        return False


def notify_tenant_package_lock_warning(*, tenant, request=None):
    """Warn that access will be locked at expiry+2 days 00:00."""
    recipients = get_tenant_user_emails(tenant)
    if not recipients:
        logger.warning('Lock warning skipped: no user emails for tenant %s', tenant.slug)
        return False

    info = _package_detail_lines(tenant)
    site = _site_url(request)
    renew_url = f'{site}/{tenant.slug}/renew/'
    subject = f'[Biz-Flow] แจ้งล็อกระบบหลังหมดอายุ — {tenant.name}'
    text_body = (
        f'เรียน ผู้ใช้งาน {info["tenant_name"]}\n\n'
        f'แพ็กเกจ {info["package_name"]} หมดอายุแล้ว หรืออยู่ในช่วงผ่อนผัน\n\n'
        f'วันหมดอายุ: {info["expiry_date"]}\n'
        f'จะไม่สามารถใช้โปรแกรมได้หลังจากวันที่: {info["lock_date"]}\n'
        f'(นับจากวันหมดอายุไปอีก 2 วัน เวลา 00:00 น.)\n\n'
        f'กรุณาต่ออายุหรือเปลี่ยนแพ็กเกจก่อนระบบล็อก:\n{renew_url}\n'
    )
    html_body = f'''
    <div style="font-family:Segoe UI,Tahoma,sans-serif;line-height:1.6;color:#1f2937;">
      <h2 style="color:#b91c1c;">แจ้งเตือน: ระบบจะล็อกการใช้งาน</h2>
      <p>เรียน ผู้ใช้งาน <strong>{info["tenant_name"]}</strong></p>
      <p>แพ็กเกจ <strong>{info["package_name"]}</strong> ({info["package_code"]}) หมดอายุแล้ว
         หรือใกล้ครบช่วงผ่อนผัน</p>
      <table style="border-collapse:collapse;margin:16px 0;">
        <tr><td style="padding:4px 12px 4px 0;color:#64748b;">วันหมดอายุ</td>
            <td><strong>{info["expiry_date"]}</strong></td></tr>
        <tr><td style="padding:4px 12px 4px 0;color:#64748b;">จะใช้โปรแกรมไม่ได้หลัง</td>
            <td><strong style="color:#b91c1c;">{info["lock_date"]}</strong></td></tr>
        <tr><td style="padding:4px 12px 4px 0;color:#64748b;">หมายเหตุ</td>
            <td>นับจากวันหมดอายุ + 2 วัน เวลา 00:00 น.</td></tr>
      </table>
      <p style="margin:24px 0;">
        <a href="{renew_url}" style="display:inline-block;background:#0d9488;color:#fff;padding:12px 20px;
           border-radius:8px;text-decoration:none;font-weight:600;margin-right:8px;">ต่ออายุแพ็กเกจ</a>
        <a href="{renew_url}" style="display:inline-block;background:#17385d;color:#fff;padding:12px 20px;
           border-radius:8px;text-decoration:none;font-weight:600;">เปลี่ยนแพ็กเกจ</a>
      </p>
    </div>
    '''
    try:
        _send_html_mail(
            subject=subject, text_body=text_body, html_body=html_body, recipient_list=recipients,
        )
        logger.info('Lock warning sent to %s for tenant %s', recipients, tenant.slug)
        return True
    except Exception:
        logger.exception('Failed lock warning for tenant %s', tenant.slug)
        return False


def notify_superusers_renewal_request(*, user, tenant, package, request=None):
    """Notify admins that a tenant requested package renewal/change."""
    recipients = get_package_signup_notify_emails()
    if not recipients:
        return False
    site = _site_url(request)
    tenants_url = f'{site}/tenants/'
    current = tenant.package.name if tenant.package_id else '-'
    subject = f'[Biz-Flow] คำขอต่ออายุ/เปลี่ยนแพ็กเกจ — {tenant.name}'
    body = (
        f'มีคำขอต่ออายุหรือเปลี่ยนแพ็กเกจ\n\n'
        f'Tenant: {tenant.name} ({tenant.slug})\n'
        f'แพ็กเกจปัจจุบัน: {current}\n'
        f'แพ็กเกจที่ขอ: {package.name} ({package.code})\n'
        f'วันหมดอายุปัจจุบัน: '
        f'{tenant.package_expiry_local_date().strftime("%d/%m/%Y") if tenant.package_expiry_local_date() else "-"}\n'
        f'ผู้ขอ: {user.email or user.username}\n\n'
        f'อนุมัติโดยตั้งแพ็กเกจและรีเซ็ตช่วงทดลองใช้ที่:\n{tenants_url}\n'
    )
    try:
        send_mail(
            subject=subject,
            message=body,
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', None),
            recipient_list=recipients,
            fail_silently=False,
        )
        return True
    except Exception:
        logger.exception('Failed renewal request notify for tenant %s', tenant.slug)
        return False


def notify_superusers_package_payment(*, payment, request=None):
    """Email superusers when a payment slip is uploaded."""
    recipients = get_package_signup_notify_emails()
    if not recipients:
        logger.warning('Package payment notify skipped: no recipient email')
        return False
    site = _site_url(request)
    admin_url = f'{site}/package-payments/'
    tenant = payment.tenant
    package = payment.package
    user = payment.user
    subject = f'[Biz-Flow] สลิปชำระแพ็กเกจรออนุมัติ — {tenant.name}'
    text_body = (
        f'มีสลิปโอนเงินรออนุมัติ\n\n'
        f'Tenant: {tenant.name} ({tenant.slug})\n'
        f'แพ็กเกจ: {package.name} ({package.code})\n'
        f'ยอด: {payment.amount:,.2f} บาท\n'
        f'ผู้ชำระ: {(user.email or user.username) if user else "-"}\n'
        f'หมายเหตุ: {payment.note or "-"}\n\n'
        f'อนุมัติที่: {admin_url}\n'
    )
    slip_note = ''
    if payment.slip:
        slip_path = f'/package-payments/{payment.pk}/slip/'
        slip_note = f'<p>สลิป: <a href="{site}{slip_path}">{site}{slip_path}</a></p>'
    html_body = f'''
    <div style="font-family:Segoe UI,Tahoma,sans-serif;line-height:1.6;color:#1f2937;">
      <h2 style="color:#17385d;">สลิปชำระแพ็กเกจรออนุมัติ</h2>
      <table style="border-collapse:collapse;margin:16px 0;">
        <tr><td style="padding:4px 12px 4px 0;color:#64748b;">Tenant</td>
            <td><strong>{tenant.name}</strong> ({tenant.slug})</td></tr>
        <tr><td style="padding:4px 12px 4px 0;color:#64748b;">แพ็กเกจ</td>
            <td>{package.name} ({package.code})</td></tr>
        <tr><td style="padding:4px 12px 4px 0;color:#64748b;">ยอดชำระ</td>
            <td><strong>{payment.amount:,.2f} บาท</strong></td></tr>
        <tr><td style="padding:4px 12px 4px 0;color:#64748b;">ผู้ชำระ</td>
            <td>{(user.email or user.username) if user else "-"}</td></tr>
        <tr><td style="padding:4px 12px 4px 0;color:#64748b;">หมายเหตุ</td>
            <td>{payment.note or "-"}</td></tr>
      </table>
      {slip_note}
      <p style="margin:24px 0;">
        <a href="{admin_url}" style="display:inline-block;background:#0d9488;color:#fff;padding:12px 20px;
           border-radius:8px;text-decoration:none;font-weight:600;">ไปหน้าอนุมัติ</a>
      </p>
    </div>
    '''
    try:
        _send_html_mail(
            subject=subject, text_body=text_body, html_body=html_body, recipient_list=recipients,
        )
        return True
    except Exception:
        logger.exception('Failed package payment notify for payment %s', payment.pk)
        return False


def notify_applicant_package_payment_result(*, payment, approved):
    """Email tenant user when payment is approved or rejected."""
    user = payment.user
    to_email = ((user.email if user else '') or '').strip()
    if not to_email:
        # fallback first tenant user email
        emails = get_tenant_user_emails(payment.tenant)
        to_email = emails[0] if emails else ''
    if not to_email:
        return False

    site = _site_url()
    login_url = f'{site}/login/'
    tenant = payment.tenant
    package = payment.package
    if approved:
        exp = tenant.package_expiry_local_date()
        exp_txt = exp.strftime('%d/%m/%Y') if exp else '-'
        subject = f'[Biz-Flow] อนุมัติการชำระแพ็กเกจแล้ว — {package.name}'
        text_body = (
            f'การชำระเงินของคุณได้รับการอนุมัติแล้ว\n\n'
            f'Tenant: {tenant.name}\n'
            f'แพ็กเกจ: {package.name}\n'
            f'ยอด: {payment.amount:,.2f} บาท\n'
            f'ใช้ได้ถึง: {exp_txt}\n\n'
            f'เข้าสู่ระบบ: {login_url}\n'
            f'ใช้งาน: {site}/{tenant.slug}/\n'
        )
        html_body = f'''
        <div style="font-family:Segoe UI,Tahoma,sans-serif;line-height:1.6;color:#1f2937;">
          <h2 style="color:#0d9488;">อนุมัติการชำระแพ็กเกจแล้ว</h2>
          <p>แพ็กเกจ <strong>{package.name}</strong> ของ <strong>{tenant.name}</strong> พร้อมใช้งานแล้ว</p>
          <p>ยอดชำระ: <strong>{payment.amount:,.2f} บาท</strong><br>
             ใช้ได้ถึง: <strong>{exp_txt}</strong></p>
          <p><a href="{site}/{tenant.slug}/" style="display:inline-block;background:#0d9488;color:#fff;
             padding:12px 20px;border-radius:8px;text-decoration:none;font-weight:600;">เข้าใช้งาน</a></p>
        </div>
        '''
    else:
        subject = f'[Biz-Flow] การชำระแพ็กเกจไม่ผ่านการอนุมัติ — {package.name}'
        text_body = (
            f'การชำระเงินของคุณไม่ผ่านการอนุมัติ\n\n'
            f'Tenant: {tenant.name}\n'
            f'แพ็กเกจ: {package.name}\n'
            f'ยอด: {payment.amount:,.2f} บาท\n'
            f'หมายเหตุจากผู้ดูแล: {payment.admin_note or "-"}\n\n'
            f'กรุณาตรวจสอบสลิปแล้วอัปโหลดใหม่ที่หน้าต่ออายุ\n'
            f'{site}/{tenant.slug}/renew/\n'
        )
        html_body = f'''
        <div style="font-family:Segoe UI,Tahoma,sans-serif;line-height:1.6;color:#1f2937;">
          <h2 style="color:#b91c1c;">การชำระไม่ผ่านการอนุมัติ</h2>
          <p>แพ็กเกจ <strong>{package.name}</strong> — ยอด {payment.amount:,.2f} บาท</p>
          <p>หมายเหตุ: {payment.admin_note or "-"}</p>
          <p><a href="{site}/{tenant.slug}/renew/pay/{package.id}/">อัปโหลดสลิปใหม่</a></p>
        </div>
        '''
    try:
        _send_html_mail(
            subject=subject, text_body=text_body, html_body=html_body, recipient_list=[to_email],
        )
        return True
    except Exception:
        logger.exception('Failed payment result email to %s', to_email)
        return False
