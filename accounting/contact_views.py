"""Public Contact Us page + superuser inbox."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .mail_notify import notify_admin_contact_message
from .models import AppSetting, ContactMessage


def _contact_context(app=None):
    app = app or AppSetting.get_singleton()
    company = (app.billing_company_name or app.app_title or '').strip()
    public_email = (app.contact_email or app.notify_email or '').strip()
    return {
        'app': app,
        'company_name': company,
        'company_address': (app.billing_address or '').strip(),
        'company_tax_id': (app.billing_tax_id or '').strip(),
        'contact_phone': (app.contact_phone or '').strip(),
        'contact_email': public_email,
        'contact_website': (app.contact_website or '').strip(),
        'contact_line': (app.contact_line or '').strip(),
        'contact_hours': (app.contact_hours or '').strip(),
    }


@require_http_methods(['GET', 'POST'])
def contact_view(request):
    app = AppSetting.get_singleton()
    ctx = _contact_context(app)
    form_data = {
        'name': '',
        'email': '',
        'phone': '',
        'subject': '',
        'message': '',
    }

    if request.method == 'POST':
        if (request.POST.get('company_website') or '').strip():
            messages.success(request, 'ส่งข้อความเรียบร้อยแล้ว ขอบคุณที่ติดต่อเรา')
            return redirect('contact')

        form_data = {
            'name': (request.POST.get('name') or '').strip()[:120],
            'email': (request.POST.get('email') or '').strip()[:254],
            'phone': (request.POST.get('phone') or '').strip()[:40],
            'subject': (request.POST.get('subject') or '').strip()[:200],
            'message': (request.POST.get('message') or '').strip()[:4000],
        }
        errors = []
        if not form_data['name']:
            errors.append('กรุณาระบุชื่อ')
        if not form_data['email'] or '@' not in form_data['email']:
            errors.append('กรุณาระบุอีเมลที่ถูกต้อง')
        if not form_data['message'] or len(form_data['message']) < 5:
            errors.append('กรุณาระบุข้อความอย่างน้อย 5 ตัวอักษร')

        if errors:
            for err in errors:
                messages.error(request, err)
        else:
            notify_admin_contact_message(
                name=form_data['name'],
                email=form_data['email'],
                phone=form_data['phone'],
                subject=form_data['subject'] or 'ข้อความจากหน้าติดต่อเรา',
                message=form_data['message'],
                request=request,
            )
            messages.success(
                request,
                'ส่งข้อความเรียบร้อยแล้ว — ทีมงานได้รับข้อความแล้วและจะติดต่อกลับทางอีเมล',
            )
            return redirect('contact')

    ctx.update({
        'form': form_data,
        'section': 'contact',
    })
    return render(request, 'accounting/contact.html', ctx)


@login_required
@require_http_methods(['GET', 'POST'])
def contact_messages_admin_view(request):
    """Superuser inbox for Contact Us form submissions."""
    if not request.user.is_superuser:
        return HttpResponseForbidden('เฉพาะ Superuser')

    if request.method == 'POST':
        msg = get_object_or_404(ContactMessage, pk=request.POST.get('message_id'))
        action = request.POST.get('action')
        if action == 'mark_read':
            msg.is_read = True
            msg.save(update_fields=['is_read'])
            messages.success(request, 'ทำเครื่องหมายว่าอ่านแล้ว')
        elif action == 'mark_unread':
            msg.is_read = False
            msg.save(update_fields=['is_read'])
        elif action == 'delete':
            msg.delete()
            messages.success(request, 'ลบข้อความแล้ว')
        return redirect('contact_messages_admin')

    unread = ContactMessage.objects.filter(is_read=False).count()
    rows = list(ContactMessage.objects.all()[:100])
    return render(request, 'accounting/contact_messages_admin.html', {
        'rows': rows,
        'unread': unread,
    })
