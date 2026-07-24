# Generated manually for TenantActivityLog

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('accounting', '0074_package_payment_promptpay'),
    ]

    operations = [
        migrations.CreateModel(
            name='TenantActivityLog',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('username', models.CharField(blank=True, default='', max_length=150)),
                ('category', models.CharField(choices=[('user', 'ผู้ใช้'), ('account', 'ผังบัญชี'), ('package', 'แพ็กเกจ'), ('document', 'เอกสาร')], db_index=True, max_length=20)),
                ('action', models.CharField(db_index=True, max_length=64)),
                ('summary', models.CharField(max_length=500)),
                ('object_type', models.CharField(blank=True, default='', max_length=80)),
                ('object_id', models.CharField(blank=True, default='', max_length=80)),
                ('object_label', models.CharField(blank=True, default='', max_length=255)),
                ('detail', models.TextField(blank=True, default='')),
                ('ip_address', models.CharField(blank=True, default='', max_length=64)),
                ('created_at', models.DateTimeField(auto_now_add=True, db_index=True)),
                ('tenant', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='activity_logs', to='accounting.tenant')),
                ('user', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='tenant_activity_logs', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name': 'บันทึกกิจกรรม Tenant',
                'verbose_name_plural': 'บันทึกกิจกรรม Tenant',
                'ordering': ['-created_at', '-id'],
            },
        ),
        migrations.AddIndex(
            model_name='tenantactivitylog',
            index=models.Index(fields=['tenant', '-created_at'], name='accounting__tenant__actlog_ca_idx'),
        ),
        migrations.AddIndex(
            model_name='tenantactivitylog',
            index=models.Index(fields=['tenant', 'category', '-created_at'], name='accounting__tenant__actlog_cat_idx'),
        ),
    ]
